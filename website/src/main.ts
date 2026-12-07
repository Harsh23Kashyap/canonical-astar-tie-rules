import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Tie = "low_g" | "high_g";
interface Counts { expansions: number; expansions_below_cstar: number; cost: number }
interface Problem { id: string; map: string; bucket: number; optimal: number; runs: Record<Tie, { astar: Counts; castar: Counts }> }
interface Summary { ratio: number; ci95: [number, number]; n_problems: number; n_maps: number; decision: string }
interface CanonicalData extends StudyData { rows_sha256: string; summary: Record<Tie, Summary>; problems: Problem[] }

const PREFS_KEY = "canonical-orderings-prefs";
const TIE_LABEL: Record<Tie, string> = { low_g: "Ties toward smaller g", high_g: "Ties toward larger g" };
const TIE_CLAIM: Record<Tie, string> = { low_g: "C1", high_g: "C2" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const select = document.querySelector<HTMLSelectElement>("#case")!;
const caseView = document.querySelector<HTMLElement>("#case-view")!;
const chart = document.querySelector<HTMLElement>("#chart")!;
const caption = document.querySelector<HTMLElement>("#chart-caption")!;
const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
const playState = document.querySelector<HTMLElement>("#playstate")!;

let data: CanonicalData;
let tie: Tie = "low_g";
let current = "";
let playback: Playback | undefined;
let wired = false;

const ratio = (p: Problem, t: Tie) => p.runs[t].castar.expansions / p.runs[t].astar.expansions;
const fmt = (x: number, d = 4) => x.toFixed(d);
const int = (x: number) => x.toLocaleString("en-US");
const byId = (id: string) => data.problems.find((p) => p.id === id)!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

function pairs(rows: [string, string][]): HTMLDListElement {
  const dl = el("dl", undefined, "pair-list");
  for (const [k, v] of rows) { dl.append(el("dt", k), el("dd", v, "num")); }
  return dl;
}

function renderCase(): void {
  const p = byId(current);
  caseView.replaceChildren();
  caseView.append(el("p", `${p.map}, problem ${p.id.split("#")[1]}, bucket ${p.bucket}, optimal length ${fmt(p.optimal, 2)}`, "case-title"));
  const grid = el("div", undefined, "stack-grid");
  for (const t of ["low_g", "high_g"] as Tie[]) {
    const r = p.runs[t];
    const box = el("div", undefined, "rule" + (t === tie ? " is-shown" : ""));
    box.append(el("h3", TIE_LABEL[t]));
    box.append(pairs([
      ["A* expansions", int(r.astar.expansions)],
      ["Canonical A* expansions", int(r.castar.expansions)],
      ["Canonical A* / A*, this problem", fmt(ratio(p, t))],
      ["Both, below optimal cost", r.astar.expansions_below_cstar === r.castar.expansions_below_cstar ? `equal, ${int(r.astar.expansions_below_cstar)}` : `differ, ${int(r.astar.expansions_below_cstar)} and ${int(r.castar.expansions_below_cstar)}`],
      ["Cohort ratio, all problems", fmt(data.summary[t].ratio)],
    ]));
    grid.append(box);
  }
  caseView.append(grid);
  const extra = (["low_g", "high_g"] as Tie[]).map((t) => p.runs[t].castar.expansions - p.runs[t].astar.expansions);
  caseView.append(el("p", `Canonical A* minus A* expansions on this problem: ${extra[0]} with ties toward smaller g, ${extra[1]} with ties toward larger g.`, "compare"));
  document.querySelectorAll<SVGElement>("#chart [data-id]").forEach((r) => r.classList.toggle("sel", r.dataset.id === current));
}

function renderChart(): void {
  const W = 720, H = 320, L = 52, R = 12, T = 12, B = 44;
  const maxBucket = Math.max(...data.problems.map((p) => p.bucket));
  const lo = 0.9, hi = 1.2;
  const x = (b: number) => L + (b / maxBucket) * (W - L - R);
  const y = (v: number) => T + (1 - (Math.min(Math.max(v, lo), hi) - lo) / (hi - lo)) * (H - T - B);
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("role", "img");
  const s = data.summary[tie];
  svg.setAttribute("aria-label", `${TIE_LABEL[tie]}: Canonical A* over A* expansions for each of ${s.n_problems} problems against path-length bucket, values above 1.2 or below 0.9 drawn as hollow tiles at the edge, with the equivalence band shaded`);
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const n = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text) n.textContent = text;
    svg.append(n);
    return n;
  };
  for (const v of [0.9, 0.97, 1, 1.03, 1.1, 1.2]) {
    add("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" });
    add("text", { x: L - 8, y: y(v) + 4, class: "tick", "text-anchor": "end" }, v.toFixed(2));
  }
  for (let b = 0; b <= maxBucket; b += 100) {
    add("line", { x1: x(b), x2: x(b), y1: T, y2: H - B, class: "grid" });
    add("text", { x: x(b), y: H - B + 18, class: "tick", "text-anchor": "middle" }, String(b));
  }
  add("text", { x: (L + W) / 2, y: H - 6, class: "axis", "text-anchor": "middle" }, "Path-length bucket");
  add("rect", { x: L, width: W - L - R, y: y(1.03), height: y(0.97) - y(1.03), class: "band" });
  add("line", { x1: L, x2: W - R, y1: y(s.ratio), y2: y(s.ratio), class: "pooled" });
  for (const p of data.problems) {
    const v = ratio(p, tie);
    const r = add("rect", { x: x(p.bucket) - 3, y: y(v) - 3, width: 6, height: 6, class: v < lo || v > hi ? "tile clipped" : "tile", "data-id": p.id });
    r.addEventListener("click", () => choose(p.id));
  }
  chart.replaceChildren(svg);
  const outside = data.problems.filter((p) => { const v = ratio(p, tie); return v < 0.97 || v > 1.03; }).length;
  const clipped = data.problems.filter((p) => { const v = ratio(p, tie); return v < lo || v > hi; }).length;
  caption.textContent = `${TIE_LABEL[tie]}. Each tile is one problem; the shaded band is the equivalence margin, the line the pooled ratio ${fmt(s.ratio)} (95% CI ${fmt(s.ci95[0])} to ${fmt(s.ci95[1])}). ${outside} of ${s.n_problems} problems fall outside the band on their own, mostly short ones where a few extra expansions move the ratio a lot; the pooled ratio divides total expansions, so long problems weigh more. ${clipped} tiles lie beyond the drawn range and sit hollow at its edge.`;
}

