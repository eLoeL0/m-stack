"""Compare blind reads (reads/*.json) with stored values (sample.json = cz.financni_vykazy export 29.10.2026 13:16,
lineitems.psv = cz.uctovne_polozky export 29.10.2026 13:40). Writes results/compare.jsonl, results/queue.json, prints a summary.

Field classes: MATCH · ROUNDED (Kč statement stored to the thousand) · WRONG (+ sub-class SCALE / SIGN / PRIOR / OTHERROW) ·
MISSING (printed, not stored = gettable) · EXTRA0 (stored 0, not printed) · EXTRA (stored ≠ 0, not printed) · NONE (neither).
"""
import collections, difflib, glob, json, math, os, re, unicodedata

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "results"); os.makedirs(OUT, exist_ok=True)
FMAP = {"a": "aktivaCelkem", "vk": "vlastniKapital", "cz": "ciziZdroje", "t": "trzby", "p": "provozniZisk", "vh": "cistyZisk"}
SIDE = {"Strana aktív": "aktiva", "Strana pasív": "pasiva", "Výkaz ziskov a strát": "vzz"}


def num(x):
    if x in (None, "", "null"):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def code_key(code, row_no):
    c = re.sub(r"\s+", "", (code or "").upper()).replace(".+", "+").rstrip(".")
    if c.strip("*") == "" and c:
        try:
            return f"*_{int(str(row_no).strip())}"
        except (TypeError, ValueError):
            return None
    return c or None


def norm_label(s):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower())


def load_lineitems():
    li = collections.defaultdict(dict)
    with open(os.path.join(D, "frame", "lineitems.psv")) as fh:
        head = [h.strip() for h in fh.readline().split("|")]
        for line in fh:
            p = [x.strip() for x in line.rstrip("\n").split("|")]
            if len(p) != len(head):
                continue
            r = dict(zip(head, p))
            side = SIDE.get(r["typ_vykazu"], r["typ_vykazu"])
            key = r["oznacenie"].upper().replace(" ", "").rstrip(".")
            li[(r["ico"], int(r["rok"]))].setdefault((side, key), []).append((num(r["hodnota_bezna"]), num(r["hodnota_minula"]), r["nazov"]))
    return li


def classify(s, r, read, field):
    if s is None and r is None:
        return "NONE", ""
    if s is None:
        return ("MISSING0" if r == 0 else "MISSING"), ""
    if r is None:
        if s == 0:
            h = read.get("headline") or {}
            val = lambda n: num((h.get(n) or {}).get("value")) if isinstance(h.get(n), dict) else None
            if field == "vlastniKapital" and val("aktivaCelkem") is not None and val("aktivaCelkem") == val("ciziZdroje"):
                return "ZERO-PROVEN", "A = CZ on the page, so VK = 0"
            if field in ("trzby", "provozniZisk", "cistyZisk") and read.get("verdict") == "statement":
                return "ZERO-POLICY", "blank P&L row stored as 0"
            return "EXTRA0", ""
        return "EXTRA", ""
    if abs(s - r) <= 1:
        return "MATCH", ""
    if abs(s - round(r, -3)) <= 1 and abs(r) >= 1000:
        return "ROUNDED", ""
    if r != 0 and (abs(s / r - 1000) < 1 or abs(s / r - 0.001) < 1e-6):
        return "WRONG", "SCALE"
    if abs(s + r) <= 1:
        return "WRONG", "SIGN"
    rows = read.get("rows") or []
    if any(num(x.get("prior")) is not None and abs(num(x.get("prior")) - s) <= 1 for x in rows):
        return "WRONG", "PRIOR"
    if any(num(x.get("current")) is not None and abs(num(x.get("current")) - s) <= 1 for x in rows):
        return "WRONG", "OTHERROW"
    return "WRONG", "OTHER"


