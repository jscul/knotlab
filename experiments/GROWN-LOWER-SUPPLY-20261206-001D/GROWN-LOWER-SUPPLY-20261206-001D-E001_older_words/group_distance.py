"""Exact steps-apart catalogue of the native stream-2 signed pair population."""

from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from functools import lru_cache
from gzip import GzipFile
from hashlib import sha256
from itertools import combinations, groupby, product
import json
from os import link
from pathlib import Path
import resource
import sqlite3
from struct import Struct
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B = "GROWN-LOWER-SUPPLY-20261206-001B"
B_SLUG = B + "-E001_size_and_supply"
B_CODE = ROOT / "experiments" / B / B_SLUG
B_ARTIFACTS = ROOT / "artifacts" / B / B_SLUG
D = "GROWN-LOWER-SUPPLY-20261206-001D"
PROTOCOL = Path("research") / D / "preregistration.md"
NAME = "group_distance_2_39"
DISCONNECTED = 255
BIN_NAMES = ("0", "1", "2", "3", "4+", "infinite")
# i, j, original-word obstruction index, shared name/sign, exact two minima, ordered 4x4 table.
SPELLING = Struct("<III4B16s")

sys.path.insert(0, str(B_CODE))
from grouped_roles import (Cohorts, KINDS, Matching, OriginalPanels, ParentFeasibility,
                           disjoint_counts, groups_of, masks, pins_from)
from screen_supply import (FirstJoin, Section, describe_parent, digest, first_source_rows,
                           holds_pair, indices, joined_masks, lower_roster, pair_donors,
                           parents_digest, parents_on, public_window, raw_blocks, read_input,
                           require, source_snapshot, variants_on)
sys.path.remove(str(B_CODE))

ACTIVATION = "80d1ab286fc1beb666d56e1a5503cab1549e2605"
B_INPUTS = {
    "growth-2.json": "0360fec0a8966d7670780b22b4aa8315705e39c4c339524c7753f4329df44092",
    "before_2_36.json.gz": "128a5441757ef929342cac3e62cdd3768080a277f3d3f388bcc4cb0fcd4d9771",
    "grouped_stream2_39.json.gz": "cd12a5435c99ca0b4b3a3cff39bbef7f15e7f7cc2e9a20482fcd590bc2cb0c1d",
    "grouped_stream2_39_proper_corrected.json.gz": "c4af55894a58bb8560003feada4254271580741e0e4fd93c600d365b4d4ca2d9",
    "grouped_stream2_39_residual.json.gz": "7e76831e00b16e5263ccedd3b0c77003dd16bbc3fa235e9bb8544f68d2796e51",
    "grouped_stream2_39_residual_check.json.gz": "2d658d86aa557210e4e12a231188c9550999ad442c5032212b14da4edd2440d9",
}


def content(path):
    with path.open("rb") as stream:
        h = sha256()
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return {"path": str(path.resolve().relative_to(ROOT)), "sha256": h.hexdigest(), "bytes": path.stat().st_size}


def input_artifact(name):
    report, checksum = read_input(B_ARTIFACTS / name)
    require(checksum == B_INPUTS[name], f"Changed archived input {name}")
    return report


def word_bin(steps):
    if steps == DISCONNECTED:
        return 5
    return min(steps, 4)


def step_table(base, n, *, avoid=None):
    """Shortest rows of co-knotted pairs using no designated distinction."""
    neighbors = [set() for _ in range(n)]
    for knot in base:
        for u, v in combinations(knot, 2):
            if avoid != u and avoid != v:
                neighbors[u].add(v)
                neighbors[v].add(u)
    rows = []
    for start in range(n):
        row = bytearray([DISCONNECTED] * n)
        if start != avoid:
            queue = deque([start])
            row[start] = 0
            while queue:
                u = queue.popleft()
                for v in neighbors[u]:
                    if row[v] == DISCONNECTED:
                        row[v] = row[u] + 1
                        queue.append(v)
        rows.append(bytes(row))
    return tuple(rows)


