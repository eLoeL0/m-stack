"""Seeded stratified sample for the 04.11.2026 third Claude audit (fresh firms: the 29.10 and 31.10 samples are excluded) — design of the 29.10.2026 Claude audit of CZ FY2024 + FY2025 statements.

Frames (snapshots copied from the box 04.11.2026, see frame/EXPORTED_AT):
  FY2024 filers  = ~/luna24/universe.jsonl
  FY2025 filers  = ~/cz25-free/completeness/2026-09-30d/ledger.jsonl ∪ batch flags RELIST_FY2025_AFTER_22_08 / SWEEP_NEVER_LISTED
                   (same definition as ~/luna-run/fix/coverage-both.py)
  rows           = cz.financni_vykazy rok=Y (bindex on the box)
  firms          = cz.subjekty with spis_oddil (dissolved = aktivny false AND datum_zaniku set → excluded, owner rule 16.10)
Populations per year:
  P1 full balance stored (A, VK, CZ) — sub-strata xml / mech / ai
  P2 row with some figure but no full balance
  P3 known filer, no figure stored
  P4 active register entity of a filing form, founded before mid-year, not a known filer, no row (index-completeness probe)
"""
import collections, json, os, random

D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, "frame")
FIELDS = ["a", "vk", "cz", "t", "p", "vh"]
ALLOC = {"P1-xml": 15, "P1-mech": 30, "P1-ai": 25, "P2": 30, "P3": 30, "P4": 20}
FILING_FORMS = {"111", "112", "113", "121", "205", "145", "706", "736", "141", "117", "118"}


def psv(path):
    with open(path) as fh:
        head = [h.strip() for h in fh.readline().split("|")]
        for line in fh:
            parts = [x.strip() for x in line.rstrip("\n").split("|")]
            if len(parts) == len(head):
                yield dict(zip(head, parts))


def frame24():
    return {json.loads(l)["ico"].zfill(8) for l in open(os.path.join(F, "universe24.jsonl"))}


def frame25():
    u = {json.loads(l)["ico"].zfill(8) for l in open(os.path.join(F, "ledger25.jsonl"))}
    s = open(os.path.join(F, "samplefirms25.cat")).read()
    dec, i = json.JSONDecoder(), 0
    while i < len(s):
        while i < len(s) and s[i].isspace():
            i += 1
        if i >= len(s):
            break
        o, i = dec.raw_decode(s, i)
        for ico, flag in o.items():
            if flag in ("RELIST_FY2025_AFTER_22_08", "SWEEP_NEVER_LISTED"):
                u.add(ico.zfill(8))
    return u


def sub_stratum(s):
    if s == "xml":
        return "xml"
    if s == "mechanical":
        return "mech"
    return "ai"


firms = {r["ico"]: r for r in psv(os.path.join(F, "subjekty_or.psv"))}
dissolved = {i for i, r in firms.items() if r["aktivny"] == "f" and r["datum_zaniku"]}
OLD = [x for run in ("cz-parse-audit", "cz-reaudit-3110") for x in json.load(open(os.path.join(os.path.dirname(D), run, "sample.json")))]
excluded = {(x["year"], x["ico"]) for x in OLD} | {(y, x["ico"]) for x in OLD for y in (2024, 2025)}
out, summary = [], {}
for year, frame in ((2024, frame24()), (2025, frame25())):
    rows = {}
    for r in psv(os.path.join(F, f"rows{year}.psv")):
        if any(r[k] for k in FIELDS):
            rows.setdefault(r["ico"], r)  # one row per ico+rok (unique in practice)
    pops = collections.defaultdict(list)
    for ico, r in rows.items():
        if all(r[k] for k in ("a", "vk", "cz")):
            pops["P1-" + sub_stratum(r["s"])].append(ico)
        else:
            pops["P2"].append(ico)
    for ico in frame:
        if ico not in rows and ico not in dissolved:
            pops["P3"].append(ico)
    mid = f"{year}-06-30"
    for ico, r in firms.items():
        if (ico not in frame and ico not in rows and ico not in dissolved and r["pravna_forma"] in FILING_FORMS
                and r["aktivny"] == "t" and r["datum_vzniku"] and r["datum_vzniku"] <= mid):
            pops["P4"].append(ico)
    rng = random.Random(f"2026-11-04/FY{year}/claude-audit3")
    summary[year] = {k: len(v) for k, v in sorted(pops.items())}
    for stratum in sorted(ALLOC):
        pool = sorted(i for i in pops[stratum] if (year, i) not in excluded)
        rng.shuffle(pool)
        for rank, ico in enumerate(pool[: ALLOC[stratum]]):
            r = rows.get(ico, {})
            out.append({"year": year, "stratum": stratum, "rank": rank, "ico": ico,
                        "popN": len(pops[stratum]), "weight": len(pops[stratum]) / ALLOC[stratum],
                        "firma": firms.get(ico, {}).get("firma", ""), "pravnaForma": firms.get(ico, {}).get("pravna_forma", ""),
                        "stored": {k: (r.get(k) or None) for k in FIELDS} if r else None,
                        "engine": r.get("s"), "doc": r.get("doc"), "rowId": r.get("id")})
json.dump(out, open(os.path.join(D, "sample.json"), "w"), ensure_ascii=False, indent=1)
json.dump(summary, open(os.path.join(D, "populations.json"), "w"), indent=1)
print(json.dumps(summary, indent=1))
print("sampled", collections.Counter((x["year"], x["stratum"]) for x in out))
print("unique icos", len({x["ico"] for x in out}))
