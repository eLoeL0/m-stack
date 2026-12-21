"""Part A (04.11.2026): re-check the firm-years of an earlier audit run against the DB of today.

Usage: recheck.py <run dir name, for example cz-parse-audit or cz-reaudit-3110> <out tag>
Truth per headline value = that run's verified page value (its results/compare.jsonl + results/findings.json).
Now = cz.financni_vykazy export of this run (frame/rows<Y>.psv). Writes results/recheck-<tag>.jsonl, prints a summary.

Truth kinds: VALUE (page prints this number) · EMPTY (page prints nothing for it) · UNKNOWN (unverified printed 0 / dash,
filer self-contradiction, unresolved) → UNKNOWN values are left out of every rate, the same as on 29.10.
States: RIGHT · WRONG (stored ≠ page) · MISSING (page prints it, empty) · OK-EMPTY · EXTRA (stored, page prints nothing).
"""
import collections, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(os.path.dirname(D), sys.argv[1] if len(sys.argv) > 1 else "cz-parse-audit")
TAG = sys.argv[2] if len(sys.argv) > 2 else "2910"
FMAP = {"a": "aktivaCelkem", "vk": "vlastniKapital", "cz": "ciziZdroje", "t": "trzby", "p": "provozniZisk", "vh": "cistyZisk"}


def num(x):
    try:
        return None if x in (None, "", "null") else float(x)
    except ValueError:
        return None


def same(a, b):
    return abs(a - b) <= 1 or (abs(b) >= 1000 and abs(a - round(b, -3)) <= 1)


def now_rows(year):
    out = {}
    with open(os.path.join(D, "frame", f"rows{year}.psv")) as fh:
        head = [h.strip() for h in fh.readline().split("|")]
        for line in fh:
            p = [x.strip() for x in line.rstrip("\n").split("|")]
            if len(p) == len(head):
                r = dict(zip(head, p))
                out.setdefault(r["ico"], r)
    return out


def truth(f, finding):
    cls = f["class"]
    if finding is not None:
        o = finding["outcome"]
        if o in ("GETTABLE", "OUR-ERROR"):
            return "VALUE", num(finding["verified"])
        if o == "GETTABLE-ZERO":
            return "VALUE", 0.0
        if o == "STORED-NOT-PRINTED":
            return "EMPTY", None
        if o == "PROD-RIGHT":
            return ("VALUE", f["stored"]) if f["stored"] is not None else ("EMPTY", None)
        return "UNKNOWN", None
    if cls in ("MATCH", "ROUNDED"):
        return "VALUE", f["read"]
    if cls in ("ZERO-POLICY", "ZERO-PROVEN"):
        return "VALUE", 0.0
    if cls == "NONE":
        return "EMPTY", None
    return "UNKNOWN", None


def judge(kind, val, stored, name, f):
    """UNKNOWN truth stays UNKNOWN unless a stored 0 matches the printed 0 / dash. A stored 0 for a value the page leaves
    blank is right when the page arithmetic proves it (A = CZ → VK 0, A = VK → CZ 0, blank P&L row → 0)."""
    if kind == "UNKNOWN":
        return "RIGHT-ZERO" if stored == 0 and f["class"] == "MISSING0" else "UNKNOWN"
    if kind == "VALUE":
        return "MISSING" if stored is None else ("RIGHT" if same(stored, val) else "WRONG")
    if stored is None:
        return "OK-EMPTY"
    return "RIGHT-ZERO" if stored == 0 and name in PROVEN.get(f["_proof"], ()) else "EXTRA"


PROVEN = {"A=CZ": ("vlastniKapital", "trzby", "provozniZisk", "cistyZisk"), "A=VK": ("ciziZdroje", "trzby", "provozniZisk", "cistyZisk"),
          "": ("trzby", "provozniZisk", "cistyZisk")}


def proof(year, ico):
    p = os.path.join(OLD, "reads", f"{year}-{ico}.json")
    h = (json.load(open(p)).get("headline") or {}) if os.path.exists(p) else {}
    v = lambda n: num(h[n].get("value")) if isinstance(h.get(n), dict) else None
    a, vk, cz = v("aktivaCelkem"), v("vlastniKapital"), v("ciziZdroje")
    if a is not None and cz is not None and vk is None and abs(a - cz) <= 1:
        return "A=CZ"
    if a is not None and vk is not None and cz is None and abs(a - vk) <= 1:
        return "A=VK"
    return ""


def main():
    findings = {(f["year"], f["ico"], f["field"]): f for f in json.load(open(os.path.join(OLD, "results", "findings.json")))}
    now = {y: now_rows(y) for y in (2024, 2025)}
    recs, tally = [], collections.Counter()
    for line in open(os.path.join(OLD, "results", "compare.jsonl")):
        r = json.loads(line)
        cur = now[r["year"]].get(r["ico"])
        out = {}
        for k, name in FMAP.items():
            f = dict(r["fields"][name], _proof=proof(r["year"], r["ico"]))
            kind, val = truth(f, findings.get((r["year"], r["ico"], name)))
            then, nowv = f["stored"], num(cur.get(k)) if cur else None
            state, state_then = judge(kind, val, nowv, name, f), judge(kind, val, then, name, f)
            moved = (then is None) != (nowv is None) or (then is not None and nowv is not None and abs(then - nowv) > 1)
            out[name] = {"truth": val, "kind": kind, "then": then, "now": nowv, "state": state, "stateThen": state_then, "moved": moved}
            tally[(r["year"], state_then, "->", state)] += 1
        recs.append({"year": r["year"], "ico": r["ico"], "stratum": r["stratum"], "weight": r["weight"],
                     "rowNow": (cur or {}).get("id"), "engineNow": (cur or {}).get("s"), "docNow": (cur or {}).get("doc"),
                     "fields": out})
    with open(os.path.join(D, "results", f"recheck-{TAG}.jsonl"), "w") as fh:
        for x in recs:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    for k in sorted(tally):
        print(k, tally[k])


if __name__ == "__main__":
    main()
