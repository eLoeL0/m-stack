"""Gap causes per missing (gettable) value of the fresh sample — same rules as the 31.10 run. Writes results/gettable-causes.json."""
import json, collections, re, os
N = os.path.dirname(os.path.abspath(__file__))
fc = {}
with open(N + "/frame/fc.psv") as fh:
    fh.readline()
    for l in fh:
        p = [x.strip() for x in l.rstrip("\n").split("|", 2)]
        if len(p) == 3:
            try:
                fc[(p[0], int(p[1]))] = json.loads(p[2])
            except Exception:
                pass
out = []
for l in open(N + "/results/fresh.jsonl"):
    r = json.loads(l)
    miss = [n for n, f in r["fields"].items() if f["state"] == "MISSING"]
    if not miss:
        continue
    rd = json.load(open(f"{N}/reads/{r['year']}-{r['ico']}.json"))
    t = json.dumps(rd, ensure_ascii=False)
    sd = rd.get("statementDocs") or []
    forms = {(s.get("form") or "") for s in sd}; kinds = {(s.get("kind") or "") for s in sd}
    scan = any(s.get("scan") for s in sd); ends = {(s.get("periodEnd") or "")[5:] for s in sd}
    ck = rd.get("checks") or {}
    if re.search(r"JÚ mapping|cash-basis|Přehled o majetku a závazcích|jednoduché účetnictví|Výkaz o majetku", t): cause = "JÚ (cash-basis)"
    elif any(e and e != "12-31" for e in ends): cause = "split year"
    elif "504" in forms: cause = "504 scan" if scan else "504 text"
    elif "annual-report" in kinds: cause = "annual report"
    elif ck.get("aktivaEqPasiva") is False or ck.get("vkCzDEqPasiva") is False: cause = "filing does not balance"
    elif scan: cause = "scan, business form"
    elif "xml" in kinds: cause = "XML"
    else: cause = "text, business form"
    st = fc.get((r["ico"], r["year"]), {})
    out.append([r["year"], r["stratum"], r["ico"], cause, miss, st.get("docType"), st.get("engine") or st.get("source"), r["weight"]])
json.dump(out, open(N + "/results/gettable-causes.json", "w"), indent=0)
c = collections.Counter(); v = collections.Counter(); w = collections.Counter()
for y, s, i, cause, m, dt, e, wt in out:
    c[(cause, y)] += 1; v[(cause, y)] += len(m); w[(cause, y)] += wt
print("cause | FY2024 values/firm-years (weighted firm-years) | FY2025")
for k in sorted({x[3] for x in out}, key=lambda k: -(v[(k, 2024)] + v[(k, 2025)])):
    print(f"{k} | {v[(k,2024)]}/{c[(k,2024)]} (~{w[(k,2024)]:,.0f}) | {v[(k,2025)]}/{c[(k,2025)]} (~{w[(k,2025)]:,.0f})")
print("total", sum(v[(k, 2024)] for k in {x[3] for x in out}), sum(c[(k, 2024)] for k in {x[3] for x in out}),
      sum(v[(k, 2025)] for k in {x[3] for x in out}), sum(c[(k, 2025)] for k in {x[3] for x in out}))
print("FY2024 P1 gaps:")
for x in out:
    if x[0] == 2024 and x[1].startswith("P1"):
        print("  ", x[:7])
print("missing fields", collections.Counter((x[0], f) for x in out for f in x[4]))
