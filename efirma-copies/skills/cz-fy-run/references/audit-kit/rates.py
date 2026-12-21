"""Weighted value-level rates with a stratified bootstrap (4 000 resamples, seed 29) — the 29.10 report's method.

Input: a jsonl with one line per firm-year: year, stratum, weight, fields{name: {<stateKey>: RIGHT|RIGHT-ZERO|WRONG|EXTRA|
MISSING|OK-EMPTY|UNKNOWN}}. Usage: rates.py <file.jsonl> [stateKey=state] [strata=P1,P2,P3]
  wrong        = WRONG + EXTRA of stored values with a known page value (unweighted count, as on 29.10)
  values       = MISSING / (MISSING + OK-EMPTY), weighted by popN / n of the stratum
  firm-years   = firm-years with ≥ 1 MISSING / firm-years with ≥ 1 empty value, weighted
UNKNOWN values (unverified printed 0 / dash, filer self-contradiction) are left out, the same as on 29.10.
"""
import collections, json, random, sys

STORED = ("RIGHT", "RIGHT-ZERO", "WRONG", "EXTRA")


def unit(rec, key):
    st = [f[key] for f in rec["fields"].values()]
    miss = sum(s == "MISSING" for s in st)
    empty = miss + sum(s == "OK-EMPTY" for s in st)
    return miss, empty, int(miss > 0), int(empty > 0)


def estimate(groups):
    num = den = fnum = fden = 0.0
    for lst in groups.values():
        for w, (m, e, fm, fe) in lst:
            num += w * m; den += w * e; fnum += w * fm; fden += w * fe
    return (num / den if den else 0.0), (fnum / fden if fden else 0.0)


def main(path, key="state", strata=("P1", "P2", "P3")):
    recs = [json.loads(l) for l in open(path)]
    for year in sorted({r["year"] for r in recs}):
        ys = [r for r in recs if r["year"] == year and r["stratum"].split("-")[0] in strata]
        stored = collections.Counter(f[key] for r in ys for f in r["fields"].values() if f[key] in STORED)
        groups = collections.defaultdict(list)
        for r in ys:
            groups[r["stratum"]].append((r["weight"], unit(r, key)))
        v, fy = estimate(groups)
        rng, bv, bf = random.Random(29), [], []
        for _ in range(4000):
            g = {s: [rng.choice(lst) for _ in lst] for s, lst in groups.items()}
            a, b = estimate(g)
            bv.append(a); bf.append(b)
        bv.sort(); bf.sort()
        ci = lambda xs: f"{xs[100]:.1%}–{xs[3899]:.1%}"
        popn = sum(lst[0][0] * len(lst) for lst in groups.values())
        print(f"FY{year} [{key}] strata {','.join(strata)}: wrong {stored['WRONG'] + stored['EXTRA']}/{sum(stored.values())} stored · "
              f"false-empty values {v:.1%} ({ci(bv)}) · firm-years {fy:.1%} ({ci(bf)}) ≈ {fy * sum(w * fe for lst in groups.values() for w, (_, _, _, fe) in lst):,.0f} "
              f"of {popn:,.0f}")
        per = {s: (sum(u[2] for _, u in lst), sum(u[3] for _, u in lst), len(lst)) for s, lst in sorted(groups.items())}
        print("   per stratum (firm-years with a missing value / with an empty value / n):", per)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1] if len(a) > 1 else "state", tuple(a[2].split(",")) if len(a) > 2 else ("P1", "P2", "P3"))
