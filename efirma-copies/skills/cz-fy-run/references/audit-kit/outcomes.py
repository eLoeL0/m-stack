"""Merge compare results with verifier decisions → results/outcomes.jsonl (one line per firm-year) + results/findings.json.

Per case (verify-key.jsonl maps X/Y to stored/read):
  decision picks the STORED side        → production right (reader error if the classes differed)
  decision picks the READ side          → WRONG → our error · MISSING → gettable · EXTRA → stored value not printed
  NEITHER (verifier value)              → our error if we stored a value; gettable if we stored nothing
  CANNOT-DECIDE / no verify file        → unresolved (counted apart, never as an error)
Boss overrides (boss-overrides.json: {case: {"outcome": ..., "why": ...}}) win over everything.
"""
import collections, glob, json, os

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(D, "results")
num = lambda v: None if v in (None, "", "NOT PRINTED") else float(v)
keys = {}
for l in open(os.path.join(D, "verify-key.jsonl")):
    k = json.loads(l); keys[k["case"]] = k
over = json.load(open(os.path.join(D, "boss-overrides.json"))) if os.path.exists(os.path.join(D, "boss-overrides.json")) else {}
# only cases that are still disputed after the latest compare (re-reads after late downloads resolved some)
live = set()
for q in json.load(open(os.path.join(R, "queue.json"))) + (json.load(open(os.path.join(D, "extra-cases.json"))) if os.path.exists(os.path.join(D, "extra-cases.json")) else []):
    live.add(f"{q['year']}-{q['ico']}-{q['field']}".replace(":", "_").replace("*", "s"))
findings = []
for case, k in keys.items():
    if case not in live:
        continue
    vf = os.path.join(D, "verify", case + ".json")
    v = json.load(open(vf)) if os.path.exists(vf) else None
    dec = (v or {}).get("decision")
    side = k.get(dec) if dec in ("X", "Y") else None
    stored, read = k["stored"], k["read"]
    if case in over:
        out = over[case]["outcome"]
    elif v is None or dec in (None, "CANNOT-DECIDE"):
        out = "UNRESOLVED"
    elif side == "stored":
        out = "PROD-RIGHT"
    elif side == "read":
        out = {"WRONG": "OUR-ERROR", "MISSING": "GETTABLE", "EXTRA": "STORED-NOT-PRINTED", "EXTRA0": "STORED-ZERO-NOT-PRINTED",
               "LI-WRONG": "OUR-ERROR", "LI-FX": "OUR-ERROR"}.get(k["class"], "OUR-ERROR")
    else:  # NEITHER
        vv = num((v or {}).get("value"))
        if stored is None:
            out = "GETTABLE" if vv not in (None, 0) else ("GETTABLE-ZERO" if vv == 0 else "PROD-RIGHT")
        else:
            out = "PROD-RIGHT" if vv is not None and abs(vv - stored) <= 1 else "OUR-ERROR"
    if out == "GETTABLE" and num((v or {}).get("value")) == 0:
        out = "GETTABLE-ZERO"
    findings.append({"case": case, "year": k["year"], "ico": k["ico"], "stratum": k["stratum"], "field": k["field"],
                     "class": k["class"], "stored": stored, "read": read, "decision": dec,
                     "verified": (v or {}).get("value"), "confidence": (v or {}).get("confidence"),
                     "crop": (v or {}).get("crop"), "why": (over.get(case) or {}).get("why") or (v or {}).get("why"),
                     "outcome": out})
json.dump(findings, open(os.path.join(R, "findings.json"), "w"), ensure_ascii=False, indent=1)
byfirm = collections.defaultdict(list)
for f in findings:
    byfirm[(f["year"], f["ico"])].append(f)
sample = {(x["year"], x["ico"]): x for x in json.load(open(os.path.join(D, "sample.json")))}
with open(os.path.join(R, "outcomes.jsonl"), "w") as fh:
    for l in open(os.path.join(R, "compare.jsonl")):
        r = json.loads(l)
        fs = byfirm.get((r["year"], r["ico"]), [])
        bal = ("aktivaCelkem", "vlastniKapital", "ciziZdroje")
        stored_bal = all(r["fields"][n]["stored"] is not None for n in bal)
        got_bal = all(r["fields"][n]["stored"] is not None or any(f["field"] == n and f["outcome"] == "GETTABLE" for f in fs) for n in bal)
        s = sample[(r["year"], r["ico"])]
        rd = json.load(open(os.path.join(D, "reads", f"{r['year']}-{r['ico']}.json")))
        ck = rd.get("checks") or {}
        hv = {n: num(((rd.get("headline") or {}).get(n) or {}).get("value")) if isinstance((rd.get("headline") or {}).get(n), dict) else None
              for n in ("aktivaCelkem", "vlastniKapital", "ciziZdroje", "casoveRozliseniPasiv")}
        closes = ck.get("vkCzDEqPasiva") is True or (None not in (hv["aktivaCelkem"], hv["vlastniKapital"], hv["ciziZdroje"]) and
                 abs(hv["aktivaCelkem"] - hv["vlastniKapital"] - hv["ciziZdroje"] - (hv["casoveRozliseniPasiv"] or 0)) <= 2000)
        fh.write(json.dumps({"year": r["year"], "ico": r["ico"], "stratum": r["stratum"], "popN": s["popN"], "verdict": r["verdict"],
                             "firmWrong": any(f["outcome"] in ("OUR-ERROR", "STORED-NOT-PRINTED") and not f["field"].startswith("lineItem") for f in fs),
                             "firmLineItemWrong": any(f["outcome"] == "OUR-ERROR" and f["field"].startswith("lineItem") for f in fs),
                             "firmGettable": any(f["outcome"] == "GETTABLE" for f in fs),
                             "fullBalGettable": (not stored_bal) and got_bal,
                             "fullBalGettableClean": (not stored_bal) and got_bal and closes,
                             "firmGettableClean": any(f["outcome"] == "GETTABLE" and (
                                 (f["field"] in bal and closes) or
                                 (f["field"] in ("trzby", "provozniZisk", "cistyZisk") and ck.get("vzzChainCloses") is not False))
                                 for f in fs),
                             "unresolved": sum(1 for f in fs if f["outcome"] == "UNRESOLVED"),
                             "outcomes": {f["field"]: f["outcome"] for f in fs}}, ensure_ascii=False) + "\n")
print(collections.Counter(f["outcome"] for f in findings))
print(collections.Counter((f["class"], f["outcome"]) for f in findings))
