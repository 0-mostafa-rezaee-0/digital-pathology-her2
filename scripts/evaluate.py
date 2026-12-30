"""Test the frozen settings once, compare with two simpler or stronger rivals, and probe stability.

    python scripts/evaluate.py cells_adel.npz cells_ihc40.npz

Writes results/metrics.json and results/cases.csv. scripts/report.py turns them into text.
"""

import argparse
import csv
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
from _common import (
    ROOT,
    SCORES,
    SEED,
    Pool,
    as_label,
    confusion,
    load,
    objective,
    split_half,
    summary,
    weighted_kappa,
)
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from her2score.rules import CATEGORIES, Thresholds, score_cells

REDRAWS = 20
FIELDS_DRAWN = 5


def mean_stain(cases) -> np.ndarray:
    return np.array([s.mean() for s in cases.sectors])


def fit_cuts(x: np.ndarray, y: np.ndarray) -> list[float]:
    """Rival 1: one number per case, the average stain, with three cut-offs."""
    grid = np.quantile(x, np.linspace(0.02, 0.98, 49))
    options = [(a, b, c) for i, a in enumerate(grid) for j, b in enumerate(grid[i + 1:], i + 1)
               for c in grid[j + 1:]]
    x3 = [np.searchsorted(o, x, side="right") for o in options[::7]]
    return list(map(float, options[::7][int(np.argmax([objective(y, p) for p in x3]))]))


def features(cases) -> np.ndarray:
    """Rival 2 sees 27 numbers per case: how cell averages and cell gaps are spread."""
    q = np.linspace(5, 95, 9)
    return np.array([np.concatenate([np.percentile(s.mean(1), q),
                                     np.percentile(np.percentile(s, 20, axis=1), q),
                                     np.percentile(s.max(1), q)]) for s in cases.sectors])


def paired_gain(y, a, b, repeats: int = 2000) -> list[float]:
    """Weighted kappa of `a` minus that of `b` on the same cases: value and 95% interval."""
    rng = np.random.default_rng(SEED)

    def gain(i):
        return weighted_kappa(confusion(y[i], a[i])) - weighted_kappa(confusion(y[i], b[i]))

    boot = [gain(rng.integers(0, len(y), len(y))) for _ in range(repeats)]
    return [gain(np.arange(len(y))), *np.percentile(boot, [2.5, 97.5]).tolist()]


def crossings(before: np.ndarray, after: np.ndarray) -> np.ndarray:
    """(cases, 4 boundaries): did the case move across it? Two steps cross two boundaries."""
    return np.stack([(before >= k) != (after >= k) for k in (1, 2, 3, 4)], 1).astype(float)


