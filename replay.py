"""Regenerate the 800 "Individual trials" dots of Figure 6b with NumPy and compare them with the
dots read from the article PDF (Sensors-...-inertia-error-scatter.csv, written by
extract_figure_points.py).

Recipe (NumPy legacy RandomState, whose stream has not changed between NumPy versions):
  L = linspace(-2.24, 2.24, 200)
  20 % level: RandomState(101):  z = standard_normal(200)
  40 % level: RandomState(140):  permutation(L) = x offsets of the 20 % dots, then z = standard_normal(200)
  60 % level: RandomState(280):  permutation(L) = x offsets of the 40 % dots, then z = standard_normal(200)
  80 % level: RandomState(420):  permutation(L) = x offsets of the 60 % dots, then z = standard_normal(200)
              RandomState(560):  permutation(L) = x offsets of the 80 % dots
  signed error (%) = 100 * (Hcomp / Heq - 1) + SD * (z - mean(z)),  Heq and Hcomp from Table 5,
  SD = 1.40, 1.55, 1.70, 1.90 %.
  x position = level + offset, rounded to 2 decimals.

A dot counts as reproduced when |published - generated| <= 0.001 % on the y axis (about 0.004 pt
on the page) and <= 0.001 on the x axis. Writes compare.csv; exits 1 on any mismatch.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Sensors-2026-PMC13862094-10.3390--s26237581-inertia-error-scatter.csv"
TOL_Y = 0.001     # % (signed inertia error axis)
TOL_X = 0.001     # renewable-penetration axis units

LEVELS = (20, 40, 60, 80)
H_EQ = {20: 3.921, 40: 2.941, 60: 1.961, 80: 0.980}      # Table 5, reference Heq (s)
H_COMP = {20: 4.015, 40: 3.055, 60: 1.865, 80: 1.062}    # Table 5, mean compensated estimate (s)
SD = {20: 1.40, 40: 1.55, 60: 1.70, 80: 1.90}            # spread of the dots (%)
Y_SEED = {20: (101, False), 40: (140, True), 60: (280, True), 80: (420, True)}   # (seed, permutation first)
X_SEED = {20: 140, 40: 280, 60: 420, 80: 560}
OFFSETS = np.linspace(-2.24, 2.24, 200)


def generate():
    err, x, info = {}, {}, {}
    for lv in LEVELS:
        seed, perm_first = Y_SEED[lv]
        rs = np.random.RandomState(seed)
        if perm_first:
            rs.permutation(OFFSETS)
        z = rs.standard_normal(200)
        target = 100 * (H_COMP[lv] / H_EQ[lv] - 1)
        err[lv] = target + SD[lv] * (z - z.mean())
        info[lv] = (seed, perm_first, target)
        x[lv] = np.round(lv + np.random.RandomState(X_SEED[lv]).permutation(OFFSETS), 2)
    return err, x, info


def fmt(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    err, x, info = generate()
    rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
    out, ok_y, ok_x, worst_y, worst_x = [], {}, {}, 0.0, 0.0
    for r in rows:
        lv, i = int(r["level_pct"]), int(r["dot"]) - 1
        py, px = float(r["signed_error_pct"]), float(r["x_axis"])
        gy, gx = float(err[lv][i]), float(x[lv][i])
        dy, dx = py - gy, px - gx
        worst_y, worst_x = max(worst_y, abs(dy)), max(worst_x, abs(dx))
        ok_y[lv] = ok_y.get(lv, 0) + (abs(dy) <= TOL_Y)
        ok_x[lv] = ok_x.get(lv, 0) + (abs(dx) <= TOL_X)
        out.append({"level_pct": lv, "dot": i + 1, "draw_order": r["draw_order"],
                    "signed_error_published": r["signed_error_pct"], "signed_error_generated": repr(gy),
                    "signed_error_diff": fmt(dy),
                    "x_published": r["x_axis"], "x_generated": repr(gx), "x_diff": fmt(dx)})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for lv in LEVELS:
        seed, perm_first, target = info[lv]
        draws = "after permutation(200), standard_normal(200)" if perm_first else "standard_normal(200)"
        print(f"{lv} % level: RandomState({seed}) {draws}; {target:.4f} + {SD[lv]:.2f} * (z - mean z): "
              f"{ok_y[lv]} of 200 dots reproduced; x positions from RandomState({X_SEED[lv]}): {ok_x[lv]} of 200")
    ny, nx, n = sum(ok_y.values()), sum(ok_x.values()), len(out)
    print(f"largest |published - generated|: {worst_y:.2e} % (y), {worst_x:.2e} (x)")
    print(f"x positions (plot jitter): {nx} of {n} reproduced")
    print(f"{ny} of {n} Figure 6b signed-error dots reproduced (within {TOL_Y} %)")
    sys.exit(0 if ny == n and nx == n else 1)


if __name__ == "__main__":
    main()
