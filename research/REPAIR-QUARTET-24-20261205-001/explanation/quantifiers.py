"""Literal check of the inherited full-state counterexample and the interface criterion."""
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
A=ROOT/"artifacts/IMMEDIATE-JOINT-23-20261204-001/IMMEDIATE-JOINT-23-20261204-001-E001_one_birth"
OLD=ROOT/"artifacts/REPEAT-FREE-USE-20261204-001/REPEAT-FREE-USE-20261204-001-E001_independent_history"
CID="f64ce5cf9f797b5dd715574153d6311f015de08d00aa58a26061879f948b42f6"
PINS=(3,6,22)


def load(path,expected):
    data=path.read_bytes()
    assert sha256(data).hexdigest()==expected, path
    return json.loads(data)


def bit(st,v):
    return (st>>v)&1


def read(st,names):
    return "".join(str(bit(st,k)) for k in names)


def satisfies(st,laws):
    return all(len(set(read(st,law)))>1 for law in laws)


def run():
    prior=load(ROOT/"research/IMMEDIATE-JOINT-23-20261204-001/projected_reading/reading.json",
               "cd80055c3a19c8abfdc4da15f7c60c665aa459ba295d2ca6716ea3d1181a69ad")
    actual=load(A/"comparisons/0001-rank-1206/actual.json",
                "953647a8bd56a78c02e753ec886cdc3eac477cf14d5c1ba1e8afa601def8ac7d")
    core=load(OLD/"control"/("birth-0023-holder-0030-"+CID)/"cores/core-21-full.json",
              "99d9feeb4b4d5cc27a29c8e5817ea0d8cd2b104ff2ee90234692e4c3fdccdcf1")
    raw=int(prior["all_four_stages_raw_fullstate_witnesses_by_projected_word"]["actual24"]["00011"],16)
    base,births=(tuple(map(tuple,actual[k])) for k in ("base","births"))
    private=tuple(map(tuple,core["private_laws"]))
    pm={int(i):j for i,j in core["fresh_name_map"].items()}
    reference=base+births[:21]
    assert births[22:]==((5,24,30),(5,22,28)) and pm[14]==43 and (3,22,43) in private
    assert read(raw,(3,6,22,28,24))=="00011" and read(raw,(5,24,30))=="110"
    assert satisfies(raw,base+births)
    # Preserve the entire actual state. Use two independently renamed copies
    # of its complete prefix-21 state; the reference shares only the old pins.
    ref_map={v:(v if v in PINS else 60+v) for v in range(31)}
    mirror=tuple(tuple(ref_map[v] for v in k) for k in reference)
    full=(raw|sum(bit(raw,i)<<j for i,j in pm.items())
          |sum(bit(raw,i)<<j for i,j in ref_map.items() if i not in PINS)
          |((1-bit(raw,5))<<59))
    assert (full&((1<<31)-1))==raw
    assert all(bit(full,ref_map[i])==bit(raw,i) for i in range(31))
    assert all(bit(full,j)==bit(raw,i) for i,j in pm.items())
    sponsors=((5,24,59),(5,43,59))
    last=(5,24,43)
    rows=[]
    for age in (23,24):
        chronological=base+births[:22]+births[23:age]+private+sponsors+mirror
        assert satisfies(raw,base+births[:age]) and satisfies(full,chronological)
        assert read(full,(3,22))=="00" and read(full,last)=="111"
        # These two triples are inconsistent on this fixed complete raw state
        # for all hypothetical private assignments, even when both q and h are free.
        for q in (0,1):
            assert not (len({bit(raw,3),bit(raw,22),q})>1 and len({bit(raw,5),bit(raw,24),q})>1)
        rows.append({"age":age,"actual_full_state_allowed":True,"private_off_full_extension_hex":hex(full),
                     "private_on_full_extension_possible_with_q_h_free":False})
    containing_two=[k for k in reference if len(set(k)&set(PINS))>=2]
    assert containing_two==[(3,14,22)]
    return {"inherited_actual_state":hex(raw),"quartet_3_22_28_24":read(raw,(3,22,28,24)),
            "shared_3_6_22":read(raw,PINS),"raw_5_24_30":read(raw,(5,24,30)),
            "private_43_forced_by":[3,22,43],"private_43_forced_value":1,"sponsor_h":bit(full,59),
            "actual_state_preserved_off_but_excluded_on":rows,
            "scope":"This disproves preservation of every intact physical state for the holder-43 substitution. "
                    "A different completion of the same quartet word can still preserve that word.",
            "source_deduplication":{"sole_original_law_with_two_old_shared_names":containing_two[0],
                 "if_fourth_shared_is":14,"consequence":"The complete private copy literally writes the omitted "
                 "raw lower knot (3,14,22) in the lower-cut context. A single representation of duplicate laws "
                 "does not remove this constraint or independently sponsor it."},
            "separator":{"raw_state":"x","shared_assignment":"k, containing the original three pins and any extra shared name",
                 "M(k)":"The independent source's set of allowed q values at k; it can be empty.",
                 "off":"An actual cut state and its already compatible, separately intact reference extend iff M(k) "
                       "is nonempty. The fresh helper h can always be chosen opposite to raw 5.",
                 "on":"At a restored post-24 word 0001 or 1110, the kept birth 24 forces raw 5=24=t. An extension "
                      "survives the final private join iff M(k) contains 1-t. Preserving that full state OFF and "
                      "excluding it ON is equivalent to M(k)={t}.",
                 "scope_of_all":"For the same-state assertion quantify this criterion over every relevant raw "
                     "restoration in each actual B and L separately. For the entire post-use private-cut projection "
                     "also quantify over the chronological raw roster omitting BOTH old laws. A state violating both "
                     "is absent in B and L and could still survive the private join.",
                 "full_intact_extension_with_original_holder":"When q copies raw holder 30, the source part of every "
                     "intact raw stage-23 or stage-24 state supplies a private completion by copying all its values. "
                     "Any additional shared name then already agrees, and q=raw30 accepts the private final join "
                     "because this real state obeys birth 23. This is forward inclusion, not identity of full raw relations."}}


if __name__=="__main__":
    data=json.dumps(run(),indent=2)+"\n"
    path=HERE/"inherited.json"
    if path.exists() and path.read_text()!=data:
        raise ValueError("Archived counterexample changed")
    if not path.exists(): path.write_text(data)
    print(path.relative_to(ROOT),sha256(path.read_bytes()).hexdigest())
