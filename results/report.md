# From a position stand to its citation network

The 2026 ACSM position stand draws on a bibliography of **203 entries**, published between 1945 and 2025. Of these, **175** have outgoing references indexed by Europe PMC. Across those lists, **10,717 distinct source-to-PubMed-record links** reach **6,509 distinct target PMIDs**. These totals count each target once per citing work and once overall, respectively.

![Within-bibliography citation counts](citations.svg)

**Reading the figure.** Reference 11, [American College of Sports Medicine position stand. Progression models in resistance training for healthy adults.](https://pubmed.ncbi.nlm.nih.gov/19204579/), is cited by 53 other entries in this bibliography. The graph contains **609 directed internal links**. The position stand's own citations are excluded from these counts. Incoming links describe how often a source recurs in this selected literature. They do not measure clinical importance or independent replication.

**Who published together?** The three most frequent pairs of listed author names are BJ Schoenfeld and J Grgic (11 papers), BJ Schoenfeld and JW Krieger (8 papers), B Lazinica and BJ Schoenfeld (4 papers). The [pair table](coauthors.csv) counts shared bibliography entries; ties are ordered alphabetically. Initials, name variants and truncated author lists limit identity resolution.

**Concurrent training.** The stand groups references 119–124 when discussing how concurrent aerobic and resistance exercise affects strength. They span work led by Cadore, Huiberts, Petré, Sabag, Trowell and Wilson. The authors judged the available data insufficient to determine an effect for this comparison. This documents the use of these sources to express uncertainty. It does not establish that the modalities have equivalent effects. In one traceable example, Huiberts et al. cite both Wilson et al. and Petré et al. as references 9 and 10. [Position stand](https://pmc.ncbi.nlm.nih.gov/articles/PMC12965823/) · [Huiberts et al.](https://doi.org/10.1007/s40279-023-01943-9)

Arrows run from citing document to cited work. The six links from ACSM come from the strength passage; links among reviews come from the indexed reference lists.

```mermaid
graph LR
    stand["ACSM 2026"]
    stand --> r119["EL Cadore et al. · 2013"]
    stand --> r120["RO Huiberts et al. · 2024"]
    stand --> r121["H Petré et al. · 2021"]
    stand --> r122["A Sabag et al. · 2018"]
    stand --> r123["D Trowell et al. · 2020"]
    stand --> r124["JM Wilson et al. · 2012"]
    r120 --> r121
    r120 --> r124
    r121 --> r122
    r121 --> r124
    r122 --> r124
    r123 --> r124
```

**How far does the trail reach into the topic literature?** An independent title/abstract search returned 386 PubMed records published before the position stand. The stand cites 7 directly by matched PMID; its bibliography entries cite 97; 98 are reached by either route. Every match is in the [topic-level export](topic_reach.csv). This is a measurement of identifiable citation paths through one bibliography. The query requires concurrent-training terminology and strength/resistance and endurance/aerobic language. It can miss relevant papers that use other terms. The stand uses broader questions and eligibility criteria, so the counts cannot be interpreted as its search sensitivity.

**Do these reviews draw on similar sources?** Among 15 evaluable pairs out of 15, references 121 and 122 had the largest proportional overlap: 23 shared PMIDs from lists of 62 and 53 distinct PMIDs (Jaccard index 0.25). The [overlap table](concurrent_overlap.csv) uses the intersection divided by the union of identifiable PubMed targets. Bibliographies contain background and methods papers too; this metric cannot establish overlap in included trials.

**Coverage.** Of 203 entries, 175 supplied indexed lists, 10 returned zero indexed references, 18 lacked a PMID in the seed metadata, and 0 could not be retrieved after retries. Starting with one expert document selects for the questions, languages and dates it covers. This map includes background and methods references as well as reviews. Missing identifiers and unindexed reference lists reduce observed connectivity. External targets can include primary studies and methodological works outside resistance training. Use the [work-level coverage table](works.csv) when interpreting an absent link.
