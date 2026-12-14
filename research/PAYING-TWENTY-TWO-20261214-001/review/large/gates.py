"""Re-open every named width-24 case to verify the two last-service filters."""
from collections import Counter
import json
from math import comb
from plan import C, STUDY, choices, read, scan


def check():
    records = [r for r in read(STUDY/"reaches/discovery.json")["candidates"]
               if len(r["prepayment_names"]) == 24]
    _, book = C.seed()
    examples, answers = [], []
    for record in records:
        x = scan.actual_candidate(book.entries[0],record)
        for j,p in enumerate(examples):
            if C.matching(x.acting,(),p,()) is not None:
                answers[j]["types"].append(record["type"])
                break
        else:
            pre = x.acting
            counts = Counter()
            for pair,m in choices(pre.transpositions):
                r = C.R.step("width 24",pair,max(pre.names)+1)
                ks = C.split(pre.advance(r))
                counts[tuple(sorted(len(k.names) for k in ks))] += m
            assert sum(counts.values())==comb(24,2)
            if counts[28,]==60:
                assert counts[6,6,16]==216
            if counts[28,]==96:
                assert counts[6,22]==144 and counts[12,16]==36
            examples.append(pre)
            answers.append({"types":[record["type"]],"count":pre.count,
                            "partitions":[[k,v] for k,v in sorted(counts.items())]})
    applicable = {tuple(t["types"]) for t in answers
                  if dict((tuple(k),v) for k,v in t["partitions"])[28,] in (60,96)}
    assert applicable == {(1,2,3), (125,)} and len(records) == 23
    return answers


if __name__ == "__main__":
    print(json.dumps(check(),indent=2))
