"""Load and validate data/uitm_diplomas.json (produced by scraper/parse_raw.py)."""
import json
from functools import lru_cache
from pathlib import Path

from knowledge_base import COMMON_SUBJECTS, FIELDS, GRADE_RANK, TRAITS

DATA_FILE = Path(__file__).resolve().parent / "data" / "uitm_diplomas.json"
REQ_TYPES = {"subject", "n_of_groups", "any_n", "any_of"}
SPECIAL_TYPES = {"bumiputera", "interview", "health", "citizen", "note"}


class DataValidationError(ValueError):
    pass


def _check_req(req, where):
    t = req.get("type")
    if t not in REQ_TYPES:
        raise DataValidationError(f"{where}: unknown requirement type {t!r}")
    if t == "any_of":
        if not req.get("options"):
            raise DataValidationError(f"{where}: any_of without options")
        for j, o in enumerate(req["options"]):
            _check_req(o, f"{where}.options[{j}]")
        return
    if req.get("min_grade") not in GRADE_RANK:
        raise DataValidationError(f"{where}: invalid min_grade {req.get('min_grade')!r}")
    if t == "subject" and not req.get("subject"):
        raise DataValidationError(f"{where}: subject requirement without subject")
    if t in ("n_of_groups", "any_n") and not (isinstance(req.get("n"), int) and req["n"] >= 1):
        raise DataValidationError(f"{where}: n must be a positive integer")
    if t == "n_of_groups" and not (req.get("groups") and all(req["groups"])):
        raise DataValidationError(f"{where}: n_of_groups needs non-empty groups")


def validate(data):
    if "programs" not in data or not isinstance(data["programs"], list):
        raise DataValidationError("missing 'programs' list")
    seen = set()
    for i, p in enumerate(data["programs"]):
        where = f"programs[{i}] ({p.get('code')})"
        for key in ("code", "name", "field", "syarat_am", "syarat_khas"):
            if key not in p:
                raise DataValidationError(f"{where}: missing '{key}'")
        if p["code"] in seen:
            raise DataValidationError(f"{where}: duplicate code")
        seen.add(p["code"])
        if p["field"] not in FIELDS:
            raise DataValidationError(f"{where}: unknown field {p['field']!r}")
        for t in p.get("traits", []):
            if t not in TRAITS:
                raise DataValidationError(f"{where}: unknown trait {t!r}")
        for sec in ("syarat_am", "syarat_khas"):
            for j, r in enumerate(p[sec].get("requirements", [])):
                _check_req(r, f"{where}.{sec}[{j}]")
            for sc in p[sec].get("special_conditions", []):
                if sc.get("type") not in SPECIAL_TYPES:
                    raise DataValidationError(f"{where}.{sec}: unknown special condition {sc.get('type')!r}")
    return data


@lru_cache(maxsize=1)
def load_data(path=DATA_FILE):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found — run the Playwright scrape + `python scraper/parse_raw.py` first")
    return validate(json.loads(path.read_text(encoding="utf-8")))


def load_programs():
    return load_data()["programs"]


def all_subjects():
    """Every subject named in the data plus common SPM subjects, for the UI dropdowns."""
    names = {s.lower(): s for s in COMMON_SUBJECTS}

    def walk(req):
        if req["type"] == "subject":
            names.setdefault(req["subject"].lower(), req["subject"])
        elif req["type"] == "n_of_groups":
            for g in req["groups"]:
                for s in g:
                    names.setdefault(s.lower(), s)
        elif req["type"] == "any_of":
            for o in req["options"]:
                walk(o)
    for p in load_programs():
        for sec in ("syarat_am", "syarat_khas"):
            for r in p[sec]["requirements"]:
                walk(r)
    return sorted(names.values(), key=str.lower)
