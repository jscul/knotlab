"""Feed the independent recount to the shared runner."""

import gzip
import json

from recount import FEED, raw_names, read_stage


def cases():
    with gzip.open(FEED, "rt") as source:
        rows = [json.loads(line) for line in source]
    # Reach the previously omitted panel and its controls first, then read
    # every remaining archived stage.
    rows.sort(key=lambda r: (r["form"] != "MC-HOLD", len(raw_names(r["stage"])) <= 63))
    for row in rows:
        yield f'{row["form"]}:{row["start"]}:{row["round"]}', row


def run(case_id, row):
    stage = row.pop("stage")
    return row | read_stage(stage)
