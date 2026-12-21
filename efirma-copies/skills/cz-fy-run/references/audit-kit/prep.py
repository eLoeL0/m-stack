"""Build one blind reader card per sampled firm-year (no stored values on the card).

Incremental: only firms whose fetch is done (done-CA*.txt) and whose card is missing.
Per attachment: XML → path; PDF → per-page text layer (pdftotext) or tesseract OCR when the page has no
text, keyword score per page, statement pages (+ all pages of short docs) rendered to PNG at 150 dpi.
"""
import glob, json, os, re, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor

D = os.path.dirname(os.path.abspath(__file__))
CORPORA = [os.path.join(D, "corpus"), os.path.join(D, "boxfetch", "corpus")]
PNG = "/Users/martinhatlas/Projects/ares/.screenshots/cz-audit3-0411/pages"
CARDS = os.path.join(D, "cards")
TXT = os.path.join(D, "pagetext")
FIN = {"komplet", "rozvaha", "vzz", "priloha", "vyrocni-zprava"}
STRONG = re.compile(r"aktiva celkem|pasiva celkem|aktiva\s+celkem|vysledek hospodareni za ucetni obdobi|vlastni zdroje celkem|"
                    r"cizi zdroje celkem|vysledek hospodareni po zdaneni|provozni vysledek hospodareni|naklady celkem|vynosy celkem")
WEAK = re.compile(r"rozvaha|vykaz zisku|vlastni kapital|cizi zdroje|trzby|stalal? aktiva|obezna aktiva|kratkodobe zavazky|"
                  r"balance sheet|profit and loss|income statement|total assets")
os.makedirs(CARDS, exist_ok=True); os.makedirs(TXT, exist_ok=True)


