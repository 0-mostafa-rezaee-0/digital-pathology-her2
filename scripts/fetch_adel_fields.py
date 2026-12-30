"""Download ADEL fields without downloading ADEL (360 GB).

    python scripts/fetch_adel_fields.py OUTPUT_FOLDER

The authors publish plain tar archives on Hugging Face. A tar keeps a 512-byte header in front of
every file, so the script reads the headers alone, then asks for the two largest tiles of each
slide (more bytes, more tissue). In each 10,000 x 10,000 tile it keeps the ten 1024 x 1024 fields
with the most nuclei. It never looks at the HER2 label. Expect about 50 GB of traffic, 3.5 GB on
disk and 15 minutes.

Data: ADEL, Dunenova et al. 2025, CC BY 4.0, doi.org/10.5281/zenodo.15872690
"""

import argparse
import io
import json
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import requests
from PIL import Image

Image.MAX_IMAGE_PIXELS = None  # 10,000 x 10,000 is expected here
REPO = "aidosSarsembayev/adel_dataset_1"
LIST = f"https://huggingface.co/api/datasets/{REPO}/tree/main/data"
FILES = f"https://huggingface.co/datasets/{REPO}/resolve/main/data/"
FIELD, KEEP, TILES_PER_SLIDE = 1024, 10, 2


def read_range(url: str, start: int, size: int) -> bytes:
    for attempt in range(5):
        try:
            r = requests.get(url, headers={"Range": f"bytes={start}-{start + size - 1}"},
                             timeout=120)
            if r.status_code == 416:  # past the end of the archive
                return b""
            if r.status_code == 206:
                return r.content
        except requests.RequestException:
            pass
        time.sleep(2 * (attempt + 1))
    raise OSError(f"could not read {url}")


def list_archive(name: str) -> list[tuple]:
    out, offset = [], 0
    while True:
        head = read_range(FILES + name, offset, 512)
        if len(head) < 512 or not any(head):
            return out
        path = head[:100].split(b"\0")[0].decode()
        size = int(head[124:136].strip(b"\0 "), 8)
        if path.endswith(".jpg") and "/.cache/" not in path:
            out.append((path.split("/")[1], size, name, offset + 512))
        offset += 512 + (size + 511) // 512 * 512


def nuclei_share(field: np.ndarray) -> float:
    """Share of pixels that absorb red light, as blue nuclei do. Folds and ink are marked down."""
    od = -np.log10(np.clip(field[::4, ::4].astype(np.float32), 1, 255) / 245)
    share = float((od[..., 0] > 0.15).mean())
    return share if (od.min(-1) > 0.7).mean() < 0.03 else 0.1 * share


def fetch_tile(job: tuple) -> None:
    slide, rank, size, archive, offset, out = job
    done = out / f"{slide}_r{rank}.json"
    if done.exists():
        return
    data = read_range(FILES + archive, offset, size)
    img = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
    found = []
    for y in range(img.shape[0] // FIELD):
        for x in range(img.shape[1] // FIELD):
            f = img[y * FIELD:(y + 1) * FIELD, x * FIELD:(x + 1) * FIELD]
            found.append((nuclei_share(f), y, x, f))
    found.sort(key=lambda v: v[:3], reverse=True)
    names = []
    for _, y, x, f in found[:KEEP]:
        names.append(f"{slide}_r{rank}_y{y:02d}x{x:02d}.jpg")
        Image.fromarray(f).save(out / names[-1], quality=92)
    done.write_text(json.dumps(names))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    archives = [f["path"].split("/")[-1] for f in requests.get(LIST, timeout=60).json()]
    with ThreadPoolExecutor(16) as ex:
        tiles = [t for part in ex.map(list_archive, archives) for t in part]
    by_slide = defaultdict(list)
    for slide, size, archive, offset in tiles:
        by_slide[slide].append((size, archive, offset))
    jobs = [(s, k, *t, out) for s, v in sorted(by_slide.items())
            for k, t in enumerate(sorted(v, reverse=True)[:TILES_PER_SLIDE])]
    with ProcessPoolExecutor(4) as ex:
        for i, _ in enumerate(ex.map(fetch_tile, jobs), 1):
            if i % 50 == 0:
                print(f"{i} of {len(jobs)} tiles", flush=True)


if __name__ == "__main__":
    main()
