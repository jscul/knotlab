"""Select a real accepted knot on 126 without 27; the winning generator stops at the knot."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "stream"
OLD = "FOLLOW-HOLDER-126-20261204-001"
OLD_FAMILY = Path(OLD) / (OLD + "-E001_next_reading")
sys.path.insert(0, str(ROOT / "experiments" / OLD_FAMILY))
import follow_history as old

twins = old.twins
HISTORY = ROOT / "artifacts" / OLD_FAMILY / "growth/history.json"
KNOWN = ROOT / "artifacts" / OLD_FAMILY / "growth/offers.json.gz"
HISTORY_SHA = "ca9c0afe2b35a5863daa1f0e220ac8347dcfe18c4c1316b323d3573dcd4e49f5"
KNOWN_SHA = "2f03468970fa6b4f9791cd670e43a1de57d20f6eb2f4a221b824da985186e066"
NATURAL_SEED = 202612040700000
ORIGIN = 274
FORK = 875
NATURAL_END = 1475
MILESTONE = OUT / "milestone.json"
NULL = OUT / "no_milestone.json"
NATURAL = OUT / "natural_search.json.gz"
RANKS = OUT / "first_draw_ranks.json.gz"
FALLBACK = OUT / "selected_first_draw.json.gz"


def get(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def source():
    assert twins.file_hash(HISTORY) == HISTORY_SHA and twins.file_hash(KNOWN) == KNOWN_SHA
    h = get(HISTORY)
    base = tuple(map(tuple,h["base"]))
    births = tuple(map(tuple,h["births"]))
    raw = get(KNOWN)["raw_offers"]
    assert len(births) == FORK and h["seed"] == NATURAL_SEED and h["holder"] == 126 and h["determined_at"] is None
    assert len(base) == 32 and births[274] == (3,27,126) and twins.digest(base+births) == h["stage_sha256"]
    assert len(raw) == 2279 and tuple(tuple(r[4]) for r in raw if r[5] == "accepted") == births[ORIGIN:]
    return base,births,raw


def germane(knot):
    return 126 in knot and 27 not in knot


class Marked(Exception):
    pass


class Draws:
    """Independently reconstruct pair, third and repeats of the canonical generator's actual calls."""
    def __init__(self, stage, seed):
        self.rng = random.Random(seed)
        self.existing = set(stage)
        self.held = {p for t in stage for p in combinations(t,2)}
        self.pool = sorted(self.held)
        self.width = max(map(max,stage))+1
        self.raw = []

    def add(self, birth, offered, passed, reason):
        while True:
            pair = self.rng.choice(self.pool)
            third = self.rng.randrange(self.width) if self.rng.random() < 0.9 else self.width
            knot = tuple(sorted((*pair,third)))
            if third in pair or knot in self.existing:
                self.raw.append([len(self.raw)+1,birth,list(pair),third,list(knot),"repeat",None])
                continue
            assert knot == offered
            break
        self.raw.append([len(self.raw)+1,birth,list(pair),third,list(knot),"accepted" if passed else "rejected",reason])
        if passed:
            self.existing.add(knot)
            self.held.update(combinations(knot,2))
            self.pool = sorted(self.held)
            self.width = max(self.width,knot[-1]+1)


def counts(rows):
    outcomes = Counter(r[5] for r in rows)
    reasons = Counter((r[5],r[6]) for r in rows if r[6] is not None)
    return {"raw_offers":len(rows),"repeat_offers":outcomes["repeat"],"accepted_births":outcomes["accepted"],
            "rejected_offers":outcomes["rejected"],"accepted_fresh":reasons["accepted","fresh"],
            "accepted_word_scan":reasons["accepted","word_scan"],"rejected_three_held_laws":reasons["rejected","three_held_laws"],
            "rejected_word_scan":reasons["rejected","word_scan"]}


def play(base, prefix, seed, cap, expected_raw, stop_on_accepted):
    """Start at the RNG's actual origin; halt before any offer after an accepted stopping event."""
    stage = base+prefix
    draws = Draws(stage,seed)
    suffix = []
    native = None

    def inspect(batch, passed, reason):
        knot, = batch
        birth = len(prefix) + len(suffix) + 1
        start = len(draws.raw)
        draws.add(birth,knot,passed,reason)
        end = min(len(draws.raw),len(expected_raw))
        if start < end:
            assert draws.raw[start:end] == expected_raw[start:end]
        if passed:
            suffix.append(knot)
            if stop_on_accepted(birth,knot):
                raise Marked

    try:
        recorded,native = old.load_growth().generate(stage, "pair", 1, 0.9, seed, cap-len(prefix), trace=inspect)
    except Marked:
        pass
    else:
        assert list(recorded) == suffix and len(prefix)+len(suffix) == cap and not native["failed_intermediate_prefixes"]
        assert all(native[k] == v for k,v in counts(draws.raw).items())
    assert len(draws.raw) >= len(expected_raw)
    assert tuple(tuple(r[4]) for r in draws.raw if r[5]=="accepted") == tuple(suffix)
    return prefix + tuple(suffix), draws.raw


