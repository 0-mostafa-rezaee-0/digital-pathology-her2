import { CATEGORIES, GEOMETRY, SECTORS, readCells, scoreCells } from "./her2.mjs";

const $ = (id) => document.getElementById(id);
const MAX_SIDE = 2048;
const NAMES = ["No stain", "Weak, incomplete", "Weak to moderate and complete, or stronger but incomplete", "Intense and complete"];
const SHORT = ["No stain", "Weak, incomplete", "In between (2+ type)", "Intense, complete"];
const LADDER = { "0": "null", "0+": "ultralow", "1+": "low", "2+": "gene test next", "3+": "positive" };
const MEANING = {
  "0": "No membrane stain above the noise level. This is called HER2-null.",
  "0+": "Faint, incomplete stain in 10% of cells or fewer. This is called HER2-ultralow.",
  "1+": "Faint, incomplete stain in more than 10% of cells. This belongs to HER2-low.",
  "2+": "Equivocal. A gene test (ISH) decides: amplified means HER2-positive, not amplified means HER2-low.",
  "3+": "Intense, complete stain in more than 10% of cells. This is HER2-positive.",
};
const SLIDERS = [
  ["visible", "Stain counts as visible from", 0.02, 0.4, 0.005, "OD", "Lower it and faint background starts to count."],
  ["moderate", "Weak becomes moderate at", 0.05, 1, 0.01, "OD", "Moderate but incomplete cells count towards 2+."],
  ["strong", "Moderate becomes intense at", 0.2, 2, 0.01, "OD", "Separates 2+ from 3+."],
  ["complete", "A membrane is complete when this much is stained", 0.3, 1, 0.01, "share", "Pathologists judge this by eye."],
  ["touched", "A cell counts as stained when this much is stained", 0.04, 0.9, 0.01, "share", "Keeps single specks from counting."],
  ["percent", "Share of cells needed", 1, 50, 1, "%", "The guideline fixes this at 10%. Move it to see why it matters."],
];

let study, thresholds, current, chosen = -1, result, marks, ticket = 0;

const el = (tag, props = {}, ...kids) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids);
  return node;
};
const svg = (tag, attrs, text) => {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
};
const show = (v, unit) => (unit === "%" ? `${v}%` : unit === "share" ? `${Math.round(v * 100)}%` : `${v.toFixed(unit === "OD" ? 3 : 2)} OD`);
const colour = (i) => getComputedStyle(document.documentElement).getPropertyValue(`--p${i}`).trim();

function unpack(text) {
  const bytes = Uint8Array.from(atob(text), (c) => c.charCodeAt(0)), out = [];
  for (let i = 0; i < bytes.length; i += SECTORS) out.push(Array.from(bytes.subarray(i, i + SECTORS), (v) => v / 100));
  return out;
}

async function loadImage(source) {
  const img = new Image();
  img.src = source;
  await img.decode();
  return img;
}

async function openCase(info) {
  const mine = ++ticket;
  $("status").textContent = "Loading…";
  try {
    const [data, img] = await Promise.all([
      fetch(`data/${info.id}.json`).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }),
      loadImage(`samples/${info.id}.jpg`),
    ]);
    if (mine !== ticket) return;
    const shown = unpack(data.shown), cells = unpack(data.cells);
    use({ ...info, img, cells, shown: data.centres.map(([row, col], i) => ({ row, col, sectors: shown[i] })),
      basis: `${cells.length} cells drawn at random from the ${data.total} found in ${data.fields} fields of this slide. The image is one of those fields.` });
    $("file").value = "";
    for (const b of $("cases").children) b.setAttribute("aria-pressed", String(b.dataset.id === info.id));
  } catch {
    if (mine === ticket) $("status").textContent = "This case could not be loaded. Reload the page to try again.";
  }
}

async function openFile(file) {
  const mine = ++ticket, url = URL.createObjectURL(file);
  $("status").textContent = "Finding cells…";
  try {
    const img = await loadImage(url);
    if (img.width > MAX_SIDE || img.height > MAX_SIDE) {
      $("status").textContent = `That image is ${img.width} x ${img.height}. Crop it to ${MAX_SIDE} x ${MAX_SIDE} or smaller: shrinking it would change the cell size the program expects.`;
      return;
    }
    await new Promise((r) => setTimeout(r, 30)); // let the message appear first
    const c = el("canvas", { width: img.width, height: img.height }), x = c.getContext("2d");
    x.drawImage(img, 0, 0);
    const cells = readCells(x.getImageData(0, 0, c.width, c.height).data, c.width, c.height, 2, GEOMETRY);
    if (mine !== ticket) return;
    if (!cells.length) { $("status").textContent = "No nuclei were found in that image."; return; }
    for (const b of $("cases").children) b.setAttribute("aria-pressed", "false");
    use({ id: "own", img, cells: cells.map((v) => v.sectors), shown: cells, basis: `${cells.length} cells found in your image. A real score needs the whole tumor on the slide.` });
  } catch {
    if (mine === ticket) $("status").textContent = "That file could not be read as an image.";
  } finally {
    URL.revokeObjectURL(url);
  }
}