def line_items(read, stored):
    if not stored:
        return {"stored": 0}
    m = w = miss = 0
    wrong = []
    for x in read.get("rows") or []:
        cur = num(x.get("current"))
        if cur is None:
            continue
        side = x.get("statement")
        key = code_key(x.get("code"), x.get("rowNo"))
        cands = stored.get((side, key), []) if key else []
        if not cands and norm_label(x.get("label")) in ("aktivacelkem", "pasivacelkem"):
            cands = stored.get((side, "CELKEM"), [])
        rl = norm_label(x.get("label"))
        # a code can repeat inside one statement (VZZ: Roman I. tržby vs letter I. úpravy hodnot) — require the labels to agree
        cands = [c for c in cands if not rl or not norm_label(c[2]) or rl[:12] == norm_label(c[2])[:12]
                 or difflib.SequenceMatcher(None, rl[:40], norm_label(c[2])[:40]).ratio() >= 0.6]
        hit = cands[0] if cands else None
        if hit is None:
            miss += 1
            continue
        if hit[0] is not None and abs(hit[0] - cur) <= 1:
            m += 1
        else:
            w += 1
            wrong.append({"side": side, "code": key, "label": x.get("label"), "stored": hit[0], "read": cur, "page": x.get("page")})
    return {"stored": sum(len(v) for v in stored.values()), "match": m, "wrong": w, "readNotStored": miss, "wrongRows": wrong[:12]}


def main():
    sample = {(x["year"], x["ico"]): x for x in json.load(open(os.path.join(D, "sample.json")))}
    li = load_lineitems()
    recs, queue = [], []
    for path in sorted(glob.glob(os.path.join(D, "reads", "*.json"))):
        read = json.load(open(path))
        key = (int(read["year"]), str(read["ico"]).zfill(8))
        smp = sample.get(key)
        if smp is None:
            continue
        st = smp["stored"] or {}
        head = read.get("headline") or {}
        fields = {}
        for k, name in FMAP.items():
            s = num(st.get(k))
            h = head.get(name) if isinstance(head, dict) else None
            r = num(h.get("value")) if isinstance(h, dict) else None
            cls, sub = classify(s, r, read, name)
            fields[name] = {"stored": s, "read": r, "class": cls, "sub": sub,
                            "conf": h.get("confidence") if isinstance(h, dict) else None,
                            "page": h.get("page") if isinstance(h, dict) else None,
                            "docId": h.get("docId") if isinstance(h, dict) else None}
            if cls in ("WRONG", "MISSING", "EXTRA", "EXTRA0"):
                queue.append({"year": key[0], "ico": key[1], "field": name, "stored": s, "read": r, "class": cls, "sub": sub,
                              "stratum": smp["stratum"], "storedDoc": smp.get("doc"), "readDoc": fields[name]["docId"],
                              "readPage": fields[name]["page"], "verdict": read.get("verdict")})
        rec = {"year": key[0], "ico": key[1], "stratum": smp["stratum"], "weight": smp["weight"], "verdict": read.get("verdict"),
               "storedDoc": smp.get("doc"), "engine": smp.get("engine"), "fields": fields,
               "lineItems": line_items(read, li.get((key[1], key[0]))), "checks": read.get("checks")}
        rec["firmWrong"] = any(f["class"] == "WRONG" for f in fields.values())
        rec["firmGettable"] = any(f["class"] == "MISSING" for f in fields.values())
        rec["fullBalanceGettable"] = all(fields[n]["read"] is not None for n in ("aktivaCelkem", "vlastniKapital", "ciziZdroje")) \
            and not all(fields[n]["stored"] is not None for n in ("aktivaCelkem", "vlastniKapital", "ciziZdroje"))
        recs.append(rec)
    with open(os.path.join(OUT, "compare.jsonl"), "w") as fh:
        for r in recs:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    json.dump(queue, open(os.path.join(OUT, "queue.json"), "w"), ensure_ascii=False, indent=1)
    by = collections.defaultdict(collections.Counter)
    for r in recs:
        b = by[(r["year"], r["stratum"])]
        b["n"] += 1; b["wrong"] += r["firmWrong"]; b["gettable"] += r["firmGettable"]; b["fullBalGettable"] += r["fullBalanceGettable"]
        b["verdict:" + str(r["verdict"])] += 1
        for f in r["fields"].values():
            b[f["class"]] += 1
    for k in sorted(by):
        print(k, dict(by[k]))
    print("queue", len(queue), collections.Counter(q["class"] + ("/" + q["sub"] if q["sub"] else "") for q in queue))


if __name__ == "__main__":
    main()