def dump(path, obj):
    return twins.immutable(path,obj,compress=path.suffix==".gz")


def path_ref(path):
    return {"file":str(path.relative_to(ROOT)),"sha256":twins.file_hash(path)}


def check_ref(ref):
    path=ROOT/ref["file"]
    assert twins.file_hash(path)==ref["sha256"]
    return get(path)


def compact_log(seed, origin, prior_raw, known_prefix, rows):
    fresh = rows[len(prior_raw):]
    assert rows[:len(prior_raw)] == prior_raw
    return {"seed":seed,"rng_started_after_birth":origin,"raw_offset":len(prior_raw),
            "last_preceding_accepted_birth":known_prefix,"schema":["seed_raw_draw","absolute_accepted_position","held_pair","third",
            "proposal","verdict","gate_reason"],"rows":fresh,"raw_sha256_compact_json":twins.digest(fresh),"counts":counts(fresh)}


def check_log(ref):
    record = check_ref(ref)
    rows = record["rows"]
    assert record["counts"] == counts(rows) and twins.digest(rows) == record["raw_sha256_compact_json"]
    assert [r[0] for r in rows] == list(range(record["raw_offset"]+1,record["raw_offset"]+len(rows)+1))
    cursor = record["last_preceding_accepted_birth"]+1
    for r in rows:
        assert r[1] == cursor
        cursor += r[5] == "accepted"
    return record


def selection():
    assert get(HERE/"contract.json")["status"] == "Frozen"
    base,prior,known = source()
    if MILESTONE.exists() or NULL.exists():
        return verify_selection()
    if NATURAL.exists():
        trace = check_log(path_ref(NATURAL))
        assert trace["seed"]==NATURAL_SEED and trace["raw_offset"]==len(known)
        natural = prior+tuple(tuple(row[4]) for row in trace["rows"] if row[5]=="accepted")
    else:
        natural, raw = play(base,prior[:ORIGIN],NATURAL_SEED,NATURAL_END,known,
                            lambda birth,knot: birth>FORK and germane(knot))
        assert natural[:FORK] == prior and raw[:len(known)] == known
        trace = compact_log(NATURAL_SEED,ORIGIN,known,FORK,raw)
        dump(NATURAL,trace)
    marks=[i for i,t in enumerate(natural,1) if i>FORK and germane(t)]
    assert marks == [len(natural)] or not marks and len(natural)==NATURAL_END
    print(json.dumps({"natural_end":len(natural),"marked_births":marks,"accepted":len(natural)-FORK,
                      "raw_offers":trace["counts"]["raw_offers"]}),flush=True)
    sources = {str(p.relative_to(ROOT)):twins.file_hash(p) for p in
               (HISTORY,KNOWN,HERE/"contract.json",ROOT/"research"/HERE.parent.name/"preregistration.md",HERE/"free_stream.py",
                old.PREV_EXPERIMENT/"continuation.py",twins.origin.PREVIOUS/"growth.py",twins.origin.PREVIOUS/"gate_words.cpp")}
    common = {"natural_seed":NATURAL_SEED,"natural_origin_after":ORIGIN,"parent_stage_after_birth":FORK,
              "parent_stage_sha256":twins.digest(base+prior),"source_hashes":sources,
              "parent_history":path_ref(HISTORY),"known_raw_offers":path_ref(KNOWN),
              "natural_search":path_ref(NATURAL),"natural_search_end":len(natural),
              "known_raw_draws_replayed":len(known),"known_accepted_births_replayed":len(prior)-ORIGIN,
              "qualification":"Actual accepted knot containing 126 and omitting 27, chosen using only its proposal and whole-stage gate."}
    if marks:
        branch,seed,births,origin = "natural",NATURAL_SEED,natural,ORIGIN
    else:
        import free_stream_rank as rank
        summary,ledger = rank.select(base+prior)
        dump(RANKS,ledger)
        common.update({"fallback_selection":summary,"fallback_ranks":path_ref(RANKS),
                       "fallback_producer":path_ref(HERE/"free_stream_rank.py")})
        if summary["seed"] is None:
            common.update({"branch":None,"milestone_birth":None,"milestone_knot":None})
            dump(NULL,common)
            return verify_selection()
        seed,origin,branch=summary["seed"],FORK,"conditioned_first_draw"
        births,rows=play(base,prior,seed,FORK+1,[],lambda birth,knot: True)
        assert len(rows)==1 and rows[0][5]=="accepted" and tuple(rows[0][4])==tuple(summary["offer"]) and germane(births[-1])
        assert tuple(rows[0][2])==tuple(summary["held_pair"]) and rows[0][3]==summary["third"]
        dump(FALLBACK,compact_log(seed,FORK,[],FORK,rows))
        common["fallback_winning_draw"]=path_ref(FALLBACK)
    common.update({"branch":branch,"branch_seed":seed,"branch_rng_started_after":origin,"base":base,"births":births,
                   "holder":126,"excluded_name":27,"milestone_birth":len(births),"milestone_knot":births[-1],
                   "base_sha256":twins.digest(base),"births_sha256":twins.digest(births),
                   "prefix_stage_sha256":twins.digest(base+births),
                   "immediately_before_stage_sha256":twins.digest(base+births[:-1])})
    dump(MILESTONE,common)
    return verify_selection()