function use(next) {
  current = next;
  chosen = -1;
  $("view").width = next.img.width;
  $("view").height = next.img.height;
  $("status").textContent = "";
  update();
  const best = current.shown.length ? mostTypical() : -1;
  choose(best);
}

/** Start on a cell of the pattern that decided the call, so the chart is never empty. */
function mostTypical() {
  const want = { "0": 0, "0+": 1, "1+": 1, "2+": 2, "3+": 3 }[result.category];
  const i = current.shown.findIndex((c, k) => marks[k].pattern === want);
  return i < 0 ? 0 : i;
}

function update() {
  if (!current) return;
  result = scoreCells(current.cells, thresholds);
  marks = scoreCells(current.shown.map((c) => c.sectors), thresholds).each;
  const cat = result.category;
  const usual = scoreCells(current.cells, study.thresholds).category;
  $("now").hidden = false;
  $("now").replaceChildren(`${current.name ? `Case ${current.name}` : "Your image"}: `, el("strong", { textContent: cat }),
    `, H-score ${Math.round(result.hScore)}.`, cat === usual ? "" : ` With the study settings it is ${usual}.`);
  $("category").textContent = cat;
  $("meaning").textContent = MEANING[cat];
  $("lab").textContent = current.label === undefined ? `H-score ${Math.round(result.hScore)} of 300. No laboratory score is known for your image.`
    : `H-score ${Math.round(result.hScore)} of 300. The laboratory reported ${current.label}${agree(cat, current.label) ? ", the same." : "."}`;
  $("ladder").replaceChildren(...CATEGORIES.map((c) => {
    const li = el("li", {}, el("div", { textContent: c }), el("div", { textContent: LADDER[c] }));
    if (c === cat) li.setAttribute("aria-current", "true");
    return li;
  }));
  const p = Object.values(result.percent);
  $("bars").replaceChildren(...[3, 2, 1, 0].map((i) => {
    const fill = el("div", { className: `fill c${i}` });
    fill.style.width = `${p[i]}%`;
    const track = el("div", { className: "track" }, fill);
    if (i) { const m = el("div", { className: "mark" }); m.style.left = `${thresholds.percent}%`; track.append(m); }
    return el("div", { className: "bar", title: NAMES[i] }, el("span", { className: "name", textContent: SHORT[i] }), track,
      el("span", { className: "value", textContent: `${p[i].toFixed(1)}%` }));
  }));
  $("basis").textContent = `The upright line marks ${thresholds.percent}% of cells. Stronger cells also count towards the lines below them. ${current.basis}`;
  draw();
  polar();
  strip();
}

/** Public labels have no ultralow group: a lab "0" covers both 0 and 0+. */
const agree = (mine, lab) => (mine === "0+" ? "0" : mine) === lab;

function draw() {
  const c = $("view"), x = c.getContext("2d");
  x.drawImage(current.img, 0, 0);
  if ($("rings").checked) {
    const inks = [0, 1, 2, 3].map(colour);
    current.shown.forEach((cell, i) => {
      x.beginPath();
      x.arc(cell.col, cell.row, 17, 0, 2 * Math.PI);
      x.lineWidth = 6; x.strokeStyle = "rgba(255,255,255,.75)"; x.stroke();
      x.lineWidth = 3; x.strokeStyle = inks[marks[i].pattern]; x.stroke();
    });
  }
  if (chosen >= 0) {
    const cell = current.shown[chosen];
    x.beginPath(); x.arc(cell.col, cell.row, 27, 0, 2 * Math.PI);
    x.lineWidth = 9; x.strokeStyle = "#fff"; x.stroke();
    x.lineWidth = 4; x.strokeStyle = "#111"; x.stroke();
  }
}

function polar() {
  const s = $("polar");
  s.replaceChildren();
  if (chosen < 0) { $("cellText").textContent = "No cell chosen."; return; }
  const { sectors } = current.shown[chosen], d = marks[chosen];
  const peak = Math.max(...sectors, 2 * thresholds.visible);
  const top = [0.25, 0.5, 1, 1.5, 2, 2.5].find((v) => v >= peak) ?? 3, r0 = 22, R = (v) => r0 + (86 - r0) * Math.min(v / top, 1);
  for (const v of [top / 2, top]) {
    s.append(svg("circle", { r: R(v), class: "axis" }), svg("text", { x: 3, y: -R(v) - 2 }, `${v} OD`));
  }
  sectors.forEach((v, i) => {
    const a = (2 * Math.PI * (i - 0.42)) / SECTORS, b = (2 * Math.PI * (i + 0.42)) / SECTORS, r = Math.max(R(v), r0 + 1);
    const P = (q, t) => `${(q * Math.cos(t)).toFixed(1)} ${(q * Math.sin(t)).toFixed(1)}`;
    s.append(svg("path", { class: v >= thresholds.visible ? `s${Math.max(d.pattern, 1)}` : "s0",
      d: `M${P(r0, a)} L${P(r, a)} A${r} ${r} 0 0 1 ${P(r, b)} L${P(r0, b)} A${r0} ${r0} 0 0 0 ${P(r0, a)}Z` }));
  });
  s.append(svg("circle", { r: R(thresholds.visible), class: "cut" }));
  const n = Math.round(d.completeness * SECTORS);
  $("cellText").textContent = `Stained in ${n} of ${SECTORS} directions, ${Math.round(100 * d.completeness)}% of the outline. `
    + (n ? `Average there: ${d.intensity.toFixed(2)} OD. ` : "") + `Call: ${NAMES[d.pattern].toLowerCase()}. The dashed ring is the visible limit.`;
}

