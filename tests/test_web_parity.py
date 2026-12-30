"""The web demo re-implements the scorer in JavaScript. Both must give the same numbers."""

import base64
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from her2score.pipeline import read_cells, read_image
from her2score.rules import Thresholds, score_cells

ROOT = Path(__file__).resolve().parents[1]
FIELDS = [p for p in sorted((ROOT / "web" / "samples").glob("*.jpg")) if "_small" not in p.stem]


def run_js(img, factor, t) -> dict:
    h, w = img.shape[:2]
    rgba = np.dstack([img, np.full((h, w), 255, np.uint8)]).tobytes()
    payload = json.dumps({"w": w, "h": h, "factor": factor, "thresholds": t.to_dict(),
                          "rgba": base64.b64encode(rgba).decode()})
    done = subprocess.run(["node", str(Path(__file__).with_name("run_web.mjs"))],
                          input=payload, capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("path", FIELDS, ids=lambda p: p.stem)
def test_same_cells_and_score(path):
    img, t = read_image(path), Thresholds.load()
    py, js = read_cells(img), run_js(img, 2, t)
    assert [[c["row"], c["col"]] for c in js["cells"]] == py.centres.tolist()
    np.testing.assert_allclose([c["sectors"] for c in js["cells"]], py.sectors, atol=1e-9)
    expected = score_cells(py.sectors, t)
    assert js["score"]["category"] == expected["category"]
    assert js["score"]["hScore"] == pytest.approx(expected["h_score"])
    assert js["score"]["percent"] == pytest.approx(expected["percent"])


def test_page_uses_the_same_thresholds():
    page = json.loads((ROOT / "web" / "data" / "params.json").read_text())
    assert page["thresholds"] == Thresholds.load().to_dict()
