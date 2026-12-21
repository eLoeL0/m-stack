"""Cut verifier batches from results/queue.json (+ boss-added line-item cases in extra-cases.json).
One line per disputed field; all cases of one firm-year stay in one batch. X/Y order comes from a hash so the
verifier cannot tell which value is production's; the key goes to verify-key.jsonl (boss only).
Usage: mkverify.py [firm-years per batch, default 12]
"""
import collections, hashlib, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(D, "verify"), exist_ok=True); os.makedirs(os.path.join(D, "vbatches"), exist_ok=True)
cap = int(sys.argv[1]) if len(sys.argv) > 1 else 12
queue = json.load(open(os.path.join(D, "results", "queue.json")))
extra = os.path.join(D, "extra-cases.json")
if os.path.exists(extra):
    queue += json.load(open(extra))
keyf = os.path.join(D, "verify-key.jsonl")
known = {json.loads(l)["case"] for l in open(keyf)} if os.path.exists(keyf) else set()
fmt = lambda v: "NOT PRINTED" if v is None else f"{v:,.0f}".replace(",", " ")
by = collections.OrderedDict()
for q in sorted(queue, key=lambda q: (q["year"], q["ico"], q["field"])):
    case = f"{q['year']}-{q['ico']}-{q['field']}".replace(":", "_").replace("*", "s")
    if case in known:
        continue
    swap = int(hashlib.sha1(case.encode()).hexdigest(), 16) % 2 == 1
    x, y = (q["read"], q["stored"]) if swap else (q["stored"], q["read"])
    by.setdefault((q["year"], q["ico"]), []).append((case, q, x, y, swap))
firms = list(by.items())
n = len([f for f in os.listdir(os.path.join(D, "vbatches")) if f.startswith("v")])
made = 0
with open(keyf, "a") as kf:
    for i in range(0, len(firms), cap):
        lines = []
        for (year, ico), cases in firms[i:i + cap]:
            card = os.path.join(D, "cards", f"{year}-{ico}.json")
            for case, q, x, y, swap in cases:
                lines.append(f"{case} · {year} · {ico} · {q['field']} · X = {fmt(x)} · Y = {fmt(y)} · {card}")
                kf.write(json.dumps({"case": case, "X": "read" if swap else "stored", "Y": "stored" if swap else "read", **q},
                                    ensure_ascii=False) + "\n")
        n += 1; made += 1
        open(os.path.join(D, "vbatches", f"v{n:02d}.txt"), "w").write("\n".join(lines) + "\n")
        print(f"v{n:02d}: {len(firms[i:i + cap])} firm-years, {len(lines)} cases")
print(f"{sum(len(c) for _, c in firms)} new cases in {made} batch(es)")
