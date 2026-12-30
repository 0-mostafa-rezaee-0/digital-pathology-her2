"""The category rule, checked against the wording of the CAP template (docs/sources.md)."""

import numpy as np
import pytest

from her2score.rules import Thresholds, category, cell_patterns, describe_cells, score_cells

T = Thresholds(visible=0.1, moderate=0.25, strong=0.7, complete=0.8, touched=0.25)


def cell(share: float, od: float) -> np.ndarray:
    """One cell whose membrane is stained at `od` over `share` of its outline."""
    s = np.zeros(24)
    s[: round(24 * share)] = od
    return s


def case(*groups) -> np.ndarray:
    """case((n, share, od), ...) -> n cells of each kind, padded to 100 with blank cells."""
    cells = [cell(share, od) for n, share, od in groups for _ in range(n)]
    return np.array(cells + [cell(0, 0)] * (100 - len(cells)))


@pytest.mark.parametrize(("groups", "expected"), [
    ([], "0"),  # nothing at all: null
    ([(5, 0.4, 0.15)], "0+"),  # faint, incomplete, up to 10%: ultralow
    ([(10, 0.4, 0.15)], "0+"),  # exactly 10% is still "up to 10%"
    ([(11, 0.4, 0.15)], "1+"),  # faint, incomplete, more than 10%
    ([(11, 1.0, 0.15)], "2+"),  # weak but complete, more than 10%
    ([(11, 1.0, 0.4)], "2+"),  # moderate and complete
    ([(11, 0.5, 0.9)], "2+"),  # intense but incomplete: the less common 2+ pattern
    ([(10, 1.0, 0.9)], "2+"),  # intense and complete, but in 10% or fewer
    ([(11, 1.0, 0.9)], "3+"),  # intense, complete, more than 10%
])
def test_category_follows_the_guideline(groups, expected):
    assert score_cells(case(*groups), T)["category"] == expected


def test_completeness_and_intensity():
    c, i = describe_cells(np.array([cell(0.5, 0.4), cell(0, 0)]), T)
    assert c.tolist() == [0.5, 0.0]
    assert i.tolist() == pytest.approx([0.4, 0.0])


def test_patterns():
    kinds = np.array([cell(0.1, 0.9), cell(0.5, 0.15), cell(0.5, 0.9), cell(1, 0.15), cell(1, 0.9)])
    assert cell_patterns(*describe_cells(kinds, T), T).tolist() == [0, 1, 2, 2, 3]


def test_h_score_by_hand():
    # The worked example in docs/lesson.md: 40 blank, 30 weak, 20 moderate, 10 strong.
    r = score_cells(case((30, 0.5, 0.15), (20, 1.0, 0.4), (10, 1.0, 0.9)), T)
    assert r["h_score"] == pytest.approx(30 * 1 + 20 * 2 + 10 * 3)


def test_same_h_score_different_category():
    """H-score cannot see completeness, so it cannot replace the category."""
    a = score_cells(case((60, 0.5, 0.15)), T)
    b = score_cells(case((20, 1.0, 0.9)), T)
    assert a["h_score"] == pytest.approx(b["h_score"])
    assert (a["category"], b["category"]) == ("1+", "3+")


def test_more_stain_never_lowers_the_category():
    order = ["0", "0+", "1+", "2+", "3+"]
    base = np.random.default_rng(0).uniform(0, 0.25, (300, 24))
    got = [order.index(score_cells(base * k, T)["category"]) for k in np.linspace(0, 8, 60)]
    assert got == sorted(got)


def test_no_cells_gives_no_score():
    assert score_cells(np.zeros((0, 24)), T)["category"] is None


def test_ten_percent_is_not_a_tuned_number():
    assert Thresholds.load().percent == 10
    p = {"complete_strong": 10.0, "equivocal": 0.0, "partial_weak": 0.0}
    assert category(p, Thresholds.load()) == "2+"
