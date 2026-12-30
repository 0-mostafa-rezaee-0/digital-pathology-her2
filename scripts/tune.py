"""Choose the five numbers that the guideline leaves as words. Uses calibration cases only.

    python scripts/tune.py cells_adel.npz cells_ihc40.npz

Random search. The answer is the median of the best 1% of settings, not the single best one:
the best one is partly luck, and the spread of the top group shows what the data cannot decide.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from _common import ROOT, SEED, Pool, as_label, load, objective, split_half

from her2score.rules import Thresholds

NAMES = ("visible", "moderate", "strong", "complete", "touched")
RANGES = ((0.04, 0.25), (0.12, 0.70), (0.35, 1.40), (0.40, 0.98), (0.10, 0.60))
TRIES, CELLS_PER_CASE = 1600, 1000


def candidates() -> list[Thresholds]:
    rng, out = np.random.default_rng(SEED), []
    while len(out) < TRIES:
        t = Thresholds(*(float(rng.uniform(*r)) for r in RANGES))
        if t.visible < t.moderate < t.strong and t.touched < t.complete:
            out.append(t)
    return out


def _start(sectors, limit, labels):
    global POOL, LABELS
    POOL, LABELS = Pool(sectors, limit), labels


def _try(t):
    return objective(LABELS, as_label(POOL.calls(t)))


def search(sectors, labels, limit=CELLS_PER_CASE) -> dict:
    ts = candidates()
    with ProcessPoolExecutor(initializer=_start, initargs=(sectors, limit, labels)) as ex:
        value = np.array(list(ex.map(_try, ts, chunksize=20)))
    top = np.argsort(value)[::-1][: TRIES // 100]
    table = np.array([[getattr(ts[i], n) for n in NAMES] for i in top])
    chosen = dict(zip(NAMES, np.round(np.median(table, 0), 3).tolist(), strict=True))
    return {"thresholds": Thresholds(**chosen).to_dict(), "best_objective": float(value[top[0]]),
            "plausible": [ts[i].to_dict() for i in top],
            "plausible_objective": [float(value[top[-1]]), float(value[top[0]])]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("adel", type=Path)
    ap.add_argument("ihc40", type=Path)
    a = ap.parse_args()
    adel = load(a.adel)
    d = adel.pick(split_half(adel.labels))
    main_fit = search(d.sectors, d.labels)
    print("ADEL calibration", len(d.labels), main_fit["thresholds"], main_fit["best_objective"])
    other = load(a.ihc40)
    keep = (other.split == "train") & (np.array([len(s) for s in other.sectors]) >= 10)
    # Class 2+ has 523 training images. Take as many of each class, so that none dominates.
    rng = np.random.default_rng(SEED)
    i = np.concatenate([rng.permutation(np.flatnonzero(keep & (other.labels == c)))[:500]
                        for c in range(4)])
    mask = np.zeros(len(keep), bool)
    mask[i] = True
    e = other.pick(mask)
    other_fit = search(e.sectors, e.labels, None)
    print("HER2-IHC-40x train", len(e.labels), other_fit["thresholds"], other_fit["best_objective"])
    (ROOT / "src" / "her2score" / "params.json").write_text(json.dumps(
        {"note": "Chosen by scripts/tune.py on 208 ADEL calibration slides.",
         "thresholds": main_fit["thresholds"]}, indent=2) + "\n")
    (ROOT / "results" / "tuning.json").write_text(json.dumps(
        {"adel": main_fit, "ihc40": other_fit}, indent=1) + "\n")


if __name__ == "__main__":
    main()