def step_reference(base, n, avoid=None):
    """Independent all-pairs check, including cases that become disconnected."""
    table = [[DISCONNECTED] * n for _ in range(n)]
    for u in range(n):
        if u != avoid:
            table[u][u] = 0
    for knot in base:
        for u, v in combinations(knot, 2):
            if avoid not in (u, v):
                table[u][v] = table[v][u] = 1
    for v in range(n):
        for row in table:
            for j in range(n):
                row[j] = min(row[j], row[v] + table[v][j])
    return tuple(map(bytes, table))


def predecessor(base, n, physical_names):
    earlier = input_artifact("before_2_36.json.gz")
    old = lower_roster(earlier["base"])
    old_names = earlier["source_receipt"]["physical_name_for_original_index"]
    require(earlier["base_sha256"] == digest(old), "Changed 36-name compact roster")
    later_to_earlier = {physical_names.index(v): i for i, v in enumerate(old_names)}
    isolated = set(range(n)) - later_to_earlier.keys()
    require(len(base) == len(old) + 1 and isolated == set(base[-1])
            and tuple(physical_names[v] for v in base[-1]) == tuple(earlier["raw_independent_original_knot"])
            and tuple(tuple(later_to_earlier[v] for v in row) for row in base[:-1]) == old,
            "The last actual write does not factor off as an independent knot")
    width = len(old_names)
    before = clauses(old)
    with Glucose4(bootstrap_with=before) as solver:
        for u, v in combinations(range(width), 2):
            for assignment in ((-u-1, -v-1), (-u-1, v+1)):
                require(solver.solve(assumptions=list(assignment)), "A prior original pair is already constrained")
    for shared in (None, *later_to_earlier):
        later = step_table(base, n, avoid=shared)
        past = step_table(old, width, avoid=later_to_earlier.get(shared))
        require(all(later[u][v] == past[a][b]
                    for u, a in later_to_earlier.items() for v, b in later_to_earlier.items()),
                "An older step count changes after the isolated knot")
    return {
        "receipt": content(B_ARTIFACTS / "before_2_36.json.gz"), "base_sha256": earlier["base_sha256"],
        "width": width, "lower_knots": len(old), "physical_name_for_original_index": old_names,
        "isolated_compact_names": sorted(isolated), "isolated_physical_names": sorted(physical_names[v] for v in isolated),
        "compact_39_to_36": sorted(later_to_earlier.items()), "full_original_pair_projections": width * (width-1) // 2,
        "pair_signs_checked_up_to_complement": width * (width-1),
        "intact_and_avoid_tables_compared": width + 1, "old_original_extensions_per_sign": 6,
        "same_catalogue_and_ban_flags": True,
    }, isolated


def clauses(base):
    return [tuple(sign * (u+1) for u in law) for law in base for sign in (-1, 1)]


class OlderWords:
    def __init__(self, base, cohorts, saved_cores=()):
        self.base = base
        self.cohorts = cohorts
        self.entries = [{"kind": "complete_projection"}]
        self.known = []
        self.responses = {}
        self.fallback = OriginalPanels(cohorts)
        for cut, law in enumerate(base):
            self.add("written_original_knot", tuple((u, 0) for u in law), lower_index=cut)
        with Glucose4(bootstrap_with=clauses(base)) as solver:
            for category, words in saved_cores:
                for pins in words:
                    for flip in (0, 1):
                        assumptions = [u+1 if bit ^ flip else -(u+1) for u, bit in pins]
                        require(not solver.solve(assumptions=assumptions), "An archived forbidden original subword is possible")
                    self.add(category, pins)

    def add(self, category, pins, **extra):
        zero, one = masks(pins)
        self.entries.append({"kind": category, "pins": pins, **extra})
        self.known.append((zero | one, len(self.entries)-1))
        return len(self.entries)-1

    def locate(self, measured):
        if measured in self.responses:
            return self.responses[measured]
        for names, index in self.known:
            if names & measured == names:
                break
        else:
            result = self.fallback.check(measured)
            index = 0
            if result["status"] == "incomplete_original_panel":
                index = self.add("exact_projection_fallback", result["forbidden_original_pins"])
        self.responses[measured] = index
        return index


