"""Convert data/raw_scrape.json (captured from e-Panduan via Playwright MCP) into the
structured data/uitm_diplomas.json consumed by the rule engine.

Usage:  python scraper/parse_raw.py
"""
import html
import json
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from knowledge_base import PROGRAM_PROFILES  # noqa: E402

RAW = ROOT / "data" / "raw_scrape.json"
OUT = ROOT / "data" / "uitm_diplomas.json"
LOG = ROOT / "data" / "scrape_log.json"

NUM_WORDS = {"SATU": 1, "DUA": 2, "TIGA": 3, "EMPAT": 4, "LIMA": 5, "ENAM": 6}
VOID = {"br", "hr", "img", "input", "meta", "link"}


# ---------------------------------------------------------------- tiny DOM
class Node:
    def __init__(self, tag, parent=None):
        self.tag, self.parent, self.children = tag, parent, []

    def text(self, skip=("table",)):
        out = []
        for c in self.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag not in skip:
                out.append(c.text(skip))
        return re.sub(r"\s+", " ", " ".join(out)).strip()

    def find_all(self, tag):
        for c in self.children:
            if isinstance(c, Node):
                if c.tag == tag:
                    yield c
                yield from c.find_all(tag)


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        if data.strip():
            self.cur.children.append(data)


def parse_html(s):
    b = Builder()
    b.feed(s)
    return b.root


# ------------------------------------------------------------ normalisation
def canon_subject(name):
    name = html.unescape(name).strip().rstrip(".").strip()
    name = re.sub(r"\s+", " ", name)
    if name.isupper():
        name = name.title()
    return name


def parse_count(text):
    m = re.search(r"\b(SATU|DUA|TIGA|EMPAT|LIMA|ENAM)\s*\((\d+)\)", text)
    return int(m.group(2)) if m else 1


def parse_grade(text):
    m = re.search(r"Gred\s+([A-G][+-]?)", text)
    if m:
        return m.group(1)
    m = re.search(r"\b([A-G][+-]?)\s+dalam\b", text)  # "DUA (2) C dalam ..."
    return m.group(1) if m else None


# Non-academic eligibility lines are out of UniGuide's scope: never parsed or kept.
OUT_OF_SCOPE = re.compile(r"(?i)warganegara|berketurunan|bumiputera")


def classify_special(text):
    t = text.lower()
    if "temu duga" in t or "temuduga" in t or "ujian" in t:
        return {"type": "interview", "text": text}
    if any(k in t for k in ("buta warna", "rabun warna", "kesihatan", "cacat", "fizikal", "tidak mempunyai")):
        return {"type": "health", "text": text}
    return {"type": "note", "text": text}


def unit_to_requirement(node_text, table_rows):
    """Turn one requirement sentence (+ its subject table) into a REQ dict or None."""
    grade = parse_grade(node_text)
    if not grade or "Gred" not in node_text:
        return None
    n = parse_count(node_text)
    if "mana-mana" in node_text:
        excl = bool(re.search(r"selain|belum (diambil )?(kira|dikira)", node_text))
        return {"type": "any_n", "n": n, "min_grade": grade, "exclude_counted": excl,
                "text": node_text}
    if table_rows:
        groups = [[canon_subject(s) for s in row.split(" / ") if s.strip()] for row in table_rows]
        return {"type": "n_of_groups", "n": n, "min_grade": grade, "groups": groups,
                "text": node_text + " " + " • ".join(" / ".join(g) for g in groups)}
    m = re.search(r"mata ?pelajaran\s+(.+)$", node_text)
    if m:
        return {"type": "subject", "subject": canon_subject(m.group(1)), "min_grade": grade,
                "text": node_text}
    return None


