import type { BenchData, Case, Setting } from "./bench";

// Float noise below the shown precision (about 1e-16) prints as 0.000, never -0.000.
export const fmt = (v: number | null, digits = 3): string => {
  if (v === null) return "none";
  const s = v.toFixed(digits);
  return /^-0(\.0+)?$/.test(s) ? s.slice(1) : s;
};
const dec = (v: number): string => v.toPrecision(4);

export function settingText(s: Setting): string {
  const adders = s.dropped_bits === 0 ? "exact adders" : `adders drop ${s.dropped_bits}`;
  return `${s.x}-bit inputs, ${s.c}-bit coefficients, ${adders}`;
}

// Bit cells: one square per bit for inputs, coefficients, products and adder outputs; dropped bits hatched.
export function bitCells(s: Setting): string {
  const cell = 8, gap = 2, rowH = 12;
  const rows: [string, number, number][] = [["in", s.x, 0], ["coef", s.c, 0], ["prod", s.prod, 0], ["add", s.prod, s.dropped_bits]];
  const width = 10 * (cell + gap);
  let out = `<svg class="bits" viewBox="0 0 ${width} ${rows.length * rowH}" width="${width}" height="${rows.length * rowH}" aria-hidden="true" focusable="false">`;
  rows.forEach(([, n, dropped], r) => {
    for (let i = 0; i < n; i++) {
      const isDropped = i >= n - dropped;
      const x0 = i * (cell + gap) + 0.5, y0 = r * rowH + 0.5;
      out += `<rect x="${x0}" y="${y0}" width="${cell - 1}" height="${cell - 1}" class="${isDropped ? "bit-drop" : "bit"}"/>`;
      if (isDropped) out += `<line x1="${x0}" y1="${y0 + cell - 1}" x2="${x0 + cell - 1}" y2="${y0}" class="bit-drop"/>`;
    }
  });
  return out + "</svg>";
}

// Gap ruler: E at the left end, then B_T, B_L and B_P, drawn to scale for one configuration.
export function gapRuler(c: Case): string {
  const W = 600, H = 40;
  const e = c.e_max_float, bt = c.b_tap_float, bl = c.b_lattice, bp = c.b_pacti;
  const gap = bp - e;
  if (!(gap > 0)) return `<p class="muted">No gap: B_P equals E for this configuration.</p>`;
  const x = (v: number) => ((v - e) / gap) * W;
  const seg = (from: number, to: number, cls: string) => `<rect class="${cls}" x="${x(from).toFixed(2)}" y="8" width="${Math.max(0, x(to) - x(from)).toFixed(2)}" height="24"/>`;
  return `<svg class="ruler" viewBox="-4 0 ${W + 8} ${H}" role="img" aria-label="Gap ruler: cross-operation share ${fmt(c.cross_op_share)}, within-operation share ${fmt(c.within_op_share)}, lattice share ${fmt(c.lattice_share)}">
    <defs><pattern id="hatch-${c.setting}-${c.triple.join("-")}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" class="hatch-bg"/><line x1="0" y1="0" x2="0" y2="6" class="hatch-line"/></pattern></defs>
    ${seg(bl, bp, "seg-lattice").replace("class=\"seg-lattice\"", `class="seg-lattice" fill="url(#hatch-${c.setting}-${c.triple.join("-")})"`)}
    ${seg(bt, bl, "seg-within")}
    ${seg(e, bt, "seg-cross")}
    <line x1="0" y1="2" x2="0" y2="38" class="ruler-end"/><line x1="${W}" y1="2" x2="${W}" y2="38" class="ruler-end"/>
  </svg>`;
}

export function legend(c: Case): string {
  return `<ul class="legend">
    <li><span class="key key-cross" aria-hidden="true"></span>Cross-operation, B_T minus E: share ${fmt(c.cross_op_share)}</li>
    <li><span class="key key-within" aria-hidden="true"></span>Within-operation, B_L minus B_T: share ${fmt(c.within_op_share)}</li>
    <li><span class="key key-lattice" aria-hidden="true"></span>Lattice, B_P minus B_L: share ${fmt(c.lattice_share)}</li>
  </ul>`;
}

