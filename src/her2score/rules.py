"""From membrane measurements to a HER2 category.

The 10% rule and the wording of each category come from the ASCO/CAP criteria as printed in the
CAP breast biomarker template v1.6.2.0 (September 2026). See docs/sources.md. The guideline gives
words, not numbers, for "faint", "intense" and "complete". Those four numbers live in Thresholds
and were chosen on the training slides.
"""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

CATEGORIES = ("0", "0+", "1+", "2+", "3+")  # "0" is null, "0+" is ultralow
PATTERNS = ("none", "partial_weak", "equivocal", "complete_strong")
PARAMS_FILE = Path(__file__).with_name("params.json")


@dataclass(frozen=True)
class Thresholds:
    visible: float = 0.10  # OD at which a stretch of membrane counts as stained
    moderate: float = 0.25  # cell average from which staining is moderate, not weak
    strong: float = 0.70  # cell average from which staining is intense
    complete: float = 0.80  # share of the outline that must be stained to call it complete
    touched: float = 0.25  # share of the outline that must be stained to count the cell at all
    percent: float = 10.0  # the guideline's 10% of tumour cells. Not tuned.
    trace: float = 1.0  # % of cells below which stain is treated as measurement noise. Not tuned.

    @classmethod
    def load(cls, path: Path = PARAMS_FILE) -> "Thresholds":
        return cls(**json.loads(Path(path).read_text())["thresholds"])

    def to_dict(self) -> dict:
        return asdict(self)


def describe_cells(sectors: np.ndarray, t: Thresholds) -> tuple[np.ndarray, np.ndarray]:
    """Per cell: completeness (0 to 1) and intensity (mean OD over the stained part)."""
    stained = sectors >= t.visible
    n = stained.sum(1)
    completeness = n / sectors.shape[1]
    intensity = np.where(n > 0, (sectors * stained).sum(1) / np.maximum(n, 1), 0.0)
    return completeness, intensity


def cell_patterns(completeness: np.ndarray, intensity: np.ndarray, t: Thresholds) -> np.ndarray:
    """Index into PATTERNS for each cell.

    equivocal = weak-to-moderate complete, or moderate-to-intense but incomplete.
    """
    complete = completeness >= t.complete
    strong = intensity >= t.strong
    moderate = intensity >= t.moderate
    out = np.where(complete | moderate, 2, 1)
    out = np.where(complete & strong, 3, out)
    return np.where(completeness < t.touched, 0, out)


def category(percent: dict[str, float], t: Thresholds) -> str:
    """The ASCO/CAP decision, read from the top down."""
    strong = percent["complete_strong"]
    equivocal = percent["equivocal"] + strong
    any_stain = percent["partial_weak"] + equivocal
    if strong > t.percent:
        return "3+"
    if equivocal > t.percent or strong > t.trace:
        return "2+"
    if any_stain > t.percent:
        return "1+"
    return "0+" if any_stain > t.trace else "0"


def h_score(completeness: np.ndarray, intensity: np.ndarray, t: Thresholds) -> float:
    """1 x % weak + 2 x % moderate + 3 x % strong, 0 to 300. It ignores completeness."""
    if len(intensity) == 0:
        return 0.0
    grade = 1 + (intensity >= t.moderate).astype(int) + (intensity >= t.strong)
    return float(100 * np.where(completeness < t.touched, 0, grade).mean())


def score_cells(sectors: np.ndarray, t: Thresholds) -> dict:
    """Score a case from all its cells, whatever number of images they came from."""
    n = len(sectors)
    if n == 0:
        return {"category": None, "cells": 0, "h_score": None,
                "percent": dict.fromkeys(PATTERNS, 0.0)}
    completeness, intensity = describe_cells(sectors, t)
    counts = np.bincount(cell_patterns(completeness, intensity, t), minlength=4)
    percent = {name: float(100 * k / n) for name, k in zip(PATTERNS, counts, strict=True)}
    return {"category": category(percent, t), "cells": n,
            "h_score": h_score(completeness, intensity, t), "percent": percent}
