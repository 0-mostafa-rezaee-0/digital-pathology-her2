// Browser twin of src/her2score (Python). Same steps, same numbers.
// tests/test_web_parity.py runs both on the same images and compares them.

export const SECTORS = 24;
export const CATEGORIES = ["0", "0+", "1+", "2+", "3+"];
export const PATTERNS = ["none", "partial_weak", "equivocal", "complete_strong"];
export const GEOMETRY = {
  nucleusSigma: 5, nucleusMin: 0.035, spacing: 6, inner: 4, outer: 18, overlap: 2, smooth: 0.7,
};

const HEMATOXYLIN = [0.65, 0.70, 0.29], DAB = [0.27, 0.57, 0.78], WHITE = 245;
const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const unit = (v) => { const n = Math.hypot(...v); return v.map((x) => x / n); };
const cross = (a, b) => [
  a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0],
];

function invert3([[a, b, c], [d, e, f], [g, h, i]]) {
  const A = e * i - f * h, B = f * g - d * i, C = d * h - e * g, det = a * A + b * B + c * C;
  return [
    [A / det, (c * h - b * i) / det, (b * f - c * e) / det],
    [B / det, (a * i - c * g) / det, (c * d - a * f) / det],
    [C / det, (b * g - a * h) / det, (a * e - b * d) / det],
  ];
}

/** Average factor x factor pixels, then split the colour into two stain maps (optical density). */
export function separate(rgba, width, height, factor) {
  const w = Math.floor(width / factor), h = Math.floor(height / factor);
  const hv = unit(HEMATOXYLIN), dv = unit(DAB), inv = invert3([hv, dv, unit(cross(hv, dv))]);
  const hema = new Float64Array(w * h), dab = new Float64Array(w * h), od = [0, 0, 0];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    for (let ch = 0; ch < 3; ch++) {
      let s = 0;
      for (let i = 0; i < factor; i++) for (let j = 0; j < factor; j++) {
        s += rgba[4 * ((y * factor + i) * width + x * factor + j) + ch];
      }
      od[ch] = -Math.log10(clamp(s / (factor * factor), 1, WHITE) / WHITE);
    }
    const p = y * w + x;
    hema[p] = Math.max(od[0] * inv[0][0] + od[1] * inv[1][0] + od[2] * inv[2][0], 0);
    dab[p] = Math.max(od[0] * inv[0][1] + od[1] * inv[1][1] + od[2] * inv[2][1], 0);
  }
  return { hema, dab, w, h };
}

function kernel(sigma, second) {
  const r = Math.floor(4 * sigma + 0.5), s2 = sigma * sigma;
  const k = Float64Array.from({ length: 2 * r + 1 }, (_, i) => Math.exp(-((i - r) ** 2) / (2 * s2)));
  const sum = k.reduce((a, b) => a + b, 0);
  return k.map((v, i) => (v / sum) * (second ? (i - r) ** 2 / (s2 * s2) - 1 / s2 : 1));
}

function convolve(img, w, h, kx, ky) {
  const r = (kx.length - 1) / 2, tmp = new Float64Array(w * h), out = new Float64Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let s = 0;
    for (let i = -r; i <= r; i++) s += kx[i + r] * img[y * w + clamp(x + i, 0, w - 1)];
    tmp[y * w + x] = s;
  }
  for (let y = 0; y < h; y++) for (let i = -r; i <= r; i++) {
    const row = clamp(y + i, 0, h - 1) * w, k = ky[i + r];
    for (let x = 0; x < w; x++) out[y * w + x] += k * tmp[row + x];
  }
  return out;
}

const blur = (img, w, h, sigma) => convolve(img, w, h, kernel(sigma), kernel(sigma));

/** Peaks of a blob filter on the blue map, leaving out cells cut by the edge. */
function findNuclei({ hema, dab, w, h }, g) {
  const blue = hema.map((v, i) => Math.min(Math.max(v - 0.5 * dab[i], 0), 0.6));
  const g0 = kernel(g.nucleusSigma), g2 = kernel(g.nucleusSigma, true);
  const a = convolve(blue, w, h, g2, g0), b = convolve(blue, w, h, g0, g2);
  const blob = a.map((v, i) => -(g.nucleusSigma ** 2) * (v + b[i]));
  const out = [], m = g.outer, r = g.spacing;
  for (let y = m; y < h - m; y++) for (let x = m; x < w - m; x++) {
    const v = blob[y * w + x];
    if (!(v > g.nucleusMin)) continue;
    let top = true;
    for (let i = -r; top && i <= r; i++) for (let j = -r; j <= r; j++) {
      if (blob[(y + i) * w + x + j] > v) { top = false; break; }
    }
    if (top) out.push([y, x]);
  }
  return out;
}

