"""The protocol §7.1 and §7.5 worked examples (S50, S51)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from assoc.metrics import calibration_metrics, confidences, ess, ess_fraction, logit


def frames(rows):
    """``rows`` = (c, r, c_hat, w) per rule -> the two ``confidences()`` frames."""
    real = pd.DataFrame(
        [dict(rule=f"r{i}", nA=100, conf=c, suppA=w, base=r) for i, (c, r, _, w) in enumerate(rows)]
    )
    syn = pd.DataFrame(
        [dict(rule=f"r{i}", nA=100, conf=ch, suppA=w, base=r) for i, (c, r, ch, w) in enumerate(rows)]
    )
    return real, syn


def test_wmae_and_plain_mae():
    # §7.1: weights 0.459 and 0.050 with errors 0.02 and 0.10.
    real, syn = frames([(0.80, 0.50, 0.82, 0.459), (0.60, 0.50, 0.70, 0.050)])
    m = calibration_metrics(real, syn)
    assert m["wMAE"] == pytest.approx(0.028, abs=5e-4)
    assert m["MAE"] == pytest.approx(0.060, abs=5e-4)


@pytest.mark.parametrize(
    "c, r, c_hat, expected",
    [
        (0.888, 0.669, 0.950, +0.062),
        (0.888, 0.669, 0.800, -0.088),
        (0.10, 0.30, 0.05, +0.050),
        (0.10, 0.30, 0.20, -0.100),
    ],
)
def test_exaggeration_cases(c, r, c_hat, expected):
    real, syn = frames([(c, r, c_hat, 1.0)])
    m = calibration_metrics(real, syn)
    assert m["exaggeration"] == pytest.approx(expected, abs=1e-9)


def test_exception_retention():
    # §7.1: c = 0.888, c_hat = 0.979 -> 0.19.
    real, syn = frames([(0.888, 0.669, 0.979, 1.0)])
    m = calibration_metrics(real, syn)
    assert m["exception_retention"] == pytest.approx(0.1875, abs=1e-9)
    assert round(m["exception_retention"], 2) == 0.19


def test_retention_window_and_hardening():
    # S51: only rules with 0.70 <= c <= 0.97 count; 0.99 is the hardening threshold.
    real, syn = frames([(0.99, 0.50, 1.00, 1.0), (0.80, 0.50, 0.995, 1.0)])
    m = calibration_metrics(real, syn)
    assert m["exception_retention"] == pytest.approx((1 - 0.995) / (1 - 0.80))
    assert m["hardening_rate"] == pytest.approx(1.0)


def test_ess_worked_example():
    # §7.1/§7.5: weights 1, 1, 1, 5 -> 64 / 28.
    assert ess([1, 1, 1, 5]) == pytest.approx(64 / 28, abs=1e-9)
    assert round(ess([1, 1, 1, 5]), 2) == 2.29
    assert ess_fraction([1, 1, 1, 5]) == pytest.approx(64 / 28 / 4)


def test_logit_slope_is_one_when_identical():
    real, syn = frames([(0.8, 0.5, 0.8, 1.0), (0.6, 0.5, 0.6, 2.0), (0.9, 0.5, 0.9, 1.0)])
    m = calibration_metrics(real, syn)
    assert m["logit_slope"] == pytest.approx(1.0, abs=1e-9)
    assert m["wMAE"] == pytest.approx(0.0)


def test_empty_regions_are_dropped_and_counted():
    real = pd.DataFrame([dict(rule="a", nA=10, conf=0.8, suppA=0.5, base=0.5),
                         dict(rule="b", nA=10, conf=0.8, suppA=0.5, base=0.5)])
    syn = pd.DataFrame([dict(rule="a", nA=0, conf=np.nan, suppA=0.0, base=0.5),
                        dict(rule="b", nA=10, conf=0.9, suppA=0.5, base=0.5)])
    m = calibration_metrics(real, syn)
    assert m["n_rules"] == 1
    assert m["rules_missing_in_syn"] == 1
    assert m["wMAE"] == pytest.approx(0.1)


def test_logit_clips_at_one_in_a_thousand():
    assert logit(0.0) == pytest.approx(np.log(1e-3) - np.log1p(-1e-3))
