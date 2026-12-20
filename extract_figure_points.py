"""Read the plotted dots of Figure 6b out of the article PDF and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3390--s26237581.pdf (open access, CC BY 4.0; not redistributed with this repository;
https://pmc-oa-opendata.s3.amazonaws.com/PMC13862094.1/PMC13862094.1.pdf).

Figure 6b (PDF page 18) is a strip plot: for each renewable penetration level (20, 40, 60, 80 %)
200 semi-transparent filled circles ("Individual trials"), a vertical 5%-95% range line and a
short horizontal median line. Every dot is a filled circle (four Bezier curves, 1.3 pt wide); its
centre is the centre of its bounding box. Dots are kept in the order in which the PDF draws them.

The y axis is calibrated from the panel's own horizontal grid lines, which sit at the labelled
ticks -10, 0 and 10 (each grid line's y equals the centre of its label's text line within 1 pt):
value = a + b * y_pt, fitted by least squares over the three ticks. The x axis (20, 40, 60, 80)
is calibrated from the vertical grid lines at the labelled x ticks.

Writes:
  Sensors-...-inertia-error-scatter.csv  one row per dot: level, dot number (drawing order),
                                         PDF x and y (pt), x and y in axis units
  axes.csv                               the tick lines used for the calibration
  figure_lines.csv                       the drawn 5%-95% range lines and median lines, in axis units
  figure6a_markers.csv                   the 12 markers of Figure 6a (reference Heq, uncompensated and
                                         compensated mean estimates), read off panel (a)'s own axis

Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s26237581.pdf"
NAME = "Sensors-2026-PMC13862094-10.3390--s26237581-inertia-error-scatter"
OUT = HERE / f"{NAME}.csv"
AXES = HERE / "axes.csv"
LINES = HERE / "figure_lines.csv"
MARKERS = HERE / "figure6a_markers.csv"
PAGE = 18
PANEL_X0 = 380.0          # panel (b) lies right of this page x (panel (a) is left of it)
LEVELS = (20, 40, 60, 80)


def label_number(s):
    s = s.replace("\u2212", "-")
    return float(s) if re.fullmatch(r"-?\d+(\.\d+)?", s) else None


def axis_calibration(page, drawings, panel="b"):
    """Grid lines of panel (b) (or (a)) paired with their numeric tick labels."""
    right = panel == "b"
    lo, hi = (PANEL_X0 - 15, 600) if right else (150, PANEL_X0 - 15)
    words = [w for w in page.get_text("words") if lo < w[0] < hi and 560 < w[1] < 700]
    hs, vs = set(), set()
    for d in drawings:
        if d.get("type") != "s" or (d["rect"].x0 < PANEL_X0) == right:
            continue
        for it in d["items"]:
            if it[0] != "l":
                continue
            p, q = it[1], it[2]
            if abs(p.y - q.y) < 1e-6 and abs(p.x - q.x) > 100:      # horizontal grid line
                hs.add(round(p.y, 4))
            if abs(p.x - q.x) < 1e-6 and abs(p.y - q.y) > 90:       # vertical grid line
                vs.add(round(p.x, 4))
    yt, xt = [], []
    for y in sorted(hs):
        lab = [label_number(w[4]) for w in words if abs((w[1] + w[3]) / 2 - y) < 3
               and min(abs(w[2] - x0) for x0 in vs) < 15]
        lab = [v for v in lab if v is not None]
        if lab:
            yt.append((y, lab[0]))
    for x in sorted(vs):
        lab = [label_number(w[4]) for w in words if abs((w[0] + w[2]) / 2 - x) < 3 and w[1] > 686]
        lab = [v for v in lab if v is not None]
        if lab:
            xt.append((x, lab[0]))
    return yt, xt


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    drawings = page.get_drawings(extended=True)
    yt, xt = axis_calibration(page, drawings)
    by, ay = np.polyfit([t[0] for t in yt], [t[1] for t in yt], 1)
    bx, ax = np.polyfit([t[0] for t in xt], [t[1] for t in xt], 1)
    ry = max(abs(ay + by * t[0] - t[1]) for t in yt)
    rx = max(abs(ax + bx * t[0] - t[1]) for t in xt)
    print(f"y axis: {len(yt)} ticks {[t[1] for t in yt]}, value = {ay:.6f} + {by:.7f} * y_pt "
          f"({-1 / by:.5f} pt per %), largest tick residual {ry:.2e}")
    print(f"x axis: {len(xt)} ticks {[t[1] for t in xt]}, value = {ax:.6f} + {bx:.7f} * x_pt, "
          f"largest tick residual {rx:.2e}")

    dots, lines = [], []
    order = 0
    for d in drawings:
        if d.get("type") in ("clip", "group"):
            continue
        order += 1
        r = d["rect"]
        if r.x0 < PANEL_X0:
            continue
        ops = [it[0] for it in d["items"]]
        if d["type"] == "fs" and ops == ["c"] * 4 and r.width < 2 and d.get("fill_opacity", 1) < 1:
            dots.append({"order": order, "x": (r.x0 + r.x1) / 2, "y": (r.y0 + r.y1) / 2})
        elif d["type"] == "s" and ops == ["l"] and r.width == 0 and 10 < r.height < 40:
            lines.append(("5%-95% range", r.x0, r.y1, r.y0))        # low end = larger page y
        elif d["type"] == "s" and ops == ["l"] and r.height == 0 and 9 < r.width < 10:
            lines.append(("median", (r.x0 + r.x1) / 2, r.y0, r.y0))

    # the legend dot ("Individual trials") stands alone at the top left of the panel
    rows = []
    for lv in LEVELS:
        xc = (lv - ax) / bx
        grp = [d for d in dots if abs(d["x"] - xc) < 8 and d["y"] > 595]
        grp.sort(key=lambda d: d["order"])
        for i, d in enumerate(grp, 1):
            rows.append({"level_pct": lv, "dot": i, "draw_order": d["order"],
                         "x_pt": repr(d["x"]), "y_pt": repr(d["y"]),
                         "x_axis": f"{ax + bx * d['x']:.6f}",
                         "signed_error_pct": f"{ay + by * d['y']:.7f}"})
        print(f"{lv}% level: {len(grp)} dots")
    legend = [d for d in dots if not any(abs(d["x"] - (lv - ax) / bx) < 8 and d["y"] > 595 for lv in LEVELS)]
    print(f"not exported: {len(legend)} legend dot(s) at y < 595 pt")

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["axis", "pt", "tick_label"])
        for t in yt:
            w.writerow(["y", repr(t[0]), f"{t[1]:g}"])
        for t in xt:
            w.writerow(["x", repr(t[0]), f"{t[1]:g}"])
        # the white legend box of panel (b), drawn after the dots (dots under it are hidden)
        box = [d["rect"] for d in drawings if d.get("type") == "f" and d["rect"].x0 > PANEL_X0
               and d.get("fill") == (1.0, 1.0, 1.0) and d["rect"].width > 50]
        for name, v in zip(("legend_box_x0", "legend_box_y0", "legend_box_x1", "legend_box_y1"), box[0]):
            w.writerow([name, repr(v), ""])
    with open(LINES, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["level_pct", "line", "low_pct", "high_pct"])
        for kind, x, ylo, yhi in sorted(lines, key=lambda t: (t[1], t[0])):
            lv = int(round(ax + bx * x))
            if lv not in LEVELS or abs(ax + bx * x - lv) > 0.05:    # the legend's sample lines
                continue
            w.writerow([lv, kind, f"{ay + by * ylo:.4f}", f"{ay + by * yhi:.4f}"])
    # Figure 6a: circle = Reference Heq, square = Uncompensated, triangle = Dynamic compensation
    ya, xa = axis_calibration(page, drawings, panel="a")
    bya, aya = np.polyfit([t[0] for t in ya], [t[1] for t in ya], 1)
    bxa, axa = np.polyfit([t[0] for t in xa], [t[1] for t in xa], 1)
    print(f"Figure 6a: y ticks {[t[1] for t in ya]}, x ticks {[t[1] for t in xa]}")
    kinds = {"cccc": "Reference Heq", "re": "Uncompensated", "lll": "Dynamic compensation"}
    marks = []
    for d in drawings:
        if d.get("type") != "fs":
            continue
        r = d["rect"]
        ops = "".join(it[0] for it in d.get("items", []))
        if d.get("type") != "fs" or r.x0 > PANEL_X0 or ops not in kinds or not 3 < r.width < 4.5:
            continue
        xv = axa + bxa * (r.x0 + r.x1) / 2
        if abs(xv - round(xv)) > 0.05 or int(round(xv)) not in LEVELS:      # legend keys
            continue
        # a triangle's centre: mean of its three corners
        yc = (np.mean([it[1].y for it in d["items"]]) if ops == "lll" else (r.y0 + r.y1) / 2)
        marks.append((int(round(xv)), kinds[ops], aya + bya * yc))
    with open(MARKERS, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["level_pct", "series", "equivalent_inertia_s"])
        for m in sorted(marks):
            w.writerow([m[0], m[1], f"{m[2]:.4f}"])
    print(f"wrote {OUT.name}: {len(rows)} dots; wrote {AXES.name}, {LINES.name}, {MARKERS.name} ({len(marks)} markers)")


if __name__ == "__main__":
    main()
