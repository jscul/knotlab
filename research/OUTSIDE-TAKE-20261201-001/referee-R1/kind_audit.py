"""Check carriers by exact renaming of laws and distinctions."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from itertools import chain, islice
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "out"
FORMS = ("MO", "MN", "MC", "M1", "N1")
CONTROLS = {
    "G5": ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6)),
    "C6": ((0, 3, 6), (1, 3, 6), (1, 4, 8), (1, 5, 7), (2, 4, 8), (2, 5, 7)),
    "stock-take": ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)),
    "leading six-law kind": ((3, 7, 11), (7, 9, 13), (7, 12, 16), (12, 13, 17),
                             (11, 16, 20), (16, 17, 21)),
}


def bare_chain(length):
    return tuple((number - 3, number - 1, number) for number in range(3, length + 3))


def bare_chain_without_second(length):
    chain_laws = bare_chain(length + 1)
    return chain_laws[:1] + chain_laws[2:]


def normalized(laws):
    names = {value: i for i, value in enumerate(sorted(set(chain.from_iterable(laws))))}
    return tuple(sorted(tuple(sorted(names[value] for value in law)) for law in laws))


class MeetingPattern:
    def __init__(self, laws):
        self.laws = laws
        holders = Counter(chain.from_iterable(laws))
        self.holder_profile = Counter(holders.values())
        self.fingerprint = (
            tuple(sorted(self.holder_profile.items())),
            tuple(sorted(tuple(sorted(holders[value] for value in law)) for law in laws)),
        )
        count = len(laws)
        self.neighbors = [0] * (count + len(holders))
        self.labels = [(0, len(law)) for law in laws] + [(1, holders[i]) for i in range(len(holders))]
        for index, law in enumerate(laws):
            for value in law:
                self.neighbors[index] |= 1 << (count + value)
                self.neighbors[count + value] |= 1 << index

    def refined_signatures(self, colors):
        return [(colors[i], tuple(sorted(colors[j] for j in indexes(neighbors))))
                for i, neighbors in enumerate(self.neighbors)]


def indexes(mask):
    while mask:
        bit = mask & -mask
        mask ^= bit
        yield bit.bit_length() - 1


def isomorphic(left, right):
    if left.fingerprint != right.fingerprint:
        return False
    if left.laws == right.laws:
        return True

    left_colors, right_colors = left.labels, right.labels
    previous_count = 0
    while True:
        new_left = left.refined_signatures(left_colors)
        new_right = right.refined_signatures(right_colors)
        if Counter(new_left) != Counter(new_right):
            return False
        classes = {signature: i for i, signature in enumerate(sorted(set(new_left)))}
        left_colors = [classes[signature] for signature in new_left]
        right_colors = [classes[signature] for signature in new_right]
        if len(classes) == previous_count:
            break
        previous_count = len(classes)

    targets = defaultdict(int)
    for index, color in enumerate(right_colors):
        targets[color] |= 1 << index

    def extend(choices):
        if not choices:
            return True
        source = min(choices, key=lambda index: choices[index].bit_count())
        for target in indexes(choices[source]):
            compared = {}
            for other, options in choices.items():
                if other == source:
                    continue
                adjacent = bool(left.neighbors[source] & (1 << other))
                right_neighbors = right.neighbors[target]
                valid = options & (right_neighbors if adjacent else ~right_neighbors) & ~(1 << target)
                if not valid:
                    break
                compared[other] = valid
            else:
                if extend(compared):
                    return True
        return False

    return extend({index: targets[color] for index, color in enumerate(left_colors)})


def check_renaming():
    laws = CONTROLS["leading six-law kind"]
    renamed = tuple(tuple(31 - value for value in reversed(law)) for law in reversed(laws))
    assert isomorphic(MeetingPattern(normalized(laws)), MeetingPattern(normalized(renamed)))
    assert not isomorphic(MeetingPattern(normalized(laws)), MeetingPattern(normalized(CONTROLS["C6"])))

    def patterns(pairs):
        return tuple(tuple(index for index, pair in enumerate(pairs) if law in pair) for law in range(8))

    connected = patterns([(u, v) for u in range(8) for v in range(u + 1, 8)
                          if (u ^ v).bit_count() == 1])
    disconnected = patterns([(u, v) for u in range(8) for v in range(u + 1, 8)
                             if u // 4 == v // 4])
    left, right = (MeetingPattern(normalized(laws)) for laws in (connected, disconnected))
    assert left.fingerprint == right.fingerprint and not isomorphic(left, right)


class Classifier:
    def __init__(self):
        self.buckets = defaultdict(list)
        self.names = {}
        self.catalog = {}
        for name, laws in CONTROLS.items():
            self.names[self.identify(normalized(laws))] = name

    @lru_cache(maxsize=8192)
    def identify(self, laws):
        pattern = MeetingPattern(laws)
        bucket = self.buckets[pattern.fingerprint]
        for known, identity in bucket:
            if isomorphic(pattern, known):
                return identity
        identity = len(self.catalog) + 1
        bucket.append((pattern, identity))
        length = len(laws)
        segment = isomorphic(pattern, bare_pattern(length, False))
        omitted = length >= 10 and isomorphic(pattern, bare_pattern(length, True))
        assert not (segment and omitted)
        self.catalog[identity] = {
            "laws": laws,
            "holder_profile": dict(sorted(pattern.holder_profile.items())),
            "bare_chain_segment": segment,
            "bare_chain_segment_without_second_law": omitted,
        }
        return identity


@lru_cache(maxsize=None)
def bare_pattern(length, omit_second):
    laws = bare_chain_without_second(length) if omit_second else bare_chain(length)
    return MeetingPattern(normalized(laws))


class FormCounts:
    def __init__(self):
        self.counts = Counter()
        self.first_round = {}
        self.classes = defaultdict(Counter)
        self.starts = defaultdict(set)
        self.stage_keys = defaultdict(set)
        self.sizes = Counter()
        self.whole_stage = []
        self.examples = {}
        self.only_zero_fresh = {}
        self.insufficient_rosters = []

    def add(self, classifier, row, needed, blocks, triples, full):
        stage = row["stage"]
        laws = tuple(stage[index] for index in needed)
        identity = classifier.identify(normalized(laws))
        counts = self.classes[identity]
        birth_details = [row["births"][i] for i in needed if i >= row["n_start"]]
        assert birth_details and all(detail is not None for detail in birth_details)
        born = len(birth_details) == len(needed)
        zero_fresh = any(detail[2] == 0 for detail in birth_details)
        key = (row["start"], row["round"])
        counts.update({"occurrences": 1, "binding_rosters": triples, "born_occurrences": int(born),
                       "full_occurrences": int(full), "zero_fresh_occurrences": int(zero_fresh),
                       "whole_stage_occurrences": int(len(needed) == len(stage))})
        self.starts[identity].add(row["start"])
        self.stage_keys[identity].add(key)
        self.sizes[len(laws)] += 1
        self.first_round[row["start"]] = min(row["round"], self.first_round.get(row["start"], row["round"]))
        self.only_zero_fresh[row["start"]] = self.only_zero_fresh.get(row["start"], True) and zero_fresh
        if len(needed) == len(stage):
            self.whole_stage.append({"start": row["start"], "round": row["round"], "laws": len(stage),
                                     "distinctions": len(set(chain.from_iterable(stage)))})
        self.examples.setdefault(identity, {"start": row["start"], "round": row["round"], "laws": laws,
                                            "blocks": blocks})

    def report(self, classifier):
        rows = [dict(self.classes[identity], shape=identity, starts=len(starts),
                     stages=len(self.stage_keys[identity]), start_ids=sorted(starts), example=self.examples[identity])
                for identity, starts in self.starts.items()]
        rows.sort(key=lambda row: (-row["starts"], -row["occurrences"], row["shape"]))
        matches = [row for row in rows if classifier.catalog[row["shape"]]["bare_chain_segment"]]
        omitted = [row for row in rows if classifier.catalog[row["shape"]]["bare_chain_segment_without_second_law"]]
        return {
            "counts": dict(self.counts),
            "kinds": len(rows),
            "law_counts": dict(sorted(self.sizes.items())),
            "law_count_range": [min(self.sizes), max(self.sizes)] if self.sizes else None,
            "qualifying_carriers": sum(self.sizes.values()),
            "starts_with_carrier": len(self.first_round),
            "first_rounds": dict(sorted(Counter(self.first_round.values()).items())),
            "starts_whose_all_carriers_use_zero_fresh_births": sorted(
                start for start, only in self.only_zero_fresh.items() if only),
            "whole_stage": self.whole_stage,
            "rosters_with_insufficient_needed_laws": self.insufficient_rosters,
            "bare_chain_segment_occurrences": sum(row["occurrences"] for row in matches),
            "born_bare_chain_segment_occurrences": sum(row["born_occurrences"] for row in matches),
            "bare_chain_segment_without_second_law_occurrences": sum(row["occurrences"] for row in omitted),
            "born_bare_chain_segment_without_second_law_occurrences": sum(row["born_occurrences"] for row in omitted),
            "named_kinds": {classifier.names[row["shape"]]: {key: row[key] for key in ("occurrences", "starts", "stages")}
                            for row in rows if row["shape"] in classifier.names},
            "kinds_by_starts": rows,
        }


def json_lines(path):
    open_file = gzip.open if path.suffix == ".gz" else open
    with open_file(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def key(row):
    return row["form"], row["start"], row["round"]


def archive_rows():
    rows = {}
    for form in FORMS:
        for path in sorted((ARCHIVE / "run").glob(f"{form}_*.jsonl")):
            for record in json_lines(path):
                for stage in record["rounds"]:
                    stage_key = form, record["start"], stage["round"]
                    assert stage_key not in rows
                    rows[stage_key] = stage
    return rows


def record_archived(classifier, counts, row, saved):
    listed = saved.get("carrier list", [])
    logged = saved.get("carriers bound alone, a birth in N", 0)
    counts.counts["qualifying_carriers_counted_before_slicing"] += logged
    counts.counts["born_carriers_counted_before_slicing"] += saved.get("born carriers", 0)
    counts.counts["stages_with_sliced_list"] += saved.get("carriers", 0) > len(listed)
    for carrier in listed:
        needed = carrier["needed laws"]
        assert carrier["a birth in N"] == any(index >= row["n_start"] for index in needed)
        if not (carrier["a birth in N"] and carrier["bound by N alone"]):
            continue
        assert carrier["born"] == all(index >= row["n_start"] for index in needed)
        assert carrier["births in N"] == [row["births"][i] for i in needed if i >= row["n_start"]]
        blocks = carrier["example blocks"]
        uses_all = set(chain.from_iterable(blocks)) <= set(chain.from_iterable(row["stage"][i] for i in needed))
        assert carrier["full"] == uses_all
        counts.add(classifier, row, needed, blocks, carrier["triples"], uses_all)


def record_recount(classifier, counts, row, readback):
    if "hits" not in readback:
        counts.counts["stage_without_completed_reader"] += 1
        return
    counts.counts["stages_read"] += 1
    if readback.get("unfaithful"):
        counts.counts["stages_with_needed_law_failing_knot_test"] += 1
    groups = defaultdict(list)
    for hit in readback["hits"]:
        needed = tuple(sorted(hit["needed"]))
        if any(i >= row["n_start"] for i in needed):
            groups[needed].append(hit)
    for needed, hits in groups.items():
        alone = [hit for hit in hits if hit["alone"]]
        counts.counts["birth_needed_rosters_failing_alone"] += len(hits) - len(alone)
        counts.counts["birth_needed_sets_with_mixed_alone_results"] += bool(alone) and len(hits) != len(alone)
        for hit in hits:
            if not hit["alone"]:
                counts.insufficient_rosters.append(dict(hit, start=row["start"], round=row["round"]))
        if alone:
            full = [hit for hit in alone if hit["full"]]
            counts.counts["birth_needed_sets_with_mixed_full_results"] += bool(full) and len(alone) != len(full)
            # Use a full roster as the example when only some use nine held distinctions.
            counts.add(classifier, row, needed, (full or alone)[0]["blocks"], len(alone), bool(full))


def pooled(counts_by_form, classifier):
    classes = defaultdict(Counter)
    names = defaultdict(set)
    for counts in counts_by_form.values():
        for identity, start_set in counts.starts.items():
            classes[identity]["form_start_pairs"] += len(start_set)
            classes[identity].update(counts.classes[identity])
            names[identity].update(start_set)
    return sorted((dict(values, shape=identity, name=classifier.names.get(identity), distinct_census_starts=len(names[identity]))
                   for identity, values in classes.items()), key=lambda row: (-row["occurrences"], row["shape"]))


def verify_published(classifier, archived):
    differences = []
    published = json.loads((ARCHIVE / "carrier_kinds.json").read_text(encoding="utf-8"))
    chain_counts = json.loads((ARCHIVE / "chain_share.json").read_text(encoding="utf-8"))
    for form, report in archived.items():
        own = {row["shape"]: row for row in report["kinds_by_starts"]}
        seen = set()
        for row in published[form]["rows"]:
            identity = classifier.identify(normalized(row["example"]["laws"]))
            fields = {"starts": "starts", "occurrences": "occurrences", "born occurrences": "born_occurrences"}
            expected = ("G5", "C6", "stock-take")
            name = classifier.names.get(identity)
            if identity in seen or identity not in own or any(row[a] != own[identity][b] for a, b in fields.items()):
                differences.append({"form": form, "shape": identity, "field": "class counts or duplicate"})
            if row["named"] != (name if name in expected else None):
                differences.append({"form": form, "shape": identity, "field": "named class"})
            if classifier.catalog[identity]["holder_profile"] != {int(k): v for k, v in row["holder profile"].items()}:
                differences.append({"form": form, "shape": identity, "field": "holder profile"})
            seen.add(identity)
        if set(own) != seen or report["kinds"] != published[form]["kinds"]:
            differences.append({"form": form, "field": "class coverage"})
        chain_fields = {"carriers": "qualifying_carriers", "chain segment": "bare_chain_segment_occurrences",
                        "born chain segment": "born_bare_chain_segment_occurrences"}
        for a, b in chain_fields.items():
            if chain_counts[form][a] != report[b]:
                differences.append({"form": form, "field": f"chain {a}"})
    return differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stages", type=Path, default=HERE / "stages.jsonl.gz")
    parser.add_argument("--recount", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    check_renaming()
    classifier = Classifier()
    archived_rows = archive_rows()
    first_layer = {key(row): row for row in json_lines(args.recount)} if args.recount else {}
    archived_counts = {form: FormCounts() for form in FORMS}
    independent_counts = defaultdict(FormCounts)
    for row in islice(json_lines(args.stages), args.limit):
        form, _, _ = key(row)
        saved = archived_rows.pop(key(row), None)
        if saved is not None and row["origin"] == "read":
            record_archived(classifier, archived_counts[form], row, saved)
        readback = first_layer.pop(key(row), None)
        if readback is not None:
            assert readback["origin"] == row["origin"]
            record_recount(classifier, independent_counts[row["origin"], form], row, readback)
            record_recount(classifier, independent_counts["all", form], row, readback)
        elif args.recount:
            independent_counts[row["origin"], form].counts["stage_without_reader_record"] += 1
            independent_counts["all", form].counts["stage_without_reader_record"] += 1
    archived = {form: counts.report(classifier) for form, counts in archived_counts.items()}
    report = {
        "limit": args.limit,
        "archive_stage_rows_without_replay": len(archived_rows),
        "reader_stage_rows_without_replay": len(first_layer),
        "archived_lists": archived,
        "archived_lists_pooled": pooled(archived_counts, classifier),
        "recount": {},
        "catalog": classifier.catalog,
    }
    if args.limit is None and not archived_rows:
        report["published_class_differences"] = verify_published(classifier, archived)
    for origin in sorted({origin for origin, _ in independent_counts}):
        by_form = {form: counts for (source, form), counts in independent_counts.items() if source == origin}
        report["recount"][origin] = {"by_form": {form: counts.report(classifier) for form, counts in by_form.items()},
                                     "pooled": pooled(by_form, classifier)}
    for identity, entry in classifier.catalog.items():
        entry["name"] = classifier.names.get(identity)
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for form, item in archived.items():
        print(form, item["counts"], item["qualifying_carriers"], item["kinds"], item["first_rounds"])
    print("Archive rows awaiting replay:", len(archived_rows), "Reader rows awaiting replay:", len(first_layer))
    print("Differences in published shape tables:", report.get("published_class_differences"))
    for source, item in report["recount"].items():
        for form, form_counts in item["by_form"].items():
            print(source, form, form_counts["counts"], form_counts["qualifying_carriers"],
                  form_counts["kinds"], form_counts["first_rounds"])


if __name__ == "__main__":
    main()
