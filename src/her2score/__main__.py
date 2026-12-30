"""her2score image1.jpg image2.jpg ...   All images are read as fields of one case."""

import argparse
import json

import numpy as np

from .pipeline import read_cells, read_image
from .rules import Thresholds, score_cells


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--factor", type=int, default=2,
                    help="shrink to about 0.5 um per pixel; 2 suits a 40x scan (default)")
    a = ap.parse_args()
    sectors = [read_cells(read_image(p), a.factor).sectors for p in a.images]
    print(json.dumps(score_cells(np.concatenate(sectors), Thresholds.load()), indent=2))
    print("Research demo, not a diagnosis.")


if __name__ == "__main__":
    main()
