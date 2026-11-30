"""Check freeze history, earlier objects, witness symmetries and both readings."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations, permutations, product
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
PREFIX = STUDY.relative_to(ROOT)
FREEZE = "7782a82ca8"
CLOSE = "b61845f968"
UPPER = [(i, 3+i, 6+(i+d) % 3) for d in (0, 1) for i in range(3)]


def run(*args, env=None):
    return subprocess.check_output(args, cwd=ROOT, env=env)


def audit_freeze():
    rows = []
    for field in (STUDY / "frozen.sha256").read_text().splitlines():
        checksum, filename = field.split()
        matches = [sha256(run("git", "show", f"{rev}:{filename}")).hexdigest() == checksum
                   for rev in (FREEZE, CLOSE)]
        matches.append(sha256((ROOT / filename).read_bytes()).hexdigest() == checksum)
        assert all(matches)
        rows.append({"file": Path(filename).name, "sha256": checksum,
                     "matches_freeze_close_and_disk": matches})
    return {"commits": [FREEZE, CLOSE], "hashes": rows,
            "raw_files": sorted(f.name for f in (STUDY / "out").iterdir()),
            "post_directory_present": (STUDY / "post").exists(),
            "outputs_at_freeze": run("git", "ls-tree", "-r", "--name-only", FREEZE,
                                     str(PREFIX / "out")).decode().splitlines()}


def prior_objects(queries):
    results = {}
    for query in queries:
        reply = run(sys.executable, "-B", "scripts/track.py", "objects", query,
                    "--exclude", STUDY.name, "--until", "2026-11-30", "--limit", "10", "--json")
        results[query] = [r["id"] for r in json.loads(reply)["index"]]
    return results


def six_symmetries():
    laws = [tuple(k) for k in json.loads((STUDY / "out/six.json").read_text())["knots"]]
    def rename(k, signs, shift, inner):
        mapped = []
        for x in k:
            letter, digits = divmod(x, 9)
            digit1, digit2 = divmod(digits, 3)
            new1 = (signs[0] * digit1 + shift + (letter == 2 and signs[0] < 0)) % 3
            new2 = (signs[1] * digit2 + inner + (letter == 2 and signs[1] < 0)) % 3
            mapped.append(9*letter + 3*new1 + new2)
        return tuple(mapped)
    seen = set()
    for s1, s2, u, v in product((-1, 1), (-1, 1), range(3), range(3)):
        mapped = [rename(k, (s1, s2), u, v) for k in laws]
        assert set(mapped) == set(laws)
        seen.add(mapped[0])
    by_hand = "010111000" + "001000111" + "010110000"
    broken = [i for i,k in enumerate(laws) if len({by_hand[x] for x in k}) == 1]
    assert broken == [0]
    return {"size_of_first_law_orbit": len(seen), "witness": by_hand,
            "only_violated_law_indices": broken}


def four_symmetries():
    laws = [frozenset(k) for k in json.loads((STUDY / "out/four.json").read_text())["knots"]]
    upper = [frozenset(x) for x in UPPER]
    used = [{i for i,k in enumerate(laws) if x in k} for x in range(27)]
    incidence = {x: frozenset(i//4 for i in hits) for x, hits in enumerate(used)}
    choices = list(permutations(range(3)))
    symmetries = []
    for tops in choices:
        for p in product(choices, repeat=3):
            b = [3*tops[i]+p[i][j] for i in range(3) for j in range(3)]
            permuted = [frozenset(b[t] for t in s) for s in upper]
            if set(permuted) != set(upper):
                continue
            image = [upper.index(s) for s in permuted]
            mapping = {}
            for x, hits in incidence.items():
                expected = frozenset(image[r] for r in hits)
                options = [y for y in range(3*b[x//3], 3*b[x//3]+3) if incidence[y] == expected]
                assert len(options) == 1
                mapping[x] = options[0]
            replacement = [frozenset(mapping[x] for x in k) for k in laws]
            if set(replacement) == set(laws):
                symmetries.append([laws.index(s) for s in replacement])
    orbits = {tuple(sorted({m[i] for m in symmetries})) for i in range(24)}
    return {"renamings_preserving_the_nested_partition": len(symmetries),
            "law_orbits": sorted(orbits)}


def check_relations(pilot):
    words = [v for v in product(range(2), repeat=9)
             if all(len({v[i] for i in s}) > 1 for s in UPPER)]
    triples = UPPER + [tuple(range(i, i+3)) for i in (0, 3, 6)]
    projections = [sorted({''.join(str(v[i]) for i in s) for v in words}) for s in triples]
    projections += [sorted({''.join(str(int(sum(v[i:i+3]) >= 2)) for i in (0,3,6))
                            for v in words})]
    canonical = {}
    roles = list('ABC')[:1] if pilot else list('ABC')
    for accepted in sorted(set(tuple(words) for words in projections)):
        missing = sorted(set(''.join(bits) for bits in product('01', repeat=3)) - set(accepted))
        clauses = [' '.join(v if bit == '0' else '~'+v for v,bit in zip('ABC', w))
                   for w in missing]
        # Tautologies retain the three declared names for a full relation.
        formula = '; '.join(clauses or (v+' ~'+v for v in 'ABC'))
        flags = {}
        for contact in roles:
            loops = [v for v in 'ABC' if v != contact]
            answer = json.loads(run(sys.executable, "-B", "-m", "knotlab", "check",
                                    "--cnf", formula, "--loops", *loops, "--contact", contact,
                                    "--json", env=dict(os.environ, PYTHONPATH="tools")))
            assert set(answer["allowed"]) == set(accepted)
            flags[contact] = answer["is_knot"]
        canonical[' '.join(accepted)] = flags
    partitions = []
    for chosen in combinations(UPPER, 3):
        if len({i for group in chosen for i in group}) != 9:
            continue
        top = {''.join(str(int(sum(v[i] for i in group) >= 2)) for group in chosen) for v in words}
        assert {'000', '111'} <= top
        partitions.append({"blocks": chosen, "possible_tops": sorted(top)})
    return {"regroupings_into_three_bound_triples": partitions, "upper_words": len(words), "crossing_then_internal_then_top": projections,
            "canonical_by_word_set_and_contact": canonical}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    start = perf_counter()
    queries = ["strict block majority tower", "disjoint block majority two layers",
               "nesting substitution outer law lifts", "faithful co-knotted pair growth",
               "uniform addition missing triples"]
    results = {"freeze": audit_freeze(), "earlier_object_searches": prior_objects(queries[:1] if pilot else queries),
               "six_law_symmetries_and_witness": six_symmetries(),
               "four_law_symmetries": four_symmetries(), "relations": check_relations(pilot)}
    if pilot:
        print(json.dumps({"seconds": perf_counter()-start, "query_count": 1}))
    else:
        (HERE / "record.json").write_text(json.dumps(results, indent=2) + "\n")
        print(json.dumps({key: results[key] for key in ("six_law_symmetries_and_witness", "four_law_symmetries")}))
