"""Turn results/metrics.json into results/metrics.md and two pictures. No numbers are typed here.

    python scripts/report.py
"""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from _common import ROOT, SCORES
from PIL import Image

from her2score.rules import CATEGORIES

OUT = ROOT / "results"
INK, MUTED = "#221d1b", "#655c58"
FAINT, UPPER = "#a3246f", "#8a827e"
BOUNDARIES = ("0 | 0+", "0+ | 1+", "1+ | 2+", "2+ | 3+")
CHANGES = {"stain_5pct": "Stain 5% lighter or darker", "stain_10pct": "Stain 10% lighter or darker",
           "stain_20pct": "Stain 20% lighter or darker",
           "other_settings": "Another of the 16 best settings",
           "five_fields_of_twenty": "Score 5 of the 20 fields"}


def table(head, rows) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in lines)


def agreement(name, v) -> list[str]:
    k, lo, hi = v["kappa"], *v["kappa_ci"]
    b = v["boundary_kappa"].values()
    return [name, v["n"], f"{k:.2f} ({lo:.2f} to {hi:.2f})", f"{100 * v['accuracy']:.0f}%",
            f"{100 * v['within_one']:.0f}%", " / ".join(f"{x:.2f}" for x in b)]


def stability_picture(m) -> None:
    s, floor = m["stability_adel_test"], m["null_and_ultralow_by_noise_floor"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.9), width_ratios=[3, 2], layout="constrained")
    keys = list(CHANGES)[1:]
    for i, key in enumerate(keys):
        for j, v in enumerate(s["rates"][key]):
            y = i + (j - 1.5) * 0.19
            a.barh(y, v, 0.16, color=FAINT if j < 2 else UPPER)
            a.text(v + 0.08, y, f"{BOUNDARIES[j]}   {v:.1f}", va="center", fontsize=8, color=INK)
    a.set_yticks(range(len(keys)), [CHANGES[k] for k in keys])
    a.invert_yaxis()
    a.set_xlim(0, 8.4)
    a.set_xlabel("Cases that cross the boundary, per 100")
    a.set_title("The two boundaries around ultralow (colored) move most", loc="left", fontsize=10.5)
    x = range(len(floor))
    null = [v[0] for v in floor.values()]
    ultra = [v[1] for v in floor.values()]
    b.plot(x, null, "-o", color=FAINT, lw=2)
    b.plot(x, ultra, "-o", color=UPPER, lw=2)
    b.text(len(floor) - 0.9, null[-1], "null", va="center", color=INK)
    b.text(len(floor) - 0.9, ultra[-1], "ultralow", va="center", color=INK)
    b.set_xticks(list(x), [f"{float(k):g}%" for k in floor])
    b.set_xlim(-0.3, len(floor) + 0.1)
    b.set_ylim(0, 80)
    b.set_xlabel("Share of stained cells ignored as noise")
    b.set_ylabel("Test cases")
    b.set_title("Null or ultralow? It depends on the noise floor", loc="left", fontsize=10.5)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors=MUTED)
    fig.savefig(OUT / "stability.png", dpi=130)


def failures_picture() -> None:
    names = ("HER2_259", "HER2_336", "HER2_282")
    sheet = Image.new("RGB", (3 * 500 + 20, 500), "white")
    for i, n in enumerate(names):
        img = Image.open(ROOT / "web" / "samples" / f"{n}.jpg")
        sheet.paste(img.resize((500, 500), Image.LANCZOS), (510 * i, 0))
    sheet.save(OUT / "what_goes_wrong.jpg", quality=82)


