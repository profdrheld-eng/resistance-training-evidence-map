"""Collect an independently defined literature search for the concurrent-training case."""
import json
from urllib.parse import urlencode

from collect import BASE, DATA, fetch

QUERY = ('SRC:MED AND FIRST_PDATE:[1900-01-01 TO 2026-03-04] AND '
         '(TITLE_ABS:"concurrent training" OR TITLE_ABS:"concurrent strength and endurance training" '
         'OR TITLE_ABS:"concurrent resistance and endurance training") AND '
         '(TITLE_ABS:strength OR TITLE_ABS:resistance) AND '
         '(TITLE_ABS:endurance OR TITLE_ABS:aerobic)')


def main():
    records = {}
    cursor = "*"
    while True:
        params = dict(query=QUERY, format="json", pageSize=500, cursorMark=cursor)
        page = json.loads(fetch(f"{BASE}/search?{urlencode(params)}"))
        for item in page["resultList"]["result"]:
            records[item["id"]] = dict(pmid=item["id"], title=item["title"],
                                       year=item["pubYear"], doi=item.get("doi", ""))
        next_cursor = page.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor or len(records) >= page["hitCount"]:
            break
        cursor = next_cursor
    if len(records) != page["hitCount"]:
        raise ValueError(f"Incomplete search: retrieved {len(records)} of {page['hitCount']}")
    snapshot = dict(query=QUERY, hit_count=page["hitCount"],
                    records=sorted(records.values(), key=lambda r:int(r["pmid"])))
    temp = DATA / "topic.tmp"
    temp.write_text(json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")) + "\n")
    temp.replace(DATA / "topic.json")
    print(f"{len(records)} unique MED records")


if __name__ == "__main__":
    main()