function choose(i) { chosen = i; if (current) { draw(); polar(); } }

function strip() {
  const gains = Array.from({ length: 21 }, (_, i) => 0.5 + i * 0.05);
  const calls = gains.map((g) => scoreCells(current.cells.map((c) => c.map((v) => v * g)), thresholds).category);
  $("strip").replaceChildren(...gains.map((g, i) => el("div", {
    className: `${calls[i] === result.category ? "same" : ""}${i === 10 ? " here" : ""}`,
    title: `Stain at ${Math.round(g * 100)}%: ${calls[i]}`, textContent: calls[i],
  })), ...["half as dark", "as stained", "half as dark again"].map((t) => el("div", { className: "g", textContent: t })));
  let down = 10, up = 10;
  while (down > 0 && calls[down - 1] === calls[10]) down--;
  while (up < 20 && calls[up + 1] === calls[10]) up++;
  const lo = down > 0 ? `at ${Math.round(100 * (1 - gains[down - 1]))}% lighter it becomes ${calls[down - 1]}` : "";
  const hi = up < 20 ? `at ${Math.round(100 * (gains[up + 1] - 1))}% darker it becomes ${calls[up + 1]}` : "";
  $("firm").textContent = lo || hi ? `The call is ${calls[10]} now. ${[lo, hi].filter(Boolean).join(", and ").replace(/^a/, "A")}.`
    : `The call stays ${calls[10]} over the whole range.`;
}

function buildSliders() {
  $("sliders").replaceChildren(...SLIDERS.map(([key, label, min, max, step, unit, help]) => {
    const out = el("output", { id: `o-${key}`, textContent: show(thresholds[key], unit) });
    const input = el("input", { type: "range", id: `s-${key}`, min, max, step });
    input.value = thresholds[key];
    input.setAttribute("aria-describedby", `h-${key}`);
    input.addEventListener("input", () => {
      thresholds = { ...thresholds, [key]: Number(input.value) };
      out.textContent = show(thresholds[key], unit);
      update();
    });
    return el("div", {}, el("label", { htmlFor: input.id }, el("span", { textContent: label }), out), input,
      el("small", { id: `h-${key}`, textContent: help }));
  }));
}

function nearest(event) {
  const c = $("view"), box = c.getBoundingClientRect(), k = c.width / box.width;
  const x = (event.clientX - box.left) * k, y = (event.clientY - box.top) * k;
  let best = -1, d = 45 ** 2;
  current?.shown.forEach((cell, i) => {
    const e = (cell.col - x) ** 2 + (cell.row - y) ** 2;
    if (e < d) { d = e; best = i; }
  });
  return best;
}

$("view").addEventListener("pointermove", (e) => { const i = nearest(e); if (i >= 0 && i !== chosen) choose(i); });
$("view").addEventListener("pointerdown", (e) => { const i = nearest(e); if (i >= 0) choose(i); });
$("view").addEventListener("keydown", (e) => {
  const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key], n = current?.shown.length;
  if (!step || !n) return;
  e.preventDefault();
  choose((chosen + step + n) % n);
});
$("rings").addEventListener("change", () => current && draw());
$("file").addEventListener("change", (e) => e.target.files[0] && openFile(e.target.files[0]));
$("reset").addEventListener("click", () => { thresholds = { ...study.thresholds }; buildSliders(); update(); });
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", update);

$("legend").replaceChildren(...SHORT.map((t, i) => el("li", {}, el("span", { className: `swatch c${i}` }), t)));
try {
  const [params, cases] = await Promise.all(["params", "cases"].map((f) => fetch(`data/${f}.json`).then((r) => r.json())));
  study = params;
  thresholds = { ...study.thresholds };
  buildSliders();
  $("trust").replaceChildren(...study.trust.map((t) => el("li", { textContent: t })));
  $("cases").replaceChildren(...cases.map((c) => {
    const b = el("button", { type: "button" }, el("img", { src: `samples/${c.id}_small.jpg`, alt: "" }), `Case ${c.name}, lab ${c.label}`);
    b.dataset.id = c.id;
    b.addEventListener("click", () => openCase(c));
    return b;
  }));
  await openCase(cases.find((c) => c.first) ?? cases[0]);
} catch {
  $("status").textContent = "The page could not load its data. If you opened the file directly, run a small web server instead: see web/README.md.";
}
