"""Find nuclei, then look outward from each one for a brown membrane."""

from dataclasses import dataclass

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

SECTORS = 24  # directions checked around each nucleus, one every 15 degrees


@dataclass(frozen=True)
class Geometry:
    """Sizes in working pixels (about 0.5 um). Fixed from cell anatomy, not tuned on labels."""

    nucleus_sigma: float = 5.0  # blob filter width; suits nuclei about 7 um across
    nucleus_min: float = 0.035  # weakest blob response accepted as a nucleus
    spacing: int = 6  # two nuclei cannot be closer than this
    inner: int = 4  # start looking for the membrane here
    outer: int = 18  # stop here, 9 um from the centre
    overlap: float = 2.0  # look this far past the midline to a neighbour
    smooth: float = 0.7  # light blur of the DAB map before measuring


def find_nuclei(hema: np.ndarray, dab: np.ndarray, g: Geometry) -> np.ndarray:
    """Centres (row, col) of blue blobs: peaks of the scale-normalised Laplacian of Gaussian."""
    blue = np.maximum(hema - 0.5 * dab, 0)
    s = g.nucleus_sigma
    blob = -(s**2) * ndi.gaussian_laplace(np.minimum(blue, 0.6), s, mode="nearest", truncate=4)
    top = ndi.maximum_filter(blob, size=2 * g.spacing + 1, mode="nearest")
    return np.argwhere((blob == top) & (blob > g.nucleus_min))


def _reach(centres: np.ndarray, dirs: np.ndarray, g: Geometry) -> np.ndarray:
    """How far each ray may go before it is nearer to a neighbour's nucleus."""
    reach = np.full((len(centres), len(dirs)), float(g.outer))
    tree = cKDTree(centres)
    for i, near in enumerate(tree.query_ball_point(centres, 2 * g.outer)):
        d = centres[[j for j in near if j != i]] - centres[i]
        if len(d) == 0:
            continue
        along = d @ dirs.T
        with np.errstate(divide="ignore"):
            mid = np.where(along > 1e-9, (d**2).sum(1)[:, None] / (2 * along), np.inf)
        reach[i] = np.minimum(reach[i], mid.min(0) + g.overlap)
    return reach


def _rays() -> np.ndarray:
    angles = 2 * np.pi * np.arange(SECTORS) / SECTORS
    return np.stack([np.sin(angles), np.cos(angles)], 1)


def _sample(img: np.ndarray, centres: np.ndarray, radii: np.ndarray) -> np.ndarray:
    """Read the map along every ray: array (cells, SECTORS, radii)."""
    pos = centres[:, None, None, :] + _rays()[None, :, None, :] * radii[None, None, :, None]
    return ndi.map_coordinates(img, [pos[..., 0], pos[..., 1]], order=1, mode="nearest")


def measure(dab: np.ndarray, centres: np.ndarray, g: Geometry) -> np.ndarray:
    """Membrane stain of every cell in every direction: array (cells, SECTORS), in OD.

    Along each ray, the membrane is the brownest point between the nucleus and the midline to
    the next cell.
    """
    if len(centres) == 0:
        return np.zeros((0, SECTORS))
    radii = np.arange(g.inner, g.outer + 1)
    c = centres.astype(np.float64)
    val = _sample(ndi.gaussian_filter(dab, g.smooth, mode="nearest", truncate=4), c, radii)
    far = radii[None, None, :] > np.maximum(_reach(c, _rays(), g), g.inner + 1)[..., None]
    return np.where(far, -1.0, val).max(-1)


def keep_inside(centres: np.ndarray, shape: tuple[int, int], g: Geometry) -> np.ndarray:
    """Drop cells cut by the image edge: half a cell cannot show a complete membrane."""
    r, c = centres[:, 0], centres[:, 1]
    m = g.outer
    return centres[(r >= m) & (c >= m) & (r < shape[0] - m) & (c < shape[1] - m)]
