"""Read the four actual distinctions on the frozen chronological private switch."""
import gzip
import hashlib
import json
import sys
from itertools import product
from pathlib import Path

from pysat.solvers import Cadical195

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "result.json"
PREVIOUS = "IMMEDIATE-JOINT-23-20261204-001"
ART = ROOT / "artifacts" / PREVIOUS / (PREVIOUS + "-E001_one_birth")
SRC = ROOT / "research" / PREVIOUS
ORDER = (3, 22, 28, 24)
SHARED = (3, 6, 22)
OLD = (5, 24, 30)
WINNER = (5, 22, 28)
PAID = ((5, 24, 59), (5, 58, 59), (5, 24, 58))
COMPARISONS = (("private_off", "omit_23"), ("private_lower_off", "omit_lower"),
               ("private_on", "actual"), ("private_lower_on", "actual"))
PHASES = ("before_24", "after_24")


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def laws(values):
    return tuple(tuple(v) for v in values)


def bits(state, names):
    return "".join(str((state >> n) & 1) for n in names)


def obeys(state, stage):
    return all(bits(state, k) not in ("000", "111") for k in stage)


def indicators(names, word):
    return [(v+1) * (1 if sign=="1" else -1) for v, sign in zip(names, word, strict=True)]


def lut(stage):
    clauses = [[s*(v+1) for v in k] for k in stage for s in (1,-1)]
    return Cadical195(bootstrap_with=clauses)


def example(stage, names, word):
    with lut(stage) as s:
        if not s.solve(assumptions=indicators(names, word)):
            return None
        state = sum(1 << (v-1) for v in s.get_model() if v>0)
        assert obeys(state, stage) and bits(state, names)==word
        return hex(state)


def material():
    contract = read(FAMILY / "contract.json")
    for path, sha in contract["input_sha256"].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha, path
    old = read(ART / "comparisons/0001-rank-1206/actual.json")
    core_path, = [p for p in contract["input_sha256"] if p.endswith("/core-21-full.json")]
    core = read(ROOT / core_path)
    base, born = laws(old["base"]), laws(old["births"])
    assert len(base)==32 and len(born)==24 and born[-2:]==(OLD,WINNER)
    assert base[13]==(3,14,22) and base[18]==(5,12,22)
    copy = laws(core["private_laws"])
    renaming = {int(k):v for k,v in core["fresh_name_map"].items()} | {v:v for v in SHARED}
    source = base+born[:21]
    assert set(renaming)==set(range(31)) and len(copy)==len(source)==53 and renaming[30]==58
    assert tuple(tuple(sorted(renaming[x] for x in k)) for k in source)==copy
    assert {v for k in copy for v in k} & set(range(31)) == set(SHARED)
    prefix = base+born[:22]
    lower = base[:13]+base[14:]+born[:22]
    pre = {"actual":prefix+(OLD,), "omit_23":prefix, "omit_lower":lower+(OLD,)}
    for label, raw in [("",prefix),("_lower",lower)]:
        for switch, paid in [("off", PAID[:2]), ("on", PAID)]:
            pre[f"private{label}_{switch}"] = raw+copy+paid
    post = {key: stage+(WINNER,) for key,stage in pre.items()}
    return source, renaming, {PHASES[0]:pre,PHASES[1]:post}


def gates(stages):
    # These inherited on-path receipts also cover the copied source and first two sponsors.
    issued = read(SRC / "independent/paid_replay.json")
    assert tuple(issued["actual_offer"])==WINNER and issued["sole_actual_paying_pair"][0]==[5,22]
    sys.path.insert(0, str(ROOT / "research/FRESH-SPONSOR-446-20261204-001/independent"))
    from gate_replay import native_offer, whole_gate
    off = {}
    for label,item in zip(("","_lower"),issued["chronological_paid_winner_gates"],strict=True):
        assert item["deletion"]==(13 if label else None)
        assert item["all_written_prefixes"]["verified_written_additions"]==57
        assert item["checked_initial_supplied_stage"]["passes"]
        for record,k in zip(item["paid_offers"], (*PAID,WINNER),strict=True):
            assert tuple(record["proposal"])==k and record["exact_gate"]["passes"]
        # Verify that the paid winner may also follow the two sponsors directly in the off arm.
        key=f"private{label}_off"
        funding=native_offer(stages["before_24"][key], WINNER, (5,22), False)
        verdict=whole_gate(stages["after_24"][key])
        assert verdict["passes"] and [list(k) for k in funding["existing_sponsor_knots"]]==[[5,12,22]]
        off[key]={"funding":funding, "gate":verdict}
    return {"inherited_on_prefixes_per_lower_context":57, "off_path_winner":off}


