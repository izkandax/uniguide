# UniGuide: UiTM Diploma advisor for SPM leavers

UniGuide is a knowledge-based system. It checks a student's SPM results against the official
**Syarat Am** and **Syarat Khas** of every **UiTM Diploma** program, as listed on MOHE e-Panduan.
It then ranks the programs the student is eligible for by personality fit and career target.
Each decision comes with a human-readable IF-THEN rule trace.

## Run it locally

```powershell
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000. Use **Fill sample results** to try it quickly.

Run the tests with:
```powershell
python -m unittest discover -s tests -v
```

## Project layout

| File | Purpose |
|---|---|
| `app.py` | Flask app. Serves the UI at `/`, plus `GET /api/meta` and `POST /api/evaluate` |
| `rules_engine.py` | Hard eligibility rules and soft ranking rules, with a full trace for each program |
| `data_loader.py` | Loads and **validates** `data/uitm_diplomas.json` (types, grades, fields, traits) |
| `knowledge_base.py` | Grade scale, career fields, traits, and a hand-curated profile for each of the 81 programs |
| `data/uitm_diplomas.json` | Structured requirements for all 81 programs. Used offline, with no re-scraping |
| `data/raw_scrape.json` | Raw capture from e-Panduan (Syarat Am items, Syarat Khas HTML, card text) |
| `data/scrape_log.json` | Scrape log: counts, retries, skipped programs |
| `scraper/scrape_epanduan.js` | The Playwright snippet used through Playwright MCP `browser_run_code` |
| `scraper/parse_raw.py` | Turns the raw capture into the structured JSON schema |
| `templates/`, `static/` | Responsive HTML, CSS and vanilla JS UI |

## Data extraction (Playwright MCP)
1. `browser_navigate` to `https://online.mohe.gov.my/epanduan/ProgramPengajian/kategoriCalon/A?jenprog=spm`
2. `browser_run_code` with `scraper/scrape_epanduan.js`. This sets the filters **IPTA = UITM** and
   **Peringkat = Diploma**, clicks **Cari** (81 results over 9 pages), then on each page clicks every
   **Syarat** button and reads both tabs. Syarat Khas is loaded by AJAX. Failed clicks are retried once,
   and then logged as `skipped`.
3. `browser_evaluate` with `() => JSON.parse(localStorage.getItem('uniguide_all'))`, saving to `data/raw_scrape.json`
4. `python scraper/parse_raw.py`, which writes `data/uitm_diplomas.json`

Result of the 2026-12-12 run: 81 of 81 programs saved, none skipped. One program (UE4343004) needed a retry.

## JSON schema (per program)
```json
{
  "code": "UE4723001", "name": "DIPLOMA KEJURURAWATAN", "merit": 84.72,
  "badges": ["STEM", "Bumiputera"], "markers": ["#", "Baru"],
  "field": "health_applied_sci", "secondary_fields": [], "traits": ["people", "hands_on"],
  "syarat_am":   {"raw": ["..."], "requirements": ["REQ"], "special_conditions": [{"type": "citizen", "text": "..."}]},
  "syarat_khas": {"raw": ["..."], "requirements": ["REQ"], "special_conditions": [{"type": "bumiputera|interview|health|note", "text": "..."}]}
}
```
`REQ` takes one of these forms:
- `{"type":"subject","subject":"Bahasa Inggeris","min_grade":"C"}`
- `{"type":"n_of_groups","n":2,"min_grade":"C","groups":[["Matematik","Matematik Tambahan"],["Biologi","Fizik","Kimia","Sains"]]}`.
  A `/` inside a group means ATAU. With several groups, each subject must come from a different group.
  With a single group, the N subjects are chosen from that list.
- `{"type":"any_n","n":1,"min_grade":"C","exclude_counted":true}`. This covers "mana-mana … selain diatas / belum diambil kira".
- `{"type":"any_of","options":["REQ","REQ"]}`. This is an explicit **ATAU** block.

## IF-THEN rules
**Hard rules (eligibility)**
- `AM-CITIZEN`: IF the student is a Malaysian citizen THEN pass.
- `AM-n` / `KHAS-n`: IF the grade requirement on that line is met THEN pass. ELSE the exact unmet line is
  reported, with the student's grade and the number of grade steps short.
