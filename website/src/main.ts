import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";

interface Model {
  model_seed: number;
  acc_lin: number;
  acc_spwlin: number;
  gap: number;
  acc_spwlin_by_init: Record<string, number>;
  corollary4_agreement: number;
  sandwiched: number[];
  sandwiched_mass: number;
  error_share_sandwiched: number;
  n_errors: number;
}
interface Summary { k_models: number; mean_gap: number; ci95_bootstrap: [number, number]; verdict: string }

const PREFS_KEY = "study-114-bench";
const SAVED_SEED = 2000;
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const f4 = (x: number) => x.toFixed(4);
const signed = (x: number) => (x >= 0 ? "+" : "-") + Math.abs(x).toFixed(4);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}
function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

// The chalk tick pair: one accuracy rule from 0.90 to 1.00 with the two arms as ticks and the gap as a stroke.
function tickPair(m: Model, label: string): SVGElement {
  const w = 320, h = 76, x0 = 28, x1 = w - 28;
  const x = (a: number) => x0 + ((a - 0.9) / 0.1) * (x1 - x0);
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, class: "tick-pair", role: "img", "aria-label": label });
  root.append(svg("line", { x1: x0, x2: x1, y1: 44, y2: 44, class: "rule" }));
  for (const a of [0.9, 0.95, 1.0]) {
    root.append(svg("line", { x1: x(a), x2: x(a), y1: 40, y2: 48, class: "rule" }));
    const t = svg("text", { x: x(a), y: 66, "text-anchor": "middle", class: "axis-label" });
    t.textContent = a.toFixed(2);
    root.append(t);
  }
  root.append(svg("line", { x1: x(m.acc_lin), x2: x(m.acc_spwlin), y1: 30, y2: 30, class: "gap-stroke" }));
  root.append(svg("line", { x1: x(m.acc_lin), x2: x(m.acc_lin), y1: 18, y2: 44, class: "tick tick-lin" }));
  root.append(svg("line", { x1: x(m.acc_spwlin), x2: x(m.acc_spwlin), y1: 18, y2: 44, class: "tick tick-spw" }));
  return root;
}

function facts(m: Model): HTMLDListElement {
  const dl = el("dl", { class: "pair-list facts" });
  const inits = Object.entries(m.acc_spwlin_by_init).map(([k, v]) => `seed ${k}: ${f4(v)}`).join(", ");
  const rows: [string, string][] = [
    ["Linear scores (control)", f4(m.acc_lin)],
    ["Piecewise linear class", f4(m.acc_spwlin)],
    ["Paired gap", signed(m.gap)],
    ["Piecewise linear arm by init", inits],
    ["Corollary 4 agreement", m.corollary4_agreement.toFixed(4)],
    ["Control arm test errors", String(m.n_errors)],
    ["Classes bordering two or more others", m.sandwiched.length ? m.sandwiched.map((c) => `class ${c}`).join(", ") : "none"],
  ];
  for (const [k, v] of rows) { dl.append(el("dt", {}, k), el("dd", { class: "fig" }, v)); }
  return dl;
}

const compactGapChart = matchMedia("(max-width: 760px)");

function chart(models: Model[], s: Summary, selected: number): SVGElement {
  const sorted = [...models].sort((a, b) => a.gap - b.gap || a.model_seed - b.model_seed);
  const compact = compactGapChart.matches;
  const w = compact ? 263 : 720;
  const h = 260, l = compact ? 49 : 56, r = 16, t = 16, b = 40;
  const ymin = -0.01, ymax = 0.08;
  const x = (i: number) => l + (i + 0.5) * ((w - l - r) / sorted.length);
  const y = (v: number) => t + ((ymax - v) / (ymax - ymin)) * (h - t - b);
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, class: compact ? "gap-chart compact-ova" : "gap-chart", role: "img",
    "aria-label": `Sorted paired gaps for ${sorted.length} models with the floor and the interval of the mean` });
  root.append(svg("rect", { x: l, width: w - l - r, y: y(s.ci95_bootstrap[1]), height: y(s.ci95_bootstrap[0]) - y(s.ci95_bootstrap[1]), class: "ci-band" }));
  for (const v of [0, 0.02, 0.04, 0.06, 0.08]) {
    root.append(svg("line", { x1: l, x2: w - r, y1: y(v), y2: y(v), class: v === 0 ? "zero" : "grid" }));
    const tx = svg("text", { x: l - 8, y: y(v) + 4, "text-anchor": "end", class: "axis-label" });
    tx.textContent = v.toFixed(2);
    root.append(tx);
  }
  root.append(svg("line", { x1: l, x2: w - r, y1: y(0.01), y2: y(0.01), class: "floor" }));
  const fl = svg("text", { x: w - r, y: y(0.01) - 6, "text-anchor": "end", class: "axis-label" });
  fl.textContent = "floor 0.01";
  if (!compact) root.append(fl);
  const xl = svg("text", { x: l + (w - l - r) / 2, y: h - 8, "text-anchor": "middle", class: "axis-label" });
  xl.textContent = "true models, sorted by gap";
  root.append(xl);
  sorted.forEach((m, i) => {
    const dot = svg("circle", { cx: x(i), cy: y(m.gap), r: compact ? 2.6 : 4, class: "dot" });
    const title = svg("title", {});
    title.textContent = `seed ${m.model_seed}: gap ${signed(m.gap)}`;
    dot.append(title);
    root.append(dot);
    if (m.model_seed === selected) root.append(svg("circle", { cx: x(i), cy: y(m.gap), r: compact ? 6 : 9, class: "ring" }));
  });
  return root;
}

