import type { StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { bitCells, boundsList, fmt, gapRuler, legend, savedCase, settingText } from "./draw";

export interface Setting { key: string; family: string; x: number; c: number; prod: number; acc: number; dropped_bits: number; median_cross_op_share: number | null }
export interface Case {
  key: string; triple: number[]; coefs: string[]; setting: number; family: string;
  b_pacti: number; b_pacti_closed: string; b_lattice: number; b_lattice_closed: string;
  b_tap: string; b_tap_float: number; e_max: string; e_max_float: number; argmax_inputs: string[];
  op_maxima_mult: string[]; op_maxima_add: string[];
  lattice_share: number | null; within_op_share: number | null; cross_op_share: number | null;
}
export interface Triple { triple: number[]; coefs: string[]; median_cross_op_share: number }
export interface BenchData { settings: Setting[]; cases: Case[]; triples: Triple[]; summary: { median: number; ci95: [number, number]; rows: number; clusters: number; target: number } }

const PREFS_KEY = "study-008-bench";
const EXPORT_CLAIMS = ["C2", "C7", "C17", "C18"];

// Round before choosing the sign: two equal shares can differ by float noise (about 3.6e-16), which must print 0.000, not -0.000.
function signed(v: number, digits = 3): string {
  const mag = Math.abs(v).toFixed(digits);
  return Number(mag) === 0 ? mag : `${v > 0 ? "+" : "-"}${mag}`;
}

export function setupBench(d: BenchData, raw: StudyData): void {
  const triplesEl = document.querySelector<HTMLElement>("#triples")!;
  const settingsEl = document.querySelector<HTMLElement>("#settings")!;
  const evidence = document.querySelector<HTMLElement>("#evidence")!;
  const compareSel = document.querySelector<HTMLSelectElement>("#compare")!;
  const compareOut = document.querySelector<HTMLElement>("#compare-out")!;
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const primary = d.settings.map((s, i) => (s.family === "primary" ? i : -1)).filter((i) => i >= 0);

  const start = savedCase(d);
  const saved = readPrefs(PREFS_KEY, { triple: start.triple, setting: start.case.setting, compare: -1 });
  const inRange = (v: unknown, n: number) => (Number.isInteger(v) && (v as number) >= 0 && (v as number) < n ? (v as number) : 0);
  const state = { triple: inRange(saved.triple, d.triples.length), setting: inRange(saved.setting, d.settings.length), compare: -1 };
  const wanted = Number.isInteger(saved.compare) ? (saved.compare as number) : -1;
  state.compare = wanted >= 0 && wanted < d.settings.length && wanted !== state.setting ? wanted : partner(state.setting);

  function partner(i: number): number {
    const s = d.settings[i];
    const j = d.settings.findIndex((o, k) => k !== i && o.x === s.x && o.c === s.c && o.family === "primary" && s.family === "primary");
    return j >= 0 ? j : (i + 1) % d.settings.length;
  }
  const byKey = new Map(d.cases.map((c) => [`${c.triple.join("-")}|${c.setting}`, c]));
  const caseFor = (t: number, s: number): Case => byKey.get(`${d.triples[t].triple.join("-")}|${s}`)!;

  triplesEl.innerHTML = d.triples.map((t, i) => `<button type="button" class="triple" data-i="${i}" aria-pressed="false"><span class="num">(${t.triple.join(", ")})</span><span class="num muted">${fmt(t.median_cross_op_share)}</span></button>`).join("");
  settingsEl.innerHTML = d.settings.map((s, i) => `<button type="button" class="setting" data-i="${i}" aria-pressed="false">${bitCells(s)}<span>${settingText(s)}</span></button>`).join("");
  compareSel.innerHTML = d.settings.map((s, i) => `<option value="${i}">${settingText(s)}</option>`).join("");

  function opList(c: Case): string {
    return `<dl class="pair-list ops">
      <dt>Multiplier maxima</dt><dd class="num">${c.op_maxima_mult.join(", ")}</dd>
      <dt>Adder maxima</dt><dd class="num">${c.op_maxima_add.join(", ")}</dd>
    </dl>`;
  }

  function show(): void {
    const c = caseFor(state.triple, state.setting);
    const s = d.settings[state.setting];
    triplesEl.querySelectorAll<HTMLButtonElement>(".triple").forEach((b, i) => b.setAttribute("aria-pressed", String(i === state.triple)));
    settingsEl.querySelectorAll<HTMLButtonElement>(".setting").forEach((b, i) => b.setAttribute("aria-pressed", String(i === state.setting)));
    document.querySelectorAll<SVGCircleElement>("#strip .dot").forEach((dot) => dot.classList.toggle("dot-on", dot.dataset.triple === c.triple.join("-")));
    evidence.innerHTML = `<h4 id="evidence-head">Triple (${c.triple.join(", ")}), ${settingText(s)}</h4>
      <p class="muted">Coefficients ${c.coefs.join(", ")}. ${c.family === "primary" ? "Primary configuration." : "Exact-adder configuration, part of the negative control."}</p>
      ${gapRuler(c)}${legend(c)}${boundsList(c)}${opList(c)}`;
    if (state.compare === state.setting) state.compare = partner(state.setting);
    compareSel.value = String(state.compare);
    const o = caseFor(state.triple, state.compare);
    const diff = o.cross_op_share !== null && c.cross_op_share !== null ? o.cross_op_share - c.cross_op_share : null;
    compareOut.innerHTML = `<h4>Compared with ${settingText(d.settings[state.compare])}</h4>
      ${gapRuler(o)}${legend(o)}
      <p id="compare-result" class="num">Cross-operation share ${fmt(c.cross_op_share)} here, ${fmt(o.cross_op_share)} there${diff === null ? "" : `, a difference of ${signed(diff)}`}</p>`;
    writePrefs(PREFS_KEY, state);
  }

  triplesEl.addEventListener("click", (ev) => {
    const b = (ev.target as HTMLElement).closest<HTMLButtonElement>(".triple");
    if (b) { state.triple = Number(b.dataset.i); show(); }
  });
  settingsEl.addEventListener("click", (ev) => {
    const b = (ev.target as HTMLElement).closest<HTMLButtonElement>(".setting");
    if (b) { state.setting = Number(b.dataset.i); show(); }
  });
  compareSel.addEventListener("change", () => {
    const v = Number(compareSel.value);
    if (v !== state.setting) state.compare = v;
    show();
  });

  const playback = new Playback(primary.length, 900, (i) => { state.setting = primary[i]; show(); }, (st) => {
    playState.textContent = st === "playing" ? `playing, setting ${primary.indexOf(state.setting) + 1} of ${primary.length}` : st;
    playBtn.disabled = st === "playing";
    pauseBtn.disabled = st !== "playing";
  });
  pauseBtn.disabled = true;
  playBtn.addEventListener("click", () => { if (primary.indexOf(state.setting) === primary.length - 1) playback.jump(0); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());
  const applyMotion = () => {
    const reduced = reducedMotion.matches;
    playBtn.hidden = reduced;
    pauseBtn.hidden = reduced;
    playState.hidden = reduced;
    document.querySelector<HTMLElement>("#reduced-note")!.hidden = !reduced;
    if (reduced) playback.pause();
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();

  document.querySelector("#export")!.addEventListener("click", () => {
    const a = caseFor(state.triple, state.setting);
    const b = caseFor(state.triple, state.compare);
    const diff = a.cross_op_share !== null && b.cross_op_share !== null ? b.cross_op_share - a.cross_op_share : null;
    downloadJson(`study-008-triple-${a.triple.join("-")}-comparison.json`, {
      source_run: "results/extension/run-1",
      selection: { triple: a.triple, setting_key: d.settings[state.setting].key, compare_setting_key: d.settings[state.compare].key },
      cases: [a, b],
      comparison: { cross_op_share_difference: diff },
    }, raw, EXPORT_CLAIMS);
  });

  show();
}
