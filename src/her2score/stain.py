"""Colour image -> two stain maps in optical density (OD)."""

import numpy as np

HEMATOXYLIN = np.array([0.65, 0.70, 0.29])  # blue, nuclei
DAB = np.array([0.27, 0.57, 0.78])  # brown, HER2


def unmixing_matrix() -> np.ndarray:
    """Inverse of the stain matrix (Ruifrok and Johnston 2001). Third axis: whatever is left."""
    h, d = HEMATOXYLIN / np.linalg.norm(HEMATOXYLIN), DAB / np.linalg.norm(DAB)
    rest = np.cross(h, d)
    return np.linalg.inv(np.stack([h, d, rest / np.linalg.norm(rest)]))


def shrink(rgb: np.ndarray, factor: int = 2) -> np.ndarray:
    """Average factor x factor blocks of pixels. The target is about 0.5 um per pixel."""
    h, w = rgb.shape[0] // factor, rgb.shape[1] // factor
    x = rgb[: h * factor, : w * factor].astype(np.float64)
    return x.reshape(h, factor, w, factor, 3).mean((1, 3))


def separate(rgb: np.ndarray, white: float = 245.0) -> tuple[np.ndarray, np.ndarray]:
    """Return (hematoxylin, dab) in OD units, never below zero.

    `white` is fixed, not estimated from each image. An image filled with strong stain has no
    white background, and guessing one would make 3+ look weaker than it is.
    """
    od = -np.log10(np.clip(rgb.astype(np.float64), 1, white) / white)
    c = od @ unmixing_matrix()
    return np.maximum(c[..., 0], 0), np.maximum(c[..., 1], 0)
