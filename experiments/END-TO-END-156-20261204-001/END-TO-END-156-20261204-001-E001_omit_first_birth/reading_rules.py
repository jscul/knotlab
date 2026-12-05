"""Check the short deductions and compare them to the complete endpoint projections."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
SUPPORT = "USE-CONDITIONAL-30-20261204-001"
sys.path.insert(0, str(ROOT / "experiments" / SUPPORT / (SUPPORT + "-E001_birth_348")))
from all_supports import save

AXES = (30, 157, 75, 156, 172)


def force(births, values, age, name):
    """Two equal entries of a written knot require the other value on its third name."""
    knot = births[age-1]
    remaining = [n for n in knot if n != name]
    assert len(remaining) == 2 and values[remaining[0]] == values[remaining[1]]
    value = 1 - values[remaining[0]]
    assert values.get(name, value) == value
    values[name] = value
    return [age, name, value]


def earlier_readings(births, word):
    values = {name:(word >> name) & 1 for name in range(27)}
    x = values[21]
    t = 1-x
    support = [force(births,values,age,name) for age,name in
               ((33,33),(35,28),(63,36),(160,73),(175,90),(234,75))]
    assert values[75] == t
    trial = {**values, 58:t}
    contradiction = [force(births,trial,age,name) for age,name in ((107,48),(67,41),(89,37))]
    assert {trial[n] for n in births[50-1]} == {t}
    values[58] = x
    intact = [force(births,values,198,55),force(births,values,104,30)]
    assert values[55] == t and values[30] == x
    return {"75":support, "assume_58_equals_lost_sign":contradiction,
            "all_equal_at_birth_50":[trial[n] for n in births[49]],
            "hence_58":x, "intact_55_and_30":intact}


def reduced_words(x, intact):
    t = 1-x
    for bits in product((0,1), repeat=5):
        a, h, p, y, z = bits
        if p != t or (intact and a != x):
            continue
        # These are exactly the conditions of births 397, 442 and 446 on the fixed input.
        if (a == x and h == x) or (h == x and z == x) or (h == t and y == t):
            continue
        yield "".join(map(str,bits))


def main():
    archive = ROOT/"artifacts"/"FOLLOW-HOLDER-30-20261204-001"/"FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use"/"stream"/"terminal.json"
    data = archive.read_bytes()
    assert sha256(data).hexdigest() == "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
    births = json.loads(data)["births"][:446]
    assert [births[i-1] for i in (397,442,446)] == [[21,30,157],[21,157,172],[75,156,157]]
    rows = {}
    for word in (0x003e73f,0x7fc18c0):
        x = (word >> 21) & 1
        entry = {"earlier_deductions":earlier_readings(births,word)}
        for arm, intact in (("intact_446",True),("omitted_198",False)):
            report = json.loads((OUT/"replay"/(arm+".json")).read_bytes())
            assert tuple(report["axis_order"]) == AXES
            observed = next(r for r in report["rows"] if r["original"]==word)
            table = list(reduced_words(x, intact))
            assert table == observed["allowed"]
            for key in table:
                state = int(observed["full_state_or_null_by_tuple"][key], 16)
                assert state & ((1<<27)-1) == word
                assert "".join(str((state>>v)&1) for v in AXES) == key
            entry[arm] = table
        rows[format(word,"#09x")] = entry
    save(OUT/"reading_rules.json",{
        "axis_order":AXES,"rows":rows,
        "scope":"On these two original inputs every five-place word satisfying the listed rules has a complete witness. Other grown names are quantified away.",
    })
    print("Six retained endpoint words after omission and two intact on each signed original.")


if __name__ == "__main__":
    main()
