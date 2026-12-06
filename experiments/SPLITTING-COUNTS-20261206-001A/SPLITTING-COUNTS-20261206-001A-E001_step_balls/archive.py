"""Reconstruct the frozen source lowers and chronological aliases in their physical names."""

from collections import defaultdict
from dataclasses import dataclass
from gzip import decompress
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "SPLITTING-COUNTS-20261206-001A"
SUPPLY = "GROWN-LOWER-SUPPLY-20261206-001"
DEEP = "DEEPER-GROWN-JOINS-20261206-001"
SIXTEEN = "SIXTEEN-CAUSES-20261206-001"
ALTERNATE = "ALTERNATE-THINNINGS-20261206-001"
LAST = "LAST-TWENTY-TWO-20261206-001"
WEIGHTED = "WEIGHTED-PASSING-20261205-001A"
HEIGHT3_HASHES = (
    "3052bc6e17e1164e10a0fc76431247d2c7b88f098cac7734d50153c1eb833351",
    "99872e918c12ed0a5496595bf5a4f201ede01cdaafa3c5b07db73002c3a56507",
    "0360fec0a8966d7670780b22b4aa8315705e39c4c339524c7753f4329df44092",
)
ALT_TIPS = "ALTERNATE-THINNINGS-20261206-001A-E001_different_orders"
WEAVE_CODE = Path("experiments/SPACE-ORDER-20261117-001A/SPACE-ORDER-20261117-001A-E001_weave_phases/weaves.py")


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), allow_nan=False).encode("ascii")).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_module(path, name):
    spec = spec_from_file_location(name, ROOT / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def triples(raw):
    knots = tuple(tuple(knot) for knot in raw)
    require(all(len(knot) == 3 and len(set(knot)) == 3 and all(type(v) is int and v >= 0 for v in knot) for knot in knots),
            "Invalid physical knot")
    normalized = tuple(tuple(sorted(row)) for row in knots)
    require(len(normalized) == len(set(normalized)), "Repeated written knot in a roster")
    return normalized


@dataclass(frozen=True)
class State:
    knots: tuple
    names: tuple
    omitted_from_routes: tuple

    @property
    def pairs(self):
        omitted = set(self.omitted_from_routes)
        return tuple(sorted({(a, b) for knot in self.knots for a, b in combinations(knot, 2)
                             if a not in omitted and b not in omitted}))

    @property
    def centres(self):
        return tuple(v for v in self.names if v not in self.omitted_from_routes)


class Catalogue:
    def __init__(self):
        self.states = {}
        self.aliases = {}
        self.sources = {}
        self.state_aliases = defaultdict(list)
        self.groups = defaultdict(list)
        self.named = []

    def bind(self, path, *, sha=None, revision=None):
        p = Path(path)
        blob = (ROOT / p).read_bytes()
        actual = sha256(blob).hexdigest()
        require(sha is None or sha == actual, f"Archived source bytes changed at {p}")
        if str(p) not in self.sources:
            self.sources[str(p)] = {"sha256": actual, "bytes": len(blob)}
        if revision is not None:
            self.sources[str(p)]["sealed_revision"] = revision
        return blob

    def read(self, path, *, sha=None, revision=None):
        blob = self.bind(path, sha=sha, revision=revision)
        return json.loads(decompress(blob) if Path(path).suffix == ".gz" else blob)

    def add(self, name, group, knots, source, *, named=False, blocked=(), prior=None, **details):
        require(name not in self.aliases, f"Duplicate stage label: {name}")
        require(str(source) in self.sources, f"Unbound source for {name}")
        chron = triples(knots)
        names = tuple(sorted({v for row in chron for v in row}))
        omit = tuple(sorted(blocked))
        require(set(omit) <= set(names), f"Unavailable name omitted from routes for {name}")
        canonical = tuple(sorted(chron))
        key = digest((canonical, names, omit))
        if key not in self.states:
            self.states[key] = State(canonical, names, omit)
        self.aliases[name] = {"group": group, "state_sha256": key, "physical_ordered_knots_sha256": digest(chron),
                              "source": str(source), "ordered_knots": chron, "previous_alias": prior, **details}
        self.state_aliases[key].append(name)
        self.groups[group].append(name)
        if named:
            self.named.append(name)
        return name

    def alias(self, name, group, state, source, *, named=False, **details):
        anchor = self.aliases[state]
        blocked = self.states[anchor["state_sha256"]].omitted_from_routes
        result = self.add(name, group, anchor["ordered_knots"], source, named=named, blocked=blocked,
                          transfer_of=state, **details)
        assert self.aliases[result]["state_sha256"] == anchor["state_sha256"]
        return result

    def prefix(self, trace_label, group, rows, source, *, terminal=None, committed_units=(), **details):
        knots = triples(rows)
        previous = None
        names = []
        unit_of_birth = {age: unit for before, after, unit in committed_units for age in range(before+1, after+1)}
        for i in range(1, len(knots)+1):
            new = f"{trace_label}/birth-{i:03d}"
            names.append(self.add(new, group, knots[:i], source, prior=previous, trace=trace_label,
                                  retained_birth=i, native_unit=unit_of_birth.get(i),
                                  terminal_state=terminal if i == len(knots) else None, **details))
            previous = new
        return tuple(names)


def ordinary(catalogue):
    supply_path = Path(f"research/{DEEP}/supply/supply.py")
    supply = read_module(supply_path, "step_ball_closed_lower_sources")
    catalogue.bind(supply_path)
    roster_frame = supply.published_frame()["closed_lower_frame"]
    catalogue.bind(supply.CATALOGUE, sha=supply.CATALOGUE_SHA256, revision=supply.CATALOGUE_REVISION)
    assert len(roster_frame) == 256
    cases = {}
    for row in roster_frame:
        method, i = row["method"], row["index"]
        origin = row["source"]
        path = origin["path"]
        d = catalogue.read(path, sha=origin["sha256"], revision=origin["revision"])
        assert (d["bias"], d["family"]) == (method, i) and d["lower"]["status"] == "enrolled"
        selected = d["lower"]["attempts"][-1]
        native = selected["record"]
        knots = triples(d["real_start"])
        assert selected["qualified"] and native["seed"] == d["lower"]["selected_seed"]
        assert knots == triples(native["thinned list"]) and digest(knots) == row["roster_sha256"]
        assert tuple(sorted({v for t in knots for v in t})) == tuple(range(27))
        raw = triples(native["knots list"])
        assert tuple(t for t in raw if t in set(knots)) == knots
        stem = f"donor27/{method}-{i:03d}"
        log = catalogue.prefix(stem, "ordinary_27_growth_prefix", raw, path,
                               terminal="completed_before_thinning", seed=native["seed"],
                               upper_sampling_method=method, family_index=i, selected_attempt=len(d["lower"]["attempts"]))
        cases[(method, i)] = catalogue.add(stem + "/thinned", "ordinary_27_enrolled", knots, path, prior=log[-1],
                                           seed=native["seed"], upper_sampling_method=method, family_index=i,
                                           completed_native_layer=True, thinned=True)
    d = catalogue.read(supply.J_DONOR, sha=supply.J_SHA256, revision=supply.J_REVISION)
    assert digest(d["base"]) == d["base_sha256"] and d["group"] == 0
    raw = triples(d["attempts"][-1]["record"]["knots list"])
    previous = catalogue.prefix("J-donor", "J_history", raw, supply.J_DONOR, terminal="completed_before_thinning",
                                seed=d["seed"], supply_role="independently enrolled J donor")
    j = catalogue.add("J-donor/thinned", "J_and_alternate", d["base"], supply.J_DONOR, named=True, prior=previous[-1],
                      seed=d["seed"], completed_native_layer=True, thinned=True)
    ranked_path = f"research/{DEEP}/supply/rank.json"
    ranked = catalogue.read(ranked_path)
    alt = ranked["ranked_raw_supply"][0]
    assert (alt["method"], alt["index"]) == ("stratified", 11)
    catalogue.alias("J-alternate/max-held-pairs", "J_and_alternate", cases[("stratified", 11)], ranked_path,
                    named=True, fixed_alternate_rank=1, sampled_again=False)
    return j


def height_three(catalogue):
    family = Path(f"artifacts/{SUPPLY}B/{SUPPLY}B-E001_size_and_supply")
    stages, trace = {}, {}
    for i, sha in enumerate(HEIGHT3_HASHES):
        path = family / f"growth-{i}.json"
        d = catalogue.read(path, sha=sha)
        name = f"stream-{i}"
        rows = triples(d["all_retained_raw_knots"])
        trace[i] = catalogue.prefix(name, "native_height3_prefix", rows, path, terminal=d["outcome"],
                                    seed=d["seed"], stream=i, committed_units=d["successfully_retained_units"], level=3)
        stages[f"{name}-raw-terminal"] = catalogue.alias(f"{name}/unthinned-terminal", "native_height3_terminal", trace[i][-1], path,
                                                        named=True, outcome=d["outcome"], raw_growth_seed=d["seed"])
        for snapshot in d["snapshots"]:
            them, = snapshot["target_sizes"]
            active = snapshot["physical_name_for_original_index"]
            translated = triples(tuple(tuple(active[v] for v in knot) for knot in snapshot["roster"]))
            count = snapshot["birth_count"]
            assert digest(translated) == snapshot["physical_roster_sha256"] and len(active) == snapshot["original_n"] and len(translated) == count
            if them == "thinned":
                assert d["outcome"] == "complete" and tuple(k for k in rows if k in set(translated)) == translated
                stages[f"{name}-thinned"] = catalogue.add(f"{name}/thinned", "native_height3_terminal", translated, path,
                                                          named=True, prior=trace[i][-1], seed=d["seed"], thinned=True)
            else:
                assert translated == rows[:count]
                stages[f"{name}-{them}"] = catalogue.alias(f"{name}/checkpoint-{them}", "native_height3_checkpoint", trace[i][count-1],
                                                            path, named=True, threshold=them, compact_to_physical=active)
    for i in (0, 2):
        path = family / f"before_{i}_36.json.gz"
        d = catalogue.read(path)
        source = d["source_receipt"]
        earlier = trace[i][source["birth_count"]-1]
        verify_compact(catalogue, earlier, d["base"], source["physical_name_for_original_index"], d["base_sha256"])
        stages[f"stream-{i}-36"] = catalogue.alias(f"stream-{i}/before-isolated-knot", "native_height3_checkpoint", earlier,
                                                    path, named=True, retained_birth=source["birth_count"], cohort="before independent 39th-name knot")
    for path in sorted((ROOT / f"research/{SUPPLY}/referee/interpolation").glob("first-*-stream-*.json.gz")):
        path = path.relative_to(ROOT)
        d = catalogue.read(path)
        source = d["source_receipt"]
        jump = source["birth_count"]
        earlier = trace[d["stream"]][jump-1]
        verify_compact(catalogue, earlier, d["base"], source["physical_name_for_original_index"], d["base_sha256"])
        alias = catalogue.alias(f"stream-{d['stream']}/first-names-{d['size']}", "native_height3_interpolation", earlier,
                                path, named=(d["stream"] == 1 and d["size"] == 34), retained_birth=jump,
                                appearing_originals=d["size"], last_retained_birth_at_size=source["last_retained_birth_at_this_size"])
        if (d["stream"], d["size"]) == (1, 34):
            stages["stream-1-34"] = alias
    history3_controls(catalogue, family)
    return stages, trace


def verify_compact(catalogue, target, compressed, physical, expected):
    assert digest(compressed) == expected
    roster = triples([tuple(physical[v] for v in row) for row in compressed])
    assert roster == catalogue.aliases[target]["ordered_knots"]


def history3_controls(catalogue, family):
    path = family / "calibration-growth.json"
    d = catalogue.read(path)
    old = Path("research/PAIR-GROW-20261203-001/out/h3_h2_P6_r0_pair_s_k0_R20_11_r0_pair_s_k0_R20_30.json")
    archived = catalogue.read(old)
    run = archived["rows"][0]
    physical = triples(run["knots list"])
    assert physical[:len(d["all_retained_raw_knots"])] == triples(d["all_retained_raw_knots"])
    prefix = catalogue.prefix("historical-height3", "historical_pair_grow", physical, old,
                              terminal="completed_before_thinning" if run["finished"] else "retry_stop", seed=d["seed"], level=3)
    catalogue.alias("historical-height3/archived-timing-prefix", "historical_pair_grow_named", prefix[len(d["all_retained_raw_knots"])-1],
                    path, named=True)
    catalogue.alias("historical-height3/unthinned-terminal", "historical_pair_grow_named", prefix[-1], old, named=True)
    if "thinned list" in run:
        catalogue.add("historical-height3/thinned", "historical_pair_grow_named", run["thinned list"], old, named=True, prior=prefix[-1])


def height_four(catalogue):
    folder = Path(f"artifacts/{ALTERNATE}C/{ALTERNATE}C-E001_native4")
    path = folder / "growth.json.gz"
    active = catalogue.read(path)
    view = active["snapshots"][-1]
    assert view["targets"] == ["terminal"] and active["outcome"] == "native_unit_retry_limit" and view["n"] == 36
    assert digest(view["physical_roster"]) == view["physical_roster_sha256"]
    chronology = catalogue.prefix("native-height4", "native_height4_prefix", view["physical_roster"], path,
                                  terminal=active["outcome"], seed=active["seed"], admitted_units=active["committed_units"], level=4)
    catalogue.alias("native-height4/retained-terminal", "native_height4_named", chronology[-1], path, named=True,
                    complete_native_layer=False, ambient_positions=active["ambient_names"], never_written_child_labels=(54,55,56))
    old = folder / "calibration-h4-full.json"
    check = catalogue.read(old)
    record = check["archive"]
    reference = catalogue.read(record["path"], sha=record["sha256"])
    physical = triples(reference["rows"][0]["knots list"])
    assert physical == triples(check["read"]["physical_roster"])
    chronology = catalogue.prefix("historical-height4", "historical_pair_grow", physical, record["path"],
                                  terminal=check["outcome"], seed=check["seed"], level=4)
    catalogue.alias("historical-height4/retained-terminal", "historical_pair_grow_named", chronology[-1], old, named=True)


def transfers(catalogue, stages, trace):
    pay_path = Path(f"artifacts/{SUPPLY}D/{SUPPLY}D-E001_older_words/paid_native/rollup.json.gz")
    pay = catalogue.read(pay_path)
    assert len(pay["wins"]) == 214 and len(pay["by_file"]) == 881
    winners = {row["case_id"] for row in pay["wins"]}
    for row in pay["by_file"].values():
        identifier = row["case_id"]
        catalogue.alias(f"depth-three/{identifier}", "depth_three_archived_admission", stages[row["roster"]], pay_path,
                        archived_roster=row["roster"], top_rank=row["rank"], disposition=row["disposition"], paid=identifier in winners)
    trace_path = Path(f"research/{SUPPLY}D/trace_51.json")
    paid = catalogue.read(trace_path)
    assert [row["retained_birth"] for row in paid["stages"]] == list(range(140, 153))
    for entry in paid["stages"]:
        age = entry["retained_birth"]
        catalogue.alias(f"paid-boundary/birth-{age}", "paid_boundary", trace[0][age-1], trace_path, named=True,
                        paid=True, lower_birth=age, before_words=entry["pre_word_count"], after_words=entry["post_word_count"])
    ref = Path(f"research/{SUPPLY}D/trace_referee.json")
    catalogue.read(ref)
    catalogue.alias("paid-boundary/birth-139", "paid_boundary", trace[0][138], ref, named=True, paid=False,
                    lower_birth=139, before_words=2048, after_words=2048)
    path = Path(f"artifacts/{SIXTEEN}A/{SIXTEEN}A-E001_sixteen_roles/enrollment.json.gz")
    d = catalogue.read(path)
    verify_compact(catalogue, stages["stream-2-thinned"], d["base"], d["source"]["physical_name_for_original_index"], d["base_sha256"])
    catalogue.alias("sixteen-causes/registered-thinned-lower", "transfer_archives", stages["stream-2-thinned"], path,
                    named=True)
    p = Path(f"research/{LAST}P/controls/archive_checks.json")
    final = catalogue.read(p)
    assert len(final["frames"]) == 11
    for record in final["frames"]:
        cell = record["cell"]
        low = "stream-" + cell.split("-", 1)[1].removesuffix("-additions")
        row = catalogue.aliases[stages[low]]
        assert len(row["ordered_knots"]) == record["knots"]
        assert len(catalogue.states[row["state_sha256"]].names) == record["originals"]
        catalogue.alias(f"last-twenty-two/{cell}", "transfer_archives", stages[low], p, named=True,
                        signed_population=record["frame_population"], observations_compared=record["compared"], role_receipt_sha256=record["receipt_sha256"])


def alternate_endpoints(catalogue, stages):
    folder = Path(f"artifacts/{ALTERNATE}A/{ALT_TIPS}")
    origin = stages["stream-2-raw-terminal"]
    base = catalogue.aliases[origin]["ordered_knots"]
    assert len(base) == 292
    path = folder / "result.json.gz"
    result = catalogue.read(path)
    records = result["reached_orders_detail"]
    assert result["distinct_complete_endpoints"] == result["reached_orders"] == len(records) == 1428
    assert not result["unopened_orders"] and not result["new_native_growth_draws"]
    for index, final in enumerate(records):
        order = final["name"]
        source = folder / "orders" / (order + ".json.gz")
        d = catalogue.read(source, sha=final["receipt_sha256"])
        assert d["name"] == order and d["block"] == final["block"] and d["stop_reason"] == "single_deletion_fixed_point"
        order_removed = tuple(d["accepted_deletions"])
        removed = tuple(event["physical_position"] for event in order_removed)
        trimmed = tuple(base[i-1] for i in d["ending_physical_positions"])
        assert sorted(set(range(1, 293)) - set(removed)) == d["ending_physical_positions"]
        assert digest(trimmed) == d["ending_physical_sha256"] == final["stage_sha256"] and len(trimmed) == final["knots_at_tip"]
        assert len({v for knot in trimmed for v in knot}) == final["originals_at_tip"]
        catalogue.add(f"alternate-thinning/{order}", "alternate_thinning_tip", trimmed, source, prior=origin,
                      thinning_block=final["block"], order_index=index, seed_domain=d["seed_domain"], deleted_row_count=len(removed),
                      declared_common_predecessor=origin, endpoint_of_removal_order=True)


def copies(catalogue, j):
    original = catalogue.aliases[j]["ordered_knots"]
    shared = 11
    right = dict(zip((i for i in range(27) if i != shared), range(27, 53), strict=True)) | {shared: shared}
    plus = original + triples([[right[v] for v in triple] for triple in original])
    reference = Path(f"research/{DEEP}/recursive/two_copies.json")
    doc = catalogue.read(reference)
    catalogue.bind(f"research/{DEEP}/recursive/check.py")
    assert len(plus) == doc["actual_original_knots"] == 62 and len({v for row in plus for v in row}) == doc["actual_original_names"] == 53
    baseline = catalogue.add("supplied-copies/shared-11", "supplied_controls", plus, reference, named=True, supplied=True,
                              copy_map_right=right, shared_name=shared, j_source=j)
    path = Path(f"research/{SUPPLY}Q/paid_check/bridge.json")
    b = catalogue.read(path)
    bridge = tuple(b["bridge"])
    assert bridge == (11, 21, 47) and b["passes"] and b["new_draws"] == 0
    assert catalogue.sources[str(reference)]["sha256"] == b["source_hashes"]["two_copy_real_receipt"]["sha256"]
    afterwards = catalogue.add("supplied-copies/paid-bridge", "supplied_controls", plus+(bridge,), path, prior=baseline, named=True,
                                paid_payer=b["payer"], supplied=True)
    control = Path(f"research/{LAST}P/controls/checks.json")
    catalogue.read(control)
    for stem in (baseline, afterwards):
        catalogue.add(stem+"/condition-on-11", "supplied_conditioned_pair_controls",
                      catalogue.aliases[stem]["ordered_knots"], control, named=True, blocked=(11,), transfer_of=stem,
                      pair_control="remove 11 from routes and retain each co-knotted pair of the other names")


def weave(catalogue):
    factory = read_module(WEAVE_CODE, "stepball_repo_weave")
    catalogue.bind(WEAVE_CODE)
    result = catalogue.add("closed-one-pair-weave/9-by-9", "closed_weave_control", factory.weave(9).tolist(), WEAVE_CODE,
                           named=True, comparison="repo formula, modular six-neighbour control", supplied=True)
    specimen = catalogue.states[catalogue.aliases[result]["state_sha256"]]
    assert specimen.names == tuple(range(81)) and len(specimen.knots) == 162
    return specimen


def collect():
    catalogue = Catalogue()
    j = ordinary(catalogue)
    natives, chronology = height_three(catalogue)
    height_four(catalogue)
    transfers(catalogue, natives, chronology)
    alternate_endpoints(catalogue, natives)
    copies(catalogue, j)
    closed_weave = weave(catalogue)
    return catalogue, closed_weave