def archived_words(base):
    baseline = input_artifact("grouped_stream2_39.json.gz")
    spread = input_artifact("grouped_stream2_39_proper_corrected.json.gz")
    residual = input_artifact("grouped_stream2_39_residual.json.gz")
    independent = input_artifact("grouped_stream2_39_residual_check.json.gz")
    require(all(r["base_sha256"] == digest(base) for r in (baseline, spread, residual, independent)),
            "An earlier signed or forbidden-word receipt uses a different roster")

    def cores(receipt):
        return tuple(sorted({tuple(map(tuple, row["forbidden_original_pins"])) for row in receipt["unsigned_original_panels"]}))

    old, new = cores(spread), cores(residual)
    require(len(old) == 26 and len(new) == 9 and len(set(old) | set(new)) == 35
            and independent["independent_signed_unsat_cores"] == 35, "Changed independently checked original subwords")
    return baseline, independent, (("26_presolved_original_cores", old), ("nine_additional_cores", new))


def physical_spellings(left, right, viable_left, viable_right):
    right_bits = viable_right[0] | viable_right[1]
    for cuts, (a, c) in left.by_bundle:
        keep = (a & viable_left[0]) | (c & viable_left[1])
        if keep:
            other = right_bits & ~right.cut_forbidden(cuts)
            if other:
                left_ids = (left.ids[i] for i in indices(keep))
                right_ids = tuple(right.ids[j] for j in indices(other))
                yield from product(left_ids, right_ids)


class HiddenRoles:
    def __init__(self, base, width, parents, variants):
        self.intact = step_table(base, width)
        self.without = tuple(step_table(base, width, avoid=s) for s in range(width))
        require(self.intact == step_reference(base, width) and all(
            t == step_reference(base, width, avoid=i) for i, t in enumerate(self.without)),
            "The two shortest co-knotted pair checks disagree")
        self.roles = tuple(tuple(h for source in parent.leaves for _, h in source.feeds) for parent in parents)
        self.sets = tuple(sum(1 << h for h in set(names)) for names in self.roles)
        self.variant_parents = tuple(v.parent for v in variants)
        self._compare = lru_cache(maxsize=65536)(self._compare)

    def pair(self, i, j, shared):
        a, b = self.variant_parents[i], self.variant_parents[j]
        left, right = self.sets[a], self.sets[b]
        shape = self._compare(self.roles[a], self.roles[b], shared)
        return (left, right) if left < right else (right, left), shape

    def _compare(self, a, b, shared):
        direct = self.intact
        other = self.without[shared]
        word = bytes(direct[u][v] for u in a for v in b)
        avoided = min(other[u][v] for u in a for v in b)
        pair_counts = Counter((min(u, v), max(u, v), direct[u][v]) for u in a for v in b)
        return word, min(word), avoided, tuple(sorted(pair_counts.items()))


