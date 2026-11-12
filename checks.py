"""Consistency checks on Table 4 of PMC13212647 that need no random-number generator.

Run: python checks.py
"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table4.csv", encoding="utf-8")))
n = len(rows)


def decimals(s):
    return len(s.split(".")[1]) if "." in s else 0


print(f"Table 4: {n} rows ({', '.join(sorted({r['Group'] for r in rows}))}) x "
      f"{len({r['Parameter'] for r in rows})} parameters\n")

# 1. The text's ranges against the column ------------------------------------------------------
rh = [float(r["R_hat"]) for r in rows]
ess = [float(r["ESS"]) for r in rows]
print("1. Ranges stated in the text vs the published columns")
print('   text: R-hat "ranged from 1.000 to 1.085"; ESS "exceeded 1300 for all parameters"')
print(f"   published R-hat: min {min(rh):.3f}, max {max(rh):.3f}")
print(f"   published ESS:   min {min(ess):.2f}, max {max(ess):.2f}")
print("   generator bounds (replay.py): uniform(1.0, 1.085) and uniform(1200, 4600)")
print(f"   R-hat cells above 1.01: {sum(v > 1.01 for v in rh)} of {n}; "
      f"above 1.05: {sum(v > 1.05 for v in rh)} of {n}")

# 2. Credible intervals derived from Mean and SD ---------------------------------------------------
print("\n2. CI_Lower / CI_Upper against Mean -/+ 1.96 x SD (all printed values)")
worst = 0.0
within = 0
for r in rows:
    m, s = float(r["Mean"]), float(r["SD"])
    lo, hi = float(r["CI_Lower"]), float(r["CI_Upper"])
    dev = max(abs(lo - (m - 1.96 * s)), abs(hi - (m + 1.96 * s)))
    worst = max(worst, dev)
    within += dev <= 0.015
off = [(r["Group"], r["Parameter"], r["CI_Lower"], r["CI_Upper"],
        round(float(r["Mean"]) - 1.96 * float(r["SD"]), 2), round(float(r["Mean"]) + 1.96 * float(r["SD"]), 2))
       for r in rows
       if max(abs(float(r["CI_Lower"]) - (float(r["Mean"]) - 1.96 * float(r["SD"]))),
              abs(float(r["CI_Upper"]) - (float(r["Mean"]) + 1.96 * float(r["SD"])))) > 0.015]
print(f"   rows where both bounds equal Mean -/+ 1.96 SD within 0.015: {within} of {n}")
print(f"   largest deviation: {worst:.4f}")
for o in off:
    print(f"   differs: {o[0]} {o[1]}: printed [{o[2]}, {o[3]}], Mean -/+ 1.96 SD = [{o[4]}, {o[5]}]")

# 3. Printed precision and final digits ----------------------------------------------------------
print("\n3. Printed precision and last digits")
for col, dec in (("R_hat", 3), ("ESS", 2)):
    full = sum(decimals(r[col]) == dec for r in rows)
    zero = sum(r[col][-1] == "0" for r in rows)
    print(f"   {col}: {full} of {n} cells printed with {dec} decimals; cells ending in the digit 0: {zero}")
short = []
for col, dec in (("Mean", 2), ("SD", 2), ("CI_Lower", 2), ("CI_Upper", 2)):
    for r in rows:
        if decimals(r[col]) < dec:
            short.append(f"{r['Group']} {r['Parameter']} {col} = {r[col]}")
print(f"   Mean, SD, CI_Lower, CI_Upper: {len(short)} cells printed with fewer than 2 decimals "
      f"(a trailing zero dropped), e.g. {'; '.join(short[:3])}")
p0 = 0.9 ** (2 * n)
print(f"   if each last digit were 0 one time in ten, the chance that none of the {2 * n} R-hat and ESS"
      f" cells ends in 0 is 0.9^{2 * n} = {p0:.5f}")
cmp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))   # written by replay.py
z = d = both = 0
for c in cmp:
    for col, dec in (("R_hat", 3), ("ESS", 2)):
        printed = f"{round(float(c[col + '_generated']), dec):.{dec}f}"
        ends0, differs = printed.endswith("0"), printed != c[col + "_published"]
        z += ends0
        d += differs
        both += ends0 and differs
print(f"   compare.csv: generated values that round to a final 0: {z}; printed cells that differ from the"
      f" rounded generated value: {d}; both: {both}")