function choose(id: string): void {
  current = id;
  select.value = id;
  renderCase();
  writePrefs(PREFS_KEY, { tie, current });
}

function setTie(t: Tie): void {
  tie = t;
  document.querySelectorAll<HTMLButtonElement>("[data-tie]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.tie === t)));
  renderChart();
  renderCase();
  writePrefs(PREFS_KEY, { tie, current });
}

function render(d: CanonicalData): void {
  data = d;
  const claims = new Map(d.claims.map((c) => [c.id, c.text]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((n) => { n.textContent = claims.get(n.dataset.claim!) ?? ""; });
  const sorted = [...d.problems].sort((a, b) => a.map.localeCompare(b.map) || a.bucket - b.bucket);
  select.replaceChildren(...sorted.map((p) => { const o = el("option", `${p.map}, bucket ${p.bucket}`); o.value = p.id; return o; }));
  const prefs = readPrefs<{ tie: string; current: string }>(PREFS_KEY, { tie: "low_g", current: "" });
  tie = prefs.tie === "high_g" ? "high_g" : "low_g";
  current = d.problems.some((p) => p.id === prefs.current) ? prefs.current : [...d.problems].sort((a, b) => b.bucket - a.bucket)[0].id;
  select.value = current;
  document.querySelectorAll<HTMLButtonElement>("[data-tie]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.tie === tie)));
  renderChart();
  renderCase();
  const longest = [...d.problems].sort((a, b) => b.bucket - a.bucket).slice(0, 12).map((p) => p.id);
  playBtn.hidden = reducedMotion.matches;
  playback = new Playback(longest.length, 900, (i) => choose(longest[i]), (st) => {
    playState.textContent = st === "playing" ? "playing" : st === "done" ? "done" : "paused";
    playBtn.textContent = st === "playing" ? "Pause" : "Walk the longest problems";
  });
  if (wired) return;
  wired = true;
  select.addEventListener("change", () => choose(select.value));
  document.querySelectorAll<HTMLButtonElement>("[data-tie]").forEach((b) => b.addEventListener("click", () => setTie(b.dataset.tie as Tie)));
  playBtn.addEventListener("click", () => { if (playBtn.textContent === "Pause") playback?.pause(); else playback?.play(); });
  document.querySelector("#export")!.addEventListener("click", () => {
    const p = byId(current);
    downloadJson(`canonical-astar-case-${p.map.replace(/\W+/g, "-")}-${p.id.split("#")[1]}.json`, {
      kind: "canonical-astar-case",
      rows_sha256: data.rows_sha256,
      case: { id: p.id, map: p.map, bucket: p.bucket, optimal: p.optimal, runs: p.runs },
      ratios: { low_g: ratio(p, "low_g"), high_g: ratio(p, "high_g") },
      cohort: { low_g: data.summary.low_g.ratio, high_g: data.summary.high_g.ratio },
    }, data, [TIE_CLAIM.low_g, TIE_CLAIM.high_g, "C3", "C4"]);
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = (await loadData()) as CanonicalData;
    if (!Array.isArray(d.problems) || !d.summary) throw new Error("unexpected data shape");
    render(d);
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
