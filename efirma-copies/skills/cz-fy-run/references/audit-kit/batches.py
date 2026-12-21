"""Group ready, unassigned cards into reader batches (~10 firm-years or ~70 rendered pages).

Cards with no filing for the target window are recorded as `no-filing` reads by the boss (no reader needed).
Usage: batches.py [--final]   (--final also flushes a small last batch)
"""
import glob, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(D, "batches"), exist_ok=True)
os.makedirs(os.path.join(D, "reads"), exist_ok=True)
assigned = set()
for f in glob.glob(os.path.join(D, "batches", "b*.txt")):
    assigned |= {l.strip() for l in open(f) if l.strip()}
REDO = os.path.join(D, "redo.txt")
redo = {l.strip() for l in open(REDO) if l.strip()} if os.path.exists(REDO) else set()
assigned -= redo
ready, auto = [], 0
for path in sorted(glob.glob(os.path.join(D, "cards", "*.json"))):
    if path in assigned:
        continue
    c = json.load(open(path))
    if not c["documents"]:
        out = os.path.join(D, "reads", os.path.basename(path))
        if not os.path.exists(out):
            json.dump({"ico": c["ico"], "year": c["year"], "reader": "boss-script", "verdict": "no-filing",
                       "verdictWhy": f"register lists no statement/notes/annual report for {c['year'] - 1}–{c['year'] + 1} "
                                     f"(statement years listed: {c['allStatementListingYears']})",
                       "statementDocs": [], "headline": None, "rows": []}, open(out, "w"), ensure_ascii=False, indent=1)
            auto += 1
        continue
    pages = sum(len(a.get("render", [])) for d in c["documents"] for a in d["attachments"])
    ready.append((path, max(pages, 1)))
n = len(glob.glob(os.path.join(D, "batches", "b*.txt")))
cur, load, made = [], 0, []
for path, pages in ready:
    cur.append(path); load += pages
    if len(cur) >= 10 or load >= 70:
        made.append(cur); cur, load = [], 0
if cur and ("--final" in sys.argv or len(cur) >= 8):
    made.append(cur)
batched = {p for b in made for p in b}
open(REDO, "w").write("".join(p + "\n" for p in sorted(redo - batched)))
for b in made:
    n += 1
    open(os.path.join(D, "batches", f"b{n:02d}.txt"), "w").write("\n".join(b) + "\n")
    print(f"b{n:02d}: {len(b)} cards")
print(f"auto no-filing {auto} · unbatched ready {len(ready) - sum(len(b) for b in made)}")
