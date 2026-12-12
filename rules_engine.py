"""UniGuide rule engine: explicit IF-THEN rules with a human-readable trace.

Hard rules (eligibility)
  AM-CITIZEN   IF student is a Malaysian citizen                     THEN pass ELSE fail
  AM-n         IF grade(subject) >= min_grade (per Syarat Am line)    THEN pass ELSE fail
  KHAS-n       IF grade(subject) >= min_grade (per Syarat Khas line)  THEN pass ELSE fail
               n_of_groups: IF N distinct subjects (one per listed group, "/" = ATAU) reach min_grade
               any_n:       IF N subjects (not already counted, when stated) reach min_grade
               any_of:      IF any ATAU alternative passes
  KHAS-BUMI    IF program is open to Bumiputera only THEN student must be Bumiputera
  KHAS-TEST    IF program requires a test / interview THEN flag (cannot be checked offline)

Soft rules (ranking, eligible programs + near-misses)
  S-CAREER     IF program.field == career target                THEN +40
  S-CAREER-2   IF career target in program.secondary_fields      THEN +20
  S-TRAIT      IF student trait in program.traits                THEN +15 each (max +30)
  S-STRENGTH   IF student has >= A- in a subject named in Syarat Khas (excluding BI/BM/Sejarah) THEN +15
  S-MERIT      IF estimated merit >= program's average merit     THEN +15
               IF estimated merit is > 10 points below average   THEN -10 (competitiveness warning)
  NEAR-MISS    IF not eligible AND only grade shortfalls remain AND total shortfall <= 2 grade steps
               THEN list as near-miss with the exact gap to close

Chance tiers (eligible programs, by estimated merit vs the program's published average merit)
  CHANCE-GOOD         IF estimated merit >= average            THEN "Good chance"
  CHANCE-COMPETITIVE  IF 0 < average - estimated merit <= 10  THEN "Competitive"
                      (also programs with no published average: new programs)
  CHANCE-REACH        IF average - estimated merit > 10        THEN "Reach"
"""
from itertools import combinations

from knowledge_base import FIELDS, GRADE_ORDER, GRADE_POINTS, GRADE_RANK, MERIT_STREAMS, MERIT_UNIVERSAL, TRAITS

NEAR_MISS_MAX_STEPS = 2
NOT_TAKEN_PENALTY = 99  # a subject not taken cannot be "closed" by improving a grade
COMPETITIVE_BAND = 10.0
BASE_SUBJECTS_FOR_STRENGTH_EXCLUDE = {"bahasa inggeris", "bahasa melayu", "sejarah"}


def norm(s):
    return " ".join(s.lower().replace("&amp;", "&").split())


def at_least(g):
    return "a pass (E or better)" if g == "E" else f"{g} or better"


def cap(s):
    return s[:1].upper() + s[1:]


def list_subjects(names, limit=4):
    names = list(names)
    if len(names) <= limit + 1:
        return " or ".join([", ".join(names[:-1]), names[-1]]) if len(names) > 1 else names[0]
    return ", ".join(names[:limit]) + f" or {len(names) - limit} more"


class Student:
    def __init__(self, grades, traits=(), career=None, bumiputera=True, citizen=True, kokurikulum=0.0, stream=None):
        self.grades = {norm(k): v for k, v in grades.items() if v in GRADE_RANK}
        self.display = {norm(k): k for k in grades}
        self.traits = [t for t in traits if t in TRAITS]
        self.career = career if career in FIELDS else None
        self.bumiputera = bool(bumiputera)
        self.citizen = bool(citizen)
        self.kokurikulum = max(0.0, min(10.0, float(kokurikulum or 0)))
        self.stream = stream if stream in MERIT_STREAMS else None   # None = "not sure": use the best-scoring stream

    def grade(self, subject):
        return self.grades.get(norm(subject))

    def name(self, key):
        return self.display.get(key, key.title())

    def merit_breakdown(self):
        """UPU's official SPM merit formula (e-Panduan Kalkulator Merit):
        ((Wajib/72*40 + Pakej/36*30 + Tambahan/36*10) / 80) * 90 + Ko-kurikulum.
        Uses the student's stream (aliran) when given; otherwise scores every stream and keeps the highest.
        Subjects not taken count as 0, as TIADA does on e-Panduan."""
        if not self.grades:
            return {"merit": 0.0, "stream": self.stream, "stream_label": None, "stream_chosen": bool(self.stream)}
        pts = {s: GRADE_POINTS[g] for s, g in self.grades.items()}
        wajib = sum(pts.get(s, 0) for s in MERIT_UNIVERSAL)
        rest = {s: p for s, p in pts.items() if s not in MERIT_UNIVERSAL}
        best = None
        streams = {self.stream: MERIT_STREAMS[self.stream]} if self.stream else MERIT_STREAMS
        for code, (label, allowed, n) in streams.items():
            pakej = sorted(((p, s) for s, p in rest.items() if s in allowed), reverse=True)[:n]
            used = {s for _, s in pakej}
            tambahan = sorted((p for s, p in rest.items() if s not in used), reverse=True)[:2]
            total = wajib / 72 * 40 + sum(p for p, _ in pakej) / (18 * n) * 30 + sum(tambahan) / 36 * 10
            merit = round(total / 80 * 90 + self.kokurikulum, 2)
            if best is None or merit > best["merit"]:
                best = {"merit": merit, "stream": code, "stream_label": label, "stream_chosen": bool(self.stream)}
        return best

    def estimated_merit(self):
        return self.merit_breakdown()["merit"]


