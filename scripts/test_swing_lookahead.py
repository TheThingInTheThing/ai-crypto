import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.indicators.technical import find_recent_swing_low, find_recent_swing_high  # noqa: E402


def test_swing_low_no_lookahead():
    # Non-flat rising baseline with a dip at index 4 (value 5.0) and window=1.
    # Bar 4 requires right window [bar 5] (lows[5] = 10.0) to confirm.
    # At decision_idx=4 (forming bar 4) or decision_idx=5 (bar 5 is forming/current decision point),
    # bar 4 cannot be confirmed yet because bar 5 is forming or unavailable (i + window >= end).
    lows = [10.0, 11.0, 12.0, 13.0, 5.0, 14.0, 15.0]
    df = pd.DataFrame({"low": lows})

    # At decision_idx = 5, candidate i = 4 gives i + window = 5 >= end (5), so bar 4 is not confirmed.
    res_at_5 = find_recent_swing_low(df, idx=5, window=1, lookback=10)
    assert res_at_5 is None, f"Expected None at decision_idx=5, got {res_at_5}"

    # At decision_idx = 6, end = 6, candidate i = 4 gives i + window = 5 < end (6), so bar 4 is confirmed.
    res_at_6 = find_recent_swing_low(df, idx=6, window=1, lookback=10)
    assert res_at_6 == 5.0, f"Expected 5.0 at decision_idx=6, got {res_at_6}"
    print("test_swing_low_no_lookahead passed!")


def test_swing_high_no_lookahead():
    # Non-flat falling baseline with a peak at index 4 (value 25.0) and window=1.
    # Bar 4 requires right window [bar 5] (highs[5] = 10.0) to confirm.
    highs = [20.0, 19.0, 18.0, 17.0, 25.0, 10.0, 9.0]
    df = pd.DataFrame({"high": highs})

    # At decision_idx = 5, candidate i = 4 gives i + window = 5 >= end (5), so bar 4 is not confirmed.
    res_at_5 = find_recent_swing_high(df, idx=5, window=1, lookback=10)
    assert res_at_5 is None, f"Expected None at decision_idx=5, got {res_at_5}"

    # At decision_idx = 6, end = 6, candidate i = 4 gives i + window = 5 < end (6), so bar 4 is confirmed.
    res_at_6 = find_recent_swing_high(df, idx=6, window=1, lookback=10)
    assert res_at_6 == 25.0, f"Expected 25.0 at decision_idx=6, got {res_at_6}"
    print("test_swing_high_no_lookahead passed!")


def test_flat_region_returns_no_swing():
    # Issue #13: in a flat region every bar ties with its neighbours, so a non-strict
    # comparison would flag every bar as a swing and return the flat price (100.0) as a
    # bogus turning point. The strict comparison must return None.
    lows = [100.0] * 10 + [90.0, 95.0, 96.0]
    highs = [100.0] * 10 + [110.0, 105.0, 104.0]
    df = pd.DataFrame({"low": lows, "high": highs})

    sl = find_recent_swing_low(df, idx=9, window=2, lookback=50)
    sh = find_recent_swing_high(df, idx=9, window=2, lookback=50)
    assert sl is None, f"flat region produced bogus swing low {sl}"
    assert sh is None, f"flat region produced bogus swing high {sh}"


def test_genuine_swing_still_detected_after_flat_region():
    # The same data must still surface the real turning point (90.0 at index 10) once
    # there is enough right-side context to confirm it (end >= 13).
    lows = [100.0] * 10 + [90.0, 95.0, 96.0]
    highs = [100.0] * 10 + [110.0, 105.0, 104.0]
    df = pd.DataFrame({"low": lows, "high": highs})
    real = find_recent_swing_low(df, idx=13, window=2, lookback=50)
    assert real == 90.0, f"expected genuine swing low 90.0, got {real}"


if __name__ == "__main__":
    test_swing_low_no_lookahead()
    test_swing_high_no_lookahead()
    test_flat_region_returns_no_swing()
    test_genuine_swing_still_detected_after_flat_region()
