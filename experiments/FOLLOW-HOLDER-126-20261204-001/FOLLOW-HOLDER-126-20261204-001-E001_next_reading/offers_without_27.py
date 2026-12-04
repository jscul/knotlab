"""Explain the eight recorded gate refusals involving 126 and omitting 27."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import random
from time import perf_counter

from pysat.solvers import Cadical195, Glucose4, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "growth"
HISTORY = OUT / "history.json"
OFFERS = OUT / "offers.json.gz"
RESULT = OUT / "offers_without_27.json"
HISTORY_SHA = "ca9c0afe2b35a5863daa1f0e220ac8347dcfe18c4c1316b323d3573dcd4e49f5"
OFFERS_SHA = "2f03468970fa6b4f9791cd670e43a1de57d20f6eb2f4a221b824da985186e066"
ALL_WORDS = tuple("".join(bits) for bits in product("01", repeat=3))


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def recorded():
    hb, ob = HISTORY.read_bytes(), OFFERS.read_bytes()
    assert sha256(hb).hexdigest() == HISTORY_SHA and sha256(ob).hexdigest() == OFFERS_SHA
    history, offers = json.loads(hb), json.loads(gzip.decompress(ob))
    base, births = tuple(map(tuple, history["base"])), tuple(map(tuple, history["births"]))
    assert len(births) == 875 and births[274] == (3,27,126) and history["raw_offers_file_sha256"] == OFFERS_SHA
    assert history["lawful_prefixes"]["prefixes"]["prefixes_certified"] == len(births)
    submitted = [r for r in offers["raw_offers"] if 276 <= r[1] <= 875 and 126 in r[4] and 27 not in r[4]
                 and r[5] != "repeat"]
    assert len(submitted) == 8 and all(r[5:] == ["rejected", "word_scan"] for r in submitted)
    assert all([r[1],r[4],False,r[6]] in offers["nonrepeat"] for r in submitted)
    return base, births, submitted


def clauses(laws):
    result = []
    for t in laws:
        positive = [v+1 for v in t]
        result.extend([positive, [-lit for lit in positive]])
    return result


def pins(t, word):
    return [v+1 if b == "1" else -v-1 for v,b in zip(t,word,strict=True)]


def word_at(mask, t):
    return "".join(str((mask >> v) & 1) for v in t)


def full_state(solver, width):
    return sum(1 << (v-1) for v in solver.get_model() if 0 < v <= width)


def allowed(state, laws):
    return all(word_at(state,t) not in ("000","111") for t in laws)


def table(solver, t, assumptions=()):
    return [w for w in ALL_WORDS if solver.solve(assumptions=list(assumptions) + pins(t,w))]


def original_defects(post, backend):
    """Test every required original-triple word, one representative per complement pair."""
    held, bad = set(post), []
    checks = 0
    with backend(bootstrap_with=clauses(post)) as sat:
        for t in combinations(range(27),3):
            for w in ALL_WORDS[:4]:
                if w == "000" and t in held:
                    continue
                checks += 1
                if not sat.solve(assumptions=pins(t,w)):
                    bad.append([list(t), w])
    return {"triples": 2925, "required_complement_classes_tested": checks, "missing_classes": bad}


def first_disjoint_defect(before_holder, post, offered):
    """Visit unheld triples in ascending order of largest name, then the other two names."""
    names = sorted(before_holder - set(offered) - {27})
    n = 1 + max(map(max,post))
    held = set(post)
    cols = [0]*n
    mask = 0
    with Cadical195(bootstrap_with=clauses(post)) as sat:
        def remember():
            nonlocal mask
            lane = mask+1
            mask |= lane
            for lit in sat.get_model():
                if lit > 0:
                    cols[lit-1] |= lane

        # Every packed column is from a full satisfying state. Uncovered words are queried exactly.
        rng = random.Random(562)
        for _ in range(100):
            signs = rng.getrandbits(n)
            sat.set_phases([v+1 if (signs >> v)&1 else -v-1 for v in range(n)])
            assert sat.solve()
            remember()
        for i,c in enumerate(names):
            for a,b in combinations(names[:i],2):
                t = (a,b,c)
                if t in held:
                    continue
                for index,w in enumerate(ALL_WORDS[:4]):
                    x,y = cols[a]^cols[b], cols[a]^cols[c]
                    if (x if index&2 else mask^x) & (y if index&1 else mask^y):
                        continue
                    if sat.solve(assumptions=pins(t,w)):
                        remember()
                    else:
                        return t,w
    raise ValueError("No disjoint earlier-name certificate for this recorded refusal")


def verify_proof(cnf, proof):
    additions = 0
    with Minisat22(bootstrap_with=cnf) as check:
        for line in proof:
            if line.startswith("d "):
                continue
            c = list(map(int,line.split()))
            assert c.pop() == 0 and 0 not in c
            assert not check.propagate(assumptions=[-v for v in c])[0]
            check.add_clause(c)
            additions += 1
    assert "0" in proof
    return additions


def prove(cnf):
    with Glucose4(bootstrap_with=cnf, with_proof=True) as sat:
        assert not sat.solve()
        proof = sat.get_proof()
    if "0" not in proof:
        proof.append("0")
    return {"cnf_sha256_compact_json": digest(cnf), "drup": proof, "checked_rup_additions": verify_proof(cnf,proof)}


def analyze(base, births, row, before_holder):
    draw, next_birth, held_pair, third, offered, disposition, reason = row
    pre = base + births[:next_birth-1]
    offered = tuple(offered)
    post = pre + (offered,)
    target, word = first_disjoint_defect(before_holder,post,offered)
    width = 1 + max(map(max,pre))
    assert offered not in pre and max(offered) < width and target not in post
    with Cadical195(bootstrap_with=clauses(pre)) as initial, Cadical195(bootstrap_with=clauses(post)) as tested:
        before, after = table(initial,target), table(tested,target)
        assert before == list(ALL_WORDS) and word not in after and after
        assert initial.solve(assumptions=pins(target,word))
        old_state = full_state(initial,width)
        forced = table(initial,offered,pins(target,word))
        assert word_at(old_state,target) == word and allowed(old_state,pre)
        assert set(forced) <= {"000","111"} and word_at(old_state,offered) in forced
    complement = "".join("1" if b=="0" else "0" for b in word)
    assert complement not in after
    proof = prove(clauses(post) + [[v] for v in pins(target,word)])
    return {"raw_draw": draw, "after_accepted_birth": next_birth-1, "next_accepted_birth_index": next_birth,
            "sampled_held_pair": held_pair, "sampled_third": third, "offered": offered, "registered_verdict": disposition,
            "registered_gate_method": reason, "prefix_stage_sha256": digest(pre), "prefix_knots": len(pre),
            "unheld_disjoint_triple": target, "before_words": before, "after_words": after, "excluded_word": word,
            "excluded_complement": complement, "before_state_hex": hex(old_state),
            "permitted_words_on_offer_when_excluded_word_is_pinned_before": forced,
            "post_exclusion_proof": proof, "original_only_gate": original_defects(post, Minisat22)}


def produce():
    base, births, stream = recorded()
    before_holder = {v for t in base+births[:274] for v in t}
    results = [analyze(base,births,r,before_holder) for r in stream]
    return {"scope":"Every actually refused nonrepeat offer containing 126 and omitting 27 between accepted births 276 and 875. Each is added only to its actual preceding accepted prefix.",
            "history_sha256":HISTORY_SHA,"offers_sha256":OFFERS_SHA,
            "source_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),
            "certificate_choice":"An unheld triple on pre-birth-275 names, disjoint from the offered triple and from 27. Choose smallest maximum name, then ascending other names, then the first missing word starting at zero. This names one defect per refusal.",
            "projection_convention":"Words use the stored triple in ascending raw-name order. Each missing original-only class starting with 0 includes its bitwise complement. Only required words are tested: a held triple requires six mixed words and an unheld triple requires all eight.",
            "rows":results, "counts":{
                "actual_nonrepeat_submissions":len(stream),"verified_refusals":len(results),
                "also_loses_original_triple_word":sum(bool(r["original_only_gate"]["missing_classes"]) for r in results),
                "all_original_triple_words_required_by_gate_remain":sum(not r["original_only_gate"]["missing_classes"] for r in results),
                "chosen_disjoint_word_forces_one_signed_equal_word_on_offer":sum(len(r["permitted_words_on_offer_when_excluded_word_is_pinned_before"])==1 for r in results),
                "selected_triple_post_sizes":dict(Counter(map(lambda r:str(len(r["after_words"])),results))),
                "holder_was_sampled_third":sum(r["sampled_third"]==126 for r in results)}}


def verify(saved):
    base, births, stream = recorded()
    assert saved["source_sha256"] == sha256(Path(__file__).read_bytes()).hexdigest()
    assert saved["history_sha256"] == HISTORY_SHA and saved["offers_sha256"] == OFFERS_SHA
    assert len(stream) == len(saved["rows"])
    for observed, r in zip(stream,saved["rows"],strict=True):
        draw, next_birth, pair, third, offer, refusal, why = observed
        assert (draw,next_birth,pair,third,offer,refusal,why) == (r["raw_draw"],r["next_accepted_birth_index"],r["sampled_held_pair"],
                                                                 r["sampled_third"],r["offered"],r["registered_verdict"],r["registered_gate_method"])
        pre = base + births[:next_birth-1]
        post = pre + (tuple(offer),)
        t,w = tuple(r["unheld_disjoint_triple"]),r["excluded_word"]
        assert max(t) < 126 and not set(t) & (set(offer)|{27}) and t not in post
        assert len(pre) == r["prefix_knots"] and digest(pre) == r["prefix_stage_sha256"]
        state = int(r["before_state_hex"],16)
        assert allowed(state,pre) and word_at(state,t) == w and word_at(state,offer) in ("000","111")
        with Minisat22(bootstrap_with=clauses(pre)) as a, Minisat22(bootstrap_with=clauses(post)) as b:
            assert table(a,t) == r["before_words"] == list(ALL_WORDS)
            assert table(b,t) == r["after_words"] and w not in r["after_words"]
            assert table(a,offer,pins(t,w)) == r["permitted_words_on_offer_when_excluded_word_is_pinned_before"]
        cert = r["post_exclusion_proof"]
        check_cnf = clauses(post) + [[v] for v in pins(t,w)]
        assert cert["cnf_sha256_compact_json"] == digest(check_cnf)
        assert cert["checked_rup_additions"] == verify_proof(check_cnf,cert["drup"])
        assert r["original_only_gate"] == original_defects(post, Glucose4)
    return saved["counts"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    if not args.verify:
        data = json.dumps(produce(),indent=2)+"\n"
        if RESULT.exists() and RESULT.read_text() != data:
            raise ValueError("Existing offer explanation differs from replay")
        RESULT.write_text(data)
    record = json.loads(RESULT.read_bytes())
    print(json.dumps({"verified":verify(record),"elapsed_s":round(perf_counter()-start,3)}))
