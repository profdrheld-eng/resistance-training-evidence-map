"""Audit the archived analysis against a second, set-based reconstruction."""
import csv
import json
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent


def read_table(filename):
    with (ROOT / "results" / filename).open(newline="") as file:
        return list(csv.DictReader(file))


def main():
    data = json.loads((ROOT / "data/snapshot.json").read_text())
    works = {w["ref"]: w for w in data["works"]}
    assert len(works) == len(data["works"]) == 203, "Review changes to the seed bibliography"
    ids = {w["pmid"]: n for n, w in works.items() if w["pmid"]}
    assert len(ids) == sum(bool(w["pmid"]) for w in works.values())
    lists = {s["source"]: s for s in data["reference_lists"]}
    assert works.keys() == lists.keys()
    for n, s in lists.items():
        targets = s["targets"]
        assert len(targets) == len(set(targets))
        if not works[n]["pmid"]:
            assert s["status"] == "no_seed_pmid" and s["total"] is None and not targets
        elif s["status"] == "retrieval_failed":
            assert s["total"] is None and not targets
        else:
            assert s["total"] >= len(targets)
            assert s["status"] == ("indexed" if s["total"] else "no_indexed_references")
    expected = {(n, ids[t]) for n,s in lists.items() for t in s["targets"] if t in ids and ids[t] != n}
    rows = read_table("internal_citations.csv")
    assert len(rows) == len(expected)
    assert {(int(r["citing_ref"]), int(r["cited_ref"])) for r in rows} == expected
    # Publisher references 9 and 10 serve as two independent positive controls.
    assert works[120]["pmid"] == "37847373" and {(120,121), (120,124)} <= expected
    names = {n:set(w["authors"]) for n,w in works.items()}
    coauthors = read_table("coauthors.csv")
    assert sum(int(r["joint_works"]) for r in coauthors) == sum(len(a)*(len(a)-1)//2 for a in names.values())
    for r in coauthors[:10]:
        assert sum({r["author_a"],r["author_b"]} <= a for a in names.values()) == int(r["joint_works"])
    pairs = read_table("concurrent_overlap.csv")
    assert len(pairs) == sum(bool(lists[a]["targets"] and lists[b]["targets"]) for a,b in combinations(range(119,125),2))
    for p in pairs:
        a,b = (set(lists[int(p[k])]["targets"]) for k in ("ref_a","ref_b"))
        assert len(a & b) == int(p["shared_pmids"])
        assert abs(len(a & b)/len(a | b) - float(p["jaccard"])) <= 0.000051
    topic = json.loads((ROOT / "data/topic.json").read_text())
    topic_rows = read_table("topic_reach.csv")
    assert len({r["pmid"] for r in topic["records"]}) == topic["hit_count"] == len(topic_rows)
    assert {r["pmid"] for r in topic_rows} == {r["pmid"] for r in topic["records"]}
    targets_by_source = [set(s["targets"]) for s in lists.values()]
    for row in topic_rows:
        pmid = row["pmid"]
        assert bool(int(row["in_stand_bibliography"])) == (pmid in ids)
        assert int(row["number_of_seed_works_citing"]) == sum(pmid in refs for refs in targets_by_source)
    ElementTree.parse(ROOT / "results/citations.svg")
    print("Validated seed, coverage, citation directions, author counts, overlap and figure.")


if __name__ == "__main__":
    main()