function render(data: StudyData): void {
  const models = data.models as Model[];
  const summary = data.summary as Summary;
  const bySeed = new Map(models.map((m) => [m.model_seed, m]));
  const seeds = models.map((m) => m.model_seed);
  const prefs = readPrefs(PREFS_KEY, { seed: SAVED_SEED, compare: seeds[1] });
  let seed = bySeed.has(Number(prefs.seed)) ? Number(prefs.seed) : SAVED_SEED;
  let compare = bySeed.has(Number(prefs.compare)) ? Number(prefs.compare) : seeds[1];

  const saved = bySeed.get(SAVED_SEED)!;
  const savedBox = document.querySelector<HTMLElement>("#saved-example")!;
  savedBox.replaceChildren(
    el("p", { class: "seed-line fig" }, `Model seed ${saved.model_seed}`),
    tickPair(saved, `Seed ${saved.model_seed}: linear scores ${f4(saved.acc_lin)}, piecewise linear ${f4(saved.acc_spwlin)}`),
    el("p", { class: "legend" }, `Grey tick, linear scores ${f4(saved.acc_lin)}. Blue tick, piecewise linear ${f4(saved.acc_spwlin)}. Gap ${signed(saved.gap)}.`),
  );

  const list = document.querySelector<HTMLElement>("#model-list")!;
  const select = document.querySelector<HTMLSelectElement>("#compare")!;
  const evidence = document.querySelector<HTMLElement>("#evidence")!;
  const compareOut = document.querySelector<HTMLElement>("#compare-out")!;
  const chartBox = document.querySelector<HTMLElement>("#chart")!;

  list.replaceChildren(...models.map((m) => {
    const b = el("button", { type: "button", class: "model", "data-seed": String(m.model_seed), "aria-pressed": "false" });
    b.append(el("span", { class: "fig" }, `seed ${m.model_seed}`), el("span", { class: "fig muted" }, signed(m.gap)));
    b.addEventListener("click", () => { seed = m.model_seed; update(); });
    return b;
  }));
  select.replaceChildren(...models.map((m) => el("option", { value: String(m.model_seed) }, `seed ${m.model_seed}`)));
  select.addEventListener("change", () => { compare = Number(select.value); update(); });

  function update(): void {
    const m = bySeed.get(seed)!;
    const c = bySeed.get(compare)!;
    list.querySelectorAll<HTMLButtonElement>("button.model").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === seed)));
    select.value = String(compare);
    evidence.replaceChildren(
      el("h3", { id: "evidence-h" }, `Model seed ${m.model_seed}`),
      tickPair(m, `Seed ${m.model_seed}: linear scores ${f4(m.acc_lin)}, piecewise linear ${f4(m.acc_spwlin)}`),
      facts(m),
    );
    const diff = m.gap - c.gap;
    compareOut.replaceChildren(el("p", { id: "compare-text" },
      `Seed ${c.model_seed}: gap ${signed(c.gap)} (linear ${f4(c.acc_lin)}, piecewise linear ${f4(c.acc_spwlin)}). ` +
      `Seed ${m.model_seed} minus seed ${c.model_seed}: ${signed(diff)}.`));
    chartBox.replaceChildren(chart(models, summary, seed));
    compactGapChart.onchange = () => chartBox.replaceChildren(chart(models, summary, seed));
    writePrefs(PREFS_KEY, { seed, compare });
  }

  document.querySelector("#open-saved")!.addEventListener("click", () => {
    seed = SAVED_SEED; update();
    document.querySelector<HTMLElement>("#bench-h")!.scrollIntoView();
    document.querySelector<HTMLButtonElement>(`button.model[data-seed="${SAVED_SEED}"]`)!.focus();
  });
  document.querySelector("#export")!.addEventListener("click", () => {
    const pick = (s: number) => ({ ...bySeed.get(s)! });
    downloadJson(`study-114-models-${seed}-vs-${compare}.json`,
      { selected: pick(seed), compared: pick(compare), gap_difference: bySeed.get(seed)!.gap - bySeed.get(compare)!.gap },
      data, ["C1", "C3", "C6"]);
  });
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.models) || !data.summary) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