def steps_short(grade, min_grade):
    """0 if grade meets min_grade, else number of grade steps missing (NOT_TAKEN_PENALTY if absent)."""
    if grade is None or grade == "TH":
        return NOT_TAKEN_PENALTY
    return max(0, GRADE_RANK[grade] - GRADE_RANK[min_grade])


def gap_item(subject, have, need):
    s = steps_short(have, need)
    return {"subject": subject, "have": have, "need": need,
            "steps": None if s >= NOT_TAKEN_PENALTY else s}


# ------------------------------------------------------------------ plain labels
def req_label(req):
    t = req["type"]
    if t == "subject":
        return f"{req['subject']}: {at_least(req['min_grade'])}"
    if t == "n_of_groups":
        n, g, groups = req["n"], req["min_grade"], req["groups"]
        if len(groups) == 1:
            subjects = groups[0]
            if n == 1:
                return f"{cap(at_least(g))} in {list_subjects(subjects)}"
            return f"{cap(at_least(g))} in {n} of: {list_subjects(subjects)}"
        if all(len(x) == 1 for x in groups):
            flat = [x[0] for x in groups]
            return f"{cap(at_least(g))} in {n} of: {list_subjects(flat)}"
        parts = " and ".join(f"one of {list_subjects(x, 3)}" for x in groups[:n] if x)
        return f"{cap(at_least(g))} in {n} subjects: {parts}"
    if t == "any_n":
        which = "other" if req.get("exclude_counted") else "more"
        return f"{cap(at_least(req['min_grade']))} in {req['n']} {which} subject{'s' if req['n'] > 1 else ''}"
    if t == "any_of":
        return "Either: " + "; or: ".join(req_label(o) for o in req["options"])
    return req.get("text", "")


def req_subjects(req):
    if req["type"] == "subject":
        return [req["subject"]]
    if req["type"] == "n_of_groups":
        return [s for g in req["groups"] for s in g]
    if req["type"] == "any_of":
        return [s for o in req["options"] for s in req_subjects(o)]
    return []


# ---------------------------------------------------------------- requirement evaluators
# Each returns dict(ok, gap, used, evidence, gaps, detail)
def eval_subject(req, st, counted):
    subj, mg = req["subject"], req["min_grade"]
    g = st.grade(subj)
    gap = steps_short(g, mg)
    used = {norm(subj)} if g else set()
    if gap == 0:
        return dict(ok=True, gap=0, used=used, detail=f"You have {g}.", gaps=[])
    if g is None:
        detail = f"You haven't entered a grade for {subj}."
    else:
        detail = f"You have {g}, {gap} grade step{'s' if gap > 1 else ''} short."
    return dict(ok=False, gap=gap, used=used, detail=detail, gaps=[gap_item(subj, g, mg)])


