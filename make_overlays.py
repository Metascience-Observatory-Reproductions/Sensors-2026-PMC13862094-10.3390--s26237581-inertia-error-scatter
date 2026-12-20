"""Overlay the generated values on Figure 6b of the article PDF.

Left: Figure 6b as published. Right: the same crop with
  - every dot that replay.py reproduces circled in red,
  - the generated value drawn as a black + at the dot's own x position and at the y position of
    the generated value (converted to the page with the same tick calibration as
    extract_figure_points.py, from axes.csv),
  - dots that are not reproduced circled in grey (there are none),
  - each level labelled with its seed, stream positions and constants.

Writes overlays/figure_6_overlay.png. Needs PyMuPDF, NumPy and matplotlib, and the article PDF in
sources/. Run extract_figure_points.py and replay.py first (replay.py writes compare.csv).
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
PDF = HERE / "sources" / "10.3390--s26237581.pdf"
DOTS = HERE / "Sensors-2026-PMC13862094-10.3390--s26237581-inertia-error-scatter.csv"
OUT = HERE / "overlays"
ZOOM = 6          # render scale (pixels per pt)
PAGE = 18
CLIP = fitz.Rect(349, 558, 562, 714)   # panel (b) with its title, axes, legend and axis labels
TOL_Y = 0.001     # same tolerance as replay.py (%)

LABELS = {  # level -> (label, place the label above (True) or below the group)
    20: ("seed 101, draws 0-199\n2.3973 + 1.40 (z - mean z)", False),
    40: ("seed 140, after permutation,\ndraws 0-199\n3.8762 + 1.55 (z - mean z)", False),
    60: ("seed 280, after permutation,\ndraws 0-199\n-4.8955 + 1.70 (z - mean z)", True),
    80: ("seed 420, after permutation,\ndraws 0-199\n8.3673 + 1.90 (z - mean z)", False),
}


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    ticks = [(float(r["pt"]), float(r["tick_label"])) for r in csv.DictReader(open(HERE / "axes.csv"))
             if r["axis"] == "y"]
    b, a = np.polyfit([t[0] for t in ticks], [t[1] for t in ticks], 1)   # value = a + b * y_pt
    gen = {(r["level_pct"], r["dot"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    d = []
    for r in csv.DictReader(open(DOTS)):
        g = gen[(r["level_pct"], r["dot"])]
        gv = float(g["signed_error_generated"])
        d.append({"level": int(r["level_pct"]), "x": float(r["x_pt"]), "y": float(r["y_pt"]),
                  "y_gen": (gv - a) / b, "diff": float(r["signed_error_pct"]) - gv})
    for r in d:
        r["ok"] = abs(r["diff"]) <= TOL_Y
    sim = [r for r in d if r["ok"]]
    other = [r for r in d if not r["ok"]]

    page = fitz.open(PDF)[PAGE - 1]
    img = render(page, CLIP)
    ext = [CLIP.x0, CLIP.x1, CLIP.y1, CLIP.y0]
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.2), dpi=150)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(CLIP.x0, CLIP.x1)
        ax.set_ylim(CLIP.y1, CLIP.y0)
        ax.axis("off")
    axes[0].set_title("Figure 6b as published", fontsize=11)
    axes[1].set_title(f"Figure 6b: {len(sim)} of {len(d)} dots reproduced by NumPy RandomState "
                      f"standard_normal()\n(seeds 101, 140, 280, 420)", fontsize=10)
    ax = axes[1]
    xy = lambda rows, k="y": ([r["x"] for r in rows], [r[k] for r in rows])
    if other:
        ax.scatter(*xy(other), s=14, facecolors="none", edgecolors="0.55", linewidths=0.4)
    ax.scatter(*xy(sim), s=14, facecolors="none", edgecolors="#d62728", linewidths=0.35)
    ax.scatter(*xy(sim, "y_gen"), s=5, marker="+", color="black", linewidths=0.3)
    for lv, (label, above) in LABELS.items():
        col = [r for r in sim if r["level"] == lv]
        xc = np.mean([r["x"] for r in col])
        if above:
            pos, va = min(r["y"] for r in col) - 2, "bottom"
        else:
            pos, va = max(r["y"] for r in col) + 2, "top"
        ax.annotate(label, (xc, pos), ha="center", va=va, fontsize=6, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#d62728", lw=0.4, alpha=0.85))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published dot, not reproduced (none)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=9, frameon=False)
    fig.text(0.5, 0.055, f"max |published - generated| in this figure: {max(abs(r['diff']) for r in d):.1e} % "
             f"(signed inertia error axis)", ha="center", fontsize=8, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.11, wspace=0.03)
    fig.savefig(OUT / "figure_6_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
