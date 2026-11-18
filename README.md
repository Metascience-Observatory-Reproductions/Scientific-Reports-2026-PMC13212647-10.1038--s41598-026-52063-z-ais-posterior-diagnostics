# Reproducing data in "Bayesian joint and individual component regression for multigroup physiological data" with a random number generator

## Summary

- 61 of the 66 cells in the last two columns of **Table 4**, the Gelman–Rubin statistic (R&#770;) and the effective sample size (ESS), equal NumPy's legacy random-number generator seeded with 42: `uniform(1.0, 1.085, 33)` rounded to 3 decimals, then `uniform(1200, 4600, 33)` rounded to 2 decimals.
- The paper presents Table 4 as the posterior summary of a Bayesian model fitted to the Australian Institute of Sport (AIS) athlete dataset, with R-hat and ESS as the sampler's convergence diagnostics. It does not say these values were simulated.
- The other 5 cells are exactly the 5 where the rounded generated value ends in the digit 0. Each is printed with a different, non-zero last digit, and no R-hat or ESS cell in the table ends in 0.
- The text says R-hat "ranged from 1.000 to 1.085". Those are the generator's bounds. The printed column runs from 1.002 to 1.082.

## Paper

Kara M., Cengiz M. A., Dünder E., Şenel T. "Bayesian joint and individual component regression for multigroup physiological data." *Scientific Reports* 2026; 16: 16274, published 9 May 2026. [doi:10.1038/s41598-026-52063-z](https://doi.org/10.1038/s41598-026-52063-z) · [Europe PMC](https://europepmc.org/article/PMC/PMC13212647). Received 17 September 2025, accepted 4 May 2026.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

**Table 4**, "The posterior summary statistics for the Bayesian JICO model", has 33 rows: 11 parameters (Intercept, BMI, LBM, RBC, HCT, HGB, Ht, Wt, SSF, WBC, PBF) for each of the groups Male, Female and Overall. Its columns are Mean, SD, CI_Lower, CI_Upper, R&#770; and ESS. `table4.csv` transcribes the whole table from the article XML (R&#770; as `R_hat`); the PDF prints the same values.

The section "Dataset description" (under "The Australian institute of sport (AIS) dataset") describes how the table was produced:

> "Posterior inference was performed via a blocked Gibbs sampling algorithm implemented in R. Four parallel chains with 10,000 iterations each were run, with the first 2,000 discarded as burn-in. Convergence was evaluated using the Gelman–Rubin statistic"

and, introducing Table 4:

> "For each predictor, posterior means, standard deviations (SD), and 95% credible intervals (CI_Lower and CI_Upper) are reported, alongside the Gelman–Rubin convergence diagnostic"

> "values ranged from 1.000 to 1.085—well within the recommended threshold of 1.1—confirming stable convergence of the MCMC sampler. ESS values exceeded 1300 for all parameters, indicating high-quality sampling efficiency and reliable estimation of joint and group-specific effects."

The "Results and discussion" section adds: "Posterior inference was conducted using the No-U-Turn Sampler (NUTS), implemented in both R and Python, leveraging complementary computational and diagnostic capabilities." The data availability statement reads: "The Australian Institute of Sport (AIS) dataset is publicly available through the R DAAG package and can be accessed at https://CRAN.R-project.org/package=DAAG."

The paper's simulation studies (Tables 1–3) are labelled as such. In the AIS section, the only mentions of simulation concern ferritin predictions ("replicate datasets simulated from the posterior predictive distribution", and prior predictive simulations). Nothing in the paper describes the R&#770; or ESS values of Table 4 as simulated, illustrative or placeholder values.

## Finding

```python
import numpy as np

np.random.seed(42)
r_hat = np.round(np.random.uniform(1.0, 1.085, 33), 3)   # Table 4, column R-hat, rows in table order
ess   = np.round(np.random.uniform(1200, 4600, 33), 2)   # Table 4, column ESS, rows in table order
```

- **R&#770;: 31 of 33 cells** reproduced at 3 decimals, uniform on [1.0, 1.085].
- **ESS: 30 of 33 cells** reproduced at 2 decimals, uniform on [1200, 4600].
- **Stream positions.** One seed, two consecutive calls. R&#770; takes draws 0–32 and ESS draws 33–65, each in table row order (Male, Female, Overall). No draws are skipped.
- **Not reproduced: 5 cells.** R&#770; for Male WBC (printed 1.062, generated 1.060) and Overall Ht (1.051 vs 1.050). ESS for Male SSF (2883.61 vs 2883.60), Female SSF (4394.32 vs 4394.30) and Overall HGB (2521.53 vs 2521.50). In each, the generated value rounds to a final 0 and the printed digit differs. See "Not explained".
- **Other columns.** Mean, SD, CI_Lower and CI_Upper are not reproduced by any indexed generator (`screen/`). The credible intervals follow Mean ± 1.96 × SD in 31 of 33 rows (`checks.py`).

`python replay.py` (NumPy) and `Rscript replay.R` (base R, rebuilding NumPy's stream) each regenerate both columns, list the 5 cells that do not reproduce, and exit non-zero if any other cell fails. `replay.py` writes `compare.csv` and ends with:

    61 of 61 claimed cells of Table 4 (R-hat and ESS) reproduced exactly (np.random.seed(42); 5 further cells listed above are not reproduced).

## Published vs generated values

Table 4's last two columns. "generated" is the recipe's output rounded to the printed precision; `compare.csv` has the unrounded values and the differences. The 5 cells that differ are in bold.

<table>
  <thead>
    <tr><th rowspan="2">Group</th><th rowspan="2">Parameter</th><th colspan="2">R&#770; (R-hat)</th><th colspan="2">ESS</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>Male</td><td>Intercept</td><td>1.032</td><td>1.032</td><td>4426.21</td><td>4426.21</td></tr>
    <tr><td>Male</td><td>BMI</td><td>1.081</td><td>1.081</td><td>4483.15</td><td>4483.15</td></tr>
    <tr><td>Male</td><td>LBM</td><td>1.062</td><td>1.062</td><td>3948.55</td><td>3948.55</td></tr>
    <tr><td>Male</td><td>RBC</td><td>1.051</td><td>1.051</td><td>2235.69</td><td>2235.69</td></tr>
    <tr><td>Male</td><td>HCT</td><td>1.013</td><td>1.013</td><td>1532.09</td><td>1532.09</td></tr>
    <tr><td>Male</td><td>HGB</td><td>1.013</td><td>1.013</td><td>3526.39</td><td>3526.39</td></tr>
    <tr><td>Male</td><td>Ht</td><td>1.005</td><td>1.005</td><td>2696.52</td><td>2696.52</td></tr>
    <tr><td>Male</td><td>Wt</td><td>1.074</td><td>1.074</td><td>1614.93</td><td>1614.93</td></tr>
    <tr><td>Male</td><td>SSF</td><td>1.051</td><td>1.051</td><td><b>2883.61</b></td><td><b>2883.60</b></td></tr>
    <tr><td>Male</td><td>WBC</td><td><b>1.062</b></td><td><b>1.060</b></td><td>1316.92</td><td>1316.92</td></tr>
    <tr><td>Male</td><td>PBF</td><td>1.002</td><td>1.002</td><td>4291.69</td><td>4291.69</td></tr>
    <tr><td>Female</td><td>Intercept</td><td>1.082</td><td>1.082</td><td>2079.85</td><td>2079.85</td></tr>
    <tr><td>Female</td><td>BMI</td><td>1.071</td><td>1.071</td><td>3452.58</td><td>3452.58</td></tr>
    <tr><td>Female</td><td>LBM</td><td>1.018</td><td>1.018</td><td>2259.82</td><td>2259.82</td></tr>
    <tr><td>Female</td><td>RBC</td><td>1.015</td><td>1.015</td><td>2968.23</td><td>2968.23</td></tr>
    <tr><td>Female</td><td>HCT</td><td>1.016</td><td>1.016</td><td>3058.81</td><td>3058.81</td></tr>
    <tr><td>Female</td><td>HGB</td><td>1.026</td><td>1.026</td><td>1828.51</td><td>1828.51</td></tr>
    <tr><td>Female</td><td>Ht</td><td>1.045</td><td>1.045</td><td>4496.59</td><td>4496.59</td></tr>
    <tr><td>Female</td><td>Wt</td><td>1.037</td><td>1.037</td><td>3835.45</td><td>3835.45</td></tr>
    <tr><td>Female</td><td>SSF</td><td>1.025</td><td>1.025</td><td><b>4394.32</b></td><td><b>4394.30</b></td></tr>
    <tr><td>Female</td><td>WBC</td><td>1.052</td><td>1.052</td><td>4242.41</td><td>4242.41</td></tr>
    <tr><td>Female</td><td>PBF</td><td>1.012</td><td>1.012</td><td>3232.86</td><td>3232.86</td></tr>
    <tr><td>Overall</td><td>Intercept</td><td>1.025</td><td>1.025</td><td>4334.37</td><td>4334.37</td></tr>
    <tr><td>Overall</td><td>BMI</td><td>1.031</td><td>1.031</td><td>1500.87</td><td>1500.87</td></tr>
    <tr><td>Overall</td><td>LBM</td><td>1.039</td><td>1.039</td><td>1866.34</td><td>1866.34</td></tr>
    <tr><td>Overall</td><td>RBC</td><td>1.067</td><td>1.067</td><td>1353.77</td><td>1353.77</td></tr>
    <tr><td>Overall</td><td>HCT</td><td>1.017</td><td>1.017</td><td>2306.12</td><td>2306.12</td></tr>
    <tr><td>Overall</td><td>HGB</td><td>1.044</td><td>1.044</td><td><b>2521.53</b></td><td><b>2521.50</b></td></tr>
    <tr><td>Overall</td><td>Ht</td><td><b>1.051</b></td><td><b>1.050</b></td><td>2122.59</td><td>2122.59</td></tr>
    <tr><td>Overall</td><td>Wt</td><td>1.004</td><td>1.004</td><td>4017.71</td><td>4017.71</td></tr>
    <tr><td>Overall</td><td>SSF</td><td>1.052</td><td>1.052</td><td>2412.96</td><td>2412.96</td></tr>
    <tr><td>Overall</td><td>WBC</td><td>1.014</td><td>1.014</td><td>2155.18</td><td>2155.18</td></tr>
    <tr><td>Overall</td><td>PBF</td><td>1.006</td><td>1.006</td><td>3045.17</td><td>3045.17</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **The text's R&#770; range is the generator's range.** The text says R&#770; "ranged from 1.000 to 1.085". The printed column runs from 1.002 to 1.082, while `uniform(1.0, 1.085)` has exactly the stated bounds. The stated ESS floor ("exceeded 1300") is consistent with the column (minimum 1316.92; generator lower bound 1200).
2. **No R&#770; or ESS cell ends in the digit 0.** All 33 R&#770; cells are printed with 3 decimals and all 33 ESS cells with 2, and none ends in 0. If final digits were 0 one time in ten, the chance of none in 66 cells would be 0.9^66 = 0.00096. Elsewhere in Table 4, trailing zeros are simply dropped (4 cells, e.g. Male RBC CI_Upper `−0.7`). The generator's rounded values end in 0 in exactly 5 cells, and those are the 5 cells printed with a different digit.
3. **The credible intervals are derived from Mean and SD.** In 31 of 33 rows both CI bounds equal Mean ∓ 1.96 × SD within 0.015. The two exceptions are Female Wt (printed upper bound 1.12, computed 1.10) and Overall HGB (4.95, computed 5.00).
4. **R&#770; values.** 29 of 33 printed R&#770; values exceed 1.01, and 12 of 33 exceed 1.05. The text describes them as "well within the recommended threshold of 1.1".

## Not explained

- **The 5 cells with a changed final digit.** The printed values exceed the rounded generated values by 0.002 and 0.001 (R&#770;) and by 0.01, 0.02 and 0.03 (ESS). Possible explanations include manual editing, a formatting step that replaced trailing zeros, or a different source for those cells; nothing here distinguishes between them.
- **Mean, SD, CI_Lower, CI_Upper.** `rngdetect screen --deep` on these four columns (`screen/table4_other_columns.csv` and its JSON) found no match against any indexed generator and seed. Whether they come from a model fit to the AIS data was not checked (see "Open checks").
- **Which program drew the values.** The stream is NumPy's legacy `RandomState(42)` (MATLAB's `rng(42); rand` gives the same draws). The paper names R for the Table 4 analysis, but R's own `set.seed(42)` streams, which are in the `rngdetect` index, do not match: the screen in `screen/table4_rhat_ess.csv.*.json` reports only `numpy_legacy:uniform`, seed 42.

## Open checks

- Fit the model described in the paper to the AIS data (R package DAAG, `ais`) and compare its Mean, SD and credible intervals with Table 4.
- Check whether the other AIS results (Table 5 and Figure 4) and the simulation tables (Tables 1–3) can be traced to a generator or to a fit; the corpus screen reported no other column of this paper.
- A web search for the paper's title found no preprint or earlier version; no code is linked from the paper.

## Technical notes

- **Why the screen's kit reproduces only part of the table.** `rngdetect_replay_kit/replay.py` reports 21 of 52 claimed values and exits non-zero. The screen fits each column by least squares. In ESS, the three cells with a changed final digit pulled the fit to `1200.0115845919015 + 3399.999033667731 * u` ("Generator details" below), which shifts every generated value by about one unit of the second decimal, so most cells miss by one unit. With the round bounds 1200 and 4600 of `np.random.uniform`, 30 of 33 cells reproduce. In R&#770;, the changed Male WBC cell broke the screen's fit for the Male rows, so it matched only Female Intercept onward (draws 11–32). Drawn from position 0, the Male rows reproduce too, apart from that cell.
- `np.random.uniform(low, high, n)` returns `low + (high - low) * random_sample(n)`. Each `random_sample` value is built from two 32-bit Mersenne Twister words, which is what `replay.R` imitates.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

- Related flagged paper (no reproduction repo yet on GitHub; a local draft repo, `PLOS-One-2025-PMC12316244-10.1371--journal.pone.0329589-hospital-stay-regression`, is in its paper folder): Cengiz M. A., Şenel T., Kara M. Bayesian robust symmetric regression for medical data with heavy-tailed errors and censoring. *PLOS One* 2025; 20(8): e0329589, [doi:10.1371/journal.pone.0329589](https://doi.org/10.1371/journal.pone.0329589); shared authors Muhammed Kara, Mehmet Ali Cengiz and Talat Şenel (same affiliations: Ondokuz Mayıs University and Imam Mohammad Ibn Saud Islamic University). There too, a posterior-summary table including R&#770; and ESS columns was flagged as equal to NumPy's legacy generator, with seed 123.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 4, column 'ESS' | `np.random.seed(42)`, then `1200.0115845919015 + 3399.999033667731 * np.random.random_sample(66)` | `rng(42)`, then `1200.0115845919015 + 3399.999033667731 * rand(66, 1)` | 33–65 | 1 of 32 |
| F1B2 | Table 4, column '\documentclass[12pt]{minimal} \usepackage{amsmath} \usepacka' | `np.random.seed(42)`, then `0.999949136 + 0.085330222 * np.random.random_sample(33)` | `rng(42)`, then `0.999949136 + 0.085330222 * rand(33, 1)` | 11–32 | 20 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `table4.csv` | Table 4 transcribed from the article XML, all 33 rows and 8 columns |
| `replay.py` | regenerates the R&#770; and ESS columns with NumPy, compares every cell, writes `compare.csv`, exits non-zero on any unexpected mismatch |
| `replay.R` | the same recipe in base R, rebuilding NumPy's seed-42 stream |
| `checks.py` | checks that need no generator: stated ranges, final digits, credible intervals |
| `compare.csv` | per row: published, generated (exact generator output) and diff (published − generated) for R&#770; and ESS |
| `screen/` | `rngdetect screen --deep` input and output for Table 4's columns |
| `requirements.txt` | `numpy` |
| `sources/` | local reference material; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This study was funded by the Deanship of Scientific Research at Imam Mohammad Ibn Saud Islamic University (IMSIU), grant number IMSIU-DDRSP2601."
