"""Sum the old physical-payment process from the seed and check every literal ledger row."""

from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
DATA = RESEARCH / "ROUGH-WEAVE-20261206-001B"
sys.path.insert(0, str(RESEARCH / "RANDOM-ORDER-WEAVE-20261206-001/referee"))
from physical_menu import DICTIONARY, Physical, Table, canonical


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def check():
    ledger_path = DATA / "literal_payments.jsonl.gz"
    summary_path = DATA / "census.json.gz"
    summary = read(summary_path)
    ledgers = defaultdict(dict)
    with gzip.open(ledger_path) as incoming:
        for line in incoming:
            row = json.loads(line)
            assert row["scanned_layer_complete"]
            age, identifier = row["age"], row["id"]
            assert identifier not in ledgers[age]
            physical = tuple(map(tuple, row["physical_roster"]))
            ledgers[age][identifier] = (canonical(physical), physical, row)

    tables = Table()
    current = {((0, 1, 2),): Fraction(1)}
    absorbed = Fraction(0)
    results = []
    signed = singles = offers_checked = classes = 0
    for age in range(1, 24):
        by_id = ledgers[age]
        indexed = {code: (rows, record) for code, rows, record in by_id.values()}
        assert len(indexed) == len(by_id) and set(indexed) == set(current)
        incoming = sum(current.values(), Fraction(0))
        assert absorbed + incoming == 1
        following = Counter()
        lost = Fraction(0)
        for code, probability in current.items():
            physical, record = indexed[code]
            assert Fraction(record["incoming_unconditional"]) == probability
            assert len(physical) == age
            world = Physical(physical)
            assert world.faithful()
            signed += 1
            choices, scans = world.offers(tables, audit=True)
            singles += len(scans)
            offers_checked += len(choices)
            classes += 1
            actual = {(p, third, t) for p, third, t in choices}
            listed = {(tuple(q["payer"]), q["third"], tuple(q["knot"])): q
                      for q in record["payments"]}
            assert len(listed) == len(record["payments"]) == len(actual) == record["payment_count"]
            assert set(listed) == actual
            assert record["written_choice_count"] == len({t for _, _, t in actual})
            if not actual:
                lost += probability
                continue
            portion = probability / len(actual)
            for (_, _, target), payment in listed.items():
                assert Fraction(payment["outgoing_unconditional_mass"]) == portion
                if age == 23:
                    continue
                reached = canonical((*physical, target))
                assert ledgers[age + 1][payment["next_class"]][0] == reached
                following[reached] += portion
        absorbed += lost
        live = incoming - lost
        expected = summary["complete_ledger"][age - 1]
        assert expected["written_knots"] == age
        for field, value in (("incoming_unconditional", incoming), ("new_dead_unconditional", lost),
                             ("surviving_unconditional", live), ("cumulative_dead_unconditional", absorbed)):
            assert Fraction(expected["probabilities"][field]) == value
        if age >= 15:
            results.append(dict(knots=age, classes=len(current), new_stop=str(lost), live=str(live),
                                live_given_live_at_15=str(24 * live)))
        if age != 23:
            assert sum(following.values()) == live
        current = following
    paths = [DICTIONARY, ledger_path, summary_path]
    return {"inputs_sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            "parent_classes": classes, "parent_signed_checks": signed, "singly_held_pairs_checked": singles,
            "physical_offers_checked_including_horizon": offers_checked, "levels": results}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