def eval_n_of_groups(req, st, counted):
    n, mg, groups = req["n"], req["min_grade"], req["groups"]
    group_sets = [[groups[0]] * n] if len(groups) == 1 else [list(c) for c in combinations(groups, min(n, len(groups)))]
    best = (NOT_TAKEN_PENALTY * n + 1, None)
    for gs in group_sets:
        def search(i, used, cost, picks):
            nonlocal best
            if cost >= best[0]:
                return
            if i == len(gs):
                best = (cost, list(picks))
                return
            for subj in gs[i]:
                k = norm(subj)
                if k in used:
                    continue
                c = steps_short(st.grade(subj), mg)
                picks.append((subj, st.grade(subj), c))
                search(i + 1, used | {k}, cost + c, picks)
                picks.pop()
        search(0, set(), 0, [])
    cost, picks = best
    if not picks:
        return dict(ok=False, gap=NOT_TAKEN_PENALTY, used=set(), gaps=[],
                    detail="You haven't taken enough of the listed subjects.")
    used = {norm(s) for s, g, c in picks if c == 0}
    if cost == 0:
        return dict(ok=True, gap=0, used=used, gaps=[],
                    detail="You have " + ", ".join(f"{g} in {s}" for s, g, _ in picks) + ".")
    taken = [(s, g, c) for s, g, c in picks if g]
    if not taken:
        return dict(ok=False, gap=cost, used=used, gaps=[],
                    detail=("You haven't taken any of these subjects." if n == 1
                            else f"You haven't taken {n} of these subjects."))
    short = [(s, g, c) for s, g, c in picks if c]
    gaps = [gap_item(s, g, mg) for s, g, _ in short]
    parts = []
    for s, g, c in short:
        parts.append(f"{s}: you have {g}, {c} step{'s' if c > 1 else ''} short" if g else f"{s}: not taken")
    return dict(ok=False, gap=cost, used=used, gaps=gaps, detail="Closest: " + "; ".join(parts) + ".")


def eval_any_n(req, st, counted):
    n, mg = req["n"], req["min_grade"]
    pool = [(k, g) for k, g in st.grades.items() if not (req.get("exclude_counted") and k in counted)]
    pool.sort(key=lambda kg: GRADE_RANK[kg[1]])
    chosen = pool[:n]
    cost = sum(steps_short(g, mg) for _, g in chosen) + NOT_TAKEN_PENALTY * (n - len(chosen))
    used = {k for k, g in chosen if steps_short(g, mg) == 0}
    shown = ", ".join(f"{g} in {st.name(k)}" for k, g in chosen)
    if cost == 0:
        return dict(ok=True, gap=0, used=used, gaps=[], detail=f"Counted: {shown}.")
    if len(chosen) < n:
        detail = (f"You need {n} more subject{'s' if n > 1 else ''} not already counted"
                  + (f"; you only have {shown}." if chosen else "; none left."))
        return dict(ok=False, gap=cost, used=used, gaps=[], detail=detail)
    gaps = [gap_item(st.name(k), g, mg) for k, g in chosen if steps_short(g, mg)]
    return dict(ok=False, gap=cost, used=used, gaps=gaps,
                detail=f"Your best remaining subjects (not yet counted) are {shown}.")


def eval_any_of(req, st, counted):
    results = [evaluate_req(o, st, counted) for o in req["options"]]
    for r in results:
        if r["ok"]:
            return dict(r, detail="One of the options is met. " + r["detail"])
    best = min(results, key=lambda r: r["gap"])
    return dict(best, detail="None of the options is met yet. " + best["detail"])


EVALUATORS = {"subject": eval_subject, "n_of_groups": eval_n_of_groups,
              "any_n": eval_any_n, "any_of": eval_any_of}


def evaluate_req(req, st, counted):
    return EVALUATORS[req["type"]](req, st, counted)


def run_section(section, prefix, st, unmet, already_counted=()):
    """Evaluate a Syarat Am/Khas section; 'counted' tracks subjects already used."""
    counted, gaps_total, local = set(already_counted), 0, []
    sec_name = "Syarat Am" if prefix == "AM" else "Syarat Khas"
    reqs = list(enumerate(section["requirements"], 1))
    reqs.sort(key=lambda ir: ir[1]["type"] == "any_n")  # specific rules first, then "not yet counted"
    for i, req in reqs:
        r = evaluate_req(req, st, counted)
        counted |= r["used"]
        rid = f"{prefix}-{i}"
        item = {"id": rid, "outcome": "pass" if r["ok"] else "fail", "label": req_label(req),
                "detail": r["detail"], "official": req.get("text", ""),
                "subjects": req_subjects(req) if req["type"] != "subject" else [], "gaps": r["gaps"]}
        local.append((i, item))
        if not r["ok"]:
            gaps_total += r["gap"]
            unmet.append((prefix, i, {"id": rid, "section": sec_name, "label": item["label"],
                                      "detail": r["detail"], "official": item["official"],
                                      "subjects": item["subjects"], "gaps": r["gaps"],
                                      "steps": None if r["gap"] >= NOT_TAKEN_PENALTY else r["gap"]}))
    return [it for _, it in sorted(local, key=lambda x: x[0])], gaps_total