def distances_in_raw_blocks(roles, variants, blocks):
    """Intersect registered right-hand candidate bitmaps with nested step thresholds."""
    width = len(roles.intact)
    nbytes = (len(variants)+7)//8
    columns = [bytearray(nbytes) for _ in range(width)]
    for i, parent in enumerate(roles.variant_parents):
        byte, pos = divmod(i, 8)
        for u in indices(roles.sets[parent]):
            columns[u][byte] |= 1 << pos
    bitmap = tuple(int.from_bytes(column, "little") for column in columns)
    all_names = sum(1 << u for u, bits in enumerate(bitmap) if bits)
    reach = tuple(tuple(sum(1 << v for v, step in enumerate(row) if step <= threshold)
                        for row in roles.intact) for threshold in (0, 1, 2, 3, DISCONNECTED-1))

    @lru_cache(maxsize=4096)
    def reaches(hidden):
        result = []
        hidden = tuple(indices(hidden))
        for marks in reach:
            neighbors = 0
            for u in hidden:
                neighbors |= marks[u]
            result.append(neighbors & all_names)
        return tuple(result)

    @lru_cache(maxsize=512)
    def eligible_right(names):
        bits = 0
        for u in indices(names):
            bits |= bitmap[u]
        return bits

    totals = [0] * len(BIN_NAMES)
    block_count = 0
    for _, i, right in blocks:
        n = right.bit_count()
        previous, last_names = 0, 0
        for j, names in enumerate(reaches(roles.sets[roles.variant_parents[i]])):
            if names != last_names:
                current = n if names == all_names else (eligible_right(names) & right).bit_count()
                totals[j] += current - previous
                previous, last_names = current, names
        totals[-1] += n - previous
        block_count += 1
    return dict(zip(BIN_NAMES, totals, strict=True)), block_count


def raw_minimum_comparison(roles, parents, variants, expected):
    started = perf_counter()
    labels = joined_masks(parents, variants)
    raw, blocks = distances_in_raw_blocks(roles, variants, raw_blocks(parents, variants, labels))
    require(sum(raw.values()) == expected, "The raw aligned distance bins disagree with the frozen raw denominator")
    return {"raw_spellings_by_minimum": raw, "complete_raw_blocks": blocks, "elapsed_seconds": perf_counter()-started}


