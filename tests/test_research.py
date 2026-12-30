"""Checks on the research scripts and on the numbers they stored."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from _common import Pool, as_label, split_half, weighted_kappa  # noqa: E402

from her2score.rules import CATEGORIES, Thresholds, score_cells  # noqa: E402


def test_fast_scoring_equals_the_rules():
    rng, t = np.random.default_rng(1), Thresholds.load()
    cases = [rng.gamma(1.0, level, (400, 24)) for level in np.geomspace(0.005, 1.0, 40)]
    calls = Pool(cases).calls(t)
    assert [CATEGORIES[c] for c in calls] == [score_cells(s, t)["category"] for s in cases]
    assert set(calls) == {0, 1, 2, 3, 4}


def test_ultralow_counts_as_zero_against_public_labels():
    assert as_label(np.array([0, 1, 2, 3, 4])).tolist() == [0, 0, 1, 2, 3]


def test_weighted_kappa_by_hand():
    assert weighted_kappa(np.diag([5, 5, 5, 5])) == 1
    # Two cases of 0 and two of 3, one of each called the other: no better than chance.
    m = np.zeros((4, 4), int)
    m[0, 0] = m[0, 3] = m[3, 0] = m[3, 3] = 1
    assert weighted_kappa(m) == pytest.approx(0)


def test_split_is_fixed_and_balanced():
    labels = np.repeat([0, 1, 2, 3], [138, 102, 75, 103])
    a, b = split_half(labels), split_half(labels)
    assert (a == b).all()
    assert np.bincount(labels[a]).tolist() == [69, 51, 37, 51]


def test_stored_metrics_match_the_case_table():
    rows = list(csv.DictReader((ROOT / "results" / "cases.csv").open()))
    metrics = json.loads((ROOT / "results" / "metrics.json").read_text())
    m = metrics["adel_test"]["membrane_rule"]
    same = np.mean([r["lab_score"] == r["call"].replace("0+", "0") for r in rows])
    assert len(rows) == m["n"]
    assert same == pytest.approx(m["accuracy"])


def test_settings_in_use_are_the_tuned_ones():
    tuned = json.loads((ROOT / "results" / "tuning.json").read_text())
    assert tuned["adel"]["thresholds"] == Thresholds.load().to_dict()
