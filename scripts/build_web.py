"""Write everything the web page loads: settings, facts, and twelve cases from the test half.

    python scripts/build_web.py cells_adel.npz FOLDER_WITH_FIELDS
"""

import argparse
import base64
import json
from pathlib import Path

import numpy as np
from _common import ROOT, SCORES, SEED, load, split_half
from PIL import Image

from her2score.pipeline import read_cells, read_image
from her2score.rules import Thresholds, score_cells

# Nine cases where the program and the laboratory agree, then three where they do not.
CASES = [("HER2_066", "typical"), ("HER2_040", "typical"), ("HER2_031", "typical"),
         ("HER2_220", "typical"), ("HER2_136", "typical"), ("HER2_010", "typical"),
         ("HER2_082", "typical"), ("HER2_050", "typical"), ("HER2_364", "typical"),
         ("HER2_259", "most stained"), ("HER2_336", "HER2_336_r0_y03x06.jpg"),
         ("HER2_282", "most stained")]
FIRST = "HER2_136"
SAMPLE = 2000
WEB = ROOT / "web"


def pack(sectors: np.ndarray) -> str:
    """Whole hundredths of OD in one byte each. 2.55 OD is the ceiling, far above every cut-off."""
    return base64.b64encode(np.clip(np.floor(sectors * 100 + 1e-6), 0, 255)
                            .astype(np.uint8).tobytes()).decode()


def pick_field(sectors, field, files, how: str, t: Thresholds) -> int:
    """A named file, the most stained field, or the field most like the whole case."""
    if how.endswith(".jpg"):
        return int(np.flatnonzero(files == how)[0])
    case, best = score_cells(sectors, t), []
    for u in np.unique(field):
        part = sectors[field == u]
        if len(part) < 200:
            continue
        s = score_cells(part, t)
        far = abs(s["h_score"] - case["h_score"]) / (5 + case["h_score"])
        far += s["category"] != case["category"]
        best.append((-part.mean() if how == "most stained" else far, int(u)))
    return min(best)[1]


def pct(x: float) -> str:
    return f"{100 * x:.0f}%"


def trust(m: dict) -> list[str]:
    r, lab = m["adel_test"]["membrane_rule"], m["ihc40_test_images"]["rule_tuned_there"]
    s, floor = m["stability_adel_test"], m["null_and_ultralow_by_noise_floor"]
    ten = s["rates"]["stain_10pct"]
    return [
        f"On {r['n']} test slides from Kazakhstan the program gave the laboratory's category "
        f"{pct(r['accuracy'])} of the time and was within one step {pct(r['within_one'])} of the "
        f"time. Weighted kappa {r['kappa']:.2f} (95% interval {r['kappa_ci'][0]:.2f} to "
        f"{r['kappa_ci'][1]:.2f}).",
        "The faint end moves most. With stain 10% lighter or darker, "
        f"{ten[0] + ten[1]:.1f} of 100 cases cross one of the two lines around ultralow, against "
        f"{ten[2] + ten[3]:.1f} for the two lines around 2+.",
        "The line between 0 (null) and 0+ (ultralow) also depends on what counts as noise. If "
        f"stain in up to 0.5% of cells is ignored, {floor['0.5'][0]} of {sum(floor['0.5'])} such "
        f"cases are null. If up to 5% is ignored, {floor['5.0'][0]} of {sum(floor['5.0'])} are.",
        "No public label separates 0 from 0+, so nobody can say from these data which of those "
        "answers is right.",
        "The program does not know which cells are tumor. Cases 10 to 12 show what goes wrong: "
        "small tumor islands in a lot of normal tissue, stain inside the cell instead of on its "
        "edge, and torn or folded tissue.",
        f"A second collection, from Malaysia, gave a higher kappa of {lab['kappa']:.2f} on "
        f"{lab['n']} image patches. Its makers had removed patches whose color did not match "
        "their class, so that number flatters the program.",
    ]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cells", type=Path)
    ap.add_argument("fields", type=Path)
    a = ap.parse_args()
    t, everything = Thresholds.load(), load(a.cells)
    test = set(everything.names[~split_half(everything.labels)])
    files = np.load(a.cells)["files"]
    where = {n: i for i, n in enumerate(everything.names)}
    (WEB / "data").mkdir(exist_ok=True)
    (WEB / "samples").mkdir(exist_ok=True)
    listing = []
    for k, (name, how) in enumerate(CASES, 1):
        assert name in test, name
        i = where[name]
        sectors, field = everything.sectors[i], everything.field[i]
        shown = pick_field(sectors, field, files, how, t)
        image = (a.fields / str(files[shown])).read_bytes()
        (WEB / "samples" / f"{name}.jpg").write_bytes(image)
        rgb = read_image(WEB / "samples" / f"{name}.jpg")
        Image.fromarray(rgb).resize((184, 184), Image.LANCZOS).save(
            WEB / "samples" / f"{name}_small.jpg", quality=80)
        rng = np.random.default_rng(SEED + k)
        some = sectors[rng.choice(len(sectors), min(SAMPLE, len(sectors)), replace=False)]
        cells = pack(some)
        small = np.frombuffer(base64.b64decode(cells), np.uint8).reshape(-1, 24) / 100
        full = score_cells(sectors, t)["category"]
        assert score_cells(small, t)["category"] == full, (name, full)
        r = read_cells(rgb)
        (WEB / "data" / f"{name}.json").write_text(json.dumps(
            {"total": len(sectors), "fields": len(np.unique(field)), "cells": cells,
             "shown": pack(r.sectors), "centres": r.centres.tolist()}, separators=(",", ":")))
        listing.append({"id": name, "name": k, "label": SCORES[everything.labels[i]],
                        "call": full, "first": name == FIRST})
        print(k, name, "lab", listing[-1]["label"], "call", full, files[shown], len(image) // 1024)
    metrics = json.loads((ROOT / "results" / "metrics.json").read_text())
    (WEB / "data" / "cases.json").write_text(json.dumps(listing, indent=1) + "\n")
    (WEB / "data" / "params.json").write_text(json.dumps(
        {"thresholds": t.to_dict(), "trust": trust(metrics)}, indent=1) + "\n")


if __name__ == "__main__":
    main()
