"""Consistency checks on Figure 7 of the paper; none of them needs the claimed recipe except 5-6.

Run:  python checks.py        (NumPy only; takes a few seconds)
All numbers quoted in README.md come from this output.
"""
import csv
from pathlib import Path

import numpy as np

from replay import A, B, FIRST_P3, OFFSET, matlab_randn, published   # same readout and stream as replay.py

HERE = Path(__file__).resolve().parent
sec = lambda y: (np.asarray(y) - A) / B             # PDF y coordinate -> seconds, via the figure's own y axis
Y = {p: np.array([float(r["y (PDF pt)"]) for r in published if r["Participant"] == str(p)]) for p in (1, 2, 3)}
D = {p: sec(Y[p]) for p in Y}
all90 = np.concatenate([D[1], D[2], D[3]])
matched = D[3][FIRST_P3:]                            # the 19 points of replay.py
rest71 = np.concatenate([D[1], D[2], D[3][:FIRST_P3]])
axis = list(csv.DictReader(open(HERE / "figure7b_axis.csv")))
ticks = np.array([(float(r["value (s)"]), float(r["position (PDF pt)"])) for r in axis if r["item"] == "y tick"])
line = {r["item"]: float(r["position (PDF pt)"]) for r in axis if r["item"] != "y tick"}

print("1. Axis map and the figure's reference lines")
res = ticks[:, 1] - (A + B * ticks[:, 0])
print(f"   y_pt = {A:.4f} + ({B:.4f}) * seconds; the five tick marks lie within {np.abs(res).max():.1e} pt of this line "
      f"(PDF coordinate noise about 3e-4 pt)")
mean_line = sec(line["Mean Difference"])
loa_up, loa_lo = sec(line["Limits of Agreement (upper)"]), sec(line["Limits of Agreement (lower)"])
print(f"   drawn Mean Difference {mean_line:.5f} s; drawn Limits of Agreement {loa_lo:.5f} and {loa_up:.5f} s "
      f"(half-width {(loa_up - loa_lo) / 2:.5f} s, i.e. SD {(loa_up - loa_lo) / 2 / 1.96:.5f} s if 1.96 SD)")
for lab, v in (("all 90 plotted points", all90), ("the 71 points without the 19", rest71)):
    print(f"   {lab}: mean {v.mean():.5f} s, SD {v.std(ddof=1):.5f} s, 1.96 SD {1.96 * v.std(ddof=1):.5f} s")

print("2. Repeated values and lattice structure of the plotted differences")
def distinct(v):
    return len(np.unique(np.round(np.asarray(v), 2)))             # distinct y positions at 0.01 pt
series = {"Participant 1 (30 points)": Y[1], "Participant 2 (30 points)": Y[2],
          f"Participant 3, first {FIRST_P3} points": Y[3][:FIRST_P3], f"Participant 3, last {30 - FIRST_P3} points (the 19)": Y[3][FIRST_P3:]}
for k, v in series.items():
    print(f"   {k}: {distinct(v)} distinct y positions of {len(v)}")
v = Y[3][:FIRST_P3]
qs = np.arange(1.0, 4.0, 0.0005)
dev = [np.abs((v - v[0]) / q - np.round((v - v[0]) / q)).max() for q in qs]
q = qs[int(np.argmin(dev))]
print(f"   Participant 3's first {FIRST_P3} points all lie on a grid of {q:.4f} pt = {q / -B:.6f} s "
      f"(largest deviation {min(dev) * q:.1e} pt; five distinct grid positions)")
for k, v in series.items():
    f = (v - Y[3][0]) / q
    print(f"   {k}: mean distance from that grid {np.abs(f - np.round(f)).mean():.3f} grid steps (0.250 if unrelated to it)")

N = 16000
z = matlab_randn(N)
def windows(L):
    return np.lib.stride_tricks.sliding_window_view(z, L)
def corr_scan(v):
    W = windows(len(v))
    Wc = W - W.mean(1, keepdims=True)
    vc = v - v.mean()
    return (Wc @ vc) / (np.sqrt((Wc ** 2).sum(1)) * np.sqrt((vc ** 2).sum()))