class Catalogue:
    def __init__(self, out, variants, roles):
        self.out = out
        self.db = sqlite3.connect(out / "aggregate.sqlite")
        self.db.execute("PRAGMA cache_size=-32768")
        self.db.execute("""CREATE TABLE cell(measured INTEGER, h1 INTEGER, h2 INTEGER, shared INTEGER,
                        sign INTEGER, family INTEGER, count INTEGER, example INTEGER, a INTEGER, b INTEGER,
                        PRIMARY KEY(measured,h1,h2,shared,sign,family)) WITHOUT ROWID""")
        self.families = tuple(v.family for v in variants)
        self.roles = roles
        self.kinds = {("A", "A"): 0, ("A", "C"): 1, ("C", "A"): 1, ("C", "C"): 2}
        self.id_bits = len(variants).bit_length()
        self.examples = {}
        self.totals = Counter()
        self.pair_occurrences = Counter()
        self.role_occurrences = Counter()
        self.projection_counts = Counter()
        self.spool = (out / (NAME + "_spellings.bin.gz")).open("xb")
        self.binary = GzipFile(filename="", mode="wb", fileobj=self.spool, mtime=0, compresslevel=3)

    def emit(self, measured, original_word_obstruction, token, spellings):
        shared, sign = token
        aliases = Counter()
        examples = {}
        shapes = Counter()
        rows = bytearray()
        counts = [0, 0, 0]
        for i, j in spellings:
            if j < i:
                i, j = j, i
            kind = self.kinds[self.families[i], self.families[j]]
            hidden_sets, shape = self.roles.pair(i, j, shared)
            word, primary, avoided, pair_counts = shape
            rows.extend(SPELLING.pack(i, j, original_word_obstruction, shared, sign, primary, avoided, word))
            a, b = word_bin(primary), word_bin(avoided)
            cell = (*hidden_sets, kind, a, b)
            aliases[cell] += 1
            case = (i << self.id_bits) | j
            examples[cell] = min(examples.get(cell, case), case)
            shapes[kind, a, b, pair_counts] += 1
            counts[kind] += 1
        self.binary.write(rows)
        self.db.executemany("""INSERT INTO cell VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ON CONFLICT (measured,h1,h2,shared,sign,family) DO UPDATE
                            SET count=count+excluded.count, example=min(example,excluded.example)""",
                            ((measured, h1, h2, shared, sign, kind, weight, examples[h1, h2, kind, a, b], a, b)
                             for (h1, h2, kind, a, b), weight in aliases.items()))
        self.projection_counts[original_word_obstruction] += sum(counts)
        banned = bool(original_word_obstruction)
        for (kind, a, b, pairs), weight in shapes.items():
            self.totals[kind, a, b, banned] += weight
            for pair, incidence in pairs:
                self.pair_occurrences[*pair, banned] += weight
                self.role_occurrences[*pair, banned] += weight * incidence
        for (h1, h2, kind, a, b), case in examples.items():
            item = (case >> self.id_bits, case & ((1 << self.id_bits)-1), shared, sign, original_word_obstruction)
            self.examples.setdefault(("primary", a, kind), item)
            self.examples.setdefault(("avoiding_shared", b, kind), item)
        return tuple(counts)

    def finish(self, responses):
        self.binary.close()
        self.spool.close()
        self.db.commit()
        stripe = "SELECT measured,h1,h2,shared,sign,family,count,example,a,b FROM cell ORDER BY measured,h1,h2,shared,sign,family"
        grouped_count = cell_count = mass = 0
        with (self.out / (NAME + "_catalogue.jsonl.gz")).open("xb") as wrapped:
            with GzipFile(filename="", mode="wb", fileobj=wrapped, mtime=0, compresslevel=3) as stream:
                for key, partition in groupby(self.db.execute(stripe), key=lambda row: row[:3]):
                    measured, h1, h2 = key
                    cells = [[s, sg, KINDS[f], n, BIN_NAMES[a], BIN_NAMES[b], [case >> self.id_bits, case & ((1 << self.id_bits)-1)]]
                             for _, _, _, s, sg, f, n, case, a, b in partition]
                    count = sum(row[3] for row in cells)
                    older_word = responses[measured]
                    record = {"E": list(indices(measured)), "hidden_sets": [list(indices(h1)), list(indices(h2))],
                              "signed_spellings": count, "all_banned": bool(older_word), "original_word_obstruction": older_word,
                              "strata": cells}
                    stream.write((json.dumps(record, separators=(",", ":")) + "\n").encode())
                    grouped_count += 1
                    cell_count += len(cells)
                    mass += count
        self.db.close()
        require(sum(self.totals.values()) == mass == sum(self.projection_counts.values()), "Catalogue multiplicities failed to reconcile")
        require(sum(self.role_occurrences.values()) == 16 * mass, "A physical spelling lost some role distances")
        return {"signed_spellings": mass, "distinct_E_hidden_set_pairs": grouped_count, "distinct_E": len(responses),
                "distinct_rows_in_strata": cell_count, "all_banned": mass > 0 and self.projection_counts[0] == 0}


