"""Image in, membrane measurements and score out."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from .cells import Geometry, find_nuclei, keep_inside, measure
from .rules import Thresholds, score_cells
from .stain import separate, shrink


@dataclass
class Reading:
    centres: np.ndarray  # (cells, 2), row and column in full-size pixels
    sectors: np.ndarray  # (cells, 24), membrane OD in each direction


def read_image(path: str | Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def read_cells(rgb: np.ndarray, factor: int = 2, g: Geometry | None = None) -> Reading:
    """The slow part. Run it once, then try as many thresholds as you like.

    `factor` shrinks the image to about 0.5 um per pixel: 2 for a usual 40x scan.
    """
    g = g or Geometry()
    hema, dab = separate(shrink(rgb, factor))
    centres = keep_inside(find_nuclei(hema, dab, g), hema.shape, g)
    return Reading(centres * factor, measure(dab, centres, g))


def score_images(images: list[np.ndarray], t: Thresholds | None = None) -> dict:
    """Pool the cells of all images of one case, then score the case."""
    sectors = [read_cells(im).sectors for im in images]
    return score_cells(np.concatenate(sectors), t or Thresholds.load())
