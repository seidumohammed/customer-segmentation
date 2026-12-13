import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from load_data import combine_sheets  # noqa: E402
from segment import choose_k, label_segment  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

MEDIANS = pd.Series({"recency_days": 100.0, "frequency": 4.0, "monetary": 1000.0})


def centre(recent: bool, frequent: bool, high_value: bool) -> pd.Series:
    return pd.Series({
        "recency_days": 50.0 if recent else 200.0,
        "frequency": 8.0 if frequent else 2.0,
        "monetary": 2000.0 if high_value else 400.0,
    })


@pytest.mark.parametrize("recent,frequent,high_value,expected", [
    (True, True, True, "Champions"),
    (True, True, False, "Active / Mid-Value"),
    (True, False, True, "Active / Mid-Value"),
    (False, True, True, "At-Risk (was valuable)"),
    (True, False, False, "New / Onboarding"),
    (False, True, False, "At-Risk (was valuable)"),
    (False, False, True, "At-Risk (was valuable)"),
    (False, False, False, "Low-Value / Dormant"),
])
def test_every_rfm_combination_gets_the_intended_label(recent, frequent, high_value, expected):
    assert label_segment(centre(recent, frequent, high_value), MEDIANS) == expected


def test_all_eight_combinations_are_covered():
    labels = {label_segment(centre(*c), MEDIANS) for c in itertools.product([True, False], repeat=3)}
    assert labels == {"Champions", "Active / Mid-Value", "At-Risk (was valuable)", "New / Onboarding",
                      "Low-Value / Dormant"}


def test_a_value_equal_to_the_median_counts_as_meeting_it():
    row = pd.Series({"recency_days": 100.0, "frequency": 4.0, "monetary": 1000.0})
    assert label_segment(row, MEDIANS) == "Champions"


def test_choose_k_never_returns_two_and_finds_the_obvious_structure():
    rng = np.random.default_rng(0)
    blobs = np.vstack([rng.normal(c, 0.25, size=(150, 3)) for c in ([0, 0, 0], [5, 0, 0], [0, 5, 0], [0, 0, 5])])
    k, scores = choose_k(blobs)
    assert k >= 3
    assert k == 4
    assert list(scores["k"]) == [2, 3, 4, 5, 6, 7]


def test_days_that_appear_in_both_sheets_are_counted_once():
    first = pd.DataFrame({"invoice_date": pd.to_datetime(["2010-11-30", "2010-12-01", "2010-12-09"]), "invoice": ["a", "b", "c"]})
    second = pd.DataFrame({"invoice_date": pd.to_datetime(["2010-12-01", "2010-12-09", "2010-12-10"]), "invoice": ["b", "c", "d"]})
    assert combine_sheets([first, second])["invoice"].tolist() == ["a", "b", "c", "d"]
    assert combine_sheets([second, first])["invoice"].tolist() == ["a", "b", "c", "d"]


def test_the_published_summary_matches_the_published_segments():
    segments = pd.read_csv(ROOT / "data" / "processed" / "customer_segments.csv")
    summary = pd.read_csv(ROOT / "reports" / "segment_summary.csv", index_col="segment")
    by_segment = segments.groupby("segment")["monetary"]
    assert segments["customer_id"].is_unique
    assert summary["customers"].to_dict() == by_segment.count().to_dict()
    assert summary["total_monetary"].to_dict() == pytest.approx(by_segment.sum().to_dict(), abs=0.1)
