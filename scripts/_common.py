"""Shared by the research scripts: loading, the case split, fast scoring and the metrics."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from her2score.rules import Thresholds, cell_patterns, describe_cells

ROOT = Path(__file__).resolve().parents[1]
SCORES = ("0", "1+", "2+", "3+")  # what the public labels hold; "0+" counts as 0 here
SEED = 20261229


@dataclass
class Cases:
    sectors: list[np.ndarray]
    field: list[np.ndarray]
    labels: np.ndarray
    names: np.ndarray
    split: np.ndarray

    def pick(self, mask) -> "Cases":
        i = np.flatnonzero(mask)
        return Cases(
            [self.sectors[k] for k in i],
            [self.field[k] for k in i],
            self.labels[i],
            self.names[i],
            self.split[i],
        )


def load(path) -> Cases:
    z = np.load(path)
    order = np.argsort(z["case"], kind="stable")
    cut = np.cumsum(np.bincount(z["case"], minlength=len(z["cases"])))[:-1]

    def parts(a):
        return np.split(a[order], cut)

    return Cases(
        parts(z["sectors"].astype(np.float32)),
        parts(z["field"]),
        z["labels"],
        z["cases"],
        z["split"],
    )


def split_half(labels: np.ndarray) -> np.ndarray:
    """True for calibration, False for test. Half of each class, fixed seed, made before tuning."""
    rng = np.random.default_rng(SEED)
    calibration = np.zeros(len(labels), bool)
    for c in np.unique(labels):
        i = rng.permutation(np.flatnonzero(labels == c))
        calibration[i[: len(i) // 2]] = True
    return calibration


class Pool:
    """Many cases in one array, so a set of thresholds can be tried in a fraction of a second.

    Gives the same categories as her2score.rules (tests/test_research.py checks it).
    """

    def __init__(self, sectors: list[np.ndarray], limit: int | None = None):
        rng = np.random.default_rng(SEED)
        if limit:
            sectors = [
                s if len(s) <= limit else s[rng.choice(len(s), limit, replace=False)]
                for s in sectors
            ]
        self.size = np.array([len(s) for s in sectors])
        self.start = np.concatenate([[0], np.cumsum(self.size)[:-1]])
        self.sectors = np.concatenate(sectors)

    def calls(self, t: Thresholds, gain: float = 1.0) -> np.ndarray:
        """Category index per case, 0 to 4, into rules.CATEGORIES."""
        completeness, intensity = describe_cells(self.sectors * np.float32(gain), t)
        pattern = cell_patterns(completeness, intensity, t)

        def percent(at_least):
            return 100 * np.add.reduceat(pattern >= at_least, self.start, dtype=float) / self.size

        stained, equivocal, strong = percent(1), percent(2), percent(3)
        return np.select(
            [
                strong > t.percent,
                (equivocal > t.percent) | (strong > t.trace),
                stained > t.percent,
                stained > t.trace,
            ],
            [4, 3, 2, 1],
            0,
        )


def as_label(calls: np.ndarray) -> np.ndarray:
    """Merge 0 and 0+, because the public labels do not separate them."""
    return np.maximum(calls - 1, 0)


def boundary_kappa(truth, pred, cut: int) -> float:
    """Cohen's kappa for the yes-or-no question: is the score at least `cut`?"""
    a, b = np.asarray(truth) >= cut, np.asarray(pred) >= cut
    chance = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return float(((a == b).mean() - chance) / (1 - chance)) if chance < 1 else 0.0


def objective(truth, pred) -> float:
    """What tuning maximises: mean kappa over the three boundaries, each counted the same."""
    return float(np.mean([boundary_kappa(truth, pred, k) for k in (1, 2, 3)]))


def confusion(truth, pred) -> np.ndarray:
    m = np.zeros((4, 4), int)
    np.add.at(m, (np.asarray(truth), np.asarray(pred)), 1)
    return m


def weighted_kappa(m: np.ndarray) -> float:
    """Quadratic weights: a miss by two grades costs four times a miss by one."""
    w = (np.arange(4)[:, None] - np.arange(4)[None]) ** 2
    expected = np.outer(m.sum(1), m.sum(0)) / m.sum()
    return float(1 - (w * m).sum() / (w * expected).sum()) if (w * expected).sum() else 0.0


def summary(truth, pred, repeats: int = 2000) -> dict:
    """Agreement with a 95% bootstrap interval over cases."""
    truth, pred = np.asarray(truth), np.asarray(pred)
    m = confusion(truth, pred)
    rng = np.random.default_rng(SEED)
    boot = []
    for _ in range(repeats):
        i = rng.integers(0, len(truth), len(truth))
        b = confusion(truth[i], pred[i])
        boot.append((weighted_kappa(b), np.trace(b) / b.sum()))
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    return {
        "n": len(truth),
        "kappa": weighted_kappa(m),
        "kappa_ci": [lo[0], hi[0]],
        "accuracy": np.trace(m) / m.sum(),
        "accuracy_ci": [lo[1], hi[1]],
        "objective": objective(truth, pred),
        "boundary_kappa": {
            f"{SCORES[k - 1]} | {SCORES[k]}": boundary_kappa(truth, pred, k) for k in (1, 2, 3)
        },
        "within_one": float((np.abs(truth - pred) <= 1).mean()),
        "confusion": m.tolist(),
    }
