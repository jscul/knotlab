"""Verify the historical rep7 lead under the generic S comparison code."""

import gzip
import json
import os
from pathlib import Path
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
ROOT_EXPERIMENT = ROOT / "experiments" / TICKET / f"{TICKET}-E001_two_marks"
sys.path.insert(0,str(ROOT_EXPERIMENT))

from controls import Comparisons
from job import run_tape
from rep7 import MARK, R, TARGET, USE, payment, read_run
from scan import Chronological


def main():
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    began = perf_counter()
    alias_roster = ((0,1,3),(0,2,4))
    payment_fixture = [{"birth":1,"knot":[0,1,2],"held_pair":[1,2]}]
    historical = payment(alias_roster,payment_fixture,allow_alternates_before=2)
    exact = payment(alias_roster,payment_fixture,allow_alternates_before=1)
    assert historical["alternates"][0]["chosen_payer"]==(0,1) and historical["first_unpaid"] is None
    assert historical["first_missing_actual_payer"]==exact["first_unpaid"]==1
    refs,base,_,_,events = read_run()
    early,live = [],[]
    with Chronological(base) as scanner:
        for event in events[:USE]:
            live.append(event)
            _,pairs = scanner.observe(event)
            early.extend(c for c in pairs if c["early"]["age"]==MARK and c["early"]["axes"]==R and c["later"]["axes"]==TARGET)
    assert len(early)==1 and early[0]["early"]["lower_rows"]==[11]
    result = Comparisons(base,live).probe(early[0])
    chosen = result["tested_choices"][0]
    assert result["status"]==chosen["status"]=="provisional_complete" and chosen["role"]=={"holder":28,"introduced":8}
    assert all(len(c["aligned"])==240 for c in chosen["introducing_paid_return"].values())
    assert all(len(c)==96 for c in chosen["required_mates"].values())
    ordered = run_tape(base,events)
    first = ordered["winner"]
    assert ordered["summary"]["end_scored_birth"]==58 and first["earlier_axes"]==R
    assert first["later_axes"]==(28,29,32,45) and first["retired"]==35
    assert all(len(row["before"])==len(row["sibling"])==813 for row in first["physical_later_siblings"].values())
    report = {"scope":"retrospective saved N replicate 7","historical_receipt":refs,"nominated_29_replacement":result,
              "first_in_s_order":first,"first_in_s_order_summary":ordered["summary"],"new_draws":0,
              "synthetic_alias_receipts":{"strict_at_mark":exact,"historical_before_mark":historical},
              "seconds":perf_counter()-began,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    destination = HERE / "controls.json.gz"
    destination.write_bytes(gzip.compress(json.dumps(report,sort_keys=True,separators=(",", ":")).encode(),mtime=0))
    print(json.dumps({k:v for k,v in report.items() if k not in ("nominated_29_replacement","first_in_s_order","historical_receipt","synthetic_alias_receipts")},sort_keys=True))


if __name__=="__main__":
    main()
