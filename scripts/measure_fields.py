"""Measure every cell in the downloaded images once and store the numbers.

    python scripts/measure_fields.py adel  FOLDER_WITH_FIELDS LABELS.CSV cells_adel.npz
    python scripts/measure_fields.py ihc40 FOLDER_WITH_CLASSES           cells_ihc40.npz

Output arrays: sectors (cells, 24), case (index into `cases`), field.
"""

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")  # one process per core, one thread each

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from her2score.pipeline import read_cells, read_image

IHC40_FACTOR = 5  # its nuclei are about 80 pixels wide, against 32 in ADEL


def one(job):
    path, factor = job
    return read_cells(read_image(path), factor).sectors.astype(np.float16)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dataset", choices=["adel", "ihc40"])
    ap.add_argument("paths", nargs="+", type=Path)
    *inputs, out = (a := ap.parse_args()).paths
    if a.dataset == "adel":
        files = sorted(inputs[0].glob("*.jpg"))
        with open(inputs[1]) as f:
            table = {row["fname"][:-4]: int(row["HER2score"]) for row in csv.DictReader(f)}
        names, factor = [p.name[:8] for p in files], 2
        cases = sorted(set(names))
        labels, split = [table[c] for c in cases], [""] * len(cases)
    else:  # no slide numbers were published, so every image is its own case
        files = sorted(inputs[0].glob("t*/class_*/*"))
        names, factor = [str(p.relative_to(inputs[0])) for p in files], IHC40_FACTOR
        cases = names
        labels = [int(p.parent.name[6]) for p in files]
        split = [p.parent.parent.name for p in files]
    where = {c: i for i, c in enumerate(cases)}
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(one, [(p, factor) for p in files], chunksize=16))
    n = [len(s) for s in rows]
    np.savez(out, sectors=np.concatenate(rows),
             case=np.repeat([where[c] for c in names], n).astype(np.int32),
             field=np.repeat(np.arange(len(files)), n).astype(np.int32),
             files=[p.name for p in files], cases=cases, labels=labels, split=split)
    print(f"{len(cases)} cases, {len(files)} images, {sum(n)} cells")


if __name__ == "__main__":
    main()
