---
version: 1
slug: "templates-index-html"
primary_target: "templates/index.html"
related_targets: ["static/app.js","static/style.css"]
---

# Surface brief: UniGuide main screen (templates/index.html)

- **Mode:** Operate.
- **Scope:** the whole single page. Grade entry, traits, career and results, plus every state.
- **Audience/job:** an SPM leaver deciding which UiTM Diplomas to put on their UPU list. They need to know what they qualify for, where they realistically get in, what is one grade away, and why.
- **Proof:** live rule-engine output over 81 programs scraped from e-Panduan (12 Dec 2026). No invented claims.
- **Constraints:** PRODUCT.md applies. English UI with official BM terms; never present as official MOHE/UPU/UiTM; Flask + vanilla JS; works offline except fonts; WCAG AA.
- **Open decisions:** none. The user pinned the direction in words (12 Dec 2026): Apple.com-inspired premium web design, no left sidebar, alternating light and dark full-width sections, top nav, gradients, all functionality kept. This replaces the "Friendly app" world. Roll for the record: seed:fc6f69d1bd6367d2 (both rounds re-rolled by the user).

## Direction contract

**THESIS:** A premium, product-launch-style web experience for a serious decision. Large confident type, generous whitespace and full-width bands make the reasoning feel considered, while the grade ladder stays the hero visual. It refuses the admin dashboard and the left sidebar.

**OWN-WORLD:**
- White and off-white (#F5F5F7) grounds alternating with black bands (#000) lit by a soft cobalt glow.
- Inter Tight for display (tight tracking, 56 to 80px heads), Inter for text; tabular numerals only on figures.
- One cobalt action (#2747E6) for pill buttons and links. State colours (green, amber, red) carry meaning only.
- Large rounded showcase stage (32px) with a soft multi-hue gradient; white tiles (24px) with no borders on the off-white results ground.
- A sticky white process rail card (left) beside one white stage card (right) on the Mist ground, plus a frosted sticky action bar on the input steps.

**SIGNATURE:** the grade ladder shown big in the welcome showcase, where the gap between your grade and the requirement draws itself in once (the only authored motion), and reused at working size on every near-miss tile.

**LAYOUT:**
- Global nav and disclaimer ribbon, then the user-pinned two-card layout: a sticky "Current process" rail card on the left (six steps, saved note, Start over) and one stage card on the right holding the current step (pinned 12 Dec 2026, replacing the top local nav).
- Welcome is a landing page: hero, gradient showcase, dark "All 81 UiTM Diplomas" band, light chance-tier band with merit scales, CTA band.
- The input steps are configurator pages (980px column, 640px grade list, 3-up selectable tiles).
- Result: a dark summary band over an off-white list with a segmented tab control.
- Organised footer on every step.

**ACCEPTED DETECTOR FINDINGS:**
- Cobalt radial glow on the dark bands: the brief asks for gradients.
- Inter is overused: it is the closest open face to the brief.
- Showcase plate reads as nested: it is a plate on a stage, not a card in a card.
- Scale label contrast: the label sits off the track.