print("3. The 19 values against every window of the first 16,000 draws of rng(0) randn")
r = corr_scan(Y[3][FIRST_P3:])
k_best = int(np.argmax(np.abs(r)))
second = np.sort(np.abs(r))[-2]
print(f"   correlation of the 19 y values with draws [k, k+19): largest |r| = {abs(r[k_best]):.8f} at k = {k_best} "
      f"(replay.py uses {OFFSET}); second largest |r| = {second:.3f}")

print("4. Other series against the same 16,000 draws (largest |r| over all windows)")
null = np.random.RandomState(1)
for k, v in series.items():
    if "the 19" in k:
        continue
    rr = np.abs(corr_scan(v)).max()
    nn = np.mean([np.abs(corr_scan(null.normal(size=len(v)))).max() for _ in range(5)])
    print(f"   {k}: {rr:.3f} (random normal series of the same length: about {nn:.3f})")
zz = z[OFFSET - FIRST_P3:OFFSET]
print(f"   Participant 3's first {FIRST_P3} points against the draws just before the 19 (positions {OFFSET - FIRST_P3}-{OFFSET - 1}): "
      f"r = {np.corrcoef(Y[3][:FIRST_P3], zz)[0, 1]:.3f}")

print("5. The recipe's two constants are statistics of the other 71 plotted points")
MU, SIGMA = rest71.mean(), rest71.std(ddof=1)
print(f"   mean of the other 71 differences {MU:.7f} s, SD (n-1) {SIGMA:.7f} s, SD (n) {rest71.std():.7f} s; "
      f"the 19 plotted values have mean {matched.mean():.5f} s, SD {matched.std(ddof=1):.5f} s")
for lab, sg in (("SD (n-1)", SIGMA), ("SD (n)", rest71.std())):
    gen = A + B * (MU + sg * z[OFFSET:OFFSET + 19])
    print(f"   largest |published - generated| with {lab}: {np.abs(Y[3][FIRST_P3:] - gen).max():.2e} pt")
for lab, v in (("Participants 1 and 2 only", np.concatenate([D[1], D[2]])), ("all 90 points", all90)):
    gen = A + B * (v.mean() + v.std(ddof=1) * z[OFFSET:OFFSET + 19])
    print(f"   with the mean and SD (n-1) of {lab}: largest difference {np.abs(Y[3][FIRST_P3:] - gen).max():.2f} pt")

print("6. Figure 7a bars against the Figure 7b points")
bars = list(csv.DictReader(open(HERE / "figure7a_bars.csv")))
t = np.array([(float(r["value (s)"]), float(r["position (PDF pt)"])) for r in bars if r["item"] == "y tick"])
Ba, Aa = np.polyfit(t[:, 0], t[:, 1], 1)
top = {(r["Trial"], int(r["Participant"])): (float(r["position (PDF pt)"]) - Aa) / Ba for r in bars if r["item"] == "bar top"}
n_above = 0
for p in (1, 2, 3):
    for tr in range(6):
        d = D[p][5 * tr:5 * tr + 5]
        h = top[(f"T{tr + 1}", p)]
        n_above += h > np.abs(d).max()
        print(f"   P{p} T{tr + 1}: bar {h:.4f} s; plotted 5 differences: median |d| {np.median(np.abs(d)):.4f}, max |d| {np.abs(d).max():.4f}")
print(f"   bar higher than the largest plotted |difference| of its own trial in {n_above} of 18 bars "
      f"(the caption calls the bars the median differences per trial)")

print("7. Table 3 (Heel Strike Gait Detection, RMSE in s): min 0.0195, max 0.0362, mean 0.0291 +/- 0.0084")
rm = [np.sqrt((D[p] ** 2).mean()) for p in (1, 2, 3)]
print(f"   RMSE of the plotted differences per participant: {rm[0]:.4f}, {rm[1]:.4f}, {rm[2]:.4f} "
      f"(min {min(rm):.4f}, max {max(rm):.4f}, mean {np.mean(rm):.4f} +/- {np.std(rm, ddof=1):.4f})")
