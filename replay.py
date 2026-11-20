"""Regenerate 19 plotted points of Figure 7b with NumPy only.

Figure 7b of Marinou, Kourouma & Mombaur (Sensors 2025, 25(8), 2379) plots, for three participants,
the difference (s) between marker-derived and insole heel strikes: 6 trials x 5 heel strikes each.
The 19 points of Participant 3 from trial T3, heel strike 2, to trial T6, heel strike 5 (the last 19
of that participant's 30) are reproduced by

    rng(0);  z = randn(779, 1);          % MATLAB default stream
    difference_s = MU + SIGMA * z(761:779)

where MU and SIGMA are the mean and standard deviation (n - 1) of the 71 other plotted differences
(Participants 1 and 2 and the first 11 points of Participant 3); no parameter is fitted.

mapped to the page with the figure's own y axis (y_pt = A + B * difference_s, from the five labelled
tick marks).  The published values are the marker positions stored in the PDF (PDF points,
read by extract_figure7b.py), so the comparison is to PDF coordinate precision, not to printed digits.

MATLAB's randn (Marsaglia-Tsang ziggurat on the Mersenne Twister, rng('default') = seed 5489) is
rebuilt from the raw MT19937 words that NumPy's RandomState(5489) produces.
Writes compare.csv and exits non-zero unless all 19 coordinates are within TOL points.
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = HERE.name
TOL = 1e-3            # PDF points: coordinate precision of the publisher's PDF (see README)
OFFSET = 760          # stream position (0-based) of the first reproduced point
FIRST_P3 = 11         # index within Participant 3's 30 points (T1..T6, 5 strikes each)


# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# ---------------------------------------------------------------- published values and axis map
published = list(csv.DictReader(open(HERE / f"{NAME}.csv")))
ticks = np.array([(float(r["value (s)"]), float(r["position (PDF pt)"]))
                  for r in csv.DictReader(open(HERE / "figure7b_axis.csv")) if r["item"] == "y tick"])
B, A = np.polyfit(ticks[:, 0], ticks[:, 1], 1)          # y_pt = A + B * difference_s (least squares on the 5 ticks)

def main():
    p3 = [r for r in published if r["Participant"] == "3"]
    assert len(p3) == 30
    rows = p3[FIRST_P3:]                                    # T3 strike 2 ... T6 strike 5
    others = [r for r in published if r["Participant"] != "3"] + p3[:FIRST_P3]
    d71 = (np.array([float(r["y (PDF pt)"]) for r in others]) - A) / B     # the 71 other differences, seconds
    MU, SIGMA = d71.mean(), d71.std(ddof=1)
    z = matlab_randn(OFFSET + len(rows))[OFFSET:]
    diff_s = MU + SIGMA * z                                  # generated differences, seconds
    gen = A + B * diff_s                                     # generated y-coordinate, PDF points
    
    out, n_ok, worst = [], 0, 0.0
    for r, zi, ds, g in zip(rows, z, diff_s, gen):
        pub = float(r["y (PDF pt)"])
        d = pub - g
        n_ok += abs(d) <= TOL
        worst = max(worst, abs(d))
        out.append([r["Trial"], r["Participant"], r["Heel Strike Number"], repr(pub), repr(float(g)),
                    "0" if d == 0 else f"{d:.2e}", repr(float(zi)), repr(float(ds)), r["Difference (s)"]])
    
    with open(HERE / "compare.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Trial", "Participant", "Heel Strike Number", "y (PDF pt)_published", "y (PDF pt)_generated",
                    "y (PDF pt)_diff", "z (randn draw)", "Difference (s)_generated", "Difference (s)_read from axis"])
        w.writerows(out)
    
    print(f"Participant 3, T3 strike 2 to T6 strike 5: {n_ok} of {len(rows)} marker y-coordinates within {TOL} pt "
          f"(largest difference {worst:.2e} pt); mean {MU:.7f} s and SD {SIGMA:.7f} s of the 71 other plotted differences, no fitted parameter")
    print(f"{n_ok} of {len(rows)} plotted marker coordinates reproduced within {TOL} pt (PDF coordinate precision)")
    sys.exit(0 if n_ok == len(rows) else 1)


if __name__ == "__main__":
    main()