def exact_signed(board, parents, variants, older_words, catalogue, reference):
    grouped = groups_of(parents, variants)
    matching = Matching(grouped)
    cohort = older_words.cohorts
    aligned, opposed = matching.edge_counts()
    require((aligned, opposed) == (reference["measured_group_pairs"], reference["opposite_relative_measured_group_pairs"]),
            "The measured setting frames disagree with the sealed full signed count")
    started = perf_counter()
    counts, positive = Counter(), Counter()
    print(json.dumps({"stage": "measured_setting_frame", "groups": len(grouped), "aligned_edges": aligned, "opposed_edges": opposed}), flush=True)
    for i, g in enumerate(grouped):
        bad = matching.incompatible(g, cohort.row_names)
        for name in g.public:
            value = (g.one >> name) & 1
            compatible = (matching.shared[name, value] & ~matching.overlap_mask(g, name)) >> (i+1)
            counts["aligned_group_edges"] += compatible.bit_count()
            possible = compatible & ~(bad >> (i+1))
            counts["without_explicit_pin_conflict"] += possible.bit_count()
            for relative_j in indices(possible):
                h = grouped[i+1+relative_j]
                zero, one = g.zero | h.zero, g.one | h.one
                if not cohort.intact(zero, one):
                    continue
                left, right = g.viable(zero, one, cohort), h.viable(zero, one, cohort)
                masses = disjoint_counts(g, h, left, right)
                if not any(masses):
                    continue
                measured = zero | one
                obstruction = older_words.locate(measured)
                counts["signed_group_edges"] += 1
                written = catalogue.emit(measured, obstruction, (name, value), physical_spellings(g, h, left, right))
                require(written == masses, "Signed physical matches and independent bundle counts disagree")
                positive.update(dict(zip(KINDS, written, strict=True)))
        if (i+1) % 256 == 0 or i+1 == len(grouped):
            print(json.dumps({"stage": "signed_group_scan", "groups_done": i+1, "groups_total": len(grouped),
                              "aligned_edges_done": counts["aligned_group_edges"], "signed_matches": sum(positive.values()),
                              "elapsed_seconds": perf_counter()-started}), flush=True)
    require(counts["aligned_group_edges"] == aligned and counts["signed_group_edges"] == reference["group_pairs_with_signed_eight"]
            and sum(positive.values()) == reference["signed_cuts_pass"] and all(
                positive[name] == reference[name + "_signed_cuts_pass"] for name in KINDS), "The complete signed population failed to reproduce B")
    return {**counts, "opposed_group_edges": opposed, "signed_by_family": dict(positive),
            "raw_eight_distinct_total": reference["raw_eight_distinct"],
            "signed_original_queries_cache_misses": cohort.intact.cache_info().misses,
            "omission_queries_cache_misses": cohort.release.cache_info().misses}


def by_distance(totals, coordinate):
    margins = {name: {"signed_spellings": 0, "banned_spellings": 0} for name in BIN_NAMES}
    for key, amount in totals.items():
        row = margins[BIN_NAMES[key[coordinate]]]
        row["signed_spellings"] += amount
        row["banned_spellings"] += amount * key[3]
    for row in margins.values():
        signed = row["signed_spellings"]
        row["all_banned"] = (signed == row["banned_spellings"]) if signed else None
    return margins