def norm(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def pdf_pages(path):
    out = run(["pdfinfo", path]).stdout
    m = re.search(r"Pages:\s+(\d+)", out)
    return int(m.group(1)) if m else 0


def page_text(path, p, key):
    cache = os.path.join(TXT, f"{key}-p{p}.txt")
    if os.path.exists(cache):
        return open(cache).read()
    t = run(["pdftotext", "-f", str(p), "-l", str(p), "-layout", path, "-"]).stdout
    src = "text"
    if len(re.sub(r"\W", "", t)) < 80:
        img = run(["bash", "-c", f"pdftoppm -f {p} -l {p} -r 110 -gray -png '{path}' | tesseract stdin stdout --psm 6 2>/dev/null"]).stdout
        t, src = img, "ocr"
    open(cache, "w").write(f"##SRC {src}\n" + t)
    return f"##SRC {src}\n" + t


def render(path, p, out):
    if not os.path.exists(out):
        base = out[:-4]
        run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", "150", "-png", "-singlefile", path, base])
    return out


def doc_entry(ico, doc, role):
    rok = doc["rok"]
    mans, base = [], None
    for c in CORPORA:
        mans = glob.glob(os.path.join(c, ico, str(rok), f"*_{doc['dokumentId']}.manifest.json"))
        if mans:
            base = c
            break
    e = {"docId": doc["dokumentId"], "listingYear": rok, "listingType": doc["typListiny"].replace("\n", " | "),
         "role": role, "attachments": []}
    if not mans:
        e["fetch"] = "no manifest (no attachment downloaded — see fetch log NOATTACH/ERR)"
        return e
    man = json.load(open(mans[0]))
    for a in man.get("attachments", []):
        path = os.path.join(base, a["path"])
        att = {"label": a.get("label"), "ext": a.get("ext"), "path": path, "bytes": a.get("bytes")}
        if a.get("ext") == "pdf" and os.path.exists(path) and os.path.getsize(path) > 0:
            n = pdf_pages(path)
            key = f"{ico}-{doc['dokumentId']}-{os.path.basename(path)[:-4]}"
            pages = []
            for p in range(1, n + 1):
                t = page_text(path, p, key)
                src = t.split("\n", 1)[0].replace("##SRC ", "")
                nt = norm(t)
                strong, weak = len(set(STRONG.findall(nt))), len(set(WEAK.findall(nt)))
                pages.append({"p": p, "src": src, "strong": strong, "weak": weak})
            flagged = {x["p"] for x in pages if x["strong"] >= 1 or x["weak"] >= 3}
            if n <= 8:
                flagged |= set(range(1, n + 1))
            elif not flagged:
                flagged = set(range(1, min(n, 4) + 1))
            # neighbours of statement pages often hold the continuation (pasiva / VZZ second half)
            flagged |= {p + 1 for p in flagged if p + 1 <= n and n <= 40}
            att["pages"] = n
            att["textLayer"] = sum(1 for x in pages if x["src"] == "text")
            att["render"] = []
            for p in sorted(flagged)[:24]:
                png = os.path.join(PNG, ico, f"{doc['dokumentId']}-{os.path.basename(path)[:-4]}-p{p}.png")
                os.makedirs(os.path.dirname(png), exist_ok=True)
                render(path, p, png)
                att["render"].append({"p": p, "png": png, "src": pages[p - 1]["src"],
                                      "score": f"{pages[p - 1]['strong']}/{pages[p - 1]['weak']}"})
            if len(flagged) > 24:
                att["renderTruncated"] = len(flagged)
        e["attachments"].append(att)
    return e


def card(item, listing):
    ico, y = item["ico"], item["year"]
    docs = [d for d in listing.get("docs", []) if d.get("dokumentTyp") in FIN and d.get("rok") is not None]
    primary = [d for d in docs if d["rok"] == y]
    entries = [doc_entry(ico, d, "PRIMARY (listed under the target year)") for d in primary]
    entries += [doc_entry(ico, d, "SECONDARY-SPLIT (listed under the year before — open only to check a non-calendar fiscal year ending in the target year)")
                for d in docs if d["rok"] == y - 1]
    if not primary or item["stratum"] in ("P2", "P3", "P4"):
        entries += [doc_entry(ico, d, "SECONDARY-NEXT (listed under the year after — its PRIOR column may hold the target year)")
                    for d in docs if d["rok"] == y + 1]
    other = sorted({(d["rok"], d["dokumentTyp"]) for d in docs if d["rok"] not in (y - 1, y, y + 1)})
    c = {"ico": ico, "year": y, "firma": item["firma"], "pravnaForma": item["pravnaForma"],
         "listingFound": bool(listing), "subjektId": listing.get("subjektId"),
         "allStatementListingYears": sorted({d["rok"] for d in docs}), "otherYears": other, "documents": entries}
    json.dump(c, open(os.path.join(CARDS, f"{y}-{ico}.json"), "w"), ensure_ascii=False, indent=1)
    return f"{y}-{ico}: {len(entries)} docs"


def main():
    done = set()
    listings = {}
    for f in glob.glob(os.path.join(D, "fetch", "state-*", "meta-*.jsonl")) + glob.glob(os.path.join(D, "boxfetch", "state-*", "meta-*.jsonl")):
        for l in open(f):
            o = json.loads(l)
            if o.get("subjektId") is not None:  # null = register search refused (Mac IP block 29.10 13:19)
                listings[o["ico"].zfill(8)] = o
    # A firm is ready only when its shard wrote the done-marker (every document terminal). The meta line is
    # written at the START of a firm, so listing presence alone built cards before downloads finished (13:45 bug).
    done = set()
    for f in glob.glob(os.path.join(D, "fetch", "state-*", "done-*.txt")) + glob.glob(os.path.join(D, "boxfetch", "state-*", "done-*.txt")):
        done |= {l.strip().zfill(8) for l in open(f) if l.strip()}
    done &= set(listings)
    batched = set()
    for f in glob.glob(os.path.join(D, "batches", "b*.txt")):
        batched |= {l.strip() for l in open(f) if l.strip()}
    for path in glob.glob(os.path.join(CARDS, "*.json")):
        if path not in batched and os.path.basename(path)[5:13] not in done:
            os.remove(path)  # built before the firm finished downloading; rebuilt once it is done
    # Refresh: a card holding a doc without a manifest is rebuilt once its firm is done; if the rebuild gained pages,
    # its read is discarded and the card goes to redo.txt for a new batch.
    redo = os.path.join(D, "redo.txt")
    for path in glob.glob(os.path.join(CARDS, "*.json")):
        c = json.load(open(path))
        if c["ico"] not in done or not any(d.get("fetch") for d in c["documents"]):
            continue
        before = sum(1 for d in c["documents"] if d.get("fetch"))
        item = next(x for x in json.load(open(os.path.join(D, "sample.json"))) if x["ico"] == c["ico"] and x["year"] == c["year"])
        card(item, listings[c["ico"]])
        after = sum(1 for d in json.load(open(path))["documents"] if d.get("fetch"))
        if after < before:
            rd = os.path.join(D, "reads", os.path.basename(path))
            if os.path.exists(rd):
                os.rename(rd, rd + f".stale")
            open(redo, "a").write(path + "\n")
            print(f"REDO {os.path.basename(path)}: missing docs {before} -> {after}")
    sample = json.load(open(os.path.join(D, "sample.json")))
    todo = [x for x in sample if x["ico"] in done and not os.path.exists(os.path.join(CARDS, f"{x['year']}-{x['ico']}.json"))]
    with ThreadPoolExecutor(max_workers=6) as ex:
        for r in ex.map(lambda x: card(x, listings.get(x["ico"], {})), todo):
            print(r)
    print(f"cards {len(glob.glob(os.path.join(CARDS, '*.json')))} / {len(sample)} · fetched {len(done)}", file=sys.stderr)


if __name__ == "__main__":
    main()
