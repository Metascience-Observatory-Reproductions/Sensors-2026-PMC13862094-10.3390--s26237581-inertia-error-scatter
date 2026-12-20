# Reproducing data in "Equivalent Inertia Estimation Considering Instrument- Transformer Dynamic Errors in Renewable-Dominated Power Systems" with a random number generator

**Summary**

- All 800 "Individual trials" dots of Figure 6b (signed inertia error after DEC-HRWLS compensation, 200 per renewable-penetration level of 20, 40, 60 and 80 %) equal standard normal draws from NumPy's `RandomState` with seeds 101, 140, 280 and 420, centred on their own mean, scaled by 1.40, 1.55, 1.70 and 1.90, and shifted to the mean error implied by Table 5, `100 * (Hcomp/Heq - 1)`. The largest difference is 1.4e-05 % on an axis with ticks 10 % apart.
- The horizontal positions of the dots are a random permutation of 200 evenly spaced offsets, drawn from the same seeds (140, 280, 420) just before the next level's errors, and from seed 560.
- The paper presents the dots as "the trial-by-trial scatter" of "200 paired Monte Carlo trials" run through the DEC-HRWLS estimator (Section 6.3.2). It discloses random measurement noise and random calibration perturbations as simulation inputs; it does not say that the per-trial estimator errors were drawn from a normal distribution.
- Table 5's MAPEcomp and P95comp, the abstract's "2.44%–8.37%", and the median and 5%–95% lines drawn in Figure 6b all equal statistics of these generated dots.

## Paper

