"""Read the plotted points of Figure 7b out of the article PDF (vector marker positions).

Usage:  python extract_figure7b.py [path/to/PMC12030982.1.pdf]      (needs PyMuPDF: pip install pymupdf)
        default path: sources/PMC12030982.1.pdf (open-access PDF from the PMC Open Access bucket,
        https://pmc-oa-opendata.s3.amazonaws.com/PMC12030982.1/PMC12030982.1.pdf)

Figure 7b is on PDF page 16: 6 trials x 5 heel strikes x 3 participants = 90 circles, drawn in the
order trial, participant, heel strike. Each circle is a filled disc in the participant's colour plus
a black outline. The script writes

  <repo name>.csv       Trial, Participant, Heel Strike Number, x and y of the marker centre (PDF
                        points, as stored in the PDF) and 'Difference (s)' read off the y axis
  figure7b_axis.csv     the five y-axis tick marks (value, position in PDF points) and the three
                        horizontal reference lines (Mean Difference, Limits of Agreement)
  figure7a_bars.csv     the 18 bars of the bar plot above it (Figure 7a): top of each bar and the
                        three y-axis ticks (0, 0.025, 0.05) in PDF points
"""
import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
PDF = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "sources" / "PMC12030982.1.pdf"
PAGE = 15                      # 0-based: PDF page 16
FILL = {(0.2, 0.6, 0.6): 1, (0.6, 0.7, 0.8): 2, (0.7, 0.8, 0.6): 3}   # fill colour -> participant
PANEL_Y = (237.0, 380.0)       # vertical extent of panel (b) on the page, PDF points

page = fitz.open(str(PDF))[PAGE]
markers, ticks, lines = [], [], []
for d in page.get_cdrawings(extended=True):
    if d.get("type") in ("clip", "group"):
        continue
    x0, y0, x1, y1 = d["rect"]
    if not (PANEL_Y[0] < y0 and y1 < PANEL_Y[1]):
        continue
    fill = tuple(round(c, 1) for c in d["fill"]) if d.get("fill") else None
    if fill in FILL and abs((x1 - x0) - 2.48) < 0.05 and abs((y1 - y0) - 2.48) < 0.05:
        markers.append((FILL[fill], (x0 + x1) / 2, (y0 + y1) / 2))
    elif d["items"][0][0] == "l" and len(d["items"]) == 1:
        (_, p, q) = d["items"][0]
        if abs(p[1] - q[1]) < 1e-6:
            if abs(p[0] - 58.6119) < 1e-3 and abs(q[0] - 63.4588) < 1e-3:       # y-axis tick marks
                ticks.append(p[1])
            elif (d.get("color") or (0, 0, 0))[2] > 0.6 and abs(abs(p[0] - q[0]) - (543.3541 - 58.6119)) < 0.01:
                lines.append(p[1])                                               # full-width purple lines

# drawing order: 90 data markers, then the three legend markers
data, legend = markers[:90], markers[90:]
assert len(data) == 90 and len(legend) == 3, (len(data), len(legend))
labels = sorted((w for w in page.get_text("words")
                 if w[0] < 58 and PANEL_Y[0] < w[1] < PANEL_Y[1] and w[4] in ("-0.1", "-0.05", "0", "0.05", "0.1")),
                key=lambda w: w[1])
ticks.sort()
assert len(ticks) == 5 and len(labels) == 5, (ticks, labels)
tick_rows = [(float(w[4]), y) for w, y in zip(labels, ticks)]        # top to bottom: 0.1 ... -0.1
n = len(tick_rows)
sy = sum(v for v, _ in tick_rows) / n
sp = sum(y for _, y in tick_rows) / n
B = sum((v - sy) * (y - sp) for v, y in tick_rows) / sum((v - sy) ** 2 for v, _ in tick_rows)
A = sp - B * sy                                      # y_pt = A + B * value

name = HERE.name
with open(HERE / f"{name}.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["Trial", "Participant", "Heel Strike Number", "x (PDF pt)", "y (PDF pt)", "Difference (s)"])
    for i, (part, x, y) in enumerate(data):
        trial, k = divmod(i, 15)
        w.writerow([f"T{trial + 1}", part, (k % 5) + 1, repr(x), repr(y), f"{(y - A) / B:.6f}"])
with open(HERE / "figure7b_axis.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["item", "value (s)", "position (PDF pt)"])
    for v, y in tick_rows:
        w.writerow(["y tick", v, repr(y)])
    for lab, y in zip(["Limits of Agreement (upper)", "Mean Difference", "Limits of Agreement (lower)"], sorted(lines)):
        w.writerow([lab, "", repr(y)])
print(f"wrote {len(data)} markers and {len(tick_rows)} ticks; axis map y_pt = {A:.4f} + {B:.4f} * Difference(s); "
      f"reference lines at {sorted(lines)}")

# ---- Figure 7a: bars (outline rectangles whose bottom edge is the zero line at y = 190.0746)
BASE = 190.0746
bars, ticks_a = [], []
for d in page.get_cdrawings(extended=True):
    if d.get("type") in ("clip", "group"):
        continue
    x0, y0, x1, y1 = d["rect"]
    if d.get("type") == "s" and abs(y1 - BASE) < 0.01 and abs((x1 - x0) - 14.4) < 0.1 and y0 > 70:
        bars.append((x0, y0))
    elif d["items"][0][0] == "l" and len(d["items"]) == 1 and abs(x0 - 60.0828) < 1e-3 and abs(x1 - 64.9238) < 1e-3 and y1 - y0 < 1e-6 and y0 < 200:
        ticks_a.append(y0)
assert len(bars) == 18 and len(ticks_a) == 3, (len(bars), len(ticks_a))
labels_a = sorted((w for w in page.get_text("words") if w[0] < 58 and 60 < w[1] < 200 and w[4] in ("0", "0.025", "0.05")),
                  key=lambda w: w[1])
with open(HERE / "figure7a_bars.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["item", "Trial", "Participant", "value (s)", "position (PDF pt)"])
    for (v_, y_) in zip([float(l[4]) for l in labels_a], sorted(ticks_a)):
        w.writerow(["y tick", "", "", v_, repr(y_)])
    order = sorted(bars, key=lambda b: b[0])
    # bars are grouped by trial (x0 steps of about 81 pt); inside a trial, participants 1-3 left to right
    for i, (x_, y_) in enumerate(order):
        w.writerow(["bar top", f"T{i // 3 + 1}", i % 3 + 1, "", repr(y_)])
print("wrote 18 bar tops")