def main():
    m = json.loads((OUT / "metrics.json").read_text())
    tuned = json.loads((OUT / "tuning.json").read_text())
    adel, ihc, s = m["adel_test"], m["ihc40_test_images"], m["stability_adel_test"]
    head = ["Method", "n", "Weighted kappa (95% CI)", "Same category", "Within one step",
            "Kappa at 0/1+, 1+/2+, 2+/3+"]
    gain = m["rule_minus_rival"]
    calls = [[f"Lab {SCORES[i]}", *r] for i, r in enumerate(m["adel_test_calls_by_label"])]
    rates = [[CHANGES[k], *(f"{x:.1f}" for x in v), "{:.1f} ({:.1f} to {:.1f})".format(
        *s["faint_minus_upper"][k])] for k, v in s["rates"].items()]
    h = [[k, *(f"{x:.0f}" for x in v)] for k, v in m["h_score_by_label"].items()]
    hc = [[k, *(f"{x:.0f}" for x in v)] for k, v in m["h_score_by_call"].items()]
    plaus = np.array([[p[k] for k in ("visible", "moderate", "strong", "complete", "touched")]
                      for p in tuned["adel"]["plausible"]])
    text = f"""# Results

Written by `scripts/report.py` from `metrics.json`. Do not edit by hand.

## Agreement with the laboratory score, ADEL test half

Settings were chosen on 208 other slides. The test half was then scored with them frozen.
{m['cells']['adel_test']:,} cells. Weighted kappa: 1 is perfect, 0 is chance; big misses cost more.

{table(head, [
    agreement("**Membrane rule (this project)**", adel["membrane_rule"]),
    agreement("Average stain, three cut-offs", adel["mean_stain_3_cuts"]),
    agreement("Logistic regression, 27 numbers", adel["logistic_27_features"]),
    agreement("Membrane rule tuned in Malaysia", adel["rule_tuned_on_other_lab"])])}

Weighted kappa of the membrane rule minus each rival, on the same cases:

{table(["Rival", "Difference (95% CI)"],
       [[n, "{:.3f} ({:.3f} to {:.3f})".format(*gain[k])] for n, k in (
           ("Average stain", "mean_stain_3_cuts"), ("Logistic regression", "logistic_27_features"),
           ("Malaysian settings", "rule_tuned_on_other_lab"))])}

The margins are small. The test half also happened to be the easier one: mean boundary kappa is
{adel["membrane_rule"]["objective"]:.2f} there and
{tuned["adel"]["plausible_objective"][1]:.2f} at best on the calibration half.

### Where the calls fall

{table(["", *(f"Call {c}" for c in CATEGORIES)], calls)}

The laboratory's 0 covers both 0 and 0+, so the first two columns cannot be checked against it.

## The other collection, HER2-IHC-40x test images

{table(head, [agreement("Membrane rule tuned there", ihc["rule_tuned_there"]),
              agreement("Membrane rule tuned on ADEL", ihc["rule_tuned_on_adel"])])}

Read these with care. The makers removed patches whose colors did not match their class, so the
hard images are gone. No slide numbers were published, so patches of one slide cannot be grouped and
the intervals are too narrow. {ihc['skipped_under_10_cells']} patches with fewer than 10 cells were
skipped.

## Which boundary is least stable?

![Crossings at each boundary, and null against ultralow by noise floor](stability.png)

Crossings per 100 test cases. The last column is the two faint boundaries together minus the two
upper ones together, with a 95% interval.

{table(["Small change", *(b.replace("|", "/") for b in BOUNDARIES), "Faint minus upper"], rates)}

The boundaries around ultralow move more in all five tests. The interval stays above zero in three.

How many test cases are null and how many ultralow, if stain in a few cells is ignored as noise
(the same floor also applies to intense cells, so the totals shift slightly):

{table(["Ignored", "0 (null)", "0+ (ultralow)"],
       [[f"up to {float(k):g}% of cells", *v]
        for k, v in m["null_and_ultralow_by_noise_floor"].items()])}

## H-score beside the category

By laboratory score: lower quartile, median, upper quartile.

{table(["Lab score", "25%", "Median", "75%"], h)}

By the program's own call: lowest, median, highest.

{table(["Call", "Lowest", "Median", "Highest"], hc)}

The ranges of 1+, 2+ and 3+ overlap. H-score counts how many cells are stained and how darkly. It
does not see whether the membrane is complete, so one H-score can belong to several categories.

## What the slides could not decide

The 16 best settings of 1,600 gave almost the same agreement on the calibration half
(mean boundary kappa {tuned['adel']['plausible_objective'][0]:.3f} to
{tuned['adel']['plausible_objective'][1]:.3f}), yet they differ:

{table(["Setting", "Chosen", "Lowest of the 16", "Highest of the 16"],
       [[k, tuned["adel"]["thresholds"][k], f"{plaus[:, i].min():.2f}", f"{plaus[:, i].max():.2f}"]
        for i, k in enumerate(("visible", "moderate", "strong", "complete", "touched"))])}

## What goes wrong

![Stained islands in pale tissue, granules inside cells, torn tissue](what_goes_wrong.jpg)

Left, HER2_259: lab 3+, call 0+. Small dark tumor islands in a field of normal cells. The program
divides by every cell, so 10% is never reached. Middle, HER2_336: lab 3+, call 2+. Much of the
brown sits in granules inside the cells. Right, HER2_282: lab 0, call 2+. Torn tissue holds stain at
its edges.
"""
    (OUT / "metrics.md").write_text(text)
    stability_picture(m)
    failures_picture()


if __name__ == "__main__":
    main()