Junjie Liu, Wenbo Sun, Xiaodong Yin, Xiqiang Chang, Jian Liu, Jian Wang. "Equivalent Inertia Estimation Considering Instrument- Transformer Dynamic Errors in Renewable-Dominated Power Systems". *Sensors* 2026, 26(23), 7581. DOI [10.3390/s26237581](https://doi.org/10.3390/s26237581); Europe PMC [PMC13862094](https://europepmc.org/article/PMC/PMC13862094).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article PDF from the DOI link [https://doi.org/10.3390/s26237581](https://doi.org/10.3390/s26237581) (or the PMC copy, [https://pmc-oa-opendata.s3.amazonaws.com/PMC13862094.1/PMC13862094.1.pdf](https://pmc-oa-opendata.s3.amazonaws.com/PMC13862094.1/PMC13862094.1.pdf)) and go to page 18, Figure 6, panel (b) "Compensated-error distributions (200 trials/level)". The values are the y positions (Signed inertia error, %) of the 800 small blue dots labelled "Individual trials". They are vector graphics, so their positions can be read exactly. `Sensors-2026-PMC13862094-10.3390--s26237581-inertia-error-scatter.csv` in this repository lists every dot (level, drawing order, page coordinates, and both coordinates in axis units); `extract_figure_points.py` wrote it from the PDF, calibrating the axis on the panel's labelled grid lines at −10, 0 and 10 %.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13862094-10.3390--s26237581-inertia-error-scatter.git
   cd Sensors-2026-PMC13862094-10.3390--s26237581-inertia-error-scatter
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState`, whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   20 % level: RandomState(101) standard_normal(200); 2.3973 + 1.40 * (z - mean z): 200 of 200 dots reproduced; x positions from RandomState(140): 200 of 200
   40 % level: RandomState(140) after permutation(200), standard_normal(200); 3.8762 + 1.55 * (z - mean z): 200 of 200 dots reproduced; x positions from RandomState(280): 200 of 200
   60 % level: RandomState(280) after permutation(200), standard_normal(200); -4.8955 + 1.70 * (z - mean z): 200 of 200 dots reproduced; x positions from RandomState(420): 200 of 200
   80 % level: RandomState(420) after permutation(200), standard_normal(200); 8.3673 + 1.90 * (z - mean z): 200 of 200 dots reproduced; x positions from RandomState(560): 200 of 200
   largest |published - generated|: 1.38e-05 % (y), 5.00e-05 (x)
   x positions (plot jitter): 800 of 800 reproduced
   800 of 800 Figure 6b signed-error dots reproduced (within 0.001 %)
   ```
   Success is the last line `800 of 800 ...` and exit status 0. It writes `compare.csv` with the published value, the generated value and their difference for every dot, for both axes.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   rs = np.random.RandomState(101)                       # 20 % renewable penetration
   z = rs.standard_normal(200)
   e = 100 * (4.015 / 3.921 - 1) + 1.40 * (z - z.mean())  # signed inertia error, %
   print(np.round(e[:5], 4))
   ```
   prints `[6.1194 3.2092 3.6009 3.0351 3.2413]`. These are the first five dots the PDF draws in the 20 % column of Figure 6b, whose y positions read off the axis are 6.1194, 3.2092, 3.6009, 3.0351 and 3.2413 % (rows 1–5 of the CSV, `signed_error_pct`).

## Figure

Figure 6 caption: "Mean equivalent-inertia estimates and empirical distributions of compensated errors at different renewable penetration levels." The figure graphic in the PDF titles panel (b) "Compensated-error distributions (200 trials/level)", with the legend entries "Individual trials", "5%–95% range" and "Median".

Section 6.3.2 ("Monte Carlo Evaluation Across Renewable Penetration Levels"): "For each of the four renewable penetration levels, 200 paired Monte Carlo trials are executed with random measurement noise and ±10% random calibration perturbations." and "Figure 6b illustrates the trial-by-trial scatter, median, and 5%–95% quantile intervals of the signed relative errors after DEC-HRWLS compensation. The corresponding statistical indices are summarized in Table 5."

Table 5 is titled "Paired-trial equivalent-inertia results at four renewable penetration levels (200 trials per case)." The abstract reports that the method reduces "the MAPE across the penetration scenarios from 17.31%–32.61% to 2.44%–8.37%".

The paper describes the study as simulation-based: "only the 20% case uses full EMT simulation, whereas the 40%–80% cases use an anchored testbed" (Abstract). The DEC-HRWLS estimator (Section 5) applies fractional-delay alignment, inverse dynamic filtering, magnitude–phase correction and Huber-weighted robust least squares to the simulated waveforms. Data availability: "The original contributions presented in this study are included in the article; further inquiries can be directed to the corresponding author." No code is linked.

## Finding

```python
import csv

import numpy as np

# Table 5: reference equivalent inertia Heq and mean compensated estimate (s)
H_EQ = {20: 3.921, 40: 2.941, 60: 1.961, 80: 0.980}
H_COMP = {20: 4.015, 40: 3.055, 60: 1.865, 80: 1.062}
# spread of the signed errors at each renewable penetration level (%)
SD = {20: 1.40, 40: 1.55, 60: 1.70, 80: 1.90}
# horizontal offsets of the dots around each level
OFFSETS = np.linspace(-2.24, 2.24, 200)

errors = {}
x = {}

# 20 % level: signed errors
rs = np.random.RandomState(101)
z = rs.standard_normal(200)
errors[20] = 100 * (H_COMP[20] / H_EQ[20] - 1) + SD[20] * (z - z.mean())

# seed 140: x positions of the 20 % dots, then the 40 % signed errors
rs = np.random.RandomState(140)
x[20] = np.round(20 + rs.permutation(OFFSETS), 2)
z = rs.standard_normal(200)
errors[40] = 100 * (H_COMP[40] / H_EQ[40] - 1) + SD[40] * (z - z.mean())

# seed 280: x positions of the 40 % dots, then the 60 % signed errors
rs = np.random.RandomState(280)
x[40] = np.round(40 + rs.permutation(OFFSETS), 2)
z = rs.standard_normal(200)
errors[60] = 100 * (H_COMP[60] / H_EQ[60] - 1) + SD[60] * (z - z.mean())

# seed 420: x positions of the 60 % dots, then the 80 % signed errors
rs = np.random.RandomState(420)
x[60] = np.round(60 + rs.permutation(OFFSETS), 2)
z = rs.standard_normal(200)
errors[80] = 100 * (H_COMP[80] / H_EQ[80] - 1) + SD[80] * (z - z.mean())

# seed 560: x positions of the 80 % dots
rs = np.random.RandomState(560)
x[80] = np.round(80 + rs.permutation(OFFSETS), 2)

# Figure 6b, "Individual trials": one row per dot, in the order the PDF draws them
with open("figure6b_generated.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Renewable penetration (%)", "x position", "Signed inertia error (%)"])
    for level in (20, 40, 60, 80):
        for i in range(200):
            w.writerow([level, x[level][i], errors[level][i]])
