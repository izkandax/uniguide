---
name: UniGuide
description: A premium, product-launch-style guide that shows an SPM leaver which UiTM Diplomas fit, and why.
colors:
  white: "#FFFFFF"
  mist: "#F5F5F7"
  hair: "#E8E8ED"
  line: "#D2D2D7"
  line-hover: "#86868B"
  ink: "#1D1D1F"
  ink-2: "#6E6E73"
  night: "#000000"
  on-night: "#F5F5F7"
  on-night-2: "#A1A1A6"
  action: "#2747E6"
  action-press: "#1C36C4"
  action-ink: "#2340D6"
  action-soft: "#EEF1FE"
  action-night: "#8EA2FF"
  ok: "#1A7A43"
  ok-soft: "#E7F5EC"
  near: "#8A5300"
  near-soft: "#FFF3DC"
  near-line: "#E0A63A"
  no: "#B3261E"
  no-soft: "#FDECEA"
  info: "#3A4A5C"
  info-soft: "#EEF2F6"
  good: "#1A7A43"
  good-soft: "#E7F5EC"
  comp: "#0F65A8"
  comp-soft: "#E4F0FA"
  reach: "#8A3DB8"
  reach-soft: "#F4EAFB"
typography:
  hero:
    fontFamily: "Inter Tight, Inter, system-ui, sans-serif"
    fontSize: "clamp(48px, 5.6vw, 80px)"
    fontWeight: 700
    lineHeight: 1.04
    letterSpacing: "-0.035em"
  display:
    fontFamily: "Inter Tight, Inter, system-ui, sans-serif"
    fontSize: "clamp(40px, 4.6vw, 64px)"
    fontWeight: 700
    lineHeight: 1.06
    letterSpacing: "-0.032em"
  step-title:
    fontFamily: "Inter Tight, Inter, system-ui, sans-serif"
    fontSize: "clamp(40px, 4.2vw, 60px)"
    fontWeight: 700
    lineHeight: 1.05
    letterSpacing: "-0.032em"
  section:
    fontFamily: "Inter Tight, Inter, system-ui, sans-serif"
    fontSize: "28px to 32px"
    fontWeight: 650
    lineHeight: 1.1
    letterSpacing: "-0.022em"
  card-title:
    fontFamily: "Inter Tight, Inter, system-ui, sans-serif"
    fontSize: "24px"
    fontWeight: 650
    lineHeight: 1.1
    letterSpacing: "-0.022em"
  lede:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "21px to 24px"
    fontWeight: 400
    lineHeight: 1.4
  body:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.47
    letterSpacing: "-0.011em"
  button:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 500
  label:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "12px to 14px"
    fontWeight: 500 to 600
rounded:
  ctl: "12px"
  chip: "18px"
  tile: "24px"
  plate: "28px"
  stage: "32px"
  pill: "999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "20px"
  xl: "28px"
  2xl: "48px"
  band: "128px"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "#FFFFFF"
    typography: "{typography.button}"
    rounded: "{rounded.pill}"
    padding: "0 28px"
    height: "50px"
  button-primary-hover:
    backgroundColor: "{colors.action-press}"
  button-ghost:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0 20px"
    height: "44px"
  button-link:
    textColor: "{colors.action-ink}"
    height: "44px"
  input:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.ctl}"
    padding: "0 12px"
    height: "44px"
  option-tile:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.chip}"
    padding: "16px 20px"
    height: "72px"
  option-tile-selected:
    borderColor: "{colors.action}"
  program-tile:
    backgroundColor: "{colors.white}"
    rounded: "{rounded.tile}"
    padding: "28px 32px"
  summary-band:
    backgroundColor: "{colors.night}"
    textColor: "{colors.on-night}"
  status-ok:
    backgroundColor: "{colors.ok-soft}"
    textColor: "{colors.ok}"
    rounded: "{rounded.pill}"
    height: "32px"
  status-near:
    backgroundColor: "{colors.near-soft}"
    textColor: "{colors.near}"
    rounded: "{rounded.pill}"
    height: "32px"
  status-no:
    backgroundColor: "{colors.no-soft}"
    textColor: "{colors.no}"
    rounded: "{rounded.pill}"
    height: "32px"
  segmented-tabs:
    backgroundColor: "rgba(232,232,237,.88)"
    rounded: "{rounded.pill}"
    height: "44px"
  tab-selected:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
  grade-ladder:
    backgroundColor: "{colors.near-soft}"
    rounded: "20px"
    padding: "18px 20px"
  rung:
    rounded: "10px"
    height: "42px"
  rung-have:
    backgroundColor: "{colors.ink}"
    textColor: "#FFFFFF"
  rung-need:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
  toast:
    backgroundColor: "rgba(29,29,31,.92)"
    textColor: "#FFFFFF"
    rounded: "{rounded.pill}"
