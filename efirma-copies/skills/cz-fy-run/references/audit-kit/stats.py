"""Weighted estimates from the VERIFIED outcome table (results/outcomes.jsonl, one line per firm-year).

Each outcome line: year, ico, stratum, popN, n_stratum, firmWrong (bool), firmGettable (bool), fullBalGettable (bool),
wrongFields (int), gettableFields (int).
Per stratum: proportion with a Wilson 95 % interval; population estimate = p × N. Per year: stratified sum with a normal
interval on the variance sum N_h² p_h (1 − p_h) / n_h; strata with 0 events add the rule-of-three upper bound (3 / n_h × N_h)
to the upper limit instead.
"""
import collections, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
Z = 1.96


def wilson(k, n):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / den
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def main(metric):
    rows = [json.loads(l) for l in open(os.path.join(D, "results", "outcomes.jsonl"))]
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["year"], r["stratum"])].append(r)
    years = collections.defaultdict(lambda: {"est": 0.0, "var": 0.0, "zeroUB": 0.0, "N": 0})
    print(f"metric = {metric}")
    for (y, s), lst in sorted(by.items()):
        n, N = len(lst), lst[0]["popN"]
        k = sum(1 for r in lst if r[metric])
        p = k / n
        lo, hi = wilson(k, n)
        print(f"FY{y} {s:8} n={n:3} k={k:3} p={p:6.1%}  95% CI {lo:6.1%}–{hi:6.1%}  → ~{p * N:,.0f} of {N:,} ({lo * N:,.0f}–{hi * N:,.0f})")
        Y = years[y]
        Y["est"] += p * N; Y["N"] += N
        if k == 0:
            Y["zeroUB"] += 3 / n * N
        else:
            Y["var"] += N * N * p * (1 - p) / n
    for y, Y in sorted(years.items()):
        sd = math.sqrt(Y["var"])
        print(f"FY{y} total ≈ {Y['est']:,.0f} of {Y['N']:,} ({Y['est'] / Y['N']:.2%}); 95% ≈ {max(0, Y['est'] - Z * sd):,.0f}–"
              f"{Y['est'] + Z * sd + Y['zeroUB']:,.0f} (zero-strata rule-of-three adds {Y['zeroUB']:,.0f} to the top)")


if __name__ == "__main__":
    for m in (sys.argv[1:] or ["firmWrong", "firmGettable", "fullBalGettable"]):
        main(m)
