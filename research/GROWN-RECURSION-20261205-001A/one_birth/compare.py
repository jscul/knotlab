"""Compare signed literal causes on the frozen finite list, regardless of funding."""
import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess

from options import HERE, T, S, R, Q, archive, model, physical, pins, word_mask

ROUTES = {"99": T, "65": S, "58": R, "D": Q, "J": Q}
CUT_INDEX = {"99": 34+98, "65": 34+64, "58": 34+57, "D": 13, "J": 34+19}


def flip(bit):
    return "1" if bit == "0" else "0"


def target_pins(axes, word, flip_name=None):
    return pins(axes, "".join(flip(bit) if v == flip_name else bit for v, bit in zip(axes, word, strict=True)))


def input_sets(stage, target):
    with model(stage) as board:
        while board.solve(assumptions=target):
            sample = set(board.get_model())
            original = [v if v in sample else -v for v in range(1, 28)]
            yield original
            board.add_clause([-v for v in original])


def one_sign(before, after, cut_boards, cut_stages, axes, word):
    h = axes[1]
    target = pins(axes, word)
    sibling = target_pins(axes, word, h)
    n, passed = 0, 0
    for original in input_sets(before, target):
        n += 1
        passed += after.solve(assumptions=original + sibling)
    ss, rr = ("0001", "1001") if word[0] == "0" else ("1110", "0110")
    source = {"99": word[0]*4, "65": ss, "58": rr, "D": rr, "J": rr}
    cuts = {}
    for role, board in cut_boards.items():
        fixed = pins(ROUTES[role], source[role])
        returns = board.solve(assumptions=target)
        bypass = returns and any(board.solve(assumptions=target+[-literal]) for literal in fixed)
        row = {"returns":returns, "bypass":bypass,"only_aligned":returns and not bypass}
        if role in ("99","65","58") and row["only_aligned"]:
            moving = {"99":58,"65":46,"58":44}[role]
            mate = target_pins(axes,word,moving)
            row["fixed_original_mate"] = any(after.solve(assumptions=o+mate) for o in input_sets(cut_stages[role],target))
        cuts[role]=row
    return {"pre_originals":n, "sibling_originals":passed,"cuts":cuts}


def run(release, options_seal):
    path = HERE / "options.json"
    raw = subprocess.check_output(["git","show",f"{options_seal}:{path.relative_to(physical.ROOT)}"], cwd=physical.ROOT)
    structural = json.loads(raw)
    assert structural["release"] == release
    by_stream = defaultdict(list)
    for option in structural["options"]:
        by_stream[option["stream"]].append(option)
    counts, failures, results = Counter(), Counter(), []
    source = physical.fixed()
    for stream, options in by_stream.items():
        tape = archive(release,stream,"physical.json")
        assert tape["terminal_absolute_birth"] == 146 and tape["decision"] is None
        births = [tuple(k) for k in tape["births"]]
        for option in options:
            age, knot = option["birth"],tuple(option["knot"])
            before = source["stage"] + tuple(births[:age-100])
            next_stage = before + (knot,)
            cuts = {key: tuple(k for i,k in enumerate(next_stage) if i!=n) for key,n in CUT_INDEX.items()}
            with ExitStack() as stack:
                post = stack.enter_context(model(next_stage))
                cut_boards = {key:stack.enter_context(model(stage)) for key,stage in cuts.items()}
                for panel in option["panels"]:
                    h,words=panel["holder"],panel["words"]
                    axes=(46,h,44,58)
                    counts["structural_panels"]+=1
                    expected=65535-sum(1 << int(w,2) for w in words)
                    if word_mask(post,axes)!=expected:
                        counts["failed_exact_16_to_14"]+=1
                        continue
                    signed={w:one_sign(before,post,cut_boards,cuts,axes,w) for w in words}
                    checks={"siblings": all(v["pre_originals"]==v["sibling_originals"]>0 for v in signed.values())}
                    for role in ROUTES:
                        checks["only_aligned_"+role]=all(v["cuts"][role]["only_aligned"] for v in signed.values())
                    for role in ("99","65","58"):
                        checks["fixed_mate_"+role]=all(v["cuts"][role].get("fixed_original_mate",False) for v in signed.values())
                    core=all(checks[k] for k in checks if k not in ("fixed_mate_65","fixed_mate_58"))
                    primary=core and checks["fixed_mate_65"]
                    strongest=primary and checks["fixed_mate_58"]
                    counts.update(exact=1,core=core,primary=primary,strongest=strongest)
                    failures.update(k for k,b in checks.items() if not b)
                    results.append(dict(stream=stream,birth=age,knot=knot,holder=h,words=words,checks=checks,signed=signed,
                                        core=core,primary=primary,strongest=strongest))
    return dict(science_seal=release,options_seal=options_seal,scope="Literal word tests on structural alternatives, before paid histories.",
                counts=dict(counts),failures_on_exact=dict(failures),cases=results)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release",required=True)
    parser.add_argument("--options-release",required=True)
    a=parser.parse_args()
    output=run(a.release,a.options_release)
    (HERE/"literal.json").write_text(json.dumps(output,separators=(",",":"))+"\n")
    print(output["counts"],output["failures_on_exact"])