def directly_compare(stages):
    inspected = []
    for letters in product("01", repeat=4):
        word = "".join(letters)
        models, differences = {}, []
        for phase, configs in stages.items():
            row = models[phase] = {key:example(stage, ORDER, word) for key,stage in configs.items()}
            for private,actual in COMPARISONS:
                if (row[private] is None)!=(row[actual] is None):
                    differences.append({"phase":phase,"actual":actual,"private":private})
        inspected.append({"word":word,"models":models,"differences":differences})
        if differences:
            break
    return inspected


def lift(state, renaming):
    # Every intact real completion contains the entire source through birth 21.
    # Copy that assignment including all three shared values and set the helper opposite to 5.
    out = state
    for v,new in renaming.items():
        if state & (1 << v):
            out |= (1 << new)
    return out | ((1-((state>>5)&1))<<59)


def complete_by_extension(stages, renaming, inspected):
    archived=read(ART / "unpinned.json")
    completes = {}
    for phase, configs in stages.items():
        words = archived["prefix23" if phase=="before_24" else "winning24"]
        tables = {key:{} for key in configs}
        for word, hx in words.items():
            raw = int(hx,16)
            for key, stage in configs.items():
                state = lift(raw,renaming) if key.startswith("private") else raw
                assert obeys(state,stage) and bits(state,ORDER)==word
                tables[key][word] = hex(state)
        # The first word in dispute and its global complement cost no further membership queries.
        for record in inspected:
            for key,hx in record["models"][phase].items():
                if hx is None:
                    continue
                raw = int(hx,16)
                flip = raw ^ ((1 << (1+max(v for k in configs[key] for v in k)))-1)
                for state in (raw, flip):
                    word=bits(state,ORDER)
                    assert obeys(state,configs[key])
                    tables[key].setdefault(word,hex(state))
        completes[phase] = tables
    return completes


def validate_exclusion(stage, word, proof):
    known=dict(zip(ORDER,map(int,word),strict=True))
    for item in proof["steps"]:
        knot=stage[item["index"]]
        assert tuple(item["knot"])==knot
        new,value=item["forced"]
        assert new in knot and new not in known and all(known[k]==1-value for k in knot if k!=new)
        known[new]=value
    last=stage[proof["index"]]
    assert tuple(proof["conflict"])==last and len({known[k] for k in last})==1
    return len(proof["steps"])


def run():
    source, renaming, stages = material()
    confirmations = gates(stages)
    # No extra observer restriction is introduced by a separate intact reference sharing these names.
    shared_domain={"".join(w):example(source,SHARED,"".join(w)) for w in product("01", repeat=3)}
    assert all(x is not None for x in shared_domain.values())
    direct=directly_compare(stages)
    complete=complete_by_extension(stages,renaming,direct)
    actual_before = read(ART / "unpinned.json")
    exclusions = {w:validate_exclusion(stages["after_24"]["actual"],w,p)
                  for w,p in actual_before["forced_exclusions"].items()}
    available = {phase:{key:sorted(words) for key,words in rows.items()} for phase,rows in complete.items()}
    # With a discrepancy, each inferred success below has a full literal certificate.
    # The only inferred absences used are the two previously checked real exclusions.
    full_words = {''.join(w) for w in product("01",repeat=4)}
    inferred_complete = all(full_words-set(words) <= (set(exclusions) if phase=="after_24" and key=="actual" else set())
                            for phase,rows in available.items() for key,words in rows.items())
    return {"scope":"Fixed chronological switch at the saved birth 24, with all values free outside each tested quartet word.",
            "order":ORDER,"paid":PAID,"shared":SHARED,"queries_in_order":direct,"first_differing_word":direct[-1]["word"] if direct[-1]["differences"] else None,
            "ordered_words_queried":len(direct),"unqueried_directly":16-len(direct),"gate_checks":confirmations,
            "free_reference_shared_domain":shared_domain, "available_by_constructive_extension":available,
            "full_table_settled_without_further_queries":inferred_complete,"complete_state_certificates":complete,
            "actual_exclusion_forcing_lengths":exclusions,"path":"Physical birth 23 retained in actual and in the actual lower omission, absent in every chronological private arm."}


if __name__=="__main__":
    r=run()
    data=json.dumps(r,indent=2)+"\n"
    if OUT.exists():
        assert OUT.read_text()==data
    else:
        OUT.parent.mkdir(parents=True,exist_ok=True)
        OUT.write_text(data)
    print(json.dumps({"direct":[w["word"] for w in r["queries_in_order"]],"first_difference":r["first_differing_word"],
                      "differences":r["queries_in_order"][-1]["differences"],"all_16_resolved":r["full_table_settled_without_further_queries"],
                      "post_counts":{k:len(v) for k,v in r["available_by_constructive_extension"]["after_24"].items()}}))
