"use strict";
/* UniGuide front end: form, persistence, results rendering. Vanilla JS, no build step. */

const CORE = ["Bahasa Melayu", "Bahasa Inggeris", "Sejarah", "Matematik"];
const RELIGION = ["Pendidikan Islam", "Pendidikan Moral"];
const DEFAULT_ELECTIVES = ["Matematik Tambahan", "Fizik", "Kimia", "Biologi", "Sains", "Prinsip Perakaunan", "Ekonomi", "Perniagaan"];
const LADDER = ["A+", "A", "A-", "B+", "B", "C+", "C", "D", "E", "G"];
const STORE = "uniguide:v1";
const SAVED_KEY = "uniguide:saved";
const EPANDUAN = "https://online.mohe.gov.my/epanduan/ProgramPengajian/kategoriCalon/A?jenprog=spm";
const SAMPLE = {
  core: { "Bahasa Melayu": "A-", "Bahasa Inggeris": "B+", "Sejarah": "B", "Matematik": "A" },
  religion: "Pendidikan Islam", religionGrade: "A-",
  electives: [["Matematik Tambahan", "C+"], ["Fizik", "B"], ["Kimia", "C"], ["Biologi", "B+"]],
  traits: ["analytical", "hands_on"], career: "computing_data", aliran: "STEMA", koko: "7",
};
const CHANCE = {
  good: ["Good chance", "Your estimated merit is at or above the average merit of applicants these programs took last time."],
  competitive: ["Competitive", "Your merit is up to 10 points below the average, or the program is new and has no merit history yet."],
  reach: ["Reach", "You qualify, but your merit is more than 10 points below the average, so you'd be up against applicants with higher merit."],
};

// Citizenship and Bumiputera rules apply to every UiTM Diploma, so they are not shown as Syarat (the engine still evaluates them)
const HIDDEN_RULES = new Set(["AM-CITIZEN", "KHAS-BUMI"]);
const visibleRules = (items) => items.filter(t => !HIDDEN_RULES.has(t.id));
const ORDINAL = ["1st", "2nd", "3rd"];
const TIER_ICON = { good: "check", competitive: "even", reach: "reach" };
let TOP = new Map();   // code -> rank (1..3), straight from the engine's eligible order
const STEPS = [["welcome", "Welcome"], ["spm", "SPM Result"], ["personality", "Personality"], ["career", "Career"], ["processing", "Processing"], ["result", "Result"]];
const STEP_IDS = STEPS.map(s => s[0]);
const REACHED_KEY = "uniguide:reached";
let META = null, LAST = null, stale = false, tab = "eligible", running = false;
let current = "welcome";
let reached = (() => { try { return Math.min(3, +localStorage.getItem(REACHED_KEY) || 0); } catch (_) { return 0; } })();
const view = { eligible: { q: "", sort: "fit", field: "" }, near: { q: "", sort: "steps", field: "" }, no: { q: "", sort: "gaps", field: "" }, saved: { q: "", sort: "fit", field: "" } };
const expanded = new Set();
let saved = loadSaved();