---

# Design System: UniGuide

## Overview
**Creative North Star: "The Launch Page for a Life Decision"**

The user pinned this direction: a premium web experience in the spirit of Apple's product pages, applied to choosing a UiTM Diploma. It borrows none of Apple's branding. Big, confident headlines, generous whitespace and full-width bands that alternate white, off-white and black make a serious decision feel calm and considered. The grade ladder is the signature visual on every near-miss tile; the Welcome screen stays text-only (heading, description, start buttons).

It refuses the admin dashboard, the left sidebar, and grids of small boxed cards. Every result still carries its own reasoning in plain sentences.

**Key Characteristics:**
- Alternating full-width bands: white, off-white #F5F5F7, and black with a soft cobalt glow.
- Inter Tight display type at 40 to 80px with tight tracking; Inter for text.
- One cobalt action colour, used only on things you can press.
- Two cards on the Mist ground: a sticky process rail card on the left, one stage card on the right.
- Large rounded surfaces (24 to 32px), with no borders on tiles; depth comes from soft shadows only on hover and on floating elements such as the toast.

## Colors
A near-neutral Apple-like grey scale, one cobalt action, and three state colours with one meaning each.

### Action
- **Cobalt** (#2747E6): primary pill fills (white text) and the current step mark. Hover/press **Deep Cobalt** (#1C36C4).
- **Cobalt Ink** (#2340D6): links and link buttons on light grounds. **Cobalt Night** (#8EA2FF): links on black.
- **Cobalt Wash** (#EEF1FE): saved-state background only.

### Grounds and ink
- **White** (#FFFFFF): page, configurator steps, tiles. **Mist** (#F5F5F7): ribbon, light band, results ground, footer.
- **Night** (#000000): dark bands and the results summary, lit by `radial-gradient(rgba(39,71,230,.38) → transparent)`.
- **Ink** (#1D1D1F) / **Ink 2** (#6E6E73) on light; **On Night** (#F5F5F7) / **On Night 2** (#A1A1A6) on black.
- **Hair** (#E8E8ED) dividers; **Line** (#D2D2D7) control borders, hover #86868B.

### State (meaning only)
- **Qualify Green** (#1A7A43 on #E7F5EC), **Near Amber** (#8A5300 on #FFF3DC, line #E0A63A), **Not-yet Red** (#B3261E on #FDECEA), **Info Slate** (#3A4A5C on #EEF2F6).
- On black the summary jump pills use translucent tints of the same hues (#8EE6A9, #FFC56B, #FFA39C on 16% washes).

### Chance tiers (meaning only)
- **Good chance** green (#1A7A43 on #E7F5EC, tick icon), **Competitive** ocean blue (#0F65A8 on #E4F0FA, "about even" = icon), **Reach** violet (#8A3DB8 on #F4EAFB, up-right arrow).
- These three hues never repeat amber (near-miss), red (not yet) or the cobalt action, and each carries its own icon shape plus words, so no tier depends on colour alone. On black they become #8EE6A9, #9AD0FF and #E2B8FA on 16 to 20% washes. The same colours mark the summary pills, tier groups, card chance pills, top-pick tiles and the welcome merit-scale dots.

### Named Rules
**The Pressable Cobalt Rule.** Cobalt appears only on things you can press (plus the current-step mark). If it is blue and does nothing, it is wrong.

**The One Meaning Rule.** Green, amber and red mean qualify, near-miss and not yet, nothing else. Merit chips stay neutral and state direction in words.

## Typography
**Fonts:** Inter Tight (display) and Inter (text), both variable and self-hosted in `static/fonts` (latin and latin-ext). Tabular numerals apply only to figures (counts, merit, points, grades, step marks), never to body text, so hyphens in "e-Panduan" stay tight.

### Hierarchy
- **Hero** (700, clamp 48 to 80px, -0.035em, 1.04): the Welcome question only, centred, max 14ch.
- **Display** (700, clamp 40 to 64px, -0.032em): band headlines and the results summary.
- **Step title** (700, clamp 40 to 60px): SPM Result, Personality, Career, Processing.
- **Section** (650, 28 to 32px): block heads, tier heads, promise and tier columns.
- **Card title** (650, 24px): program names.
- **Lede** (400, 21 to 24px, Ink 2): purpose lines and band ledes, max 40 to 52ch.
- **Body** (400, 17px/1.47, -0.011em). **Button** (500, 17px). **Labels** (500 to 600, 12 to 14px).

## Layout
- **Chrome:** a frosted sticky global nav (52px: brand, Overview, Check my results, e-Panduan), then the disclaimer ribbon, both on the Mist ground.
- **Two cards (the user's pinned layout):** a 1360px shell with columns `300px | 1fr` and a 24px gap.
  - **Left: the process rail card.** White, 24px radius, sticky at top 76px. It holds "Current process" (21/650), then six vertical steps (Welcome, SPM Result, Personality, Career, Processing, Result). Each step has a 34px mark, a label and a one-line live status, joined by a 2px connector that turns Ink once a step is done. The current step sits on a Cobalt Wash. Below the steps: the saved-in-browser note and Start over.
  - **Right: the stage card.** White, 28px radius, `overflow: clip` so the sticky footer still works. It holds only the current step.
- **Welcome inside the stage:**
  - a centred hero (clamp 44 to 68px);
  - the black "All 81 UiTM Diplomas" band and the Mist chance-tier band, both as inset 24px-radius panels inside the card, so the card never visually breaks;
  - the CTA with a second start button.
- **Input steps inside the stage:**
  - 56px side padding;
  - blocks separated by Hair rules, with the grade list capped at 640px;
  - three-up option tiles;
  - a sticky frosted Back/primary bar at the card's foot.
- **Result:** the stage drops its own card (no nested cards). The black summary becomes its own 28px-radius card, and the segmented tabs (sticky at 72px), toolbar and white program tiles sit directly on the Mist ground beside the rail.
- **Footer:** Mist, two link columns (UniGuide, Official sources), then the legal line.
- **Desktop is the target.**
  - Below 1180px, the rail narrows to 260px and the tier columns stack.
  - Below 900px, the rail stacks above the stage as a three-by-two grid with statuses hidden.
- **Step behaviour:** unchanged.
  - Welcome and SPM Result are always reachable.
  - Personality and Career open once the five core grades pass.
  - Processing is never clickable.
  - Result is reachable once results exist, and shows "Out of date" after any change, with "Update results".
  - Focus moves to each step heading.
## Elevation & Depth
Flat by default; depth means something floats.
- `--shadow-float` (`0 1px 2px rgba(0,0,0,.04), 0 30px 60px -30px rgba(29,29,31,.35)`): the toast.
- `--shadow-hover` (`0 2px 6px rgba(0,0,0,.04), 0 18px 40px -22px rgba(29,29,31,.28)`): program tiles on hover, with `translateY(-2px)`.
- Selected segmented tab: `0 1px 3px rgba(0,0,0,.1), 0 1px 1px rgba(0,0,0,.04)`.
- Frosted glass only where content scrolls beneath: global nav, step action bar, segmented tabs and toast.

## Shapes
Tiles and cards 24px, ladder panels 20px, option tiles 18px, advice and unmet rows 16px, controls 12px, rungs 10px, buttons, tabs, pills and toast fully round. Tiles have no borders; controls use a 1px Line border. No side-border accents.

Icons: the inline SVG `<symbol>` set in `templates/index.html` (check, cross, step, alert, info, bookmark, external, chevron, next, plus, remove, search, copy, refresh, arrow): 24 viewBox, 20px, stroke 2, round caps and joins, `currentColor`. No raster images ship.

## Motion
- **No hero animation:** the Welcome screen has no example card, so it has no entrance animation.
- **Everything else is quiet:**
  - program tiles rise 14px in a 35ms stagger;
  - the primary arrow nudges 3px on hover;
  - press is `scale(.97)`;
  - disclosure chevrons rotate;
  - scrolling is smooth.
- All of it switches off under `prefers-reduced-motion`.

## Components
- **Primary button:** a 50px cobalt pill with white 17/500 text and a trailing arrow. Hover is Deep Cobalt with the arrow nudging; press scales down; disabled is Line grey.
- **Ghost and pill buttons:** white pills, 44px, 1px Line border (hover #86868B). On black, the border is transparent white. **Link buttons:** Cobalt Ink, with underline on hover.
- **Rail step:** a 26px mark: Ink with a white tick when done, Cobalt with a white number when current, amber with an alert icon when stale, outlined when upcoming. Next to it, a label (14/600) and status (12px, Ink 2, ellipsis).
- **Grade row:** subject (17/500), a centred 600-weight grade select at 112px, and a 44px remove button. Invalid rows turn a red border on a red wash.
- **Option tile (traits, careers):** white, 72px, 18px radius, 1px Line border, with a round tick on the right. Selected adds a 2px Cobalt outline and a filled Cobalt tick. Disabled is 40%.
- **Program tile:** white, 24px, no border.
  - Top row: title and code, then status pill and Save. Saved is a Cobalt Wash with a filled bookmark.
  - Body by status: reasons (eligible), grade ladders (near), unmet rows (not yet), and advice.
  - Footer: "Why this result" and "Verify on e-Panduan".
- **Summary band:** black.
  - Display headline, then jump pills (translucent state tints).
  - A meta line, then the "How UniGuide ranks" disclosure in Cobalt Night, then "Adjust my answers" as a ghost button.
- **Segmented tabs:** a frosted grey track; the selected tab is white with a small shadow, and its count turns Cobalt Ink.
- **Grade ladder (signature):**
  - an amber panel with the sentence "Kimia: you have C, it needs C+. 1 step short.";
  - ten rungs from A+ to G;
  - Needs: white with a 2px amber ring and a tag above;
  - You: Ink with a tag below;
  - between them, an amber hatch;
  - a red tone on Not-yet tiles.
  - The whole ladder is one `role="img"` with a full-sentence label.
- **Merit scale (welcome tiers):** a 6px Line track, an Ink Average tick with its label above, and a 20px You dot in the tier colour (green, cobalt or amber) with its label below.
- **Top 3 picks:** on the Eligible tab, above the toolbar.
  - A gradient panel titled "Your top 3 picks" holds three white tiles ranked 1st, 2nd and 3rd.
  - Each tile shows a 44px Inter Tight rank, the name, code and field, a chance pill, the fit score, and a "See details" link that jumps to and focuses the full card.
  - The 1st tile and the matching full cards carry a 2px ink ring, and those cards also get an ink "1st/2nd/3rd pick" pill.
  - The picks are the engine's first three eligible programs (fit score, then merit gap, then name) and do not change with search or sort.
- **Tier groups:** each chance tier is its own tinted, 28px-radius group: a 48px icon disc in the tier colour, the tier name in that colour, a white count pill and the tier definition, then its program cards. Every eligible card also carries a chance pill.
- **Results disclaimer:** an Info Slate note with an info icon at the bottom of the results on every tab ("Disclaimer: The results provided by UniGuide are estimates...").
- **Toast:** a frosted ink pill 96px above the bottom, with a white action button.

## Do's and Don'ts
### Do:
- **Do** alternate full-width bands (white, Mist, black) instead of boxing content in cards.
- **Do** keep cobalt for pressable things and the current step.
- **Do** state every status in words beside its colour.
- **Do** keep citizenship and Bumiputera out of the UI: every UiTM Diploma requires both, so the form doesn't ask and the AM-CITIZEN and KHAS-BUMI rows are hidden from displayed Syarat (the engine still evaluates them, and the API defaults both to true).
- **Do** keep tap targets at least 44px.
- **Do** use the grade ladder whenever a grade is the blocker.
- **Do** keep tabular numerals scoped to figures.
- **Do** respect `prefers-reduced-motion`.

### Don't:
- **Don't** turn the rail into dashboard chrome or a nav menu; it is a process tracker card only.
- **Don't** copy Apple branding, product imagery or the Apple logo; borrow only the design philosophy.
- **Don't** put borders on tiles or nest a card in a card.
- **Don't** use gradient text, eyebrow or kicker labels, or side-border accents.
- **Don't** add a second accent colour or a second display face.
- **Don't** use em-dashes in UI copy.
