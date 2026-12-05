"""Read the newest value at 397 and test its dependence on the actual earlier birth."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
PREVIOUS = "USE-CONDITIONAL-30-20261204-001"
sys.path.insert(0, str(ROOT / "experiments" / PREVIOUS / (PREVIOUS + "-E001_birth_348")))
from all_supports import FULL, projected_table, save

OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
HISTORY = ROOT / "artifacts" / "FOLLOW-HOLDER-30-20261204-001" / "FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use" / "stream" / "terminal.json"
EARLIER = 198
LATER = 397
HOLDER = 30
PARTNER = 157
PORT = 21


def literal(name, bit):
    return name + 1 if bit else -(name + 1)


def support_pins(w):
    return [literal(i, (w >> i) & 1) for i in range(27)]


def clauses(laws):
    for law in laws:
        pos = [i + 1 for i in law]
        yield pos
        yield [-x for x in pos]


def allows(state, law):
    return len({(state >> i) & 1 for i in law}) == 2


def pairs_by_original(laws):
    result = {}
    for code in projected_table(laws, [*range(27), HOLDER, PARTNER]):
        word = code & FULL
        h, y = (code >> 27) & 1, (code >> 28) & 1
        result[word] = result.get(word, 0) | (1 << (2*h + y))
    return result


def possible_signs(mask, name):
    shift = {HOLDER: 1, PARTNER: 0}[name]
    return sorted({(v >> shift) & 1 for v in range(4) if mask & (1 << v)})


def stage(h, age, skip_source=False):
    return h["base"] + [v for birth, v in enumerate(h["births"][:age], 1)
                        if not (skip_source and birth == EARLIER)]


def signed_source():
    p = ROOT / "artifacts/LOWER-AND-REPEAT-20261204-001/LOWER-AND-REPEAT-20261204-001-E001_two_tests/replication/endpoint_census.json"
    data = p.read_bytes()
    assert sha256(data).hexdigest() == "7e04fce2f1ee68ac1591c676cf26c29b181b779557dcaacef67cd920db00e596"
    rows = json.loads(data)["observations"]["changed_words"][1:]
    return {int(w, 16): int(after[-1]) for w, before, after in rows if before == "open" and after.startswith("fixed_")}


def read_pairs_on_named_inputs(laws, subjects, omitted):
    result = []
    with Cadical195(bootstrap_with=clauses(laws)) as sat:
        for word, s in sorted(subjects.items()):
            pairs = []
            for h, y in product((0,1), repeat=2):
                assume = support_pins(word) + [literal(HOLDER, h), literal(PARTNER, y)]
                if not sat.solve(assumptions=assume):
                    continue
                state = sum(1 << (v-1) for v in sat.get_model() if v > 0)
                assert state & FULL == word and all(allows(state, k) for k in laws)
                assert (state >> HOLDER) & 1 == h and (state >> PARTNER) & 1 == y
                if omitted and h != s:
                    assert not allows(state, omitted)
                pairs.append({"holder_30":h, "distinction_157":y, "state":hex(state)})
            result.append({"original":word,"licensed":s,"pairs":pairs})
    return result


def main():
    data = HISTORY.read_bytes()
    assert sha256(data).hexdigest() == "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
    h = json.loads(data)
    assert h["births"][396] == [21,30,157] and h["births"][197] == [11,55,58]
    pre, post = (pairs_by_original(stage(h, age)) for age in (396,397))
    assert set(post) <= set(pre)
    source = signed_source()
    subjects = {}
    transitions = {HOLDER: Counter(), PARTNER: Counter()}
    for w, before in pre.items():
        b = (w >> PORT) & 1
        after = post.get(w, 0)
        assert after == before & ~(1 << (3*b))
        for v in (HOLDER, PARTNER):
            transitions[v][len(possible_signs(before, v)),len(possible_signs(after, v))] += 1
        if w in source and before != after:
            s = source[w]
            assert b == s and possible_signs(before,HOLDER) == [s]
            assert possible_signs(before,PARTNER) == [0,1] and possible_signs(after,PARTNER) == [1-s]
            subjects[w] = s
    if not subjects:
        raise ValueError("The conditional four-stage diagnostic is only defined on a real overlap.")
    stages = {}
    for age in (396,397):
        for skip in (False,True):
            name = f"{age}_" + ("without_198" if skip else "intact")
            laws = stage(h, age, skip)
            rows = read_pairs_on_named_inputs(laws, subjects, h["births"][197] if skip else None)
            histogram = Counter(tuple(sorted((p["holder_30"] ^ row["licensed"], p["distinction_157"] ^ row["licensed"])
                                      for p in row["pairs"])) for row in rows)
            stages[name] = {"normalized_table_counts":[[k,v] for k,v in sorted(histogram.items())],"literal_states":rows}
    report = {"evidence_role":"The intact successor reading follows from the registered test. The complete two-name truth tables before and after the same omission, and all-original marginal counts, are additional diagnostics on the archived use.",
              "source_birth": EARLIER,"use": LATER,"input_order_for_2bit_masks":[HOLDER,PARTNER],
              "normalized_table":"For both 30 and 157, write 0 when equal to the intact sign s of 30, and 1 when opposite to s. The original 21 equals s on every subject.",
              "source_newly_fixed":len(source),"same_word_subjects":sorted(subjects),"complete_396_domain":len(pre),"complete_397_domain":len(post),
              "surviving_397_originals_still_allowing_both_values_of_157":sum(possible_signs(m,157)==[0,1] for m in post.values()),
              "global_marginal_transitions_by_number_of_values":{v:[[a,b,n] for (a,b),n in sorted(c.items())] for v,c in transitions.items()},
              "tables":stages, "reference":"The intact reference on each full input supplies exactly the source sign shown in its row. The archived primary intervention checks coupled independent physical and reference completions.",
              "source_history_sha256":sha256(data).hexdigest()}
    save(OUT/"successor_reading.json",report)
    print(json.dumps({"subjects":len(subjects),"marginals":report["global_marginal_transitions_by_number_of_values"],
                      "conditions":{k:v["normalized_table_counts"] for k,v in stages.items()}}))


if __name__ == "__main__":
    main()
