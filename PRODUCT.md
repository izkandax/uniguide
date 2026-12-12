# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
SPM leavers in Malaysia using UniGuide in a web browser to decide which **UiTM Diploma** programs to apply for. They have their SPM results in hand, have a rough sense of their working style and the career area they want, and need to know two things before the UPU application: what they qualify for, and what fits them best.

## Product Purpose
UniGuide is a knowledge-based advisor. It takes a student's SPM grades, working-style traits and career target, and:
1. checks every UiTM Diploma program's **Syarat Am** and **Syarat Khas** using explicit IF-THEN rules (eligible or not, plus the exact unmet requirement);
2. ranks the eligible programs with soft IF-THEN rules (career field, traits, subject strengths, merit) into a fit score out of 100;
3. surfaces **near-miss** programs where the student falls short by at most 2 grade steps, and shows the exact gap.

Success means a student leaves knowing which programs they qualify for, why each one was ranked as it was, and what is blocking the rest.

## Positioning
UniGuide shows its reasoning. Every match, rejection and near-miss comes from named IF-THEN rules (AM-n, KHAS-n, KHAS-TEST, S-CAREER, S-TRAIT, S-STRENGTH, S-MERIT, NEAR-MISS), and the student can read the rule trace that produced it. It is scoped tightly to UiTM Diplomas and built on requirements extracted from MOHE e-Panduan, not on generic course descriptions.

## Operating Context
- Used in a web browser, after SPM results are released and before or during the UPU application window.
- Students cross-check against the official MOHE e-Panduan and UPU, which remain the authority. UniGuide is a decision aid, not the application system.
- Data comes from an offline snapshot (`data/uitm_diplomas.json`, scraped 2026-12-12 via Playwright MCP). Requests never re-scrape.

## Capabilities and Constraints
- **Scope:** UiTM (IPTA) Diploma programs only. Currently 81 programs.
- **Inputs:** SPM subject grades (A+ to G, TH), up to 3 working-style traits (analytical, creative/visual, people-oriented, structured/administrative, hands-on/technical), one career target from 8 fields, their SPM stream (aliran, optional), and co-curricular marks (0–10).
- **Outputs:** three groups (Eligible & best-matched, Near-miss, Other / unmet requirements), each program with its fit score, unmet Syarat lines and a full rule trace.
- **Hard facts to respect:** 19 of the 81 programs require a test or interview. That can only be flagged, not checked. UniGuide evaluates academic requirements only.
- **Approximations:** estimated merit is an approximation, not the official UPU formula. Program field and trait profiles are expert judgement, not e-Panduan data. e-Panduan's `#` badge has no published legend, so UniGuide shows it as-is.
- **Stack (existing):** Python + Flask (`app.py`, `rules_engine.py`, `data_loader.py`, `knowledge_base.py`), a server-rendered HTML template, plain CSS and vanilla JS. Endpoints are `GET /api/meta` and `POST /api/evaluate`.
- **Terminology:** keep the official BM terms: Syarat Am, Syarat Khas, ATAU/DAN, mata pelajaran names (Bahasa Melayu, Matematik Tambahan, …), aliran, purata markah merit, temu duga.

## Brand Commitments
- Name: **UniGuide**.
- Interface language: **English**, keeping official Bahasa Melayu terms and subject names exactly as e-Panduan uses them.
- Must never present itself as an official MOHE, UPU or UiTM product.

## Evidence on Hand
- `data/uitm_diplomas.json`: structured requirements for 81 programs, plus `data/raw_scrape.json` and `data/scrape_log.json`.
- Average merit figures for each program, as published on e-Panduan (2026). Some new programs have none.
- No testimonials, user research, usage numbers or endorsements exist. Do not fabricate any.

## Product Principles
1. **Show the reasoning.** The rule trace is a core feature, not a debug panel. Every verdict must be explainable in plain words.
2. **Make near-misses actionable.** When a student falls short, name the exact Syarat line, their grade, the required grade and the size of the gap.
3. **Defer to the official source.** Be clear about where the data comes from, how fresh it is, and what UniGuide cannot verify (interviews, merit precision).
4. **Speak the student's real vocabulary.** Use English for guidance, and the official BM terms for anything they will see again on e-Panduan or UPU.
