"""UniGuide — Flask app serving the UI and the /api/evaluate endpoint.

Run:  python app.py   ->  http://127.0.0.1:5000
"""
import os

from flask import Flask, jsonify, render_template, request

from data_loader import all_subjects, load_data, load_programs
from knowledge_base import FIELDS, GRADE_ORDER, TRAITS, MERIT_STREAMS
from rules_engine import Student, evaluate_all

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/meta")
def meta():
    data = load_data()
    return jsonify({
        "grades": GRADE_ORDER,
        "subjects": all_subjects(),
        "fields": FIELDS,
        "traits": TRAITS,
        "streams": {k: {"label": v[0], "subjects": sorted(v[1]), "n": v[2]} for k, v in MERIT_STREAMS.items()},
        "data": {k: data["meta"].get(k) for k in ("source", "scraped_at", "total_listed", "total_saved", "skipped", "filters")},
    })


@app.post("/api/evaluate")
def evaluate():
    body = request.get_json(silent=True) or {}
    grades = body.get("grades") or {}
    if not isinstance(grades, dict):
        return jsonify({"error": "The grades didn't arrive in the expected format."}), 400
    bad = sorted(s for s, g in grades.items() if g and g not in GRADE_ORDER)
    if bad:
        return jsonify({"error": f"UniGuide doesn't recognise the grade for {', '.join(bad)}."}), 400
    try:
        koko = float(body.get("kokurikulum") or 0)
    except (TypeError, ValueError):
        return jsonify({"error": "Co-curricular marks must be a number from 0 to 10."}), 400
    student = Student(
        grades=grades,
        traits=body.get("traits") or [],
        career=body.get("career"),
        bumiputera=body.get("bumiputera", True),
        citizen=body.get("citizen", True),
        kokurikulum=koko,
        stream=body.get("stream") or None,   # STEMA, STEMB, STEMC, KSI; anything else = best-scoring stream
    )
    return jsonify(evaluate_all(load_programs(), student))


if __name__ == "__main__":
    load_data()  # fail fast if the JSON is missing/invalid
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
