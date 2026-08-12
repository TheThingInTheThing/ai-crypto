"""Reproduce the flat-region swing bug from issue #13 (single-file, standalone).

Run: PYTHONPATH=. python scripts/repro_swing_strict.py
(The module imports only pandas; it does not pull in the ta/ccxt stack.)
"""
import sys

sys.path.insert(0, ".")

import pandas as pd
from src.indicators.technical import find_recent_swing_low, find_recent_swing_high

lows = [100.0] * 10 + [90.0, 95.0, 96.0]
highs = [100.0] * 10 + [110.0, 105.0, 104.0]
df = pd.DataFrame({"low": lows, "high": highs})

sl = find_recent_swing_low(df, idx=9, window=2, lookback=50)
sh = find_recent_swing_high(df, idx=9, window=2, lookback=50)
print("swing_low  (expect None):", sl)
print("swing_high (expect None):", sh)

assert sl is None, f"flat region produced bogus swing low {sl}"
assert sh is None, f"flat region produced bogus swing high {sh}"

# Still detect genuine turning points: index 10 low=90 is a real local min.
# It needs end >= 13 so the window after it is fully covered (confirmable).
df2 = pd.DataFrame({"low": lows, "high": highs})
real = find_recent_swing_low(df2, idx=13, window=2, lookback=50)
print("true swing low at idx13 (expect 90.0):", real)
assert real == 90.0, real
print("OK — flat region returns None, genuine swing still found")