def parse_khas(khas_html):
    root = parse_html(khas_html)
    ol = next(root.find_all("ol"), root)
    reqs, specials, raw = [], [], []
    pending_or = False

    def handle_unit(node):
        nonlocal pending_or
        txt = node.text()
        rows = [td.text() for tr in node.find_all("tr") for td in list(tr.find_all("td"))[1:2]]
        if not txt or OUT_OF_SCOPE.search(txt):
            return
        raw.append(txt + ((" " + " • ".join(rows)) if rows else ""))
        req = unit_to_requirement(txt, rows)
        if req is None:
            specials.append(classify_special(txt))
            return
        if pending_or and reqs:
            prev = reqs.pop()
            opts = prev["options"] if prev["type"] == "any_of" else [prev]
            reqs.append({"type": "any_of", "options": opts + [req],
                         "text": " ATAU ".join(o["text"] for o in opts + [req])})
            pending_or = False
        else:
            reqs.append(req)

    def walk(container):
        nonlocal pending_or
        for c in container.children:
            if isinstance(c, str):
                continue
            if c.tag == "li":
                handle_unit(c)
            elif c.tag == "p" and c.text().strip().upper() == "ATAU":
                pending_or = True
                raw.append("ATAU")
            elif c.tag == "div":
                if any(True for _ in c.find_all("li")):
                    walk(c)
                elif c.text():
                    handle_unit(c)

    walk(ol)
    return reqs, specials, raw


def parse_am(items):
    reqs, specials = [], []
    for it in items:
        if "Memiliki Sijil Pelajaran Malaysia" in it or OUT_OF_SCOPE.search(it):
            continue
        m = re.match(r"Gred\s+([A-G][+-]?)\s+bagi\s+matapelajaran\s+(.+?)\.?$", it)
        if m:
            reqs.append({"type": "subject", "subject": canon_subject(m.group(2)),
                         "min_grade": m.group(1), "text": it})
            continue
        if "mana-mana" in it:
            reqs.append({"type": "any_n", "n": parse_count(it), "min_grade": parse_grade(it),
                         "exclude_counted": "belum" in it, "text": it})
            continue
        specials.append(classify_special(it))
    return reqs, specials


def parse_card(card_text):
    lines = [l.strip() for l in card_text.split("\n") if l.strip()]
    title = lines[0]
    markers = []
    if "#" in title:
        markers.append("#")
    if re.search(r"\bBaru\b", title):
        markers.append("Baru")
    name = re.sub(r"\s*(#|\bBaru\b)\s*", " ", title).strip()
    badges = []
    for l in lines[1:6]:
        if "STEM" in l or "TVET" in l:
            badges = l.split()
            break
    merit = None
    if "PURATA MARKAH MERIT" in lines:
        v = lines[lines.index("PURATA MARKAH MERIT") + 1]
        m = re.match(r"([\d.]+)%", v)
        merit = float(m.group(1)) if m else None
    year = lines[lines.index("TAHUN") + 1] if "TAHUN" in lines else None
    return name, markers, badges, merit, year


def main():
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    programs, problems = [], []
    for code in sorted(raw):
        r = raw[code]
        name, markers, badges, merit, year = parse_card(r["cardText"])
        am_reqs, am_specials = parse_am(r["amItems"])
        k_reqs, k_specials, k_raw = parse_khas(r["khasHtml"])
        field, secondary, traits = PROGRAM_PROFILES.get(code, ("other", [], []))
        if code not in PROGRAM_PROFILES:
            problems.append(f"{code}: no knowledge-base profile")
        if not k_reqs:
            problems.append(f"{code}: no Syarat Khas requirements parsed")
        programs.append({
            "code": code, "name": name, "institution": "Universiti Teknologi MARA (UiTM)",
            "level": "Diploma", "year": year, "merit": merit, "badges": badges, "markers": markers,
            "field": field, "secondary_fields": secondary, "traits": traits,
            "syarat_am": {"raw": [it for it in r["amItems"] if not OUT_OF_SCOPE.search(it)], "requirements": am_reqs, "special_conditions": am_specials},
            "syarat_khas": {"raw": k_raw, "requirements": k_reqs, "special_conditions": k_specials},
        })

    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    out = {
        "meta": {
            "source": "https://online.mohe.gov.my/epanduan/ProgramPengajian/kategoriCalon/A?jenprog=spm",
            "filters": {"IPTA": "UiTM (UE)", "Peringkat Pengajian": "Diploma"},
            "scraped_at": log.get("scraped_at", str(date.today())),
            "total_listed": log.get("total_listed", len(raw)),
            "total_saved": len(programs),
            "skipped": log.get("skipped", []),
            "retried": log.get("retried", []),
            "parse_warnings": problems,
            "markers_legend": {"#": "Shown as a '#' badge next to the program name on e-Panduan (the listing page gives no legend; check the official UPU notes)",
                               "Baru": "New program"},
        },
        "programs": programs,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(programs)} programs -> {OUT}")
    for p in problems:
        print("WARN", p)


if __name__ == "__main__":
    main()