def verify_selection():
    assert MILESTONE.is_file() != NULL.is_file()
    record=get(MILESTONE if MILESTONE.is_file() else NULL)
    base,prior,known=source()
    assert record["parent_stage_sha256"]==twins.digest(base+prior) and record["known_raw_draws_replayed"]==len(known)
    assert record["known_accepted_births_replayed"]==len(prior)-ORIGIN
    for relative,checksum in record["source_hashes"].items():
        assert twins.file_hash(ROOT/relative)==checksum
    trace=check_log(record["natural_search"])
    accepted=tuple(tuple(t[4]) for t in trace["rows"] if t[5]=="accepted")
    assert record["natural_search_end"]==FORK+len(accepted)
    if record["branch"] in ("conditioned_first_draw",None):
        assert len(accepted)==NATURAL_END-FORK and not any(map(germane,accepted))
        ledger=check_ref(record["fallback_ranks"])
        assert twins.file_hash(ROOT/record["fallback_producer"]["file"])==record["fallback_producer"]["sha256"]
        assert ledger is not None
        if record["branch"] is None:
            assert record["fallback_selection"]["seed"] is None
            return record
        winning=check_log(record["fallback_winning_draw"])["rows"]
        assert len(winning)==1 and winning[0][5]=="accepted" and winning[0][0]==1
        suffix=(tuple(winning[0][4]),)
        assert record["branch_seed"]==record["fallback_selection"]["seed"]
    else:
        assert record["branch"]=="natural" and record["branch_seed"]==NATURAL_SEED
        suffix=accepted
    births=tuple(map(tuple,record["births"]))
    assert tuple(map(tuple,record["base"]))==base and births==prior+suffix
    assert record["milestone_birth"]==len(births) and tuple(record["milestone_knot"])==births[-1]
    assert any(map(germane,suffix)) and [i for i,t in enumerate(suffix) if germane(t)]==[len(suffix)-1]
    assert record["prefix_stage_sha256"]==twins.digest(base+births) and record["births_sha256"]==twins.digest(births)
    assert record["immediately_before_stage_sha256"]==twins.digest(base+births[:-1])
    return record


def pilot():
    base,prior,known=source()
    births,raw=play(base,prior[:ORIGIN],NATURAL_SEED,FORK,known,lambda i,t: False)
    assert births==prior and raw==known
    return {"known_accepted":len(births)-ORIGIN,"raw_draws":len(raw),"through":len(prior),
            "raw_sha256_compact_json":twins.digest(raw),"stage_sha256":twins.digest(base+births)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("pilot","select","verify"))
    args=parser.parse_args()
    start=perf_counter()
    if args.mode=="pilot":
        result=pilot()
    else:
        data=selection() if args.mode=="select" else verify_selection()
        result={k:data.get(k) for k in ("branch","branch_seed","milestone_birth","milestone_knot","prefix_stage_sha256")}
        result["record_sha256"]=twins.file_hash(MILESTONE if data["branch"] else NULL)
    print(json.dumps({**result,"seconds":round(perf_counter()-start,3)}),flush=True)