def evaluate_program(p, st):
    unmet_raw, flags, blocking = [], [], []
    am_items = [{"id": "AM-CITIZEN", "outcome": "pass" if st.citizen else "fail",
                 "label": "Malaysian citizen with MyKad",
                 "detail": "You said you are a Malaysian citizen." if st.citizen else "You said you are not a Malaysian citizen.",
                 "official": "Warganegara Malaysia yang mempunyai No. Kad Pengenalan / My Kad.", "subjects": [], "gaps": []}]
    if not st.citizen:
        blocking.append("citizen")
        unmet_raw.append(("AM", 0, {"id": "AM-CITIZEN", "section": "Syarat Am", "label": am_items[0]["label"],
                                    "detail": am_items[0]["detail"], "official": am_items[0]["official"],
                                    "subjects": [], "gaps": [], "steps": None}))
    items, am_gap = run_section(p["syarat_am"], "AM", st, unmet_raw)
    am_items += items
    am_named = {norm(r["subject"]) for r in p["syarat_am"]["requirements"] if r["type"] == "subject"}
    khas_items, khas_gap = run_section(p["syarat_khas"], "KHAS", st, unmet_raw, am_named)

    for sc in p["syarat_khas"].get("special_conditions", []):
        if sc["type"] == "bumiputera":
            ok = st.bumiputera
            khas_items.append({"id": "KHAS-BUMI", "outcome": "pass" if ok else "fail",
                               "label": "Open to Bumiputera applicants only",
                               "detail": "You said you are Bumiputera." if ok else "You said you are not Bumiputera.",
                               "official": sc["text"], "subjects": [], "gaps": []})
            if not ok:
                blocking.append("bumiputera")
                unmet_raw.append(("KHAS", 900, {"id": "KHAS-BUMI", "section": "Syarat Khas",
                                                "label": "Open to Bumiputera applicants only",
                                                "detail": "You said you are not Bumiputera.", "official": sc["text"],
                                                "subjects": [], "gaps": [], "steps": None}))
        elif sc["type"] in ("interview", "health", "note"):
            label = {"interview": "Pass the program's test and/or interview (temu duga)",
                     "health": "Meet the stated health or physical condition",
                     "note": "Additional condition"}[sc["type"]]
            khas_items.append({"id": "KHAS-TEST" if sc["type"] == "interview" else "KHAS-NOTE", "outcome": "flag",
                               "label": label, "detail": "UniGuide can't check this from SPM grades.",
                               "official": sc["text"], "subjects": [], "gaps": []})
            flags.append({"type": sc["type"], "label": label, "official": sc["text"]})

    unmet = [u for _, _, u in sorted(unmet_raw, key=lambda x: (x[0] != "AM", x[1]))]
    total_gap = am_gap + khas_gap
    eligible = not unmet
    near_miss = (not eligible and not blocking and total_gap <= NEAR_MISS_MAX_STEPS)

    est = st.estimated_merit()
    m = p.get("merit")
    if m is None:
        merit_band = "none"
    elif est >= m:
        merit_band = "above"
    elif m - est <= COMPETITIVE_BAND:
        merit_band = "close"
    else:
        merit_band = "below"
    chance = None
    if eligible:
        chance = {"above": "good", "close": "competitive", "none": "competitive", "below": "reach"}[merit_band]

    rank_items, score = (score_program(p, st, est) if (eligible or near_miss) else ([], None))
    status = "eligible" if eligible else ("near" if near_miss else "no")
    return {
        "code": p["code"], "name": p["name"], "merit": m, "estimated_merit": est,
        "merit_band": merit_band, "merit_gap": None if m is None else round(est - m, 1),
        "badges": [b for b in p.get("badges", []) if b != "Bumiputera"], "markers": p.get("markers", []),
        "field": p["field"], "field_label": FIELDS.get(p["field"], p["field"]),
        "traits": p.get("traits", []), "status": status, "eligible": eligible, "near_miss": near_miss,
        "chance": chance, "steps_short": total_gap if near_miss else None,
        "fit_score": score, "unmet": unmet, "flags": flags, "blocked_by": blocking,
        "trace": {"am": am_items, "khas": khas_items, "rank": rank_items},
    }