```

- **Distribution.** Each level's 200 errors are 200 standard normal draws, minus their own mean, times 1.40, 1.55, 1.70 or 1.90, plus `100 * (Hcomp/Heq - 1)` computed from Table 5's printed values (2.3973, 3.8762, −4.8955 and 8.3673 %). So the mean of the dots equals the Table 5 mean error by construction; the spread constants are round numbers that increase with penetration.
- **Stream positions.** Seed 101: draws 0–199. Seeds 140, 280 and 420: `permutation()` of the 200 offsets first, then draws 0–199 of `standard_normal`. Seed 560: the permutation only. The dots are drawn in the PDF in stream order.
- **Horizontal positions.** Each level's x offsets are the 200 values of `linspace(-2.24, 2.24, 200)` in permuted order, rounded to 2 decimals. The permutation for level *k* comes from the seed that then draws the errors of level *k* + 1. This is plot jitter, reported because it links the four seeds into one sequence.
- **Derived values.** Table 5's MAPEcomp and P95comp, and the median and 5%–95% lines of Figure 6b, are computed from the generated (unrounded) dots (observations 2 and 3).
- The paper does not say that the per-trial errors were drawn from a normal distribution, or that the plotted dots were generated around the Table 5 means.

To run and check it, see "How to reproduce".

## Published vs generated values

First three and last dot of each level, in the PDF's drawing order; all 800 are in `compare.csv`.

<table>
<tr><th rowspan="2">Renewable penetration (%)</th><th rowspan="2">dot</th><th colspan="2">Signed inertia error (%)</th><th colspan="2">x position</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>20</td><td>1</td><td>6.119</td><td>6.119</td><td>20.66</td><td>20.66</td></tr>
<tr><td>20</td><td>2</td><td>3.209</td><td>3.209</td><td>18.44</td><td>18.44</td></tr>
<tr><td>20</td><td>3</td><td>3.601</td><td>3.601</td><td>20.96</td><td>20.96</td></tr>
<tr><td>20</td><td>200</td><td>-0.631</td><td>-0.631</td><td>20.10</td><td>20.10</td></tr>
<tr><td>40</td><td>1</td><td>3.490</td><td>3.490</td><td>40.42</td><td>40.42</td></tr>
<tr><td>40</td><td>2</td><td>3.915</td><td>3.915</td><td>38.35</td><td>38.35</td></tr>
<tr><td>40</td><td>3</td><td>6.050</td><td>6.050</td><td>42.01</td><td>42.01</td></tr>
<tr><td>40</td><td>200</td><td>4.477</td><td>4.477</td><td>38.59</td><td>38.59</td></tr>
<tr><td>60</td><td>1</td><td>-5.972</td><td>-5.972</td><td>59.04</td><td>59.04</td></tr>
<tr><td>60</td><td>2</td><td>-5.459</td><td>-5.459</td><td>58.50</td><td>58.50</td></tr>
<tr><td>60</td><td>3</td><td>-4.932</td><td>-4.932</td><td>58.53</td><td>58.53</td></tr>
<tr><td>60</td><td>200</td><td>-4.723</td><td>-4.723</td><td>61.74</td><td>61.74</td></tr>
<tr><td>80</td><td>1</td><td>7.493</td><td>7.493</td><td>82.19</td><td>82.19</td></tr>
<tr><td>80</td><td>2</td><td>6.995</td><td>6.995</td><td>80.75</td><td>80.75</td></tr>
<tr><td>80</td><td>3</td><td>5.405</td><td>5.405</td><td>80.24</td><td>80.24</td></tr>
<tr><td>80</td><td>200</td><td>6.309</td><td>6.309</td><td>80.87</td><td>80.87</td></tr>
</table>

## Figure overlays

Red ring: published dot that the generator reproduces; black `+`: the generated value, at the dot's own x position; grey ring: published dot not reproduced (none).

![Figure 6: 800 of 800 points reproduced](overlays/figure_6_overlay.png)

Figure 6 of Liu et al. 2026 (CC BY 4.0), with markers added.

## Blocks by seed

One generator (NumPy legacy `RandomState`) and five seeds; seed 560 gives only x positions.

| seed | blocks | dots (y) | draws used | where |
|---|---|---|---|---|
| 101 | 1 | 200 | `standard_normal` 0–199 | Figure 6b, 20 % level (y) |
| 140 | 1 | 200 | `permutation(200)`, then `standard_normal` 0–199 | 20 % level (x), 40 % level (y) |
| 280 | 1 | 200 | `permutation(200)`, then `standard_normal` 0–199 | 40 % level (x), 60 % level (y) |
| 420 | 1 | 200 | `permutation(200)`, then `standard_normal` 0–199 | 60 % level (x), 80 % level (y) |
| 560 | 0 | 0 | `permutation(200)` | 80 % level (x) |
| **total** | **4** | **800** | | |

Seeds 140, 280, 420 and 560 are 140 times 1, 2, 3 and 4; the first level's errors use seed 101 instead.

## Supporting observations (`python checks.py`)

1. Each level has 200 dots, as the caption states.
2. For every level, the mean of the plotted dots equals `100 * (Hcomp/Heq - 1)` from Table 5 to within 1e-05 %, and the dots' mean absolute error and 95th percentile of the absolute error, rounded to 2 decimals, equal Table 5's MAPEcomp (2.44, 3.88, 4.90, 8.37) and P95comp (5.10, 6.25, 7.53, 11.16) exactly, 4 of 4 levels.
3. The drawn median lines and 5%–95% range lines of Figure 6b equal the median and the 5th/95th percentiles of the plotted dots to 4 decimals (for example 20 %: median 2.5459, range 0.0414 to 5.1013).
4. Section 6.3.3's MAPE reductions (86.32, 79.59, 84.97, 51.65 %) equal `1 - MAPEcomp/MAPEraw` from Table 5.
5. The Figure 6a markers equal Table 5's Heq, uncompensated and compensated means (for example 20 %: 3.9212, 4.6178, 4.0150).
6. The sample SDs of the dots are 1.4584, 1.3752, 1.6018 and 1.8079 %; the 60 % level's 200 dots are all negative and the 20 % level has 10 negative dots.
7. In each level, the sorted x offsets equal `linspace(-2.24, 2.24, 200)` rounded to 2 decimals exactly, 200 distinct values.
8. Table 5's MAPEraw is consistent with `|100 * (Hraw/Heq - 1)|` within the rounding of Hraw (for example 80 %: 17.30–17.40 % vs 17.31 %). The per-trial uncompensated errors are not plotted.
9. Four dots of the 40 % level (6.64 to 7.07 %) lie under the white legend box of panel (b), which the PDF draws after the dots, so they are hidden in the published figure. They are in the PDF and are counted in `replay.py`.

## Not explained

- Why the 20 % level's errors use seed 101 while the other levels use multiples of 140, and why each level's x positions come from the seed of the next level.
- How the uncompensated (raw) per-trial errors behind Table 5's MAPEraw and Figure 6a were obtained; they are not plotted per trial, so they could not be compared with a generator.
- Tables 6 and 8 and Figure 7 report other Monte Carlo summaries (30 paired trials per case). Their per-trial values are not published, so they could not be checked.

## Technical notes

- The dots are filled circles (four Bézier curves, 1.3 pt wide); their centres are read from the PDF with PyMuPDF. The page coordinates are stored in single precision, about 6e-05 pt near y = 600 pt; 0.001 % on the error axis is 0.0039 pt, well above that, and the largest difference found is 1.4e-05 %.
- The screen described the 40, 60 and 80 % blocks as positions 104–303 of a fresh seed-140 normal stream, and 112–311 (seed 280) and 100–299 (seed 420) after one 32-bit word and one uniform. `permutation(200)` consumes 32-bit words, after which NumPy's polar normal generator returns the same values as those later positions of a fresh stream; both descriptions give bit-identical draws. `replay.py` uses the simpler one, the permutation followed by the draws.
- The replay kit's own check counts 4 of 795 values "reproduced" because it uses a tolerance of about 6e-08 pt, far below the precision of the PDF's single-precision page coordinates; every value lies within the screen's fit tolerance, and `replay.py` here uses 0.001 % on the axis.

## Open checks

- No earlier version (preprint, thesis or conference paper) of this work was searched for.
- The authors' simulation code is not public; the article links no repository.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access PDF figure screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13862094.1/PMC13862094.1.pdf [page 18], y 'p18-fam0' | `np.random.seed(101)`, then `634.5113425506529 + -5.439130062344638 * np.random.standard_normal(200)` | — | 0–199 | 2 of 200 |
| F2B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13862094.1/PMC13862094.1.pdf [page 18], y 'p18-fam1' | `np.random.seed(140)`, then `629.1647144590904 + -6.021893336912055 * np.random.standard_normal(304)` | — | 104–303 | 2 of 198 |
| F3B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13862094.1/PMC13862094.1.pdf [page 18], y 'p18-fam1' | `np.random.seed(280)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `663.2714780508944 + -6.6046539656329415 * np.random.standard_normal(312)` | — | 112–311 | 0 of 199 |
| F4B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13862094.1/PMC13862094.1.pdf [page 18], y 'p18-fam1' | `np.random.seed(420)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `610.5725397590711 + -7.381671886006295 * np.random.standard_normal(300)` | — | 100–299 | 0 of 198 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this description |
| `Sensors-2026-PMC13862094-10.3390--s26237581-inertia-error-scatter.csv` | the 800 Figure 6b dots read from the PDF: level, dot number, drawing order, page x/y (pt), x and y in axis units |
| `axes.csv` | the grid lines and tick labels used for the axis calibration, and the legend box of panel (b) |
| `figure_lines.csv` | the drawn median and 5%–95% range lines of Figure 6b, in axis units |
| `figure6a_markers.csv` | the 12 markers of Figure 6a, in axis units |
| `extract_figure_points.py` | reads the four CSV files above from the article PDF (`sources/`, not included) |
| `replay.py` | regenerates the dots with NumPy, writes `compare.csv`, exits 1 on any mismatch |
| `compare.csv` | published, generated and difference for both coordinates of every dot |
| `checks.py` | consistency checks against Table 5 and the text, no generator needed |
| `make_overlays.py` | draws `overlays/figure_6_overlay.png` from the PDF, the dots CSV and `compare.csv` |
| `overlays/figure_6_overlay.png` | Figure 6b as published and with the reproduced dots marked |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research was funded by the Science and Technology Project of State Grid Corporation of China, grant number 5230HQ26001Q-242-ZN."
