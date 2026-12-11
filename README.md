# Mapping the evidence behind the 2026 ACSM resistance training position stand

Which publications recur across the bibliography of a professional society statement? Which researchers publish together, and how does the statement use the evidence on concurrent training?

**[Read the findings and figure](results/report.md)** · [Source publications and coverage](results/works.csv) · [Citation edges](results/internal_citations.csv) · [Co-author pairs](results/coauthors.csv)

This independent portfolio demonstration traces the references of the American College of Sports Medicine position stand *Resistance Training Prescription for Muscle Function, Hypertrophy, and Physical Performance in Healthy Adults: An Overview of Reviews*. It was published online on 5 March 2026. The concurrent-training case illustrates how to connect an observed citation with its meaning in the citing text. [PubMed](https://pubmed.ncbi.nlm.nih.gov/41843416/) · [DOI](https://doi.org/10.1249/MSS.0000000000003897)

## Reproduce the analysis

From the repository root, run the following command using Python 3.9 or later. The standard library includes SQLite. The analysis uses the committed metadata snapshot and works offline.

```sh
python3 analyse.py
```

To collect a new snapshot, run `python3 collect.py` and `python3 topic.py` with internet access and then run the analysis again. Europe PMC updates its index over time. For an interrupted reference crawl, supply a local directory with `python3 collect.py --cache /path/to/cache`. Successful responses are reused and failed requests are attempted again. Use an empty cache to refresh all source records. The frozen snapshot supports comparison with the published results. To reproduce the original output after a fresh clone, run `python3 analyse.py` followed by `git diff --exit-code -- results`.

## Data and method

1. Extract every numbered bibliography entry from the [Europe PMC JATS XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12965823/fullTextXML). Retain author names as indexed in the XML reference links, title, year, DOI and PMID where supplied.
2. For each seed PMID, request the complete paginated reference list from the [Europe PMC REST service](https://europepmc.org/RestfulWebService). Retain only targets with a MED identifier for matching. Track sources lacking a PMID separately from sources with zero indexed references. The reported reference total includes entries without a usable target PMID.
3. Load unique source–target pairs into SQLite. Join target PMIDs back to the seed bibliography to recover directed internal citations. The indicator in the figure counts distinct citing bibliography entries. Repeated links and self-links within a single record do not increase that indicator.
4. Enumerate unordered pairs of distinct listed author names per work. Count the number of shared works. Names are literal strings; no claim about unique individuals or institutional affiliations is made.
5. Check references 119–124 against the passage on strength in the position stand and verify two citations in the Huiberts review against the publisher's reference list. This qualitative check distinguishes citation from endorsement.

6. Search Europe PMC for MED records whose titles or abstracts mention concurrent training and both exercise modalities. Include first publication dates through 4 March 2026, the day before the stand was published online. Deduplicate by PMID, match the independent search to seed records and their cited targets, and count direct, second-step and combined reach. The [collector](topic.py) and [snapshot](data/topic.json) preserve the exact query. Titles and dates in the export allow individual matches to be inspected.

## Interpretation and provenance

The seed bibliography defines the scope. It is reproducible and relevant to a specific decision document, but cannot estimate the size of the whole literature or the effect of training. A professional society position stand represents professional guidance; this study does not sample government policy documents.

Metadata retrieved on 11 December 2026. Created as an AI-assisted work sample. Data retrieval, joins and figures are computed by the scripts. The source authors retain credit for their original work. No affiliation with or endorsement by ACSM or FAO is implied.

## Audit

Run `python3 verify.py` after rebuilding. It independently reconstructs the internal edges, checks two citations against the publisher's reference list, validates the co-authorship and overlap summaries, and parses the figure. The [pairwise overlap table](results/concurrent_overlap.csv) records the number of shared PMID-linked references for the six concurrent-training sources. Missing lists are excluded from pairwise comparison.