def khas_subjects(p):
    out = set()
    for r in p["syarat_khas"]["requirements"]:
        out.update(req_subjects(r))
    return {s for s in out if norm(s) not in BASE_SUBJECTS_FOR_STRENGTH_EXCLUDE}


def score_program(p, st, est):
    items, score = [], 0

    def add(rid, ok, pts, label, detail):
        nonlocal score
        if ok:
            score += pts
        items.append({"id": rid, "outcome": "pass" if ok else "miss", "points": pts if ok else 0,
                      "label": label, "detail": detail})

    if st.career:
        target = FIELDS[st.career]
        if p["field"] == st.career:
            add("S-CAREER", True, 40, f"Matches your career target: {target}", "Same field as the program.")
        elif st.career in p.get("secondary_fields", []):
            add("S-CAREER-2", True, 20, f"Related to your career target: {target}",
                f"Its main field is {FIELDS[p['field']]}.")
        else:
            add("S-CAREER", False, 40, "Different field from your career target",
                f"This program is {FIELDS[p['field']]}; you picked {target}.")

    matched = [t for t in st.traits if t in p.get("traits", [])]
    if st.traits:
        add("S-TRAIT", bool(matched), min(30, 15 * len(matched)),
            ("Suits your working style: " + ", ".join(TRAITS[t].split(" /")[0].lower() for t in matched)) if matched
            else "Doesn't match the working style you picked",
            "This program suits people who are " + ", ".join(TRAITS[t].split(" /")[0].lower() for t in p.get("traits", [])) + ".")

    strong = sorted(s for s in khas_subjects(p) if st.grade(s) and GRADE_RANK[st.grade(s)] <= GRADE_RANK["A-"])
    add("S-STRENGTH", bool(strong), 15,
        ("You're strong in its key subjects: " + ", ".join(f"{s} {st.grade(s)}" for s in strong)) if strong
        else "No A-range grade in its key subjects",
        "Key subjects are the ones named in its Syarat Khas.")

    m = p.get("merit")
    if m is None:
        items.append({"id": "S-MERIT", "outcome": "info", "points": 0,
                      "label": "No average merit published yet", "detail": "New program, so there's no merit history."})
    elif est >= m:
        add("S-MERIT", True, 15, "Your estimated merit is at or above the average",
            f"About {est:g}% against an average of {m:g}%.")
    elif m - est > COMPETITIVE_BAND:
        score -= 10
        items.append({"id": "S-MERIT", "outcome": "warn", "points": -10,
                      "label": "Your estimated merit is well below the average",
                      "detail": f"About {est:g}% against an average of {m:g}%: a reach for you."})
    else:
        add("S-MERIT", False, 15, "Your estimated merit is a little below the average",
            f"About {est:g}% against an average of {m:g}%.")
    return items, max(0, min(100, score))


def evaluate_all(programs, student):
    results = [evaluate_program(p, student) for p in programs]
    key = lambda r: (-(r["fit_score"] or 0), -(r["merit_gap"] if r["merit_gap"] is not None else -99), r["name"])
    eligible = sorted([r for r in results if r["eligible"]], key=key)
    near = sorted([r for r in results if r["near_miss"]], key=lambda r: (r["steps_short"], key(r)))
    other = sorted([r for r in results if r["status"] == "no"], key=lambda r: (len(r["unmet"]), r["name"]))
    blocked_all = None
    if results and not eligible and not near:
        for reason in ("citizen", "bumiputera"):
            if all(reason in r["blocked_by"] for r in results):
                blocked_all = reason
                break
    return {
        "student": {"estimated_merit": student.estimated_merit(), "merit_stream": student.merit_breakdown()["stream_label"], "stream_chosen": bool(student.stream), "traits": student.traits,
                    "career": student.career, "bumiputera": student.bumiputera, "citizen": student.citizen},
        "counts": {"total": len(results), "eligible": len(eligible), "near_miss": len(near), "other": len(other),
                   "good": sum(r["chance"] == "good" for r in eligible),
                   "competitive": sum(r["chance"] == "competitive" for r in eligible),
                   "reach": sum(r["chance"] == "reach" for r in eligible)},
        "blocked_all": blocked_all,
        "eligible": eligible, "near_miss": near, "not_eligible": other,
    }


__all__ = ["Student", "evaluate_all", "evaluate_program", "GRADE_ORDER"]