export function boundsList(c: Case): string {
  return `<dl class="pair-list">
    <dt>B_P, Pacti</dt><dd class="num">${dec(c.b_pacti)} <span class="muted">(closed form ${c.b_pacti_closed})</span></dd>
    <dt>B_L, lattice-tightened</dt><dd class="num">${dec(c.b_lattice)} <span class="muted">(closed form ${c.b_lattice_closed})</span></dd>
    <dt>B_T, per-operation exact</dt><dd class="num">${c.b_tap} <span class="muted">(${dec(c.b_tap_float)})</span></dd>
    <dt>E, exhaustive maximum</dt><dd class="num">${c.e_max} <span class="muted">(${dec(c.e_max_float)}), at inputs ${c.argmax_inputs.join(", ")}</span></dd>
  </dl>`;
}

// The saved case: the triple whose median share is nearest the overall median, at its setting nearest that triple's median.
export function savedCase(d: BenchData): { triple: number; case: Case } {
  const target = d.summary.median;
  const t = d.triples.reduce((a, b) => (Math.abs(b.median_cross_op_share - target) < Math.abs(a.median_cross_op_share - target) ? b : a));
  const rows = d.cases.filter((c) => c.family === "primary" && c.triple.join() === t.triple.join());
  const c = rows.reduce((a, b) => (Math.abs((b.cross_op_share ?? 0) - t.median_cross_op_share) < Math.abs((a.cross_op_share ?? 0) - t.median_cross_op_share) ? b : a));
  return { triple: d.triples.indexOf(t), case: c };
}

export function savedCaseHtml(d: BenchData): string {
  const c = savedCase(d).case;
  const s = d.settings[c.setting];
  return `<figure class="card saved">
    <figcaption><h2 class="card-title">Saved case: triple (${c.triple.join(", ")}), ${settingText(s)}</h2>
    <p class="muted">The triple whose median share is nearest the overall median, at its setting nearest that triple's median.</p></figcaption>
    ${bitCells(s)}
    <p class="muted bits-note">Bit rows: inputs, coefficients, products, adder outputs. Hatched cells are dropped bits.</p>
    ${gapRuler(c)}
    ${legend(c)}
    ${boundsList(c)}
  </figure>`;
}

// One measured chart: each triple's median cross-operation share on a 0 to 1 strip.
export function stripSvg(d: BenchData): string {
  const W = 720, H = 132, left = 24, right = 24, base = 92;
  const x = (v: number) => left + v * (W - left - right);
  const [lo, hi] = d.summary.ci95;
  const placed: { cx: number; cy: number; t: number[] }[] = [];
  [...d.triples].sort((a, b) => a.median_cross_op_share - b.median_cross_op_share).forEach((t) => {
    const cx = x(t.median_cross_op_share);
    let level = 0;
    while (placed.some((p) => Math.abs(p.cx - cx) < 9 && p.cy === base - level * 9)) level++;
    placed.push({ cx, cy: base - level * 9, t: t.triple });
  });
  const dots = placed.map((p) => `<circle cx="${p.cx.toFixed(1)}" cy="${p.cy}" r="4" class="dot" data-triple="${p.t.join("-")}"/>`).join("");
  return `<svg class="strip" viewBox="0 0 ${W} ${H}" role="img" aria-label="40 triple medians on a 0 to 1 axis: 38 below the 0.5 target and 2 above; overall median 0.229, interval 0.169 to 0.287">
    <rect x="${x(lo).toFixed(1)}" y="8" width="${(x(hi) - x(lo)).toFixed(1)}" height="${base - 2}" class="band"/>
    <line x1="${x(0.5)}" y1="4" x2="${x(0.5)}" y2="${base + 8}" class="target"/>
    <line x1="${x(d.summary.median).toFixed(1)}" y1="8" x2="${x(d.summary.median).toFixed(1)}" y2="${base + 6}" class="median"/>
    <line x1="${left}" y1="${base + 8}" x2="${W - right}" y2="${base + 8}" class="axis"/>
    ${dots}
    <text x="${left}" y="${base + 28}" class="tick">0</text>
    <text x="${x(0.5)}" y="${base + 28}" class="tick" text-anchor="middle">0.5 target</text>
    <text x="${W - right}" y="${base + 28}" class="tick" text-anchor="end">1</text>
  </svg>`;
}
