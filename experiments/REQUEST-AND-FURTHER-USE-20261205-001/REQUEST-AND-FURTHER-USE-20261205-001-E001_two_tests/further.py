"""Read one sealed physical continuation. Each four-name projection is tested in roster order."""

from collections import Counter
from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import argparse
import gzip
import json
import sys

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
if str(FAMILY) not in sys.path:
    sys.path.insert(0, str(FAMILY))
STUDY = FAMILY.parent.name
OUT = ROOT / "artifacts" / STUDY / FAMILY.name
PLAN = "1865be41f100416b3ee205ed5c7f5e4cf2a77a4f"
R, R_LOST = (0, 3, 32, 15), ("0010", "1101")
Q, Q_LOST = (0, 3, 8, 15), ("0000", "1111")
ORIGINAL = tuple(range(27))


def module(key, path):
    spec = spec_from_file_location(key, path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


branches = module("further_physical", FAMILY / "branches.py")
previous = "PAID-AND-DEEP-REUSE-20261205-001"
deep = module("further_deep", ROOT / "experiments" / previous / (previous + "-E001_two_arms") / "deep.py")
read = deep.read
mask_of = deep.names_mask


def forbidden(axes, words):
    return [[-x for x in read.literals(axes, word)] for word in words]


def changed(word, at):
    return word[:at] + word[at].translate(read.FLIP) + word[at + 1:]


def original_units(state):
    return read.literals(ORIGINAL, read.bits(state, ORIGINAL))


def projected_inputs(proj, axes, value):
    """Enumerate original inputs once each within this single query-owned solver."""
    fixed = read.literals(axes, value)
    while (state := proj.read_units(fixed)) is not None:
        original = original_units(state)
        proj.sat.add_clause([-x for x in original])
        yield state, original


def siblings(pre, post, axes, word, slot):
    sibling = changed(word, slot)
    rows = []
    totals = Counter()
    with ExitStack() as stack:
        before = read.Projection(stack, pre, mask_of(pre))
        after = read.Projection(stack, post, mask_of(post))
        for sample, fixed in projected_inputs(before, axes, word):
            other = after.read_units(fixed + read.literals(axes, sibling))
            if other is not None:
                category = "sibling"
            else:
                other = after.read_units(fixed)
                if other is None:
                    category = "erased"
                else:
                    assert 32 in axes and axes[slot] != 32
                    opts = [after.read_units(fixed + read.literals((axes[slot],), bit)) is not None
                            for bit in (word[slot], sibling[slot])]
                    category = {(True, True): "changed_32_both", (True, False): "changed_32_old",
                                (False, True): "changed_32_opposite"}[tuple(opts)]
            totals[category] += 1
            rows.append({"input": sample & ((1 << 27) - 1), "before": hex(sample),
                         "after": None if other is None else hex(other), "class": category})
    rows.sort(key=lambda row: row["input"])
    return {"word": word, "sibling": sibling, "cohort": len(rows), "counts": dict(totals), "rows": rows,
            "passes": bool(rows) and totals["sibling"] == len(rows)}


def tables(stage, axes, words):
    result = {}
    with ExitStack() as stack:
        for label, rules in (("raw", []), ("restore_R_restriction", forbidden(R, R_LOST)),
                             ("restore_Q_restriction", forbidden(Q, Q_LOST))):
            query = read.Projection(stack, stage, mask_of(stage), rules)
            table = query.table(axes)
            signed = []
            for w in words:
                state = table[int(w, 2)]
                signed.append(None if state is None else
                              {"state": hex(state), "input": state & ((1 << 27) - 1),
                               "R": read.bits(state, R), "Q": read.bits(state, Q)})
            result[label] = {"mask": read.table_mask(table), "signed": signed}
    result["restores"] = all(v is not None for v in result["raw"]["signed"])
    result["only_R"] = result["restores"] and result["restore_R_restriction"]["signed"] == [None, None]
    result["only_Q"] = result["restores"] and result["restore_Q_restriction"]["signed"] == [None, None]
    return result


def returning_inputs(stage, axes, words):
    counts = {}
    for word in words:
        inputs = []
        with ExitStack() as stack:
            query = read.Projection(stack, stage, mask_of(stage))
            for state, _ in projected_inputs(query, axes, word):
                inputs.append(state & ((1 << 27) - 1))
        counts[word] = sorted(inputs)
    return counts


def split(stage, donor):
    cuts = {"omit_51": (len(donor) + 50,), "M": (len(donor) + 21,), "K": (len(donor) + 29,),
            "MK": (len(donor) + 21, len(donor) + 29), "D": (5,), "J": (len(donor) + 15,)}
    return {key: tuple(law for i, law in enumerate(stage) if i not in index) for key, index in cuts.items()}


class Observer:
    def __init__(self, origin):
        self.donor = origin["donor"]
        self.stage = origin["stage"]
        self.book = deep.paid.GateBook()
        self.payment_failure = None
        self.cut = self.stage[:-1]
        assert self.stage[-1] == (7, 19, 32)
        assert self.book.check(self.cut)["passes"]
        pair_module = module("further_private_pair", FAMILY / "fresh_pair.py")
        self.private = pair_module.Control(origin)
        self.tally = Counter()
        self.prefix = []
        self.losses = []
        self.cache = {}

    def observe(self, local, law, stage, *, offer):
        pre = self.stage
        assert pre + (law,) == stage and local + 51 == offer["absolute_birth"]
        self.stage = stage
        cut_post = self.cut + (law,)
        age = 51 + local
        pair = tuple(offer["held_pair"])
        width = mask_of(pre).bit_length()
        paid = None
        if self.payment_failure is None:
            funding = deep.paid.funding(self.cut, law, width, pair)
            held = funding["original_pair_retained"]
            gate = self.book.check(cut_post) if held else None
            paid = {"age": age, "payer": pair, "held": held, "gate": gate}
            if not held or not gate["passes"]:
                self.payment_failure = paid
        self.cut = cut_post
        self.private.advance(law, offer)
        counts = Counter()
        born = set().union(*pre)
        complete = []
        with ExitStack() as stack:
            before = read.Projection(stack, pre, mask_of(pre))
            after = read.Projection(stack, stage, mask_of(stage))
            for h in sorted(born.difference(ORIGINAL, R)):
                for slot in range(4):
                    axes = R[:slot] + (h,) + R[slot + 1:]
                    if axes not in self.cache:
                        self.cache[axes] = before.table(axes)
                    old_table = self.cache[axes]
                    new_table = after.table(axes, prior=old_table, new_mask=read.law_mask(law))
                    self.cache[axes] = new_table
                    old_mask, new_mask = read.table_mask(old_table), read.table_mask(new_table)
                    assert new_mask & ~old_mask == 0
                    direct = h in law
                    counts["panels"] += 1
                    counts["direct"] += direct
                    if old_mask == new_mask:
                        continue
                    lost = read.listed(old_mask ^ new_mask)
                    counts["changed"] += 1
                    counts["changed_direct"] += direct
                    counts["lost_words"] += len(lost)
                    counts["lost_words_direct"] += len(lost) if direct else 0
                    if old_mask != 65535 or new_mask.bit_count() != 14:
                        continue
                    assert len(lost) == 2 and lost[0].translate(read.FLIP) == lost[1]
                    assert read.quartet_shape(new_mask)["is_knot"]
                    counts["exact"] += 1
                    counts["exact_direct"] += direct
                    cohorts = [siblings(pre, stage, axes, w, slot) for w in lost]
                    cuts = {name: tables(roster, axes, lost) for name, roster in split(stage, self.donor).items()}
                    local_cut = cuts["omit_51"]
                    if local_cut["restores"]:
                        local_cut["returning_inputs"] = returning_inputs(self.cut, axes, lost)
                    signed = all(row["passes"] for row in cohorts)
                    raw_local = direct and signed and local_cut["only_R"]
                    private = None
                    if raw_local:
                        private = self.private.compare(axes, lost, (R, R_LOST))
                    genealogy = (all(cuts[k]["raw"]["signed"] == [None, None] for k in ("M", "K"))
                                 and all(cuts[k]["only_R"] and cuts[k]["only_Q"] for k in ("MK", "D", "J")))
                    item = dict(birth=age, local_birth=local, law=law, payer=pair, holder=h, introduced_after_51=h>=40,
                                slot=slot, retains_32=slot!=2, axes=axes, words=lost, direct=direct, pre_mask=old_mask,
                                post_mask=new_mask, cohorts=cohorts, original_survival=signed, cuts=cuts,
                                raw_local=raw_local, ancestry_raw=genealogy, bare_payment_failure=self.payment_failure,
                                private=private)
                    item["primary"] = bool(raw_local and self.payment_failure is None and private["passes"])
                    self.losses.append(item)
                    if item["primary"]:
                        complete.append(item)
        self.tally.update(counts)
        self.prefix.append(dict(birth=age, local_birth=local, counts=dict(counts), law=law, payer=pair, omit_51=paid))
        if complete:
            best = min(complete, key=lambda x: (x["holder"], x["slot"], x["words"][0]))
            return {k: best[k] for k in ("birth", "local_birth", "law", "holder", "slot", "axes", "words")}
        return None


def archived(file):
    with (gzip.open(file, "rt") if str(file).endswith(".gz") else open(file)) as f:
        return json.load(f)


def write_compressed(path, result):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = branches.registered().encode(result)
    with path.open("xb") as destination:
        destination.write(gzip.compress(data, mtime=0))


def check_seal(commit, files):
    branches.registered().check_seal(commit, tuple(files))


def run(index, code_seal):
    check_seal(PLAN,(FAMILY/"contract.json", ROOT/"research"/STUDY/"preregistration.md", FAMILY/"branches.py"))
    check_seal(code_seal, (FAMILY/"further.py", FAMILY/"fresh_pair.py"))
    for j in range(index):
        prior = archived(OUT / "readings" / f"group-{j}.json.gz")
        assert prior["winner"] is None and prior["end_local"] == branches.CAP
    obs = Observer(branches.origin())
    tape = branches.run(index, obs.observe, OUT / "physical" / f"group-{index}.json")
    result = {"index": index, "registered_seed": branches.SEED_START + index, "end_local": tape["terminal_birth"],
              "end_absolute": tape["terminal_absolute_birth"], "draws": len(tape["raw"]), "winner": tape["decision"],
              "tally": dict(obs.tally), "prefix": obs.prefix, "losses": obs.losses,
              "bare_failure": obs.payment_failure, "fresh_pair": obs.private.summary()}
    path = OUT / "readings" / f"group-{index}.json.gz"
    write_compressed(path, result)
    return {k: result[k] for k in ("index", "registered_seed", "end_local", "end_absolute", "draws", "winner", "tally")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", type=int, choices=branches.GROUPS)
    parser.add_argument("--code", required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.group, args.code)))
