"""Read the necessary written triple for the same three shared names and paid construction.

Uses only sealed masks, the initial counterstate and its complement. No replacement is scored.
"""
import json
from itertools import product

from compare import FAMILY, ORDER, OUT, ROOT, SHARED, bits, read

receipt = read(OUT)
assert receipt["first_differing_word"] == "0001" and receipt["ordered_words_queried"] == 2
entry = receipt["queries_in_order"][-1]["models"]["after_24"]
assert entry["actual"] is None
state = int(entry["private_on"], 16)
assert bits(state, SHARED) == "000" and bits(state, ORDER) == "0001"
assert bits(state, (5,24,58,59)) == "1100"
core_path, = [p for p in read(FAMILY/"contract.json")["input_sha256"] if p.endswith("/core-21-full.json")]
core = read(ROOT / core_path)
required = {}
for sample in core["standalone_checks"]:
    assert [p[0] for p in sample["pins"]] == list(SHARED) and sample["holder_mask"] in (1,2)
    required["".join(str(v) for _,v in sample["pins"])] = sample["holder_mask"]-1
assert required == {"010":1, "101":0}
for flip in (0,1):
    shared = "".join(str(int(v)^flip) for v in bits(state, SHARED))
    backed_pair = [int(v)^flip for v in bits(state,(5,24))]
    assert backed_pair[0] == backed_pair[1]
    # A nonempty source mask that rejected the witness would have to make the join all equal.
    required[shared] = backed_pair[0]
for x, six in product((0,1), repeat=2):
    assert required[f"{x}{six}{x}"] == 1-x
matches = [law for law in core["private_laws"] if {3,22} <= set(law)]
assert matches == [[3,22,43]] and core["fresh_name_map"]["14"] == 43
answer={"source_held_fixed":"Exactly three shared names, both prior signed masks licensed, the two nonrestricting sponsors and mixed final law (5,24,q). Each shared input remains possible.",
        "necessary_q_by_shared_word":dict(sorted(required.items())),
        "reason":"When 3=22=x, both values of 6 require q=1-x. The unwritten triple (3,22,q) would then be missing 000 and 111 despite the registered eight-word gate. A valid stage with this same interface must therefore write (3,22,q).",
        "checked_current_q":58,"only_copied_law_on_the_pair":matches[0],"identity_in_the_original_source":14,
        "other_controls_tested":0,
        "limitation":"Writing the triple is only a necessary condition. Funding, all other gate projections and equality on the rest of the observed table require separate checks for any changed control."}
target=OUT.with_name("necessary_condition.json")
data=json.dumps(answer,indent=2)+"\n"
if target.exists():
    assert target.read_text()==data
else:
    target.write_text(data)
print(answer["necessary_q_by_shared_word"],matches)
