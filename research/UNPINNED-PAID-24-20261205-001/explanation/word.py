"""Explain one issued unpinned mismatch by joining independently archived complete states."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT/"artifacts/IMMEDIATE-JOINT-23-20261204-001/IMMEDIATE-JOINT-23-20261204-001-E001_one_birth"
PAID = ROOT/"artifacts/REPEAT-FREE-USE-20261204-001/REPEAT-FREE-USE-20261204-001-E001_independent_history/control"
CANDIDATE = "f64ce5cf9f797b5dd715574153d6311f015de08d00aa58a26061879f948b42f6"
SUPPORT = (3,6,22)
FOUR = (3,22,28,24)


def load(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Changed predecessor: {path}")
    return json.loads(data)


def bit(st,v):
    return (st>>v)&1


def read(st,names):
    return "".join(str(bit(st,v)) for v in names)


def mixed(st,k):
    return len(set(read(st,k)))>1


def obey(st,laws):
    return all(mixed(st,k) for k in laws)


def read_case():
    raw = load(OLD/"comparisons/0001-rank-1206/actual.json",
               "953647a8bd56a78c02e753ec886cdc3eac477cf14d5c1ba1e8afa601def8ac7d")
    prior = load(ROOT/"research/IMMEDIATE-JOINT-23-20261204-001/projected_reading/reading.json",
                 "cd80055c3a19c8abfdc4da15f7c60c665aa459ba295d2ca6716ea3d1181a69ad")
    copy = load(PAID/("birth-0023-holder-0030-"+CANDIDATE)/"cores/core-21-full.json",
                "99d9feeb4b4d5cc27a29c8e5817ea0d8cd2b104ff2ee90234692e4c3fdccdcf1")
    return raw, prior, copy


def explain(word):
    raw_doc, prior, copy = read_case()
    base,births=(tuple(map(tuple,raw_doc[k])) for k in ("base","births"))
    source=base+births[:21]
    assert len(base)==32 and len(births)==24 and base[13]==(3,14,22)
    assert births[-2:]==((5,24,30),(5,22,28)) and copy["q"]==58
    if len(word)!=4 or set(word)-{"0","1"}:
        raise ValueError("Expected one issued four-bit word")
    if word in prior["canonical_checks"]["four"]["actual24"]["allowed"]:
        raise ValueError("This construction is specifically for a private restoration of an actual missing word")
    copied=tuple(map(tuple,copy["private_laws"]))
    q,h=58,59
    sponsors=((5,24,h),(5,h,q))
    join=(5,24,q)
    pmap={int(k):v for k,v in copy["fresh_name_map"].items()}
    refmap={v:v if v in SUPPORT else 60+v for v in range(31)}
    assert len(pmap)==28 and set(pmap)==set(range(31))-set(SUPPORT)
    assert set(pmap.values())==set(range(31,59)) and pmap[30]==q
    assert copied==tuple(tuple(sorted(pmap.get(v,v) for v in k)) for k in source)
    mirror=tuple(tuple(refmap[v] for v in k) for k in source)
    # Only read the issued word, extending it to the equal-valued pin 6. An
    # existential projection permits this even though the registered pins used the other value.
    five_word=word[0]+word[0]+word[1:]
    actual_tables=prior["all_four_stages_raw_fullstate_witnesses_by_projected_word"]
    assert five_word not in actual_tables["actual24"] and five_word in actual_tables["actual23"]
    snapshots=[]
    for historic in prior["birth21_source_when_pin6_forgotten"]:
        for model in historic["source30_complete_states"].values():
            st=int(model["state"],16)
            snapshots.extend((st,st^((1<<31)-1)))
    examples=[]
    for tag,cut in (("omit23",None),("omit13",13)):
        raw=int(actual_tables[tag][five_word],16)
        keep=tuple(law for i,law in enumerate(base) if i!=cut)
        without23=births[:22]+births[23:]
        actual=keep+(births if cut==13 else without23)
        assert obey(raw,actual) and not mixed(raw,base[13] if cut==13 else births[22])
        assert read(raw,FOUR)==word and bit(raw,5)==bit(raw,24)
        s=read(raw,SUPPORT)
        conditional={}
        for sign in (0,1):
            states=[st for st in snapshots if read(st,SUPPORT)==s and bit(st,30)==sign]
            if not states or not obey(states[0],source):
                raise ValueError("No replayable complete source model for the selected value")
            conditional[sign]=states[0]
        hbit=1-bit(raw,5)
        # Choose the separately intact reference with the opposite sign from
        # the admitting private holder to demonstrate their independent quantification.
        refstate=conditional[1-hbit]
        rf=sum(bit(refstate,v)<<j for v,j in refmap.items() if v not in SUPPORT)
        lifts={}
        for sign,private in conditional.items():
            private_bits=sum(bit(private,v)<<j for v,j in pmap.items())
            full=raw|private_bits|(hbit<<h)|rf
            assert (full&((1<<31)-1))==raw and read(full,FOUR)==word
            assert all(bit(full,j)==bit(refstate,v) for v,j in refmap.items())
            assert obey(full,keep+without23+copied+sponsors+mirror)
            assert bit(full,q)==sign and bit(full,h)==hbit
            ok=mixed(full,join)
            assert ok==(sign!=bit(raw,5))
            lifts[str(sign)]={"standalone_source_state":hex(private),"complete_with_intact_reference":hex(full),
                              "two_sponsors_pass":True,"private_final_join_pass":ok}
        examples.append({"actual_static_omission":tag,"complete_restored_actual":hex(raw),
                         "raw_birth23_present_in_actual_omission":cut==13,
                         "raw_birth23_present_in_chronological_private_stage":False,
                         "real_lower13_present_in_that_private_stage":cut is None,
                         "physical_30":bit(raw,30),"raw_5_24":read(raw,(5,24)),"shared_3_6_22":s,
                         "h":hbit,"independent_intact_reference":hex(refstate),
                         "reference_holder":bit(refstate,30),"lifts_of_identical_raw_and_reference_states":lifts})
    return {"issued_quartet_word":word,"quartet_order":FOUR,"pin_assignment_used_only_as_witness":five_word[:3],
            "reference_name_map":"v stays v on 3,6,22; otherwise v becomes 60+v","examples":examples,
            "projected_switch":"A complete raw state extends before the private join exactly when the "
                "separate source admits at least one q on its shared (3,6,22) assignment. Choose h opposite to "
                "raw 5 so both sponsors always pass. With the join present, at least one allowed q must make "
                "(5,24,q) mixed. A disallowed q assignment cannot remove a word if another q admits it.",
            "intact_extension":"Every intact actual state projects to an allowed private state by copying its "
                "own birth-21 state, using q=physical30 and h opposite to 5. The private comparison can admit "
                "additional words when a different, independently admissible q on the same shared pins satisfies its join."}


def derive_table(observed):
    """Close the table by lifting inherited actual states and by global complementation; no oracle."""
    raw_doc,prior,copy=read_case()
    base,births=(tuple(map(tuple,raw_doc[k])) for k in ("base","births"))
    without13=base[:13]+base[14:]
    mirror_of={v:(v if v in SUPPORT else 60+v) for v in range(31)}
    pm={int(k):v for k,v in copy["fresh_name_map"].items()}
    copied=tuple(map(tuple,copy["private_laws"]))
    reference_laws=base+births[:21]
    mirrored=tuple(tuple(mirror_of[v] for v in k) for k in reference_laws)
    paid=((5,24,59),(5,58,59),(5,24,58))
    inherited=prior["all_four_stages_raw_fullstate_witnesses_by_projected_word"]
    # Eight prior raw models suffice to remove the entire separate witness source
    # from the projection. Only the three shared names must match any new raw state.
    reference_examples={}
    for h in inherited["actual23"].values():
        state=int(h,16)
        assert obey(state,reference_laws)
        reference_examples.setdefault(read(state,SUPPORT),h)
    assert len(reference_examples)==8
    summary={}
    lifts={}
    word=observed["issued_quartet_word"]
    flipped=word.translate(str.maketrans("01","10"))
    assert word!=flipped
    all_names=set(range(60))|set(mirror_of.values())
    complement_mask=sum(1<<v for v in all_names)
    for age in (23,24):
        real=births[:age]
        no23=real[:22]+real[23:]
        systems={"A":base+real,"B":base+no23,"L":without13+real}
        for label,lower in (("intact",base),("cut13",without13)):
            for status in ("off","on"):
                systems[f"private_{label}_{status}"]=lower+no23+copied+paid[:2+(status=="on")]+mirrored
        allowed={key:set() for key in systems}
        lifts[age]={}
        for h in inherited[f"actual{age}"].values():
            real_state=int(h,16)
            k=read(real_state,FOUR)
            if k in lifts[age]:
                continue
            # A single old A-state simultaneously models B, L, and all four
            # private rosters when its own source assignment is copied twice.
            complete=(real_state|sum(bit(real_state,v)<<j for v,j in pm.items())|
                      ((1-bit(real_state,5))<<59)|
                      sum(bit(real_state,v)<<j for v,j in mirror_of.items() if v not in SUPPORT))
            assert complete&((1<<31)-1)==real_state and read(complete,FOUR)==k
            assert all(bit(complete,j)==bit(real_state,v) for v,j in pm.items())
            assert all(bit(complete,j)==bit(real_state,v) for v,j in mirror_of.items())
            for label,laws in systems.items():
                assert obey(complete,laws)
                allowed[label].add(k)
            lifts[age][k]={"inherited_actual":h,"simultaneous_extension":hex(complete)}
        if age==24:
            assert word not in allowed["A"] and flipped not in allowed["A"] and len(allowed["A"])==14
            for example in observed["examples"]:
                lower_cut=example["actual_static_omission"]=="omit13"
                real_arm="L" if lower_cut else "B"
                private_arm="cut13" if lower_cut else "intact"
                entry,=[row for row in example["lifts_of_identical_raw_and_reference_states"].values()
                        if row["private_final_join_pass"]]
                state=int(entry["complete_with_intact_reference"],16)
                for w,s in ((word,state),(flipped,state^complement_mask)):
                    assert read(s,FOUR)==w
                    for label in (real_arm,f"private_{private_arm}_off",f"private_{private_arm}_on"):
                        assert obey(s,systems[label])
                        allowed[label].add(w)
        assert all(len(rows)==(14 if age==24 and key=="A" else 16) for key,rows in allowed.items())
        summary[str(age)]={label:sorted(ws) for label,ws in allowed.items()}
    return {"table_by_birth":summary,"one_simultaneous_lift_per_inherited_actual_word":lifts,
            "three_shared_name_patterns_complete_source_states":reference_examples,
            "first_difference_exclusion":"In the actual stage, the issued word 0001 and birth 24 force 5=24=1. "
                "The earlier independently checked prefix through birth 18 under 3=22=28=0 and 5=24=1 forces "
                "15=25=0. Birth 19 then forces physical 30=1, contrary to birth 23.",
            "source_of_remaining_entries":"The earlier actual tables give the excluded actual words. Every "
                "retained actual word has one complete state extended simultaneously into all seven rosters. "
                "For 0001, the saved distinct restored B and L states in issued_word.json and their admitted "
                "private extensions fill the other six rosters. Complement their complete states for 1110. "
                "All tests here are literal evaluations of these lifts; no further quartet word was queried."}


def save(path,value):
    data=json.dumps(value,indent=2)+"\n"
    if path.exists():
        if path.read_text()!=data:
            raise ValueError(f"Different result already issued at {path}")
    else:
        path.write_text(data)
    return sha256(path.read_bytes()).hexdigest()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--word",required=True,help="The first differing word issued after the scientific freeze")
    side=explain(p.parse_args().word)
    witness_sha=save(HERE/"issued_word.json",side)
    inferred=derive_table(side)
    proof_sha=save(HERE/"derived_table.json",{"issued_word_sha256":witness_sha,**inferred})
    print(side["issued_quartet_word"],witness_sha,proof_sha)
