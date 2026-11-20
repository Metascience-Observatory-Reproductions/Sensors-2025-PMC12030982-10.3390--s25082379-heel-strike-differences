"""Overlay the generated values on Figure 7b of the article PDF (PDF page 16).

Top: the figure as published.  Bottom: the same crop with
  - every dot that replay.py reproduces circled in red,
  - the generated value (mu + sigma * z of MATLAB rng(0); randn, draws 760-778) drawn as a cross
    at the dot's own x position and the y position of the generated value (compare.csv),
  - the other plotted dots of the figure (not reproduced) circled in grey,
  - the reproduced group labelled with its stream positions and constants.
Also writes a close-up of the reproduced region.

Writes overlays/figure_7_overlay.png and overlays/figure_7_zoom_participant3.png.
Needs PyMuPDF, NumPy and matplotlib; the article PDF in sources/.  Run replay.py first
(it writes compare.csv); this script only reads compare.csv and the points CSV.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = next((HERE / "sources").glob("*.pdf"))
POINTS = HERE / "Sensors-2025-PMC12030982-10.3390--s25082379-heel-strike-differences.csv"
AXIS = HERE / "figure7b_axis.csv"
OUT = HERE / "overlays"
PAGE = 16               # PDF page of Figure 7
ZOOM = 6                # render scale (pixels per PDF pt)
TOL = 1e-3              # replay.py: reproduced when |published - generated| <= 0.001 pt
RED = "#d62728"
GREY = "0.5"
LABEL = "draws 760-778\n0.002463 + 0.027021 z (s)"
TITLE = "Figure 7b: {n} of {m} dots reproduced by MATLAB rng(0); randn()"


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def load():
    key = lambda r: (r["Trial"], r["Participant"], r["Heel Strike Number"])
    comp = {key(r): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    rows = []
    for r in csv.DictReader(open(POINTS)):
        c = comp.get(key(r))
        row = {"x": float(r["x (PDF pt)"]), "y": float(r["y (PDF pt)"]), "ok": False}
        if c is not None:
            diff = abs(float(c["y (PDF pt)_published"]) - float(c["y (PDF pt)_generated"]))
            row.update(ok=diff <= TOL, y_gen=float(c["y (PDF pt)_generated"]), diff=diff)
        rows.append(row)
    return rows


def seconds_per_pt():
    ticks = [(float(r["value (s)"]), float(r["position (PDF pt)"]))
             for r in csv.DictReader(open(AXIS)) if r["item"] == "y tick"]
    return abs(np.polyfit([y for _, y in ticks], [v for v, _ in ticks], 1)[0])


def draw_markers(ax, rows, ring_s, cross_s, lw):
    sim = [r for r in rows if r["ok"]]
    other = [r for r in rows if not r["ok"]]
    ax.scatter([r["x"] for r in other], [r["y"] for r in other], s=ring_s, facecolors="none",
               edgecolors=GREY, linewidths=lw)
    ax.scatter([r["x"] for r in sim], [r["y"] for r in sim], s=ring_s, facecolors="none",
               edgecolors=RED, linewidths=lw * 1.2)
    ax.scatter([r["x"] for r in sim], [r["y_gen"] for r in sim], s=cross_s, marker="+",
               color="black", linewidths=lw)


def legend(fig, ncol=3, fs=8):
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value (mean + sd z)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec=GREY, label="published dot, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=ncol, fontsize=fs, frameon=False)


def main():
    OUT.mkdir(exist_ok=True)
    rows = load()
    sim = [r for r in rows if r["ok"]]
    maxdiff = max(r["diff"] for r in sim)
    maxdiff_s = maxdiff * seconds_per_pt()
    note = f"max |published - generated| in this figure: {maxdiff:.4f} pt ({maxdiff_s:.6f} s)"
    page = fitz.open(PDF)[PAGE - 1]

    # ---- whole panel (b): axes, tick labels, legend, trial labels, x-axis title
    clip = fitz.Rect(28, 232, 552, 382)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]
    w_in = 12.0
    h_panel = w_in * clip.height / clip.width
    fig, axes = plt.subplots(2, 1, figsize=(w_in, 2 * h_panel + 1.1), dpi=200)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 7b as published", fontsize=11)
    axes[1].set_title(TITLE.format(n=len(sim), m=len(rows)), fontsize=11)
    draw_markers(axes[1], rows, ring_s=28, cross_s=14, lw=0.8)
    xs = [r["x"] for r in sim]
    axes[1].annotate(LABEL, ((min(xs) + max(xs)) / 2 + 20, 246), ha="center", va="top", fontsize=6.5,
                     color=RED, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=RED, lw=0.5, alpha=0.9))
    legend(fig)
    fig.text(0.5, 0.045, note, ha="center", fontsize=8, color="0.3")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.95, bottom=0.095, hspace=0.12)
    fig.savefig(OUT / "figure_7_overlay.png")
    plt.close(fig)

    # ---- close-up of the reproduced region (Participant 3, T3 heel strike 2 to T6 heel strike 5)
    ys = [r["y"] for r in sim] + [r["y_gen"] for r in sim]
    zc = fitz.Rect(min(xs) - 12, min(ys) - 10, max(xs) + 12, max(ys) + 10)
    zimg = render(page, zc)
    in_zoom = [r for r in rows if zc.x0 <= r["x"] <= zc.x1 and zc.y0 <= r["y"] <= zc.y1]
    wz = 12.0
    hz = wz * zc.height / zc.width
    fz, axz = plt.subplots(figsize=(wz, hz + 1.0), dpi=200)
    axz.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    draw_markers(axz, in_zoom, ring_s=70, cross_s=40, lw=0.8)
    axz.set_xlim(zc.x0, zc.x1)
    axz.set_ylim(zc.y1, zc.y0)
    axz.axis("off")
    axz.set_title("Figure 7b close-up, Participant 3: red ring = published dot, black + = generated value "
                  "(draws 760-778, 0.002463 + 0.027021 z)", fontsize=8.5)
    legend(fz, fs=7.5)
    fz.subplots_adjust(left=0.005, right=0.995, top=0.94, bottom=0.07)
    fz.savefig(OUT / "figure_7_zoom_participant3.png")
    plt.close(fz)
    print("reproduced", len(sim), "of", len(rows), "; max diff", maxdiff)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
