"""Consistency checks that need no random-number generator.

Reads the dots of Figure 6b (Sensors-...-inertia-error-scatter.csv), the drawn median and
5%-95% lines (figure_lines.csv) and the Figure 6a markers (figure6a_markers.csv), all written by
extract_figure_points.py, and compares them with Table 5 and the text of the paper.

Run:  python checks.py
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Sensors-2026-PMC13862094-10.3390--s26237581-inertia-error-scatter.csv"
LEVELS = (20, 40, 60, 80)

# Table 5 of the paper, as printed
TABLE5 = {  # level: (Heq, Hraw mean, Hcomp mean, MAPEraw, MAPEcomp, P95comp)
    20: (3.921, 4.618, 4.015, 17.84, 2.44, 5.10),
    40: (2.941, 3.500, 3.055, 19.01, 3.88, 6.25),
    60: (1.961, 2.600, 1.865, 32.61, 4.90, 7.53),
    80: (0.980, 1.150, 1.062, 17.31, 8.37, 11.16),
}
# Section 6.3.3: "reductions in the measurement-chain MAPE of 86.32%, 79.59%, 84.97%, and 51.65%"
REDUCTION = {20: 86.32, 40: 79.59, 60: 84.97, 80: 51.65}

rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
E = {lv: np.array([float(r["signed_error_pct"]) for r in rows if int(r["level_pct"]) == lv]) for lv in LEVELS}
X = {lv: np.array([float(r["x_axis"]) for r in rows if int(r["level_pct"]) == lv]) for lv in LEVELS}
lines = {(int(r["level_pct"]), r["line"]): (float(r["low_pct"]), float(r["high_pct"]))
         for r in csv.DictReader(open(HERE / "figure_lines.csv", encoding="utf-8"))}
marks = {(int(r["level_pct"]), r["series"]): float(r["equivalent_inertia_s"])
         for r in csv.DictReader(open(HERE / "figure6a_markers.csv", encoding="utf-8"))}

n = 0


def obs(text):
    global n
    n += 1
    print(f"\n{n}. {text}")


obs("Number of dots per level in Figure 6b (caption: '200 trials/level').")
for lv in LEVELS:
    print(f"   {lv} %: {len(E[lv])} dots")

obs("Table 5's compensated columns recomputed from the 200 plotted dots of each level "
    "(mean signed error vs 100*(Hcomp/Heq - 1); MAPEcomp = mean |e|; P95comp = 95th percentile of |e|, "
    "NumPy default linear interpolation).")
agree = 0
for lv in LEVELS:
    heq, hraw, hcomp, mraw, mcomp, p95 = TABLE5[lv]
    e = E[lv]
    mean_t = 100 * (hcomp / heq - 1)
    mape, q95 = np.abs(e).mean(), np.percentile(np.abs(e), 95)
    ok = round(mape, 2) == mcomp and round(q95, 2) == p95
    agree += ok
    print(f"   {lv} %: mean of dots {e.mean():.5f} vs 100*(Hcomp/Heq-1) = {mean_t:.5f} "
          f"(difference {e.mean() - mean_t:+.1e}); MAPE {mape:.4f} -> {mape:.2f} (Table 5: {mcomp:.2f}); "
          f"P95 {q95:.4f} -> {q95:.2f} (Table 5: {p95:.2f}); negative dots: {(e < 0).sum()}")
print(f"   {agree} of 4 levels: MAPEcomp and P95comp of Table 5 equal the dots' values to the printed 2 decimals")

obs("Drawn median and 5%-95% range lines of Figure 6b vs the same statistics of the plotted dots.")
for lv in LEVELS:
    med = lines[(lv, "median")][0]
    lo, hi = lines[(lv, "5%-95% range")]
    q5, q95 = np.percentile(E[lv], [5, 95])
    print(f"   {lv} %: median line {med:.4f} vs {np.median(E[lv]):.4f}; range line {lo:.4f} to {hi:.4f} "
          f"vs 5th/95th percentile {q5:.4f} to {q95:.4f}")

obs("Section 6.3.3's MAPE reductions recomputed as 1 - MAPEcomp/MAPEraw from Table 5.")
for lv in LEVELS:
    r = 100 * (1 - TABLE5[lv][4] / TABLE5[lv][3])
    print(f"   {lv} %: {r:.2f} % (text: {REDUCTION[lv]:.2f} %)")

obs("Figure 6a markers (read off panel (a)'s axis) vs Table 5.")
for lv in LEVELS:
    heq, hraw, hcomp = TABLE5[lv][:3]
    print(f"   {lv} %: Reference {marks[(lv, 'Reference Heq')]:.4f} (Table 5 {heq:.3f}); "
          f"Uncompensated {marks[(lv, 'Uncompensated')]:.4f} ({hraw:.3f}); "
          f"Dynamic compensation {marks[(lv, 'Dynamic compensation')]:.4f} ({hcomp:.3f})")

obs("Spread of the dots: sample SD of each level (n - 1). The generator recipe scales the draws by "
    "1.40, 1.55, 1.70 and 1.90 (replay.py); the sample SDs differ from these because 200 draws do not "
    "have SD exactly 1.")
for lv in LEVELS:
    print(f"   {lv} %: SD {E[lv].std(ddof=1):.4f} %, min {E[lv].min():.4f}, max {E[lv].max():.4f}")

obs("Horizontal positions of the dots (plot jitter): x - level, sorted, vs linspace(-2.24, 2.24, 200) "
    "rounded to 2 decimals.")
grid = np.round(np.linspace(-2.24, 2.24, 200), 2)
for lv in LEVELS:
    off = np.sort(np.round(X[lv] - lv, 2))
    print(f"   {lv} %: largest difference {np.abs(off - grid).max():.2e}; "
          f"{len(set(off))} distinct offsets")

obs("Uncompensated errors: Table 5's MAPEraw vs |100*(Hraw/Heq - 1)| (the per-trial uncompensated "
    "errors are not plotted, so they cannot be checked against a generator).")
for lv in LEVELS:
    heq, hraw, _, mraw = TABLE5[lv][:4]
    lo, hi = sorted(abs(100 * ((hraw + d) / heq - 1)) for d in (-0.0005, 0.0005))
    print(f"   {lv} %: |mean error| {abs(100 * (hraw / heq - 1)):.2f} % (range {lo:.2f}-{hi:.2f} % allowing for "
          f"the rounding of Hraw to 3 decimals), MAPEraw {mraw:.2f} %")

obs("Dots hidden in the published Figure 6b: the panel's white legend box is drawn after the dots "
    "and covers those that fall inside it.")
ax_rows = {r["axis"]: float(r["pt"]) for r in csv.DictReader(open(HERE / "axes.csv", encoding="utf-8"))
           if r["axis"].startswith("legend_box")}
for lv in LEVELS:
    pts = [(float(r["x_pt"]), float(r["y_pt"]), float(r["signed_error_pct"])) for r in rows
           if int(r["level_pct"]) == lv]
    hid = [p for p in pts if ax_rows["legend_box_x0"] <= p[0] <= ax_rows["legend_box_x1"]
           and ax_rows["legend_box_y0"] <= p[1] <= ax_rows["legend_box_y1"]]
    if hid:
        print(f"   {lv} %: {len(hid)} dots under the legend box (signed error {min(h[2] for h in hid):.2f} "
              f"to {max(h[2] for h in hid):.2f} %); they are in the PDF and are counted in replay.py")
    else:
        print(f"   {lv} %: none")
