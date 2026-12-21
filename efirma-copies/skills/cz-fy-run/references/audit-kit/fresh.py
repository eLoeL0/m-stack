"""Part B (04.11.2026): per-field states of the FRESH sample (results/compare.jsonl + findings.json of this run),
stored = the 04.11.2026 14:42 export (sample.json). Same truth / judge rules as recheck.py, so rates.py reads both.
Writes results/fresh.jsonl. Field states also carry the verified value, so zero-only gaps can be counted apart.
"""
import json, os

import recheck

D = os.path.dirname(os.path.abspath(__file__))


def proof(year, ico):
    p = os.path.join(D, "reads", f"{year}-{ico}.json")
    h = (json.load(open(p)).get("headline") or {}) if os.path.exists(p) else {}
    v = lambda n: recheck.num(h[n].get("value")) if isinstance(h.get(n), dict) else None
    a, vk, cz = v("aktivaCelkem"), v("vlastniKapital"), v("ciziZdroje")
    if a is not None and cz is not None and vk is None and abs(a - cz) <= 1:
        return "A=CZ"
    if a is not None and vk is not None and cz is None and abs(a - vk) <= 1:
        return "A=VK"
    return ""


def main():
    findings = {(f["year"], f["ico"], f["field"]): f for f in json.load(open(os.path.join(D, "results", "findings.json")))}
    with open(os.path.join(D, "results", "fresh.jsonl"), "w") as fh:
        for line in open(os.path.join(D, "results", "compare.jsonl")):
            r = json.loads(line)
            out = {}
            for name, f0 in r["fields"].items():
                f = dict(f0, _proof=proof(r["year"], r["ico"]))
                fi = findings.get((r["year"], r["ico"], name))
                kind, val = recheck.truth(f, fi)
                out[name] = {"truth": val, "kind": kind, "stored": f["stored"],
                             "state": recheck.judge(kind, val, f["stored"], name, f),
                             "outcome": (fi or {}).get("outcome")}
            fh.write(json.dumps({"year": r["year"], "ico": r["ico"], "stratum": r["stratum"], "weight": r["weight"],
                                 "verdict": r["verdict"], "fields": out}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