- `KHAS-BUMI`: IF the program is Bumiputera-only AND the student is not Bumiputera THEN not eligible.
- The UI no longer asks about citizenship or Bumiputera status, because every UiTM Diploma requires both. The API defaults `citizen` and `bumiputera` to true, and the results page hides these two rows from the displayed Syarat.
- `KHAS-TEST`: IF the program requires a test or interview THEN it is flagged. SPM grades alone cannot check this.

**Soft rules (ranking, fit score 0–100)**
- `S-CAREER` +40 when the program's field is the student's target. `S-CAREER-2` +20 when the target is a secondary field.
- `S-TRAIT` +15 for each matching working-style trait, up to +30.
- `S-STRENGTH` +15 when the student has A- or better in a subject named in the program's Syarat Khas.
- `S-MERIT` +15 when the estimated merit is at or above the program's average merit. −10 when it is more than 10 points below.
- `NEAR-MISS`: IF the student is not eligible AND only grade shortfalls remain AND the total shortfall is 2 grade steps or less
  THEN the program is listed with the exact gap to close.

**Chance tiers (eligible programs)**
- `CHANCE-GOOD`: estimated merit at or above the program's average merit.
- `CHANCE-COMPETITIVE`: up to 10 points below the average, or no average published (new programs).
- `CHANCE-REACH`: more than 10 points below the average.

**Trace output.** Each result's `trace` is grouped as `{am, khas, rank}`. Every entry carries an `id` (for example `KHAS-2`),
an `outcome`, a plain-English `label`, a student-specific `detail` and the `official` e-Panduan wording. Unmet entries
also carry `gaps: [{subject, have, need, steps}]`, which the UI draws as the grade ladder. `blocked_all` is set when
every program fails on the same citizenship or Bumiputera condition.

## Using the UI
- The page is a six-step flow with a "Current process" rail on the left: Welcome, SPM Result, Personality, Career,
  Processing, Result. Click any completed step in the rail to change an answer; nothing is lost.
- SPM Result needs the five core grades; Personality and Career are optional. "Show my diplomas" on Career runs the rules.
- Results are grouped into **Eligible** (Good chance, Competitive, Reach), **Almost**, **Not yet** and **Saved**.
- The Eligible tab opens with **Your top 3 picks** (the engine's first three eligible programs). Each chance tier is shown as its own colour-coded group, and a disclaimer closes the results.
  If you change an answer afterwards, Result is marked out of date until you press "Update results".
- "Why this result" opens the full Syarat Am, Syarat Khas and Ranking trace for that program.
- Your answers and your shortlist are saved in this browser (localStorage) only.
- e-Panduan has no per-program link, so "Verify on e-Panduan" opens the search page and shows the program code to search for.

## Notes and limitations
- The **estimated merit** follows the official e-Panduan *Kalkulator Merit SPM* formula: `((Wajib/72*40 + Pakej/36*30 + Tambahan/36*10) / 80) * 90 + Ko-kurikulum`. Wajib = BM, BI, Matematik, Sejarah; Pakej = 2 stream subjects (STEM A: Bio/Fiz/Kim/Add Maths; STEM B adds the PB technical subjects; STEM C: 1 subject, /18; KSI: language, Islamic and arts/humanities subjects); Tambahan = best 2 others. The student picks their stream on the SPM Result step (sent as `stream`: `STEMA`, `STEMB`, `STEMC` or `KSI`). If they choose "Not sure", UniGuide scores every stream and keeps the highest. The form warns when the entered subjects can't fill the chosen stream's package, like the official calculator does (`merit_breakdown()` in `rules_engine.py`, lists in `knowledge_base.py`).
  (up to 10). It is not the official UPU merit formula.
- e-Panduan shows `#` next to some program names but gives no legend for it, so UniGuide displays it as-is.
- Program field and trait profiles in `knowledge_base.py` are expert judgements, not e-Panduan data.
- Requirements change every intake. Always confirm with the official e-Panduan and UPU before applying.
