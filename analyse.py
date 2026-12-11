"""Rebuild the figure, report and export tables offline from the snapshot."""
import csv
import json
import sqlite3
from collections import Counter
from itertools import combinations
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def table(name, header, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def chart(ranking, works):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="330" viewBox="0 0 760 330" role="img">',
             '<title>Most frequently cited works within the position stand bibliography</title>',
             '<rect width="760" height="330" fill="#faf9f5"/>',
             '<g font-family="sans-serif" fill="#123836">',
             '<text x="20" y="33" font-size="21">Which sources recur across the bibliography?</text>',
             '<text x="20" y="58" font-size="13">Number of other listed works citing each source in Europe PMC</text>']
    for i, (ref, count) in enumerate(ranking[:8]):
        w = works[ref]
        name = w["authors"][0] if w["authors"] else "Group author"
        label = f"{name} ({w['year']}) · ref {ref}"
        y = 81 + i * 30
        width = 410 * count / ranking[0][1]
        parts += [f'<text x="20" y="{y+13}" font-size="14">{escape(label)}</text>',
                  f'<rect x="260" y="{y}" width="{width:.1f}" height="16" fill="#237b74"/>',
                  f'<text x="{270+width:.1f}" y="{y+13}" font-size="14">{count}</text>']
    (OUT / "citations.svg").write_text("\n".join(parts + ["</g></svg>\n"]))


def main():
    data = json.loads((ROOT / "data/snapshot.json").read_text())
    works = {w["ref"]: w for w in data["works"]}
    lists = data["reference_lists"]
    assert len(works) == len(data["works"]) == len(lists)
    assert set(works) == {s["source"] for s in lists}
    OUT.mkdir(exist_ok=True)
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE works(ref INTEGER PRIMARY KEY, pmid TEXT UNIQUE);
        CREATE TABLE citations(source INTEGER, target_pmid TEXT, PRIMARY KEY(source,target_pmid));
    """)
    db.executemany("INSERT INTO works VALUES (?,?)", ((n,w["pmid"] or None) for n,w in works.items()))
    db.executemany("INSERT INTO citations VALUES (?,?)", ((s["source"],t) for s in lists for t in s["targets"]))
    db.execute("""CREATE VIEW internal AS SELECT source, ref AS target
                  FROM citations JOIN works ON citations.target_pmid=works.pmid WHERE source<>ref""")
    edges = list(db.execute("SELECT source,target FROM internal ORDER BY source,target"))
    ranking = list(db.execute("SELECT target,COUNT(*) AS n FROM internal GROUP BY target ORDER BY n DESC,target"))
    n_links, n_targets = db.execute("SELECT COUNT(*),COUNT(DISTINCT target_pmid) FROM citations").fetchone()
    indexed = sum(s["status"]=="indexed" for s in lists)
    coverage = Counter(s["status"] for s in lists)
    statuses = {s["source"]: s for s in lists}
    table("works.csv", ["ref","pmid","doi","year","title","listed_authors","reference_coverage","index_reported_total"],
          ((n,w["pmid"],w["doi"],w["year"],w["title"]," | ".join(w["authors"]),statuses[n]["status"],statuses[n]["total"])
           for n,w in works.items()))
    table("internal_citations.csv", ["citing_ref","cited_ref"], edges)
    authors = Counter(pair for w in works.values() for pair in combinations(sorted(set(w["authors"])),2))
    table("coauthors.csv", ["author_a","author_b","joint_works"],
          ((a,b,n) for (a,b),n in sorted(authors.items(), key=lambda p:(-p[1],p[0]))))
    # Shared references indicate overlap in cited literature; they include methods papers.
    concurrent = range(119, 125)
    overlap = []
    for left, right in combinations(concurrent, 2):
        a = set(statuses[left]["targets"])
        b = set(statuses[right]["targets"])
        if a and b:
            shared = len(a & b)
            overlap.append((left, right, len(a), len(b), shared, shared / len(a | b)))
    overlap.sort(key=lambda row: (-row[5], row[0], row[1]))
    table("concurrent_overlap.csv",
          ["ref_a","ref_b","targets_a","targets_b","shared_pmids","jaccard"],
          ((*row[:5], f"{row[5]:.4f}") for row in overlap))
    overlap_note = "No pair had two available indexed reference lists."
    if overlap:
        a, b, na, nb, shared, similarity = overlap[0]
        overlap_note = (f"Among {len(overlap)} evaluable pairs out of 15, references {a} and {b} "
                        f"had the largest proportional overlap: {shared} shared PMIDs from lists "
                        f"of {na} and {nb} distinct PMIDs (Jaccard index {similarity:.2f}).")
    topic = json.loads((ROOT / "data/topic.json").read_text())
    seed_ids = {w["pmid"] for w in works.values() if w["pmid"]}
    citing_counts = dict(db.execute("SELECT target_pmid,COUNT(*) FROM citations GROUP BY target_pmid"))
    topic_rows = [(r["pmid"], r["year"], r["doi"], r["title"], int(r["pmid"] in seed_ids),
                   citing_counts.get(r["pmid"], 0)) for r in topic["records"]]
    table("topic_reach.csv", ["pmid","year","doi","title","in_stand_bibliography",
                              "number_of_seed_works_citing"], topic_rows)
    direct = sum(row[4] for row in topic_rows)
    second = sum(row[5] > 0 for row in topic_rows)
    either = sum(bool(row[4] or row[5]) for row in topic_rows)
    # The six stand-to-review links come from the cited passage; review-to-review links use PMIDs.
    diagram = ["graph LR", '    stand["ACSM 2026"]']
    for n in concurrent:
        w = works[n]
        diagram.append(f'    stand --> r{n}["{w["authors"][0]} et al. · {w["year"]}"]')
    diagram.extend(f"    r{a} --> r{b}" for a,b in edges if a in concurrent and b in concurrent)
    mermaid = "\n".join(diagram)
    chart(ranking, works)
    years = [w["year"] for w in works.values() if w["year"]]
    peak, count = ranking[0]
    peak_url = f"https://pubmed.ncbi.nlm.nih.gov/{works[peak]['pmid']}/"
    leaders = [f"{a} and {b} ({n} papers)" for (a,b),n in sorted(authors.items(),key=lambda p:(-p[1],p[0]))[:3]]
    report = f"""# From a position stand to its citation network

