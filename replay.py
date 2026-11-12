"""Regenerate the R-hat and ESS columns of Table 4 of PMC13212647 with NumPy and compare them
with the published table.

Table 4 ("The posterior summary statistics for the Bayesian JICO model") has 33 rows (Male,
Female and Overall x 11 parameters). Its last two columns, the Gelman-Rubin statistic (R-hat,
3 decimals) and the effective sample size (ESS, 2 decimals), equal two consecutive calls to
NumPy's legacy generator seeded with 42:

    np.random.seed(42)
    r_hat = np.round(np.random.uniform(1.0, 1.085, 33), 3)
    ess   = np.round(np.random.uniform(1200, 4600, 33), 2)

61 of the 66 cells equal the generated value rounded to the printed precision. The other 5 are
the five cells whose rounded generated value ends in the digit 0; they are printed with a
different, non-zero last digit (see README, "Not explained"). This script lists them as not
reproduced, does not count them, and exits non-zero if any other cell fails to reproduce.

Writes compare.csv: row, Group, Parameter, then published / generated (the generator's exact
output, before rounding) / diff (published - generated) for each of the two columns.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 33

# --- the generating recipe ------------------------------------------------------------------
np.random.seed(42)
gen = {
    "R_hat": (np.random.uniform(1.0, 1.085, N), 3),   # stream positions 0-32
    "ESS": (np.random.uniform(1200, 4600, N), 2),     # stream positions 33-65
}

# --- compare with the published table -------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table4.csv", encoding="utf-8")))
assert len(rows) == N

# Cells known not to reproduce (rounded generated value ends in 0; printed digit differs).
# Listed here so that any *other* mismatch makes the script fail.
NOT_REPRODUCED = {("R_hat", 10), ("R_hat", 29), ("ESS", 9), ("ESS", 20), ("ESS", 28)}

out = []
ok = {c: 0 for c in gen}
misses = []
for i, r in enumerate(rows):
    rec = {"row": r["row"], "Group": r["Group"], "Parameter": r["Parameter"]}
    for col, (vals, dec) in gen.items():
        pub_txt = r[col]
        g = float(vals[i])
        pub = float(pub_txt)
        printed = f"{round(g, dec):.{dec}f}"
        d = pub - g
        rec[f"{col}_published"] = pub_txt
        rec[f"{col}_generated"] = repr(g)
        rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
        if printed == pub_txt:
            ok[col] += 1
            if (col, int(r["row"])) in NOT_REPRODUCED:
                misses.append(f"{col} row {r['row']} was expected not to reproduce but does")
        else:
            note = f"{col} row {r['row']} ({r['Group']} {r['Parameter']}): published {pub_txt}, generated {printed}"
            if (col, int(r["row"])) in NOT_REPRODUCED:
                print("not reproduced:", note)
            else:
                misses.append(note)
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print()
for col in gen:
    print(f"{col}: {ok[col]} of {N} cells reproduced at the printed precision")
claimed = 2 * N - len(NOT_REPRODUCED)
total_ok = sum(ok.values())
for m in misses:
    print("UNEXPECTED:", m)
print(f"{total_ok} of {claimed} claimed cells of Table 4 (R-hat and ESS) reproduced exactly "
      f"(np.random.seed(42); {len(NOT_REPRODUCED)} further cells listed above are not reproduced).")
sys.exit(0 if total_ok == claimed and not misses else 1)
