"""Refresh the frozen bibliographic snapshot using public Europe PMC endpoints."""
import argparse
import concurrent.futures
import hashlib
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
PMC = "PMC12965823"
DATA = Path(__file__).resolve().parent / "data"
HREF = "{http://www.w3.org/1999/xlink}href"


def fetch(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                return response.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def bibliography(xml):
    root = ET.fromstring(xml)
    assert root.findtext(".//article-meta/article-id[@pub-id-type='pmcid']") == PMC
    works = []
    for ref in root.findall(".//ref-list/ref"):
        links = {e.get("ext-link-type"): e.get(HREF) for e in ref.iter("ext-link")}
        meta = urllib.parse.parse_qs(links["google-scholar"])
        works.append(dict(ref=int(ref.findtext("label").strip(".")),
                          title=meta.get("title", [""])[0], authors=meta.get("author", []),
                          year=meta.get("publication_year", [""])[0],
                          doi=links.get("doi", "").lower(), pmid=links.get("pmid", "")))
    return works


def references(work):
    pmid = work["pmid"]
    if not pmid:
        return {"source": work["ref"], "status": "no_seed_pmid", "total": None, "targets": []}
    targets = set()
    seen = 0
    page = 1
    while True:
        url = f"{BASE}/MED/{pmid}/references?format=json&pageSize=1000&page={page}"
        result = json.loads(fetch(url))
        total = int(result["hitCount"])
        records = result.get("referenceList", {}).get("reference", [])
        targets.update(str(r["id"]) for r in records if r.get("source") == "MED" and r.get("id"))
        seen += len(records)
        if seen >= total:
            break
        if not records:
            raise ValueError(f"Incomplete reference list for {pmid}")
        page += 1
    return dict(source=work["ref"], status="indexed" if total else "no_indexed_references",
                total=total, targets=sorted(targets, key=int))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Reuse successful per-PMID downloads from an interrupted run")
    parser.add_argument("--xml", type=Path, help="Local copy of the position stand JATS XML")
    args = parser.parse_args()
    xml = args.xml.read_bytes() if args.xml else fetch(f"{BASE}/{PMC}/fullTextXML")
    works = bibliography(xml)
    assert len(works) == len({w["ref"] for w in works}) and len(works) > 100
    if args.cache:
        args.cache.mkdir(parents=True, exist_ok=True)

    def download(work):
        cache = args.cache / (work["pmid"] + ".json") if args.cache and work["pmid"] else None
        if cache and cache.exists():
            record = json.loads(cache.read_text())
            record["source"] = work["ref"]
            return record
        try:
            record = references(work)
        except (OSError, ValueError) as exc:
            print(f"Reference {work['ref']} (PMID {work['pmid']}): {exc}", flush=True)
            return dict(source=work["ref"], status="retrieval_failed", total=None, targets=[])
        if cache:
            cache.write_text(json.dumps(record))
        return record

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        lists = list(pool.map(download, works))
    snapshot = {"position_stand": PMC, "xml_sha256": hashlib.sha256(xml).hexdigest(), "works": works, "reference_lists": lists}
    temporary = DATA / "snapshot.tmp"
    temporary.write_text(json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")) + "\n")
    temporary.replace(DATA / "snapshot.json")


if __name__ == "__main__":
    main()
