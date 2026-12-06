"""Independently reconcile every funded-menu literal read before applying payment."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json

from clock391 import path
from origin391 import GROWN, HERE, MARK, SLOT, TICKET, git_bytes, origin, read_at, require, save
from read391 import intact_siblings
from relations370 import Project, blocked, same_input_pair
from replay385 import equal
from source391 import ALIGNED, READINGS, ROUTES, omit
from transfer381 import ORIGINALS, reverse_at


LITERAL = f"research/{TICKET}/one_birth/literal.json"
SIMPLE = {"remove_99": "99", "remove_65": "65", "remove_58": "58", "omit_D": "D", "omit_J": "J"}
REVERSE = {"99": 58, "65": 46, "58": 44}


def both_signs(before, after, cuts, axes, values):
    evidence, signed = {}, {}
    for w in values:
        own = intact_siblings(before, after, axes, w)
        flags = {}
        for name, token in SIMPLE.items():
            earlier = ROUTES[name]
            read = READINGS[earlier][0]
            projected = ALIGNED[w[0] * 4][earlier]
            cut = cuts[name][0]
            with Project(cut) as q, Project(cut, blocked(read, (projected,))) as r:
                some, bypass = q.obtain(axes, w), r.obtain(axes, w)
            flags[token] = {"returns": some is not None, "bypass": bypass is not None, "only_aligned": some is not None and bypass is None}
            proof = None
            if flags[token]["only_aligned"] and token in REVERSE:
                switched = reverse_at(w, axes.index(REVERSE[token]))
                proof = same_input_pair(cut, after, ORIGINALS, axes, w, switched)["same_retained_values_and_opposite_holder"]
                flags[token]["fixed_original_mate"] = proof is not None
            evidence[(w, token)] = {"return": None if some is None else hex(some),
                                    "bypass": None if bypass is None else hex(bypass), "same_original_fixed_h_mate": proof}
        signed[w] = {"pre_originals": own["cohort"], "sibling_originals": own["signed_counts"].get("sibling", 0), "cuts": flags}
    details = {w: {issue: evidence[w, issue] for issue in SIMPLE.values()} for w in values}
    return signed, details


def audit(case, science, options):
    grouped = defaultdict(list)
    for x in options:
        grouped[x["stream"]].append(x)
    count, failures = Counter(), Counter()
    result, detail = [], []
    for group, rows in sorted(grouped.items()):
        tape = read_at(science, path(group, "physical"))
        require(tape["terminal_absolute_birth"] == 146 and tape["decision"] is None, "Alternative outside a fully closed observed track")
        complete = case["births"] + tuple(map(tuple, tape["births"]))
        for row in rows:
            age, k = row["birth"], tuple(row["knot"])
            before = case["base"] + complete[:age - 1]
            after, cuts = omit(case, complete[:age - 1] + (k,))
            for panel in row["panels"]:
                h, values = panel["holder"], panel["words"]
                axes = (GROWN[0], h, *GROWN[1:])
                count["structural_panels"] += 1
                with Project(before) as pre, Project(after) as post:
                    former, later = pre.table(axes), post.table(axes)
                missing = sorted(former.keys() - later.keys())
                require(len(former) == 16 and set(values) <= set(missing) and panel["slot"] == SLOT,
                        "The independent exact read refutes the menu's precondition")
                if missing != values:
                    count["failed_exact_16_to_14"] += 1
                    continue
                signed, models = both_signs(before, after, cuts, axes, values)
                checks = {"siblings": all(v["pre_originals"] == v["sibling_originals"] > 0 for v in signed.values())}
                for key in SIMPLE.values():
                    checks["only_aligned_" + key] = all(v["cuts"][key]["only_aligned"] for v in signed.values())
                for key in REVERSE:
                    checks["fixed_mate_" + key] = all(v["cuts"][key].get("fixed_original_mate", False) for v in signed.values())
                core = all(v for k0, v in checks.items() if k0 not in ("fixed_mate_65", "fixed_mate_58"))
                primary = core and checks["fixed_mate_65"]
                strongest = primary and checks["fixed_mate_58"]
                count.update(exact=1, core=core, primary=primary, strongest=strongest)
                failures.update(name for name, flag in checks.items() if not flag)
                result.append({"stream": group, "birth": age, "knot": k, "holder": h, "words": values, "checks": checks, "signed": signed,
                               "core": core, "primary": primary, "strongest": strongest})
                detail.append(models)
    return count, failures, result, detail


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    opts = parser.parse_args()
    menu = json.loads(gzip.decompress((HERE / "options_referee.json.gz").read_bytes()))
    issue = read_at(opts.seal, LITERAL)
    equal((issue["science_seal"], issue["options_seal"]), (menu["science_seal"], menu["options_seal"]), "both immutable finite sweep inputs")
    count, rejected, rows, details = audit(origin(), menu["science_seal"], menu["options"])
    equal((count, rejected, rows), (issue["counts"], issue["failures_on_exact"], issue["cases"]), "the entire registered finite literal complement")
    print(save("literal_referee.json.gz", {"issue_seal": opts.seal, "literal_sha256": sha256(git_bytes(opts.seal, LITERAL)).hexdigest(),
                                         "counts": count, "failures_on_exact": rejected, "cases": rows,
                                         "independent_state_certificates": details, "new_random_draws": 0}, compressed=True))
    print(dict(count), dict(rejected))
