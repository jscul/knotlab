"""Find all one-write candidates on the holders used by the recorded physical write."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import ExitStack
import gzip
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
ROOT = RESEARCH.parents[1]
FAMILY = Path(RESEARCH.name) / f"{RESEARCH.name}-E001_free"
sys.path.insert(0, str(ROOT / "experiments" / FAMILY))
import physical

# The original pinned SAT representation independently encodes a mixed triple.
sys.path.insert(0, str(ROOT / "research/FREE-FROM-BIRTH-24-20261205-001/near58"))
from replay import model, pins

T = (46, 4, 44, 58)
S, R, Q = (46, 4, 44, 25), (3, 4, 44, 25), (3, 4, 18, 25)
SIGNS = {"0000": ("0001", "1001"), "1111": ("1110", "0110")}
SLOTS = (1,)
WORDS = tuple(format(i, "04b") for i in range(16))


def archive(release, stream, name):
    path = Path("artifacts") / FAMILY / "streams" / f"stream-{stream}" / name
    raw = check_output(["git", "show", f"{release}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if name.endswith(".gz") else raw)


def word_mask(board, axes):
    return sum(1 << int(w, 2) for w in WORDS if board.solve(assumptions=pins(axes, w)))


def forced_partners(board, axes, word, slot, names):
    fixed = pins(axes, word)
    assert board.solve(assumptions=fixed)
    first_model = set(board.get_model())
    value = int(word[slot])
    out = []
    for v in names:
        literal = (v + 1) if value else -(v + 1)
        if v != axes[slot] and literal in first_model and not board.solve(assumptions=fixed + [-literal]):
            out.append(v)
    return tuple(out)


def measure(source, tape, reads):
    base, stage = source["base"], source["stage"]
    sites, tally, options = [], Counter(), defaultdict(list)
    all_names = set().union(*stage)
    paid_before = True
    born = {}
    with ExitStack() as stack:
        cuts = {"intact": None, "99": len(base) + 98, "65": len(base) + 64, "58": len(base) + 57, "D": 13, "J": len(base) + 19}
        boards = {name: stack.enter_context(model(tuple(k for i, k in enumerate(stage) if i != index)))
                  for name, index in cuts.items()}
        assert [stage[cuts[n]] for n in ("99","65","58","D","J")] == [(25,46,58),(3,44,46),(6,15,44),(4,13,21),(14,23,28)]
        for offer, row, step in zip(tape["accepted_events"], reads["prefixes"], reads["retained_steps"], strict=True):
            age, law = offer["birth"], tuple(offer["knot"])
            holders = sorted(v for v in law if v in born)
            assert row["eligible_holders"] == holders and age == row["birth"] == step["birth"]
            assert sorted((p["holder"], p["slot"]) for p in row["panels"]) == [(h,i) for h in holders for i in SLOTS]
            tally.update(prefixes=1, paid_before=paid_before, direct_panels=len(row["panels"]))
            donors = {pair for k in stage for pair in combinations(sorted(k), 2)}
            for panel in row["panels"]:
                h, slot = panel["holder"], panel["slot"]
                axes = (*T[:slot], h, *T[slot+1:])
                assert tuple(panel["axes"]) == axes
                board = boards["intact"]
                before = word_mask(board, axes)
                assert before == panel["before_mask"]
                if not paid_before or before != 65535:
                    continue
                tally["paid_complete_panels"] += 1
                # Complementing every variable preserves every intact and omission law.
                # Score only the 0000 source orientation and verify its complement separately.
                selected = []
                for value in "01":
                    sign = "0000"
                    word = sign[:slot] + value + sign[slot+1:]
                    opposite = "".join(str(1-int(bit)) for bit in word)
                    s_word, r_word = SIGNS[sign]
                    restraints = {"99": (T, sign), "65": (S, s_word), "58": (R, r_word),
                                  "D": (Q, r_word), "J": (Q, r_word)}
                    viable = all(boards[k].solve(assumptions=pins(axes, word)+pins(names, constraint)) for k,(names,constraint) in restraints.items())
                    if not viable:
                        continue
                    partners = forced_partners(board, axes, word, slot, sorted(all_names))
                    assert partners == forced_partners(board, axes, opposite, slot, sorted(all_names))
                    eligible = []
                    for a,b in combinations(partners, 2):
                        knot = tuple(sorted((a,b,h)))
                        assert knot not in stage
                        if not any(pair in donors for pair in combinations(knot, 2)):
                            continue
                        eligible.append(knot)
                        options[(age,knot)].append({"holder":h,"slot":slot,"words":sorted([word,opposite])})
                    selected.append({"word":word,"forced_partners":partners,"funded_choices":len(eligible)})
                    tally.update(compatible_complementary_pairs=1, with_funded_closure=bool(eligible))
                if selected:
                    tally["compatible_panels"] += 1
                    sites.append({"birth":age,"holder":h,"slot":slot,"axes":axes,"targets":selected})
            for v in set(law)-all_names:
                born[v] = age
            all_names.update(law)
            for board in boards.values():
                for sign in (-1,1):
                    board.add_clause([sign*(v+1) for v in law])
            for panel in row["panels"]:
                assert word_mask(boards["intact"],panel["axes"]) == panel["after_mask"]
            stage += (law,)
            paid_before = all(arm["passes"] for arm in step["arms"].values())
    assert physical.registered().digest(stage) == tape["stage_sha256"]
    out = [{"stream":tape["group"], "birth":age,"knot":law,"panels":panels}
           for (age,law),panels in sorted(options.items())]
    return out, sites, tally


def calibration():
    source = physical.fixed()
    earlier = T
    assert earlier[3] == 58 and source["stage"][-1] == (25,46,58)
    with model(source["stage"][:-1]) as board:
        assert word_mask(board,earlier) == 65535
        for w in SIGNS:
            found = forced_partners(board,earlier,w,3,range(60))
            assert 25 in found and 46 in found
    return "The preceding level's prospective closure is present on both signs; no proposal drawn."


def main():
    args=ArgumentParser(description=__doc__)
    args.add_argument("--release")
    release=args.parse_args().release
    if not release:
        print(calibration())
        return
    source = physical.fixed()
    all_options, sites, totals = [], [], Counter()
    for index in range(8):
        tape = archive(release,index,"physical.json")
        study = archive(release,index,"readings.json.gz")
        assert tape["terminal_absolute_birth"]==146 and tape["decision"] is None
        rows, group_sites, count = measure(source,tape,study)
        all_options.extend(rows); sites.append({"stream":index,"sites":group_sites}); totals.update(count)
    out={"release":release,"scope":"Actually reused holders and the registered slot, paid and full before the write. Pinned T/S/R/Q for each branch are necessary prebirth conditions. Complement symmetry checked; each old-name alternative has one existing payer. Fresh thirds can always choose the opposite holder value.",
         "counts":dict(totals,unique_funded_knots=len(all_options)),"options":all_options,"eligible_sites":sites,"new_random_draws":0}
    (HERE/"options.json").write_text(json.dumps(out,separators=(",",":"))+"\n")
    print(json.dumps(out["counts"]))


if __name__=="__main__":
    main()
