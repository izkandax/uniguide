import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data_loader import load_programs  # noqa: E402
from rules_engine import Student, evaluate_all, evaluate_program  # noqa: E402

PROGRAMS = {p["code"]: p for p in load_programs()}
BASE = {"Bahasa Melayu": "B", "Bahasa Inggeris": "C", "Sejarah": "D", "Matematik": "B",
        "Pendidikan Islam": "B", "Fizik": "C", "Kimia": "C", "Biologi": "C"}


def ev(code, **grades):
    g = dict(BASE)
    g.update({k.replace("_", " "): v for k, v in grades.items()})
    return evaluate_program(PROGRAMS[code], Student(g))


class DataTests(unittest.TestCase):
    def test_all_81_programs_loaded(self):
        self.assertEqual(len(PROGRAMS), 81)

    def test_every_program_has_khas_rules(self):
        for p in PROGRAMS.values():
            self.assertTrue(p["syarat_khas"]["requirements"], p["code"])


class HardRuleTests(unittest.TestCase):
    def test_nursing_eligible_with_math_and_science(self):
        self.assertTrue(ev("UE4723001")["eligible"])  # Kejururawatan

    def test_nursing_fails_without_science_C(self):
        r = ev("UE4723001", Fizik="D", Kimia="D", Biologi="D")
        self.assertFalse(r["eligible"])
        self.assertTrue(any(u["section"] == "Syarat Khas" for u in r["unmet"]))

    def test_syarat_am_bm_failure_reported(self):
        r = ev("UE4340001", Bahasa_Melayu="D")
        ids = [u["id"] for u in r["unmet"]]
        self.assertIn("AM-1", ids)
        self.assertTrue(r["near_miss"])  # BM D -> C is one step

    def test_sejarah_must_be_pass(self):
        r = ev("UE4340001", Sejarah="G")
        self.assertIn("AM-2", [u["id"] for u in r["unmet"]])

    def test_atau_alternative(self):
        # Pengurusan Perkhidmatan Makanan: C in Sains/Sains Tambahan ATAU E in Kimia/Biologi/Fizik
        r = ev("UE4811004", Fizik="E", Kimia="G", Biologi="G")
        khas = [t for t in r["trace"]["khas"] if t["label"].startswith("Either")]
        self.assertTrue(khas and khas[0]["outcome"] == "pass")

    def test_near_miss_gap_is_structured(self):
        r = ev("UE4727001", Kimia="C", Biologi="B", Fizik="B", Matematik="A", Bahasa_Inggeris="B+")
        self.assertEqual(r["status"], "near")
        gaps = [g for u in r["unmet"] for g in u["gaps"]]
        self.assertIn({"subject": "Kimia", "have": "C", "need": "C+", "steps": 1}, gaps)

    def test_chance_tiers_cover_all_eligible(self):
        out = evaluate_all(PROGRAMS.values(), Student(dict(BASE, Matematik="A"), kokurikulum=8))
        c = out["counts"]
        self.assertEqual(c["good"] + c["competitive"] + c["reach"], c["eligible"])

    def test_uncounted_excludes_am_subjects(self):
        # Sains Komputer: KHAS "DUA (2) ... belum diambil kira" must not reuse Bahasa Melayu / Sejarah
        g = {"Bahasa Melayu": "A", "Sejarah": "A", "Bahasa Inggeris": "C", "Matematik": "C",
             "Fizik": "C", "Pendidikan Islam": "D"}
        r = evaluate_program(PROGRAMS["UE4481001"], Student(g))
        self.assertFalse(r["eligible"])
        self.assertTrue(any("counted" in u["detail"] for u in r["unmet"]))

    def test_only_grade_and_flag_rules_remain(self):
        # Syarat Am / Khas rows come only from grade requirements and flagged conditions
        out = evaluate_all(PROGRAMS.values(), Student(BASE))
        for r in out["eligible"] + out["near_miss"] + out["not_eligible"]:
            for t in r["trace"]["am"] + r["trace"]["khas"]:
                self.assertRegex(t["id"], r"^(AM|KHAS)-(\d+|TEST|NOTE)$")
        types = {s["type"] for p in PROGRAMS.values() for sec in ("syarat_am", "syarat_khas")
                 for s in p[sec]["special_conditions"]}
        self.assertLessEqual(types, {"interview", "health", "note"})

    def test_interview_flagged(self):
        flagged = [c for c, p in PROGRAMS.items()
                   if any(s["type"] == "interview" for s in p["syarat_khas"]["special_conditions"])]
        r = evaluate_program(PROGRAMS[flagged[0]], Student(BASE))
        self.assertTrue(r["flags"])