def stability(cases, t: Thresholds, plausible: list[dict]) -> dict:
    """Changes that say nothing new about the tumour. How often does the call move?

    Rates are crossings per 100 cases at 0|0+, 0+|1+, 1+|2+ and 2+|3+. `faint_minus_upper` is the
    first two together minus the last two together, with a 95% bootstrap interval over cases.
    """
    pool = Pool(cases.sectors)
    now = pool.calls(t)
    tests = {f"stain_{pct}pct": np.mean([crossings(now, pool.calls(t, 1 + s * pct / 100))
                                         for s in (-1, 1)], 0) for pct in (5, 10, 20)}
    tests["other_settings"] = np.mean([crossings(now, pool.calls(Thresholds(**p)))
                                       for p in plausible], 0)
    rng = np.random.default_rng(SEED)
    redraw = np.zeros((len(now), 4))
    for c, (s, f) in enumerate(zip(cases.sectors, cases.field, strict=True)):
        by_field = [s[f == u] for u in np.unique(f)]
        for _ in range(REDRAWS):
            pick = rng.choice(len(by_field), min(FIELDS_DRAWN, len(by_field)), replace=False)
            after = score_cells(np.concatenate([by_field[p] for p in pick]), t)["category"]
            redraw[c] += crossings(now[c:c + 1], np.array([CATEGORIES.index(after)]))[0] / REDRAWS
    tests["five_fields_of_twenty"] = redraw
    draw = rng.integers(0, len(now), (2000, len(now)))
    out = {"calls": np.bincount(now, minlength=5).tolist(), "rates": {}, "faint_minus_upper": {}}
    for name, x in tests.items():
        gap = 100 * (x[:, :2].sum(1) - x[:, 2:].sum(1))
        out["rates"][name] = (100 * x.mean(0)).tolist()
        out["faint_minus_upper"][name] = [
            gap.mean(), *np.percentile(gap[draw].mean(1), [2.5, 97.5]).tolist()]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("adel", type=Path)
    ap.add_argument("ihc40", type=Path)
    a = ap.parse_args()
    tuned = json.loads((ROOT / "results" / "tuning.json").read_text())
    t = Thresholds.load()
    assert t.to_dict() == tuned["adel"]["thresholds"]
    t40 = Thresholds(**tuned["ihc40"]["thresholds"])

    adel = load(a.adel)
    cal = split_half(adel.labels)
    d, e = adel.pick(cal), adel.pick(~cal)
    pool = Pool(e.sectors)
    calls = pool.calls(t)
    scored = [score_cells(s, t) for s in e.sectors]
    assert [CATEGORIES[i] for i in calls] == [s["category"] for s in scored]
    h = np.array([s["h_score"] for s in scored])

    cuts = fit_cuts(mean_stain(d), d.labels)
    model = make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=5000))
    model.fit(features(d), d.labels)

    other = load(a.ihc40)
    enough = np.array([len(s) for s in other.sectors]) >= 10
    f = other.pick((other.split == "test") & enough)
    pool40 = Pool(f.sectors)

    rule, by_mean = as_label(calls), np.searchsorted(cuts, mean_stain(e), "right")
    by_model, moved = model.predict(features(e)), as_label(pool.calls(t40))
    metrics = {
        "adel_test": {
            "membrane_rule": summary(e.labels, rule),
            "mean_stain_3_cuts": summary(e.labels, by_mean),
            "logistic_27_features": summary(e.labels, by_model),
            "rule_tuned_on_other_lab": summary(e.labels, moved),
        },
        "rule_minus_rival": {"mean_stain_3_cuts": paired_gain(e.labels, rule, by_mean),
                             "logistic_27_features": paired_gain(e.labels, rule, by_model),
                             "rule_tuned_on_other_lab": paired_gain(e.labels, rule, moved)},
        # How many cases are null and how many ultralow, for four ideas of "no stain".
        "null_and_ultralow_by_noise_floor": {
            str(v): np.bincount(pool.calls(replace(t, trace=v)), minlength=5)[:2].tolist()
            for v in (0.0, 0.5, 1.0, 2.0, 5.0)},
        "ihc40_test_images": {
            "skipped_under_10_cells": int(((other.split == "test") & ~enough).sum()),
            "rule_tuned_there": summary(f.labels, as_label(pool40.calls(t40))),
            "rule_tuned_on_adel": summary(f.labels, as_label(pool40.calls(t))),
        },
        "adel_test_calls_by_label": [[int(((e.labels == r) & (calls == c)).sum())
                                      for c in range(5)] for r in range(4)],
        "h_score_by_label": {SCORES[k]: np.percentile(h[e.labels == k], [25, 50, 75]).tolist()
                             for k in range(4)},
        "h_score_by_call": {CATEGORIES[k]: np.percentile(h[calls == k], [0, 50, 100]).tolist()
                            for k in range(5) if (calls == k).any()},
        "stability_adel_test": stability(e, t, tuned["adel"]["plausible"]),
        "mean_stain_cuts": cuts,
        "cells": {"adel_calibration": int(sum(map(len, d.sectors))),
                  "adel_test": int(sum(map(len, e.sectors)))},
    }
    (ROOT / "results" / "metrics.json").write_text(json.dumps(metrics, indent=1) + "\n")
    with open(ROOT / "results" / "cases.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["case", "lab_score", "call", "h_score", "cells", "pct_partial_weak",
                    "pct_equivocal", "pct_complete_strong"])
        for name, lab, s in zip(e.names, e.labels, scored, strict=True):
            p = s["percent"]
            w.writerow([name, SCORES[lab], s["category"], round(s["h_score"], 1), s["cells"],
                        *(round(p[k], 2) for k in ("partial_weak", "equivocal",
                                                   "complete_strong"))])
    for group in ("adel_test", "ihc40_test_images"):
        for k, v in metrics[group].items():
            if isinstance(v, dict):
                print(f"{group:18} {k:24} n={v['n']} kappa={v['kappa']:.3f} "
                      f"{np.round(v['kappa_ci'], 3)} acc={v['accuracy']:.3f} {v['confusion']} "
                      f"{ {b: round(x, 2) for b, x in v['boundary_kappa'].items()} }")
    print(json.dumps(metrics["rule_minus_rival"]))
    print(json.dumps(metrics["stability_adel_test"], indent=1))


if __name__ == "__main__":
    main()