def bin_examples(catalogue, variants, parents, cohorts):
    result = []
    for (method, distance, kind), (i, j, shared, sign, obstruction) in sorted(catalogue.examples.items()):
        a, b = variants[i], variants[j]
        z, o = masks((*a.pins, *b.pins))
        _, (word, minimum, avoided, _) = catalogue.roles.pair(i, j, shared)
        cuts = []
        for v in (a, b):
            p = parents[v.parent]
            for slot, cut in enumerate(p.cuts):
                zero, one = z, o
                if v.family == "C":
                    leaf = p.leaves[slot//2]
                    zero |= 1 << leaf.feeds[slot % 2][1]
                    one |= 1 << leaf.feeds[1-slot % 2][1]
                cuts.append([cut, cohorts.model(zero, one, cut)])
        require(cohorts.model(z, o) is not None and all(w is not None for _, w in cuts), "A distance example cannot be independently witnessed")
        result.append({"margin": method, "bin": BIN_NAMES[distance], "family": KINDS[kind], "variant_ids": [i, j],
                       "shared_public": [shared, sign], "minimum_steps": minimum, "minimum_avoiding_shared": avoided,
                       "ordered_hidden_steps": list(word), "original_word_obstruction": obstruction,
                       "parents": [describe_parent(v, parents[v.parent]) for v in (a, b)],
                       "signed_original_pins": pins_from(z, o), "original_state_hex": cohorts.model(z, o),
                       "lower_index_and_released_original_hex": cuts})
    return result


def historical_run(seal, output_dir, raw_compare=False):
    started = perf_counter()
    plan = check_output(["git", "show", f"{seal}:{PROTOCOL}"], cwd=ROOT)
    revision = check_output(["git", "rev-parse", f"{seal}^{{commit}}"], cwd=ROOT).decode().strip()
    _ = input_artifact("growth-2.json")
    base, n, root_id, binding = source_snapshot(B_ARTIFACTS / "growth-2.json", ACTIVATION, "39")
    base = lower_roster(base)
    require(root_id == "stream-2-39", "Changed 39-name source identity")
    binding["path"] = str(Path(binding["path"]).relative_to(ROOT))
    earlier, isolated = predecessor(base, n, binding["physical_name_for_original_index"])
    baseline, independent, saved_cores = archived_words(base)
    donors = pair_donors(base)
    window = public_window(tuple(donors), n)
    artifact_names = [NAME + "_spellings.bin.gz", NAME + "_catalogue.jsonl.gz", NAME + ".json.gz"]
    require(not any((output_dir / name).exists() for name in artifact_names), "Refusing to replace a retained result")
    with TemporaryDirectory(prefix="group_distance_", dir=output_dir) as scratch, Section(base) as board:
        work = Path(scratch)
        sources, source_counts = first_source_rows(board, donors, window["pairs"], FirstJoin, holds_pair)
        require(all(not isolated & {v for pair in (s.public, *s.feeds) for v in pair} for s in sources),
                "An archived first source reads the isolated names")
        print(json.dumps({"stage": "first_sources", "qualifying_rows": len(sources), "elapsed_seconds": perf_counter()-started}), flush=True)
        parents, parent_counts = parents_on(ParentFeasibility(board), sources)
        require(all(not isolated & p.footprint and len(base)-1 not in p.cuts for p in parents), "A parent depends on the isolated knot")
        variants = variants_on(parents)
        roles = HiddenRoles(base, n, parents, variants)
        require(parent_counts == baseline["parent_counts"] and dict(Counter(v.family for v in variants)) == baseline["candidate_variants"],
                "The native parent catalogue differs from the archived registry")
        cohort = Cohorts(board)
        words = OlderWords(base, cohort, saved_cores)
        catalogue = Catalogue(work, variants, roles)
        counts = exact_signed(board, parents, variants, words, catalogue, baseline["counts"])
        aggregate = catalogue.finish(words.responses)
        projection_kinds = Counter()
        for obstruction, mass in catalogue.projection_counts.items():
            category = words.entries[obstruction]["kind"]
            projection_kinds["old_written_triple" if category == "written_original_knot" else category] += mass
        require(dict(projection_kinds) == independent["aligned_signed_spellings_partition"],
                "The older-word obstructions differ from the archived independently checked partition")
        raw = None
        if raw_compare:
            print(json.dumps({"stage": "raw_minimum_started", "elapsed_seconds": perf_counter()-started}), flush=True)
            raw = raw_minimum_comparison(roles, parents, variants, counts["raw_eight_distinct_total"])
        artifacts = []
        for name in artifact_names[:2]:
            receipt = content(work / name)
            receipt["path"] = str((output_dir / name).relative_to(ROOT))
            artifacts.append(receipt)
        report = {
            "schema_version": 1, "design": {"path": str(PROTOCOL), "commit": revision, "sha256": sha256(plan).hexdigest()},
            "predecessor": earlier, "roster_id": root_id, "source_receipt": binding, "base_sha256": digest(base), "base": base,
            "no_new_rng_draws": True, "no_test_upper_writes": True, "counted_complement_once": True,
            "bindings": {"source_artifacts": [content(B_ARTIFACTS / name) for name in B_INPUTS],
                         "implementation": [content(path) for path in (Path(__file__), *[B_CODE / name for name in (
                             "screen_supply.py", "screen_catalogue.py", "grouped_roles.py")])]},
            "parents_sha256": parents_digest(parents), "physical_variants_in_canonical_order": len(variants),
            "first_source_counts": source_counts, "parent_rows": len(parents), "counts": {**counts, **aggregate},
            "spellings": {"fields_little_endian": SPELLING.format, "bytes_per_record": SPELLING.size,
                          "columns": ["zero_based_variant_i", "zero_based_variant_j", "original_word_obstruction",
                                      "shared_name", "shared_sign", "minimum", "minimum_avoiding_shared", "hidden_steps_4x4_row_major"],
                          "variant_order": "B.variants_on(B.parents_on(B.first_source_rows))",
                          "record_order": "ascending left measured group, each shared public name, right measured group, left cut bundle and member, right member",
                          "hidden_role_order": "first and second feeds of the earlier first source, then first and second feeds of the other source; rows i and columns j",
                          "no_finite_step_byte": DISCONNECTED},
            "catalogue_strata_columns": ["shared", "shared_sign", "family", "signed_spellings", "minimum_bin", "avoid_shared_bin", "example_variant_ids"],
            "step_bins": BIN_NAMES, "by_minimum": by_distance(catalogue.totals, 1), "by_minimum_avoiding_shared": by_distance(catalogue.totals, 2),
            "family_minimum_avoid_banned_and_count": [[KINDS[kind], BIN_NAMES[a], BIN_NAMES[b], b_flag, count]
                                                       for (kind, a, b, b_flag), count in sorted(catalogue.totals.items())],
            "hidden_name_pair_steps_banned_and_candidate_count": [[*key, num] for key, num in sorted(catalogue.pair_occurrences.items())],
            "hidden_name_pair_steps_banned_and_role_multiplicity": [[*key, num] for key, num in sorted(catalogue.role_occurrences.items())],
            "original_word_obstructions": words.entries, "counts_by_obstruction_kind": dict(projection_kinds),
            "full_step_table": [list(row) for row in roles.intact], "examples": bin_examples(catalogue, variants, parents, cohort),
            "raw_minimum_comparison": raw,
            "payloads": artifacts, "elapsed_seconds": perf_counter()-started,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        }
        with (work / artifact_names[-1]).open("xb") as wrapped:
            with GzipFile(filename="", mode="wb", fileobj=wrapped, mtime=0) as stream:
                stream.write((json.dumps(report, separators=(",", ":"), allow_nan=False) + "\n").encode())
        for name in artifact_names:
            link(work / name, output_dir / name)
    return {"report": content(output_dir / artifact_names[-1]), "counts": report["counts"], "by_minimum": report["by_minimum"],
            "by_minimum_avoiding_shared": report["by_minimum_avoiding_shared"], "elapsed_seconds": report["elapsed_seconds"],
            "peak_rss_kib": report["peak_rss_kib"]}


def self_test():
    base = ((0, 1, 2), (2, 3, 4), (4, 5, 6), (7, 8, 9))
    require(step_table(base, 10) == step_reference(base, 10), "Failed independent shortest rows")
    require(step_table(base, 10)[1][5] == 3 and step_table(base, 10)[1][7] == DISCONNECTED
            and step_table(base, 10, avoid=2)[1][5] == DISCONNECTED and step_table(base, 10, avoid=1)[1][1] == DISCONNECTED,
            "Failed shortest rows or deleting a shared distinction")
    with Section(base) as board:
        words = OlderWords(base, Cohorts(board))
        complete = sum(1 << u for u in (1, 5, 7))
        written = sum(1 << u for u in (0, 1, 2, 7))
        require(words.locate(complete) == 0 and words.entries[words.locate(written)]["lower_index"] == 0,
                "Failed older-word positive or negative control")
    return {"independent_steps": "pass", "disconnected_and_avoid": "pass", "complete_and_incomplete_E": "pass"}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--design-seal")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--raw-minimum", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        result = self_test()
    else:
        require(args.design_seal and args.output_dir, "Provide the frozen design and an output directory")
        output = args.output_dir.resolve()
        require(output.relative_to(ROOT).parts[:2] == ("artifacts", D), "Use this ticket's owned artifact directory")
        output.mkdir(parents=True, exist_ok=True)
        result = historical_run(args.design_seal, output, raw_compare=args.raw_minimum)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