/* ---------------- helpers ---------------- */
const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];
function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") n.className = v;
    else if (k === "text") n.textContent = v;
    else if (k === "html") n.innerHTML = v;
    else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else n.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) n.append(kid);
  return n;
}
function icon(name, cls = "") {
  const ns = "http://www.w3.org/2000/svg";
  const s = document.createElementNS(ns, "svg");
  s.setAttribute("class", `ic ${cls}`.trim()); s.setAttribute("aria-hidden", "true");
  const u = document.createElementNS(ns, "use"); u.setAttribute("href", `#i-${name}`); s.append(u);
  return s;
}
const SMALL = new Set(["dan", "&", "dalam", "untuk"]);
function niceName(n) {
  return n.toLowerCase().split(" ").map((w, i) => {
    if (i > 0 && SMALL.has(w)) return w;
    return w.replace(/^(\(?)(\p{L})/u, (_, p, c) => p + c.toUpperCase());
  }).join(" ");
}
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
const fmt = (x) => (Math.round(x * 10) / 10).toString();

/* ---------------- form ---------------- */
function gradeSelect(label, value = "") {
  const s = el("select", { class: "grade", "aria-label": `Grade for ${label}`, "data-grade": "" });
  s.append(el("option", { value: "", text: "–" }));
  META.grades.forEach(g => s.append(el("option", { value: g, text: g === "TH" ? "TH (absent)" : g })));
  s.value = value;
  return s;
}
function subjectSelect(value = "") {
  const s = el("select", { "aria-label": "Subject", "data-subject": "" });
  s.append(el("option", { value: "", text: "Choose a subject" }));
  META.subjects.filter(x => !CORE.includes(x) && !RELIGION.includes(x)).forEach(x => s.append(el("option", { value: x, text: x })));
  s.value = value;
  return s;
}
function coreRow(name, grade = "") {
  return el("div", { class: "grade-row core", "data-core": name },
    el("span", { class: "subject-name", id: `lbl-${name.replace(/\s/g, "")}` , text: name }),
    gradeSelect(name, grade));
}
function religionRow(subject = RELIGION[0], grade = "") {
  const s = el("select", { "aria-label": "Religious or moral education subject", "data-religion": "" });
  RELIGION.forEach(x => s.append(el("option", { value: x, text: x })));
  s.value = subject;
  const row = el("div", { class: "grade-row core", "data-core": "religion" }, s, gradeSelect("Pendidikan Islam or Moral", grade));
  s.addEventListener("change", () => row.querySelector("[data-grade]").setAttribute("aria-label", `Grade for ${s.value}`));
  return row;
}
function electiveRow(subject = "", grade = "") {
  const row = el("div", { class: "grade-row" });
  const rm = el("button", { type: "button", class: "icon-btn", "aria-label": `Remove ${subject || "this subject"}`, onclick: () => { row.remove(); changed(); } }, icon("remove"));
  const ss = subjectSelect(subject);
  const gs = gradeSelect(subject || "this subject", grade);
  ss.addEventListener("change", () => { gs.setAttribute("aria-label", `Grade for ${ss.value || "this subject"}`); rm.setAttribute("aria-label", `Remove ${ss.value || "this subject"}`); });
  row.append(ss, gs, rm);
  return row;
}
function chip(type, name, value, label) {
  return el("label", { class: "chip" }, el("input", { type, name, value }), icon("check", "tick"), label);
}

function buildForm() {
  Object.entries(META.traits).forEach(([k, v]) => $("#traits").append(chip("checkbox", "trait", k, v)));
  $("#careers").append(chip("radio", "career", "", "Not sure yet"));
  Object.entries(META.fields).forEach(([k, v]) => $("#careers").append(chip("radio", "career", k, v)));
  $("#add-subject").addEventListener("click", () => { const r = electiveRow(); $("#electives").append(r); r.querySelector("select").focus(); changed(); });
  $("#sample").addEventListener("click", () => withUndo("Sample grades filled in.", () => applyState(SAMPLE)));
  $("#clear").addEventListener("click", () => {
    const before = readState(), had = { LAST, stale, reached };
    LAST = null; stale = false; reached = 0;
    try { localStorage.removeItem(REACHED_KEY); } catch (_) {}
    applyState(emptyState()); renderWelcome(); goTo("welcome");
    showToast("Everything cleared.", () => { applyState(before); ({ LAST, stale, reached } = had); submitLabel(); renderWelcome(); goTo(LAST ? "result" : "welcome"); });
  });
  $("#form").addEventListener("submit", (e) => { e.preventDefault(); run(); });
  $$("[data-start]").forEach(b => b.addEventListener("click", () => goTo(reached > 1 ? STEP_IDS[Math.min(reached, 3)] : "spm")));
  $$("[data-go]").forEach(b => b.addEventListener("click", () => goTo(b.dataset.go)));
  $$("[data-next]").forEach(b => b.addEventListener("click", () => next(b.dataset.next)));
  // the results toolbar (search, sort, field filter) lives inside the form too; viewing results is not an answer change
  $("#form").addEventListener("change", (e) => { if (e.composedPath().some(n => n.id === "step-result")) return; if (e.target.name === "trait") traitCap(); aliranHint(); changed(e); });
  $("#form").addEventListener("input", (e) => { if (e.target.id === "koko") changed(e); });
}
// package (pakej) subjects per stream, from the official e-Panduan Kalkulator Merit SPM
const ALIRAN_HINT = {
  "": "Optional. Decides which two subjects count as your package subjects in the official merit formula. If you're not sure, UniGuide uses whichever stream scores you highest.",
  STEMA: "Package subjects: your best two of Biologi, Fizik, Kimia and Matematik Tambahan.",
  STEMB: "Package subjects: your best two of the STEM A sciences and technical subjects such as Sains Komputer, Sains Tambahan, Reka Cipta or Grafik Komunikasi Teknikal.",
  STEMC: "Package subject: your best one vocational or technical subject, such as Sains Komputer, Pertanian or a vocational (MPV) subject.",
  KSI: "Package subjects: your best two language, Islamic studies, arts or humanities subjects, such as Ekonomi, Perniagaan, Prinsip Perakaunan or Pendidikan Seni Visual.",
};
function aliranHint() {
  const v = $("#aliran").value, hint = $("#aliran-hint");
  hint.textContent = ALIRAN_HINT[v] || ALIRAN_HINT[""];
  hint.classList.remove("warn");
  const st = META && META.streams && META.streams[v];
  if (!st) return;
  // like the official calculator: warn when the entered subjects can't fill this stream's package
  const s = readState(), taken = new Set();
  s.electives.forEach(([sub, g]) => { if (sub && g) taken.add(sub.toLowerCase()); });
  if (s.religionGrade) taken.add(s.religion.toLowerCase());
  const have = st.subjects.filter(x => taken.has(x)).length;
  if (have < st.n) {
    hint.textContent = `You've entered ${have ? "only " + have : "no"} ${st.label} package ${st.n === 1 ? "subject" : "subjects"}, so ${st.n === 1 ? "it counts" : st.n - have === 1 ? "the missing one counts" : "both count"} as 0 and your merit will be low. If this isn't your stream, pick another or choose "Not sure".`;
    hint.classList.add("warn");
  }
}
function emptyState() {
  return { core: {}, religion: RELIGION[0], religionGrade: "", electives: DEFAULT_ELECTIVES.map(s => [s, ""]), traits: [], career: "", aliran: "", koko: "7" };
}
function readState() {
  const core = {};
  $$("#core [data-core]").forEach(r => { if (r.dataset.core !== "religion") core[r.dataset.core] = r.querySelector("[data-grade]").value; });
  const rel = $("#core [data-core=religion]");
  return {
    core, religion: rel.querySelector("[data-religion]").value, religionGrade: rel.querySelector("[data-grade]").value,
    electives: $$("#electives .grade-row").map(r => [r.querySelector("[data-subject]").value, r.querySelector("[data-grade]").value]),
    traits: $$("input[name=trait]:checked").map(i => i.value),
    career: ($("input[name=career]:checked") || {}).value || "",
    aliran: $("#aliran").value, koko: $("#koko").value,
  };
}
function applyState(s) {
  $("#core").replaceChildren(...CORE.map(c => coreRow(c, (s.core || {})[c] || "")), religionRow(s.religion || RELIGION[0], s.religionGrade || ""));
  const els = (s.electives && s.electives.length ? s.electives : DEFAULT_ELECTIVES.map(x => [x, ""]));
  $("#electives").replaceChildren(...els.map(([sub, g]) => electiveRow(sub, g)));
  $$("input[name=trait]").forEach(i => { i.checked = (s.traits || []).includes(i.value); });
  $$("input[name=career]").forEach(i => { i.checked = i.value === (s.career || ""); });
  $("#aliran").value = s.aliran || ""; aliranHint();
  $("#koko").value = s.koko ?? "7";
  traitCap(); clearCoreError();
  changed();
}
function payload() {
  const s = readState(), grades = {};
  s.electives.forEach(([sub, g]) => { if (sub && g) grades[sub] = g; });
  Object.entries(s.core).forEach(([sub, g]) => { if (g) grades[sub] = g; });
  if (s.religionGrade) grades[s.religion] = s.religionGrade;
  // every UiTM Diploma requires citizenship and Bumiputera status, so UniGuide no longer asks; the API defaults both to true
  return { grades, traits: s.traits, career: s.career || null, kokurikulum: s.koko, stream: s.aliran || null };
}
function persist() { try { localStorage.setItem(STORE, JSON.stringify(readState())); } catch (_) {} }
function restore() {
  try { const s = JSON.parse(localStorage.getItem(STORE)); if (s && s.core) return s; } catch (_) {}
  return null;
}
function changed() {
  persist();
  if (LAST && !stale) { stale = true; if (current === "result") renderResults(); }
  if (META) { renderRail(); submitLabel(); }
}
function submitLabel() { $("#submit").textContent = LAST && stale ? "Update results" : "Show my diplomas"; }

/* ---------------- steps ---------------- */
const coreComplete = () => $$("#core [data-grade]").every(s => s.value);
function reachable(id) {
  const i = STEP_IDS.indexOf(id);
  if (id === "processing") return false;
  if (id === "result") return !!LAST;
  if (id === "welcome" || id === "spm") return true;
  return coreComplete() && reached >= i;
}
function next(id) {
  if (current === "spm" && !validate()) return;
  goTo(id);
}
function goTo(id, opts = {}) {
  current = id;
  const i = STEP_IDS.indexOf(id);
  if (i <= 3 && i > reached) { reached = i; try { localStorage.setItem(REACHED_KEY, String(reached)); } catch (_) {} }
  $$(".step").forEach(s => { s.hidden = s.dataset.step !== id; });
  $("#stage").dataset.current = id;
  if (id === "result") renderResults();
  renderRail();
  const label = STEPS[i][1];
  $("#announce").textContent = `Step ${i + 1} of 6, ${label}.` + (opts.say ? " " + opts.say : "");
  if (!opts.keepScroll) window.scrollTo({ top: 0, behavior: "auto" });
  const h = $(`#step-${id} h1, #step-${id} h2`);
  if (h && !opts.noFocus) h.focus({ preventScroll: true });
}
function stepStatus(id) {
  const s = readState();
  switch (id) {
    case "welcome": return reached > 0 ? "Read" : "Start here";
    case "spm": {
      const n = Object.values(s.core).filter(Boolean).length + (s.religionGrade ? 1 : 0) + s.electives.filter(([a, g]) => a && g).length;
      return coreComplete() ? `${plural(n, "subject", "subjects")} · core complete` : (reached >= 1 ? "Core grades needed" : "Your grades");
    }
    case "personality": return s.traits.length ? `${s.traits.length} of 3 picked` : (reached >= 3 ? "Skipped" : "Optional");
    case "career": return s.career ? META.fields[s.career] : (reached >= 3 && $("input[name=career]:checked") ? "Not sure yet" : "Your target field");
    case "processing": return running ? "Running the rules" : "Runs the IF-THEN rules";
    case "result":
      if (!LAST) return "Not run yet";
      return stale ? "Out of date" : `${LAST.counts.eligible} eligible · ${LAST.counts.near_miss} almost`;
  }
}
function stepState(id) {
  const i = STEP_IDS.indexOf(id), ci = STEP_IDS.indexOf(current);
  if (id === current) return "current";
  if (id === "processing") return LAST ? "done" : "upcoming";
  if (id === "result") return LAST ? (stale ? "stale" : "done") : "upcoming";
  if (id === "spm") return coreComplete() && reached > 1 ? "done" : (reached >= 1 ? "visited" : "upcoming");
  return (i < ci || reached > i || (LAST && i <= 3)) ? "done" : "upcoming";
}
function renderRail() {
  const ol = $("#steps");
  ol.replaceChildren(...STEPS.map(([id, label], i) => {
    const state = stepState(id), can = reachable(id) && id !== current;
    const mark = el("span", { class: "mark", "aria-hidden": "true" },
      state === "done" ? icon("check") : state === "stale" ? icon("alert") : String(i + 1));
    const word = { current: "current step", done: "completed", stale: "out of date", visited: "started", upcoming: "not started" }[state];
    const inner = [mark, el("span", { class: "txt" }, el("span", { class: "lbl", text: label }), el("span", { class: "st", text: stepStatus(id) })), el("span", { class: "sr-only", text: `, ${word}` })];
    const btn = id === current
      ? el("span", { class: "step-btn", "aria-current": "step" }, ...inner)
      : el("button", { type: "button", class: "step-btn", disabled: !can, onclick: () => goTo(id) }, ...inner);
    return el("li", { class: `step-item ${state}`, "data-id": id }, btn);
  }));
}
function traitCap() {
  const on = $$("input[name=trait]:checked").length;
  $$("input[name=trait]").forEach(i => { i.disabled = !i.checked && on >= 3; });
  $("#trait-count").textContent = `${on} of 3`;
  $("#trait-hint").textContent = on >= 3 ? "You've picked three, the most. Untick one to swap it." : "Pick up to three, or skip this step.";
}
function clearCoreError() {
  $("#core-error").hidden = true;
  $$("#core [data-grade]").forEach(s => s.removeAttribute("aria-invalid"));
}
function validate() {
  clearCoreError();
  const missing = [];
  $$("#core [data-core]").forEach(r => {
    const g = r.querySelector("[data-grade]");
    if (!g.value) { g.setAttribute("aria-invalid", "true"); g.setAttribute("aria-describedby", "core-error"); missing.push(r.dataset.core === "religion" ? r.querySelector("[data-religion]").value : r.dataset.core); }
  });
  if (!missing.length) return true;
  const list = missing.length === 1 ? missing[0] : missing.slice(0, -1).join(", ") + " and " + missing.at(-1);
  const box = $("#core-error");
  box.replaceChildren(icon("alert"), el("span", { text: `Add a grade for ${list}. UniGuide needs all five core subjects to check Syarat Am.` }));
  box.hidden = false;
  $("#core [aria-invalid=true]").focus();
  return false;
}

/* ---------------- undo toast ---------------- */
let toastTimer = null;
function withUndo(msg, fn) {
  const before = readState();
  fn();
  showToast(msg, () => applyState(before));
}
function showToast(msg, undo) {
  const t = $("#toast");
  t.replaceChildren(el("span", { text: msg }), undo ? el("button", { type: "button", text: "Undo", onclick: () => { undo(); hideToast(); } }) : null);
  t.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(hideToast, 7000);
}
function hideToast() { $("#toast").hidden = true; }

/* ---------------- saved shortlist ---------------- */
function loadSaved() { try { return JSON.parse(localStorage.getItem(SAVED_KEY)) || []; } catch (_) { return []; } }
function storeSaved() { try { localStorage.setItem(SAVED_KEY, JSON.stringify(saved)); } catch (_) {} }
const isSaved = (code) => saved.some(s => s.code === code);
function toggleSave(r, btn) {
  if (isSaved(r.code)) saved = saved.filter(s => s.code !== r.code);
  else saved.push({ code: r.code, name: r.name });
  storeSaved();
  const on = isSaved(r.code);
  btn.setAttribute("aria-pressed", String(on));
  btn.lastChild.textContent = on ? "Saved" : "Save";
  updateTabCounts();
  if (tab === "saved") renderList();
}

/* ---------------- run ---------------- */
const wait = (ms) => new Promise(r => setTimeout(r, matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : ms));
function procLine(state, text) {
  const ic = state === "done" ? icon("check") : el("span", { class: "spinner", "aria-hidden": "true" });
  return el("li", { class: `proc ${state}` }, el("span", { class: "proc-mark" }, ic), el("span", { text }));
}
function renderProcessing(lines) {
  $("#processing-body").replaceChildren(el("ol", { class: "proc-list" }, lines.map(([s, t]) => procLine(s, t))));
}
async function run() {
  if (running) return;
  if (!coreComplete()) { goTo("spm"); validate(); return; }
  running = true;
  const n = META.data.total_saved;
  goTo("processing");
  renderProcessing([["running", `Checking Syarat Am for ${n} programs`], ["waiting", "Checking Syarat Khas"], ["waiting", "Scoring merit and fit"]]);
  try {
    const [res] = await Promise.all([
      fetch("/api/evaluate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) }),
      wait(350)]);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `The checker answered with status ${res.status}.`);
    const c = data.counts, passAm = data.eligible.length + data.near_miss.length + data.not_eligible.filter(r => !r.unmet.some(u => u.section === "Syarat Am")).length;
    const amLine = `Syarat Am: met for ${passAm} of ${c.total} programs`;
    renderProcessing([["done", amLine], ["running", "Checking Syarat Khas"], ["waiting", "Scoring merit and fit"]]);
    await wait(300);
    renderProcessing([["done", amLine], ["done", `Syarat Khas: you qualify for ${c.eligible}, and ${c.near_miss} ${c.near_miss === 1 ? "is" : "are"} within two grade steps`], ["running", "Scoring merit and fit"]]);
    await wait(300);
    renderProcessing([["done", amLine], ["done", `Syarat Khas: you qualify for ${c.eligible}, and ${c.near_miss} ${c.near_miss === 1 ? "is" : "are"} within two grade steps`], ["done", `Merit and fit scored: ${c.good} good chance, ${c.competitive} competitive, ${c.reach} reach`]]);
    await wait(350);
    LAST = data; stale = false; expanded.clear(); running = false;
    tab = c.eligible ? "eligible" : c.near_miss ? "near" : "no";
    submitLabel();
    const summary = c.eligible ? `You qualify for ${c.eligible} of ${c.total} UiTM Diplomas.` : `You qualify for none yet; ${c.near_miss} within reach.`;
    goTo("result", { noFocus: true, say: summary });
    $("#results-title").focus({ preventScroll: true });
  } catch (err) {
    running = false; renderRail();
    $("#processing-body").replaceChildren(el("div", { class: "error-box", role: "alert" },
      el("h3", { text: "UniGuide couldn't check your results." }),
      el("p", { text: `${err.message || err} Make sure the UniGuide app is still running, then try again.` }),
      el("div", { class: "row" },
        el("button", { type: "button", class: "primary-btn", onclick: run }, icon("refresh"), "Try again"),
        el("button", { type: "button", class: "ghost-btn", onclick: () => goTo("career") }, "Back to Career"))));
  }
}

/* ---------------- results ---------------- */
function body() { return $("#results-body"); }
function renderError(title, msg, retry) {
  $("#welcome-body").replaceChildren(el("div", { class: "error-box", role: "alert" },
    el("h3", { text: title }), el("p", { text: msg }),
    el("div", {}, el("button", { type: "button", class: "primary-btn", onclick: retry }, icon("refresh"), "Try again"))));
  $$("[data-start]").forEach(b => { b.disabled = true; });
}
function renderWelcome() {
  const d = META.data;
  $("#h-how").textContent = `All ${d.total_saved} UiTM Diplomas, line by line.`;
  $("#how-lede").textContent = "Every Syarat Am and Syarat Khas requirement in plain English, next to the official wording.";
  $("#promises").replaceChildren(
    el("div", {}, el("h3", { text: "Ranked by your real chance." }), el("p", { text: "Your estimated merit against each program's average, plus your style and career target." })),
    el("div", {}, el("h3", { text: "Near-misses made obvious." }), el("p", { text: "If one grade is in the way, you'll see which grade and by how much." })));
  // where your merit sits against a program's average, per chance tier
  const pos = { good: [62, 70], competitive: [62, 54], reach: [62, 26] };
  $("#tiers-intro").replaceChildren(...["good", "competitive", "reach"].map(t => el("div", { class: `tier-intro ${t}` },
    el("div", { class: "scale", "aria-hidden": "true" },
      el("span", { class: "avg", style: `left:${pos[t][0]}%` }), el("b", { class: "lbl-avg", style: `left:${pos[t][0]}%`, text: "Average" }),
      el("span", { class: "you", style: `left:${pos[t][1]}%` }), el("b", { class: "lbl-you", style: `left:${pos[t][1]}%`, text: "You" })),
    el("h3", { text: CHANCE[t][0] }), el("p", { text: CHANCE[t][1] }))));
  $("#welcome-src").replaceChildren("Data: MOHE e-Panduan, snapshot ", el("span", { class: "nowrap", text: d.scraped_at }), ". Always confirm on e-Panduan before you apply through UPU.");
  $$("[data-start]").forEach(b => b.replaceChildren(reached > 1 ? "Continue where I left off" : "Start with my SPM results", icon("arrow")));
}

function counts() {
  const c = LAST.counts;
  return { eligible: c.eligible, near: c.near_miss, no: c.other, saved: saved.length };
}
const TABS = [["eligible", "Eligible"], ["near", "Almost"], ["no", "Not yet"], ["saved", "Saved"]];
function tabsEl(where) {
  const c = counts();
  const wrap = el("div", { class: `tabs ${where}`, role: "tablist", "aria-label": "Result groups" });
  TABS.forEach(([id, label]) => {
    const b = el("button", { type: "button", role: "tab", class: "tab", id: `tab-${where}-${id}`, "aria-selected": String(tab === id), "aria-controls": "group-panel", tabindex: tab === id ? "0" : "-1", "data-tab": id,
      onclick: () => selectTab(id, where === "bottom") }, label, el("span", { class: "n", "data-count": id, text: String(c[id]) }));
    wrap.append(b);
  });
  wrap.addEventListener("keydown", (e) => {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
    const ids = TABS.map(t => t[0]); let i = ids.indexOf(tab);
    i = e.key === "Home" ? 0 : e.key === "End" ? ids.length - 1 : (i + (e.key === "ArrowRight" ? 1 : -1) + ids.length) % ids.length;
    e.preventDefault(); selectTab(ids[i], where === "bottom"); $(`#tab-${where}-${ids[i]}`).focus();
  });
  return wrap;
}
function updateTabCounts() {
  if (!LAST) return;
  const c = counts();
  $$("[data-count]").forEach(n => { n.textContent = String(c[n.dataset.count]); });
}
function selectTab(id, scroll) {
  tab = id;
  $$(".tab").forEach(b => { const on = b.dataset.tab === id; b.setAttribute("aria-selected", String(on)); b.tabIndex = on ? 0 : -1; });
  renderList();
  if (scroll) $("#group-panel").scrollIntoView({ block: "start", behavior: "smooth" });
}

function renderResults() {
  if (!LAST) return;
  const c = LAST.counts, s = LAST.student, d = META.data;
  TOP = new Map(LAST.eligible.slice(0, 3).map((r, i) => [r.code, i + 1]));
  const head = c.eligible
    ? `You qualify for ${c.eligible} of ${c.total} UiTM Diplomas.`
    : c.near_miss ? `You don't qualify for any yet, but ${plural(c.near_miss, "is", "are")} within reach.`
      : "You don't meet the requirements for any UiTM Diploma yet.";
  const jump = (cls, n, label, go, tier) => n ? el("button", { type: "button", class: `jump ${cls}`, onclick: () => { selectTab(go, true); if (tier) setTimeout(() => { const t = $(`#tier-${tier}`); if (t) t.scrollIntoView({ block: "start", behavior: "smooth" }); }, 30); } },
    TIER_ICON[cls] ? icon(TIER_ICON[cls]) : null, el("span", { class: "n", text: String(n) }), label) : null;
  const summary = el("section", { class: "summary", "aria-labelledby": "results-title" },
    el("h2", { id: "results-title", tabindex: "-1", text: head }),
    el("div", { class: "summary-line" },
      jump("good", c.good, "good chance", "eligible", "good"),
      jump("competitive", c.competitive, "competitive", "eligible", "competitive"),
      jump("reach", c.reach, "reach", "eligible", "reach"),
      jump("near", c.near_miss, c.near_miss === 1 ? "is a grade or two away" : "are a grade or two away", "near"),
      jump("no", c.other, "not yet", "no")),
    el("p", { class: "meta-line" },
      el("span", {}, "Your estimated merit: ", el("strong", { text: `about ${fmt(s.estimated_merit)}%` }), LAST.student.merit_stream ? ` (${LAST.student.merit_stream} formula)` : ""),
      el("span", {}, "Data: MOHE e-Panduan, snapshot ", el("span", { class: "nowrap", text: d.scraped_at })),
      el("span", { text: "Not an official MOHE, UPU or UiTM result" })),
    explainEl(),
    el("div", { class: "row" }, el("button", { type: "button", class: "ghost-btn", onclick: () => goTo("spm") }, "Adjust my answers")));
  const main = [];
  if (stale) main.push(el("div", { class: "stale", role: "status" }, el("span", { text: "You changed your answers. These results are out of date." }),
    el("button", { type: "button", class: "primary-btn", onclick: run }, "Update results")));
  main.push(tabsEl("top"));
  main.push(el("section", { id: "group-panel", class: "groups", role: "tabpanel", "aria-label": "Programs" }));
  main.push(el("aside", { class: "disclaimer", role: "note", "aria-label": "Disclaimer" }, icon("info"),
    el("p", {}, el("b", { text: "Disclaimer: " }), "The results provided by UniGuide are estimates based on the information submitted and the available eligibility criteria. Actual admission eligibility and acceptance may vary depending on UiTM's latest requirements, policies and admission decisions. Students are strongly encouraged to consult UiTM lecturers or official UiTM representatives to verify their eligibility and obtain accurate admission information.")));
  body().replaceChildren(summary, el("div", { class: "results-main" }, main));
  $("#step-result").dataset.stale = String(stale);
  renderList();
}

function explainEl() {
  return el("details", { class: "explain" },
    el("summary", {}, "How UniGuide ranks programs and estimates merit", icon("chevron")),
    el("div", { class: "explain-body" },
      el("div", {}, el("h3", { text: "Fit score (out of 100)" }),
        el("dl", { class: "points" },
          el("dt", { text: "+40" }), el("dd", { text: "the program is in your career target field (+20 if it's a related field)" }),
          el("dt", { text: "+15" }), el("dd", { text: "for each working style that suits the program, up to +30" }),
          el("dt", { text: "+15" }), el("dd", { text: "you have A- or better in a subject its Syarat Khas names" }),
          el("dt", { text: "+15" }), el("dd", { text: "your estimated merit is at or above its average merit" }),
          el("dt", { text: "−10" }), el("dd", { text: "your estimated merit is more than 10 points below its average" }))),
      el("div", {}, el("h3", { text: "Estimated merit" }),
        el("p", { text: `Worked out with the official e-Panduan SPM merit formula: BM, BI, Matematik and Sejarah count for 40%, your two stream (aliran) package subjects 30%, your best two other subjects 10%, scaled to 90%, plus co-curricular marks up to 10%. ${LAST.student.stream_chosen ? `UniGuide used the stream you picked (${LAST.student.merit_stream}).` : `You didn't pick a stream, so UniGuide used the one that scores you highest${LAST.student.merit_stream ? ` (${LAST.student.merit_stream})` : ""}. Pick yours on the SPM Result step for an exact figure.`} Chance labels are still a guide.` })),
      el("div", {}, el("h3", { text: "Good chance, competitive, reach" }),
        el("p", { text: "These compare your estimated merit with each program's published average merit. A program's average shows who got in last time; it isn't a cut-off." }))));
}

function filterSort(list, id) {
  const v = view[id], q = v.q.trim().toLowerCase();
  let out = list.filter(r => (!q || r.name.toLowerCase().includes(q) || r.code.toLowerCase().includes(q)) && (!v.field || r.field === v.field));
  const by = {
    fit: (a, b) => (b.fit_score ?? -1) - (a.fit_score ?? -1) || (b.merit_gap ?? -99) - (a.merit_gap ?? -99),
    merit: (a, b) => (b.merit_gap ?? -99) - (a.merit_gap ?? -99),
    name: (a, b) => a.name.localeCompare(b.name),
    steps: (a, b) => (a.steps_short ?? 9) - (b.steps_short ?? 9) || (b.fit_score ?? 0) - (a.fit_score ?? 0),
    gaps: (a, b) => a.unmet.length - b.unmet.length || a.name.localeCompare(b.name),
  }[v.sort] || (() => 0);
  return out.sort(by);
}
function toolbar(id, total, shown) {
  const v = view[id];
  const sorts = { eligible: [["fit", "Best fit"], ["merit", "Best chance"], ["name", "Name, A to Z"]],
    near: [["steps", "Closest first"], ["fit", "Best fit"], ["name", "Name, A to Z"]],
    no: [["gaps", "Fewest gaps"], ["name", "Name, A to Z"]], saved: [["fit", "Best fit"], ["name", "Name, A to Z"]] }[id];
  const q = el("input", { type: "search", value: v.q, placeholder: "Search by name or code", "aria-label": "Search programs" });
  q.addEventListener("input", () => { v.q = q.value; renderList(true); });
  const sort = el("select", { "aria-label": "Sort programs" }, sorts.map(([k, l]) => el("option", { value: k, text: l })));
  sort.value = v.sort; sort.addEventListener("change", () => { v.sort = sort.value; renderList(); });
  const field = el("select", { "aria-label": "Filter by field" }, el("option", { value: "", text: "All fields" }), Object.entries(META.fields).map(([k, l]) => el("option", { value: k, text: l })));
  field.value = v.field; field.addEventListener("change", () => { v.field = field.value; renderList(); });
  return el("div", { class: "toolbar-wrap" },
    el("div", { class: "toolbar" },
      el("label", { class: "searchbox" }, "Search", q, icon("search")),
      el("label", {}, "Sort", sort), el("label", {}, "Field", field)),
    el("p", { class: "showing", "aria-live": "polite", text: shown === total ? `Showing all ${total}` : `Showing ${shown} of ${total}` }));
}

function renderList(keepFocus) {
  const panel = $("#group-panel"); if (!panel) return;
  // cards rise in only on the first render of a new result; search, sort, filter and tab changes just swap the list
  if (panel.dataset.rendered) panel.dataset.settled = "true"; else panel.dataset.rendered = "true";
  const active = document.activeElement, caret = active && active.type === "search" ? active.selectionStart : null;
  panel.setAttribute("aria-labelledby", `tab-top-${tab}`);
  const all = { eligible: LAST.eligible, near: LAST.near_miss, no: LAST.not_eligible,
    saved: [...LAST.eligible, ...LAST.near_miss, ...LAST.not_eligible].filter(r => isSaved(r.code)) }[tab];
  const list = filterSort(all, tab);
  const kids = [];
  if (tab === "saved" && !saved.length) {
    panel.replaceChildren(el("section", { class: "card empty" }, el("h3", { text: "Nothing saved yet" }),
      el("p", { text: "Tap Save on any program to build a shortlist for your UPU application. It stays on this device." })));
    return;
  }
  if (!all.length) { panel.replaceChildren(emptyFor(tab)); return; }
  if (tab === "eligible") kids.push(topPicksEl());
  kids.push(toolbar(tab, all.length, list.length));
  if (tab === "saved") kids.push(el("div", {}, el("button", { type: "button", class: "pill-btn", onclick: copyShortlist }, icon("copy"), "Copy my shortlist")));
  if (!list.length) kids.push(el("section", { class: "card empty" }, el("h3", { text: "No programs match that search" }), el("p", { text: "Try a different name or code, or set the field filter back to All fields." })));
  else if (tab === "eligible") {
    ["good", "competitive", "reach"].forEach(t => {
      const items = list.filter(r => r.chance === t); if (!items.length) return;
      kids.push(tierEl(t, items));
    });
  } else kids.push(pagedCards(list, tab, 12));
  panel.replaceChildren(...kids);
  if (keepFocus) { const s = $("input[type=search]", panel); if (s) { s.focus(); if (caret != null) s.setSelectionRange(caret, caret); } }
}
/* top 3: the first three eligible programs in the engine's own ranking (fit score, then merit gap, then name) */
function topPicksEl() {
  const picks = LAST.eligible.slice(0, 3);
  return el("section", { class: "top-picks", "aria-labelledby": "top-h" },
    el("div", { class: "top-head" },
      el("h3", { id: "top-h" }, icon("award"), `Your top ${picks.length === 1 ? "pick" : picks.length + " picks"}`),
      el("p", { text: "The highest-ranked Diplomas you qualify for, using UniGuide's fit score and then your merit against each program's average. They stay the same whatever you search or sort below." })),
    el("ol", { class: "picks" }, picks.map((r, i) => el("li", { class: `pick rank-${i + 1}` },
      el("span", { class: "rank", "aria-label": `Ranked ${ORDINAL[i]}` }, ORDINAL[i]),
      el("div", { class: "pick-body" },
        el("h4", { text: niceName(r.name) }),
        el("p", { class: "code", text: `${r.code} · ${r.field_label}` }),
        el("div", { class: "pick-facts" }, chanceEl(r.chance), el("span", { class: "pick-fit" }, "Fit ", el("b", { text: String(r.fit_score) }), " / 100"))),
      el("button", { type: "button", class: "link-btn pick-go", onclick: () => jumpToProgram(r) }, "See details", el("span", { class: "sr-only", text: ` for ${niceName(r.name)}` }), icon("next"))))));
}
function chanceEl(t) {
  return el("span", { class: `chance ${t}` }, icon(TIER_ICON[t]), CHANCE[t][0]);
}
function jumpToProgram(r) {
  const v = view.eligible;
  if (v.q || (v.field && v.field !== r.field)) { v.q = ""; v.field = ""; }
  expanded.add(`tier-${r.chance}`);
  renderList();
  const h = document.getElementById(`p-${r.code}`);
  if (h) { h.scrollIntoView({ block: "center", behavior: "smooth" }); h.focus({ preventScroll: true }); }
}
function emptyFor(id) {
  const msg = { eligible: ["No eligible programs yet", "Check the Almost tab: some programs may be just a grade or two away."],
    near: ["No near-misses", "Nothing is within two grade steps. Either you already qualify, or the gaps are bigger."],
    no: ["You meet the requirements for every program", "Nothing is blocked by your grades."] }[id];
  return el("section", { class: "card empty" }, el("h3", { text: msg[0] }), el("p", { text: msg[1] }));
}
function tierEl(t, items) {
  return el("section", { class: `tier-group ${t}`, id: `tier-${t}`, "aria-labelledby": `tier-h-${t}` },
    el("div", { class: "tier-head" },
      el("span", { class: "tier-icon", "aria-hidden": "true" }, icon(TIER_ICON[t])),
      el("div", {},
        el("h3", { id: `tier-h-${t}` }, CHANCE[t][0], el("span", { class: "tier-n", text: plural(items.length, "Diploma", "Diplomas") })),
        el("p", { text: CHANCE[t][1] }))),
    pagedCards(items, `tier-${t}`, 6));
}
function pagedCards(items, key, size) {
  const box = el("div", { class: "tier" });
  const n = expanded.has(key) ? items.length : Math.min(size, items.length);
  items.slice(0, n).forEach((r, i) => box.append(card(r, i)));
  if (n < items.length) box.append(el("button", { type: "button", class: "ghost-btn more-btn", onclick: (e) => {
    expanded.add(key); const next = items.slice(n).map((r, i) => card(r, i)); e.currentTarget.replaceWith(...next); next[0].querySelector("h3").focus(); } },
    `Show all ${items.length}`));
  return box;
}
async function copyShortlist() {
  const items = saved.map((s, i) => `${i + 1}. ${niceName(s.name)} (${s.code})`).join("\n");
  try { await navigator.clipboard.writeText(items); showToast("Shortlist copied."); }
  catch (_) { showToast("Couldn't copy. Select the program names instead."); }
}

/* ---------------- program card ---------------- */
function card(r, i) {
  const st = r.status;
  const statusEl = st === "eligible" ? el("span", { class: "status ok" }, icon("check"), "You qualify")
    : st === "near" ? el("span", { class: "status near" }, icon("step"), r.steps_short === 1 ? "1 grade away" : `${r.steps_short} grades away`)
      : el("span", { class: "status no" }, icon("cross"), "Not yet");
  const saveBtn = el("button", { type: "button", class: "save", "aria-pressed": String(isSaved(r.code)), "aria-label": `Save ${niceName(r.name)} to your shortlist` }, icon("bookmark"), isSaved(r.code) ? "Saved" : "Save");
  saveBtn.addEventListener("click", () => toggleSave(r, saveBtn));
  const node = el("article", { class: `prog${TOP.has(r.code) && st === "eligible" ? " is-top" : ""}`, style: `--i:${Math.min(i, 8)}`, "aria-labelledby": `p-${r.code}` },
    el("div", { class: "prog-top" },
      el("div", {}, el("h3", { id: `p-${r.code}`, tabindex: "-1", text: niceName(r.name) }), el("p", { class: "code", text: `${r.code} · ${r.field_label}` })),
      el("div", { class: "top-actions" },
        TOP.has(r.code) && st === "eligible" ? el("span", { class: "rank-pill" }, icon("award"), `${ORDINAL[TOP.get(r.code) - 1]} pick`) : null,
        statusEl, st === "eligible" && r.chance ? chanceEl(r.chance) : null, saveBtn)));

  if (st === "near") node.append(...r.unmet.flatMap(u => u.gaps.filter(g => g.steps != null).map(g => gapEl(g, u))));
  const facts = el("div", { class: "facts" });
  if (st === "eligible" && r.fit_score != null) facts.append(fitEl(r.fit_score));
  if (st !== "no") facts.append(meritEl(r));
  if (r.markers.includes("Baru")) facts.append(el("span", { class: "field-tag", text: "New program" }));
  if (facts.childNodes.length) node.append(facts);

  if (st === "eligible") node.append(reasonsEl(r));
  if (st === "no") node.append(...unmetEl(r));
  if (st === "near") node.append(el("p", { class: "next" },
    "If your grade improves (for example through SPM Ulangan or a semakan semula), check again here. ",
    el("a", { href: EPANDUAN, target: "_blank", rel: "noopener" }, "Confirm the requirement on e-Panduan"), "."));
  advices(r).forEach(a => node.append(a));

  const traceId = `trace-${r.code}`;
  const traceBox = el("div", { class: "trace", id: traceId, hidden: true });
  const whyBtn = el("button", { type: "button", class: "why-btn", "aria-expanded": "false", "aria-controls": traceId },
    "Why this result", el("span", { class: "sr-only", text: ` for ${niceName(r.name)}` }), icon("chevron"));
  whyBtn.addEventListener("click", () => {
    const open = whyBtn.getAttribute("aria-expanded") !== "true";
    whyBtn.setAttribute("aria-expanded", String(open));
    if (open && !traceBox.childNodes.length) traceBox.append(...traceEl(r));
    traceBox.hidden = !open;
  });
  node.append(el("div", { class: "prog-foot" }, whyBtn,
    el("a", { class: "verify", href: EPANDUAN, target: "_blank", rel: "noopener" }, "Verify on e-Panduan", icon("external"), el("small", { text: `search ${r.code}` }))), traceBox);
  return node;
}
function fitEl(score) {
  const on = Math.round(score / 20);
  return el("span", { class: "fit" }, el("span", { class: "lbl", text: `Fit ${score}` }),
    el("span", { class: "meter", role: "meter", "aria-valuemin": "0", "aria-valuemax": "100", "aria-valuenow": String(score), "aria-label": `Fit score ${score} out of 100` },
      [0, 1, 2, 3, 4].map(k => el("i", { class: k < on ? "on" : "" }))));
}
function meritEl(r) {
  if (r.merit == null) return el("span", { class: "merit", text: "New program: no average merit yet" });
  const word = { above: "above average", close: "a little below average", below: "well below average" }[r.merit_band];
  return el("span", { class: `merit ${r.merit_band}` }, "Your ", el("b", { text: `~${fmt(r.estimated_merit)}%` }), ` vs avg ${fmt(r.merit)}%: ${word}`);
}
function reasonsEl(r) {
  const met = visibleRules([...r.trace.am, ...r.trace.khas]).filter(t => t.outcome === "pass").length;
  const ul = el("ul", { class: "reasons" },
    el("li", {}, icon("check", "yes"), el("span", { text: `Meets all ${met} Syarat Am and Syarat Khas requirements you can check` }), el("span")));
  r.trace.rank.filter(t => t.outcome === "pass").slice(0, 3).forEach(t => ul.append(el("li", {}, icon("check", "yes"), el("span", { text: t.label }), el("span", { class: "pts", text: `+${t.points}` }))));
  r.trace.rank.filter(t => t.outcome === "warn").forEach(t => ul.append(el("li", {}, icon("alert", "warn"), el("span", { text: `${t.label}. ${t.detail}` }), el("span", { class: "pts", text: `${t.points}` }))));
  return ul;
}
function gapEl(g, u, tone = "") {
  const have = LADDER.indexOf(g.have), need = LADDER.indexOf(g.need);
  const ladder = el("div", { class: "ladder", role: "img", "aria-label": `${g.subject}: you have ${g.have}, it needs ${g.need}. ${plural(g.steps, "grade step", "grade steps")} short.` },
    LADDER.map((grade, k) => {
      const cls = k === have ? "have" : k === need ? "need" : (k > need && k < have) ? "span" : "";
      return el("span", { class: `rung ${cls}`, "aria-hidden": "true" }, grade,
        k === have ? el("span", { class: "rung-tag", text: "You" }) : k === need ? el("span", { class: "rung-tag", text: "Needs" }) : null);
    }));
  return el("div", { class: `gap ${tone}`.trim() },
    el("p", { class: "gap-head" }, `${g.subject}: you have ${g.have}, it needs ${g.need}. `, el("span", { text: g.steps === 1 ? "1 step short." : `${g.steps} steps short.` })),
    el("div", { class: "ladder-wrap" }, ladder),
    el("p", { class: "next", text: `This is ${u.section} requirement ${u.id.split("-")[1]}.` }));
}
function unmetEl(r) {
  const out = [];
  const list = el("ul", { class: "unmet" });
  visibleRules(r.unmet).forEach(u => {
    const ladders = u.gaps.filter(g => g.steps != null);
    if (ladders.length) { ladders.forEach(g => out.push(gapEl(g, u, "no"))); return; }
    list.append(el("li", {}, icon("cross"),
      el("div", {}, el("b", {}, u.label, el("span", { class: "sec", text: ` ${u.section}` })), el("span", { class: "why", text: u.detail }),
        u.subjects && u.subjects.length > 5 ? el("details", { class: "subject-list" }, el("summary", { text: `See all ${u.subjects.length} subjects` }), el("p", { text: u.subjects.join(", ") })) : null)));
  });
  if (list.childNodes.length) out.unshift(list);
  return out;
}
function advices(r) {
  const out = [];
  r.flags.filter(f => f.type === "interview").forEach(() => out.push(el("div", { class: "advice" }, icon("info"),
    el("div", {}, el("b", { text: "Needs a test and/or interview (temu duga)." }), " UniGuide can't check this from your grades.",
      el("small", { text: "e-Panduan: Lulus ujian dan / atau temu duga yang ditetapkan." })))));
  r.flags.filter(f => f.type !== "interview").forEach(f => out.push(el("div", { class: "advice" }, icon("info"),
    el("div", {}, el("b", { text: `${f.label}.` }), " UniGuide can't check this.", el("small", { text: `e-Panduan: ${f.official}` })))));
  return out;
}
function traceEl(r) {
  const groups = [];
  const sec = (title, items) => {
    if (!items.length) return;
    const pass = items.filter(t => t.outcome === "pass").length, fail = items.filter(t => t.outcome === "fail").length, flag = items.filter(t => t.outcome === "flag").length;
    const tally = [`${pass} of ${pass + fail} met`, flag ? `${flag} to check yourself` : null].filter(Boolean).join(", ");
    groups.push(el("section", { class: "trace-group" }, el("h4", {}, title, el("span", { text: tally })), items.map(rowEl)));
  };
  sec("Syarat Am", visibleRules(r.trace.am));
  sec("Syarat Khas", visibleRules(r.trace.khas));
  if (r.trace.rank.length) {
    groups.push(el("section", { class: "trace-group" },
      el("h4", {}, "Ranking", el("span", { text: r.fit_score != null ? `fit ${r.fit_score} of 100` : "" })), r.trace.rank.map(rowEl)));
  }
  return groups;
}
function rowEl(t) {
  const ic = { pass: "check", fail: "cross", flag: "alert", warn: "alert", miss: "cross", info: "info" }[t.outcome] || "info";
  const word = { pass: "Met", fail: "Not met", flag: "Check yourself", warn: "Warning", miss: "No points", info: "Note" }[t.outcome];
  return el("div", { class: "trace-row" }, icon(ic, t.outcome),
    el("div", {},
      el("span", { class: "sr-only", text: `${word}: ` }),
      el("span", { class: "lbl", text: t.label }),
      t.points ? el("span", { class: "rid", text: `${t.points > 0 ? "+" : ""}${t.points}` }) : null,
      el("div", { class: "det", text: t.detail }),
      t.official ? el("div", { class: "off", text: `e-Panduan: ${t.official}` }) : null));
}

/* ---------------- boot ---------------- */
async function init() {
  try {
    const res = await fetch("/api/meta");
    if (!res.ok) throw new Error(`status ${res.status}`);
    META = await res.json();
  } catch (err) {
    renderError("UniGuide couldn't load its program data.", "Make sure the UniGuide app is still running, then try again.", () => location.reload());
    return;
  }
  buildForm();
  applyState(restore() || emptyState());
  renderWelcome(); goTo("welcome", { noFocus: true });
}
init();
