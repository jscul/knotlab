"""Check original-role certificates directly against the native lower and its signed states."""

import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path

from pysat.solvers import Glucose4


def load(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def require(test, reason):
    if not test:
        raise ValueError(reason)


def check_model(encoded, pins, lower, missing):
    state = int(encoded, 16)
    require(all((state >> v) & 1 == bit for v, bit in pins), "signed original value changed")
    violations = [i for i, row in enumerate(lower) if len({(state >> v) & 1 for v in row}) == 1]
    require(violations == ([] if missing is None else [missing]), "wrong physical knot restored")


def flips(states, pins, lower, missing, width):
    require(len(states) == 2 and int(states[0], 16) ^ int(states[1], 16) == (1 << width)-1,
            "the two complete states must complement throughout the lower")
    for sign, state in enumerate(states):
        check_model(state, [(v, b ^ sign) for v, b in pins], lower, missing)


def check_roles(candidate, lower, width):
    # Leave precisely one physical knot out of the corresponding solver.
    solvers = {}
    def possible(pins, omitted=None):
        if omitted not in solvers:
            retained = [[v+1 for v in row] for i, row in enumerate(lower) if i != omitted]
            clauses = [arm for row in retained for arm in (row, [-v for v in row])]
            solvers[omitted] = Glucose4(bootstrap_with=clauses)
        return solvers[omitted].solve(assumptions=[v+1 if bit else -v-1 for v,bit in pins])

    def pair_held(pair, omit=None):
        return any(i != omit and set(pair) <= set(row) for i,row in enumerate(lower))

    cut_ids, extra = [], {}
    reads = []
    all_pins = [tuple(p) for p in candidate["signed_original_pins"]]
    signed_by_parent = [dict(p["original_pins"]) for p in candidate["parents"]]
    shared, bit = candidate["shared_public"]
    require(set(signed_by_parent[0]) & set(signed_by_parent[1]) == {shared}
            and signed_by_parent[0][shared] == signed_by_parent[1][shared] == bit
            and sorted((signed_by_parent[0] | signed_by_parent[1]).items()) == sorted(all_pins),
            "the proposed parents do not have the declared common signed original")
    try:
        for parent, signed in zip(candidate["parents"], signed_by_parent, strict=True):
            old = dict(parent["old_original_pins"])
            require(possible(old.items()), "the individual parent has no complete intact original")
            family = parent["family"]
            replaced = parent["replaced_original"]
            require((family == "C" and replaced is None and signed == old)
                    or (family == "A" and old.get(replaced) == 1
                        and signed == {i:b for i,b in old.items() if i!=replaced}),
                    "changed the parent's retained original setting")
            require(parent["output_value_at_canonical_signed_pins"] == 0, "misaligned physical exports")
            first, second = parent["first_joins"]
            require(len(set(first["public"]) & set(second["public"])) == 1 and
                    shared in set(first["public"]) | set(second["public"]), "incorrect shared public name")
            pairs = []
            local_cuts = []
            for leaf in (first, second):
                public = tuple(leaf["public"])
                signs = list(zip(public, map(int,leaf["word"]), strict=True))
                require(pair_held(public) and all(old[v] == b for v,b in signs), "invalid public setting")
                feeds = leaf["feeds"]
                axes = (*public, *(f["measured"] for f in feeds))
                contributors = [f[k] for f in feeds for k in ("measured","hidden")]
                require(len(set((*public,*contributors))) == 6, "the source roles overlap")
                words = set()
                for word in itertools.product((0,1),repeat=5):
                    fixed = list(zip(axes,word[:4],strict=True))
                    if any(possible([*fixed,(v,word[4])]) for v in contributors):
                        words.add(word)
                require(0 < len(words) < 32 and all(len({w[:k]+w[k+1:] for w in words}) == 16
                                                       for k in range(5)), "an earlier reading fails a proper projection")
                reads.append(len(words))
                for slot, feed in enumerate(feeds):
                    m, h, cut = (feed[k] for k in ("measured","hidden","lower_index"))
                    other = feeds[1-slot]
                    mh = (m,h)
                    require(old[m] == 1 and possible([*signs,(m,1),(h,1)]) and
                            not possible([*signs,(m,1),(h,0)]), "unforced hidden value")
                    require(not possible([*signs,(other["measured"],1),(other["hidden"],0)],cut),
                            "the same single deletion also releases the crossed branch")
                    crossed = [(h,0),(other["hidden"],1)]
                    require(possible([*old.items(),*crossed],cut), "four-cause parent lacks its signed local return")
                    pairs.append(mh)
                    local_cuts.append(cut)
                    cut_ids.append(cut)
                    extra[cut] = crossed if family == "C" else []
            require(all(pair_held(p,omit) for p in pairs for omit in local_cuts), "lost an individual parent payer")
        require(len(set(cut_ids)) == len(cut_ids) == 8 and cut_ids == [c["lower_index"] for c in candidate["cut_originals_hex"]],
                "the eight rows do not have distinct physical attribution")
        flips(candidate["complete_originals_hex"], all_pins, lower, None, width)
        for row in candidate["cut_originals_hex"]:
            i = row["lower_index"]
            flips(row["states_hex"], [*all_pins,*extra[i]], lower, i, width)
        return {"case":candidate["case_id"],"family":candidate["family"],"common_original":shared,
                "parent_leaf_table_sizes":reads,"omitted_rows":cut_ids,"intact_states":2,"deletion_states":16}
    finally:
        for solver in solvers.values():
            solver.delete()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("certificate",type=Path)
    p.add_argument("--output",type=Path,required=True)
    args = p.parse_args()
    report = load(args.certificate)
    binding = report["source_receipt"]
    path = Path(binding["path"])
    require(hashlib.sha256(path.read_bytes()).hexdigest() == binding["sha256"], "changed native growth receipt")
    source = load(path)
    snapshot = next(row for row in source["snapshots"] if binding["target"] in row["target_sizes"])
    lower = snapshot["roster"]
    require(report["base"] == lower and report["n"] == snapshot["original_n"], "incorrect native roster")
    n = report["n"]
    rows = [check_roles(c,lower,n) for c in report["passing_candidates"]]
    require(bool(rows), "no positive case supplied")
    out = {"certificate":str(args.certificate),"sha256":hashlib.sha256(args.certificate.read_bytes()).hexdigest(),
           "source_sha256":binding["sha256"],"stream":source["stream"],"n":n,"original_knots":len(lower),"verified":rows}
    args.output.write_text(json.dumps(out,indent=2)+"\n")
    print(f"{len(rows)} physical role spellings, {n} original names, {len(lower)} original knots")


if __name__ == "__main__":
    main()