The 2026 ACSM position stand draws on a bibliography of **{len(works)} entries**, published between {min(years)} and {max(years)}. Of these, **{indexed}** have outgoing references indexed by Europe PMC. Across those lists, **{n_links:,} distinct source-to-PubMed-record links** reach **{n_targets:,} distinct target PMIDs**. These totals count each target once per citing work and once overall, respectively.

![Within-bibliography citation counts](citations.svg)

**Reading the figure.** Reference {peak}, [{works[peak]['title']}]({peak_url}), is cited by {count} other entries in this bibliography. The graph contains **{len(edges)} directed internal links**. The position stand's own citations are excluded from these counts. Incoming links describe how often a source recurs in this selected literature. They do not measure clinical importance or independent replication.

**Who published together?** The three most frequent pairs of listed author names are {', '.join(leaders)}. The [pair table](coauthors.csv) counts shared bibliography entries; ties are ordered alphabetically. Initials, name variants and truncated author lists limit identity resolution.

**Concurrent training.** The stand groups references 119–124 when discussing how concurrent aerobic and resistance exercise affects strength. They span work led by Cadore, Huiberts, Petré, Sabag, Trowell and Wilson. The authors judged the available data insufficient to determine an effect for this comparison. This documents the use of these sources to express uncertainty. It does not establish that the modalities have equivalent effects. In one traceable example, Huiberts et al. cite both Wilson et al. and Petré et al. as references 9 and 10. [Position stand](https://pmc.ncbi.nlm.nih.gov/articles/PMC12965823/) · [Huiberts et al.](https://doi.org/10.1007/s40279-023-01943-9)

Arrows run from citing document to cited work. The six links from ACSM come from the strength passage; links among reviews come from the indexed reference lists.

```mermaid
{mermaid}
```

**How far does the trail reach into the topic literature?** An independent title/abstract search returned {len(topic_rows)} PubMed records published before the position stand. The stand cites {direct} directly by matched PMID; its bibliography entries cite {second}; {either} are reached by either route. Every match is in the [topic-level export](topic_reach.csv). This is a measurement of identifiable citation paths through one bibliography. The query requires concurrent-training terminology and strength/resistance and endurance/aerobic language. It can miss relevant papers that use other terms. The stand uses broader questions and eligibility criteria, so the counts cannot be interpreted as its search sensitivity.

**Do these reviews draw on similar sources?** {overlap_note} The [overlap table](concurrent_overlap.csv) uses the intersection divided by the union of identifiable PubMed targets. Bibliographies contain background and methods papers too; this metric cannot establish overlap in included trials.

**Coverage.** Of {len(works)} entries, {indexed} supplied indexed lists, {coverage["no_indexed_references"]} returned zero indexed references, {coverage["no_seed_pmid"]} lacked a PMID in the seed metadata, and {coverage["retrieval_failed"]} could not be retrieved after retries. Starting with one expert document selects for the questions, languages and dates it covers. This map includes background and methods references as well as reviews. Missing identifiers and unindexed reference lists reduce observed connectivity. External targets can include primary studies and methodological works outside resistance training. Use the [work-level coverage table](works.csv) when interpreting an absent link.
"""
    (OUT / "report.md").write_text(report)
    print(f"{len(works)} seed works, {n_links} links, {len(edges)} internal edges")


if __name__ == "__main__":
    main()