const RAYS = Array.from({ length: SECTORS }, (_, i) =>
  [Math.sin((2 * Math.PI * i) / SECTORS), Math.cos((2 * Math.PI * i) / SECTORS)]);

function bilinear(img, w, h, y, x) {
  y = clamp(y, 0, h - 1); x = clamp(x, 0, w - 1);
  const y0 = Math.floor(y), x0 = Math.floor(x), fy = y - y0, fx = x - x0;
  const y1 = Math.min(y0 + 1, h - 1), x1 = Math.min(x0 + 1, w - 1);
  return (img[y0 * w + x0] * (1 - fx) + img[y0 * w + x1] * fx) * (1 - fy)
    + (img[y1 * w + x0] * (1 - fx) + img[y1 * w + x1] * fx) * fy;
}

/** Brownest point on each of 24 rays, between the nucleus and the midline to the next cell. */
function measure(map, w, h, centres, g) {
  const img = blur(map, w, h, g.smooth);
  return centres.map(([y, x], i) => {
    const near = centres.filter(([yy, xx], j) => j !== i
      && Math.hypot(yy - y, xx - x) <= 2 * g.outer).map(([yy, xx]) => [yy - y, xx - x]);
    return RAYS.map(([dy, dx]) => {
      let mid = Infinity;
      for (const [ny, nx] of near) {
        const along = ny * dy + nx * dx;
        if (along > 1e-9) mid = Math.min(mid, (ny * ny + nx * nx) / (2 * along));
      }
      const reach = Math.max(Math.min(g.outer, mid + g.overlap), g.inner + 1);
      let best = 0;
      for (let r = g.inner; r <= g.outer && r <= reach; r++) {
        best = Math.max(best, bilinear(img, w, h, y + dy * r, x + dx * r));
      }
      return best;
    });
  });
}

/** Slow part, once per image. Returns [{row, col, sectors}], in full-size pixels. */
export function readCells(rgba, width, height, factor = 2, g = GEOMETRY) {
  const maps = separate(rgba, width, height, factor);
  const centres = findNuclei(maps, g);
  const sectors = measure(maps.dab, maps.w, maps.h, centres, g);
  return centres.map(([y, x], i) => ({ row: y * factor, col: x * factor, sectors: sectors[i] }));
}

export function describeCell(sectors, t) {
  let n = 0, sum = 0;
  for (const v of sectors) if (v >= t.visible) { n++; sum += v; }
  return { completeness: n / sectors.length, intensity: n ? sum / n : 0 };
}

/** Index into PATTERNS. */
export function cellPattern({ completeness, intensity }, t) {
  if (completeness < t.touched) return 0;
  const complete = completeness >= t.complete;
  if (complete && intensity >= t.strong) return 3;
  return complete || intensity >= t.moderate ? 2 : 1;
}

export function category(percent, t) {
  const strong = percent.complete_strong, equivocal = percent.equivocal + strong;
  const any = percent.partial_weak + equivocal;
  if (strong > t.percent) return "3+";
  if (equivocal > t.percent || strong > t.trace) return "2+";
  if (any > t.percent) return "1+";
  return any > t.trace ? "0+" : "0";
}

/** Fast part: run it on every move of a slider. `cells` is a list of 24-number arrays. */
export function scoreCells(cells, t) {
  const counts = [0, 0, 0, 0];
  let h = 0;
  const each = cells.map((sectors) => {
    const d = describeCell(sectors, t), pattern = cellPattern(d, t);
    counts[pattern]++;
    if (pattern) h += 1 + (d.intensity >= t.moderate) + (d.intensity >= t.strong);
    return { ...d, pattern };
  });
  const n = cells.length;
  const percent = Object.fromEntries(PATTERNS.map((p, i) => [p, n ? (100 * counts[i]) / n : 0]));
  return { category: n ? category(percent, t) : null, cells: n, hScore: n ? (100 * h) / n : null, percent, each };
}