class SoftRuleTests(unittest.TestCase):
    def test_career_match_ranks_first(self):
        g = dict(BASE, Matematik="A", **{"Matematik Tambahan": "B", "Bahasa Inggeris": "B"})
        out = evaluate_all(PROGRAMS.values(), Student(g, traits=["analytical"], career="computing_data"))
        self.assertEqual(out["eligible"][0]["field"], "computing_data")
        self.assertTrue(all(r["fit_score"] is not None for r in out["eligible"]))


class MeritFormulaTest(unittest.TestCase):
    """Official e-Panduan formula: ((Wajib/72*40 + Pakej/36*30 + Tambahan/36*10)/80)*90 + koko."""

    def test_all_a_plus_with_full_koko_is_100(self):
        g = {s: "A+" for s in ["Bahasa Melayu", "Bahasa Inggeris", "Sejarah", "Matematik",
                               "Fizik", "Kimia", "Biologi", "Pendidikan Islam"]}
        self.assertEqual(Student(g, kokurikulum=10).estimated_merit(), 100.0)

    def test_stem_a_hand_worked(self):
        # Wajib 16+12+10+14=52 -> 28.889; Pakej Bio 12 + Fiz 10 -> 18.333; Tambahan PI 14 + MT 8 -> 6.111
        g = {"Bahasa Melayu": "A-", "Bahasa Inggeris": "B+", "Sejarah": "B", "Matematik": "A",
             "Pendidikan Islam": "A-", "Matematik Tambahan": "C+", "Fizik": "B", "Kimia": "C", "Biologi": "B+"}
        b = Student(g, kokurikulum=7).merit_breakdown()
        self.assertEqual(b["stream"], "STEMA")
        self.assertAlmostEqual(b["merit"], 67.0, places=2)

    def test_ksi_stream_and_missing_subjects_count_zero(self):
        # Wajib 4xB=40 -> 22.222; Pakej Ekonomi A + Perniagaan A -> 26.667; Tambahan PI B only -> 2.778
        g = {"Bahasa Melayu": "B", "Bahasa Inggeris": "B", "Sejarah": "B", "Matematik": "B",
             "Ekonomi": "A", "Perniagaan": "A", "Pendidikan Islam": "B"}
        b = Student(g).merit_breakdown()
        self.assertEqual(b["stream"], "KSI")
        self.assertAlmostEqual(b["merit"], round((22.2222 + 26.6667 + 2.7778) / 80 * 90, 2), places=1)

    def test_chosen_stream_is_used_even_if_another_scores_higher(self):
        # Strong in Ekonomi/Perniagaan (KSI) but declared STEM B with Sains Komputer C, Biologi C
        g = {"Bahasa Melayu": "B", "Bahasa Inggeris": "B", "Sejarah": "B", "Matematik": "B",
             "Ekonomi": "A", "Perniagaan": "A", "Sains Komputer": "C", "Biologi": "C"}
        best = Student(g).merit_breakdown()
        stem_b = Student(g, stream="STEMB").merit_breakdown()
        self.assertEqual(best["stream"], "KSI")
        self.assertEqual(stem_b["stream"], "STEMB")
        self.assertLess(stem_b["merit"], best["merit"])
        # Pakej Sains Komputer 6 + Biologi 6 -> 10.0; Tambahan Ekonomi 16 + Perniagaan 16 -> 8.889
        self.assertAlmostEqual(stem_b["merit"], round((22.2222 + 10 + 8.8889) / 80 * 90, 2), places=1)

    def test_unknown_stream_falls_back_to_best(self):
        self.assertIsNone(Student({"Bahasa Melayu": "A"}, stream="XYZ").stream)

if __name__ == "__main__":
    unittest.main()
