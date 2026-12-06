"""Genealogically independent families with exact first-hit mass accounting."""

from collections import Counter, deque
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
from math import log, sqrt
from random import Random
from statistics import stdev
from time import perf_counter

from sampler import RawSpace, Stratum, boosted_offer, encoded, key, require, resample_indices, stratified_offers


PHASES = ("initial", "higher", "use", "passing")
BIASES = ("defensive", "stratified")


def seed_for(seed, *coordinates):
    """Keep a family's RNG streams separate from its ancestry and from other families."""
    material = json.dumps([seed, *coordinates], separators=(",", ":")).encode()
    return int.from_bytes(sha256(b"weighted-passing-particles-v1\x00" + material).digest(), "big")


@dataclass
class Strand:
    path: str
    agent: object
    weight: Fraction
    rng: Random
    start_birth: int
    start_raw: int
    guided: bool = False
    probes: int = 0

    def inherit(self, path, randomness, weight):
        return Strand(path, self.agent.fork(), weight, randomness, self.start_birth, self.start_raw, self.guided, self.probes)


def counts_row(counts, reasons, stop_masses):
    return {"raw_offers": counts["raw_offers"], "accepted_births": counts["accepted"],
            "refused_offers": counts["rejected"], "repeats": counts["repeat"], "guides": counts["guides"],
            "initial_probe_sites": counts["initial_probe_sites"], "initial_nominees": counts["initial_nominees"],
            "later_measured_menus": counts["later_measured_menus"], "guidance_budgets_exhausted": counts["guidance_budgets_exhausted"],
            "offer_seconds": counts["offer_seconds"], "initial_panel_seconds": counts["initial_panel_seconds"],
            "explicit_menu_seconds": counts["explicit_menu_seconds"],
            "first_hits": counts["hit"], "terminals": dict(reasons),
            "terminal_mass_by_reason": {name: encoded(value) for name, value in stop_masses.items()}}


def enable_actual_only(agent):
    action = getattr(agent, "use_actual_only", None)
    if action is not None:
        action()


def initial_panel(node, space, budget, family_seed, ledger, counts):
    """Probe a fixed-size, independently randomized panel before the live draw."""
    if (node.agent.age - node.start_birth) % budget["initial_stride"]:
        return Stratum(space, (), "no_initial_panel_at_this_prefix")
    hint = space.first_M_priming()
    if not hint.mass:
        return Stratum(space, (), "no_initial_panel_at_this_prefix")
    label = seed_for(family_seed, node.path, "initial-panel", node.agent.age)
    rng = Random(label)
    nominated = sorted(rng.sample(hint.rows, min(budget["initial_panel_size"], len(hint.rows))))
    rows = [{"payer": p, "third": t, "knot": tuple(sorted((*p, t)))} for p, t in nominated]
    started = perf_counter()
    before = node.agent.stage, node.agent.age, node.agent.raw_draws
    matches = node.agent.probe_initial(rows)
    require(before == (node.agent.stage, node.agent.age, node.agent.raw_draws), "An initial nomination advanced the real history")
    selected = Stratum(space, (key(row["payer"], row["third"]) for row in matches), "verified_initial_panel_subset")
    require(selected.members <= set(nominated) and len(selected.rows) == len(matches), "An initial probe returned an untested or duplicate spelling")
    seconds = perf_counter() - started
    ledger.append({"kind": "initial_probe_panel", "phase": "initial", "path": node.path, "birth": node.agent.age,
                   "next_raw": node.agent.raw_draws + 1, "independent_panel_seed": label,
                   "held_pair_count": len(space.held), "present_names": space.width,
                   "structurally_possible_spellings": len(hint.rows), "structural_mass": encoded(hint.mass),
                   "nominees": [{**row, "native_mass": encoded(space.baseline_mass(spelling)),
                                 "actual_qualifier": spelling in selected.members}
                                for row, spelling in zip(rows, nominated, strict=True)],
                   "verified_qualified": matches, "guide_mass": encoded(selected.mass),
                   "elapsed_seconds": seconds})
    node.probes += 1
    counts.update(initial_probe_sites=1, initial_nominees=len(nominated), initial_panel_seconds=seconds)
    return selected


def process_phase(phase, starts, bias, family_seed, accepted_cap, raw_cap, ledger, grade, budget):
    """Run inherited path prefixes only until this phase's first mark or stop."""
    waiting, successes = deque(starts), []
    counts, stop_reasons, stop_masses = Counter(), Counter(), {}

    def retire(node, reason):
        stop_reasons[reason] += 1
        stop_masses[reason] = stop_masses.get(reason, Fraction()) + node.weight
        ledger.append({"kind": "stop", "phase": phase, "path": node.path, "reason": reason,
                       "birth": node.agent.age, "raw_clock": node.agent.raw_draws, "mass": encoded(node.weight),
                       "details": node.agent.terminal_details})
        node.agent.close()

    def act(node, spelling, factor, proposal):
        pair, third = spelling
        prior = node.weight
        node.weight *= factor
        began = perf_counter()
        observed = node.agent.offer(pair, third)
        counts["offer_seconds"] += perf_counter() - began
        require(not proposal.get("inside_stratum") or observed["mark"] is not None,
                "An exactly certified nominated spelling did not qualify on the actual observer")
        raw = observed["raw_offer"]
        require(raw[0] == node.agent.raw_draws and observed["phase_before"] == phase
                and (tuple(raw[2]), raw[3]) == spelling, "The physical ledger consumed a different proposed spelling")
        counts.update(raw_offers=1)
        counts[observed["verdict"]] += 1
        row = {"kind": "raw", "phase": phase, "path": node.path, "raw": raw, "prior_mass": encoded(prior),
               "multiplier": encoded(factor), "mass": encoded(node.weight), "proposal": proposal,
               "accepted_event": observed["accepted_event"]}
        ledger.append(row)
        if observed["mark"] is not None:
            mark = observed["mark"]
            require(observed["accepted_event"] is not None and mark["birth"] == node.agent.age
                    and node.agent.raw_draws - node.start_raw <= raw_cap and node.agent.age - node.start_birth <= accepted_cap,
                    "A first hit was detached from its lawful first accepted write or exceeds the phase bounds")
            require(node.agent.terminal_reason is not None or node.agent.phase != phase, "A first hit did not advance the registered phase")
            event = {"kind": "first_hit", "phase": phase, "path": node.path, "raw_clock": node.agent.raw_draws,
                     "mass": encoded(node.weight), "mark": mark, "ready_for_next": node.agent.terminal_reason is None,
                     "terminal_reason": node.agent.terminal_reason, "terminal_details": node.agent.terminal_details}
            if phase in ("use", "passing"):
                event["certificate"] = node.agent.snapshot()
            else:
                event["certificate"] = {"base": node.agent.base, "events": node.agent.events[:],
                                        "marks": node.agent.marks[:]}
            if grade is not None:
                event["novelty"] = grade(phase, node.agent, mark)
            ledger.append(event)
            counts["hit"] += 1
            successes.append(node)
            return False
        return True

    while waiting:
        node = waiting.popleft()
        space, stage = None, None
        while True:
            state = node.agent
            if state.terminal_reason is not None:
                retire(node, state.terminal_reason)
                break
            if state.raw_draws - node.start_raw == raw_cap:
                retire(node, f"{phase}_raw_cap")
                break
            if state.age - node.start_birth == accepted_cap:
                retire(node, f"{phase}_accepted_cap")
                break
            require(state.phase == phase and state.age - node.start_birth < accepted_cap
                    and state.raw_draws - node.start_raw < raw_cap and state.stage,
                    "A particle ran outside its current phase or bounded accepted/raw clock")
            if state.stage != stage:
                stage, space = state.stage, RawSpace(state.stage)
                pending = None
            if not node.guided and pending is None:
                if phase == "initial":
                    pending = initial_panel(node, space, budget, family_seed, ledger, counts)
                else:
                    began = perf_counter()
                    menu = state.raw_menu()
                    counts["explicit_menu_seconds"] += perf_counter() - began
                    if state.terminal_reason is not None:
                        retire(node, state.terminal_reason)
                        break
                    pending = space.exact_menu_stratum(menu)
                    # Cheap preparation before the first post-mark holder
                    # does not count against the expensive menu quota.
                    if menu.get("postmark_holders") or pending.mass:
                        node.probes += 1
                    counts["later_measured_menus"] += 1
                    ledger.append({"kind": "prospective_menu_readout", "phase": phase, "path": node.path,
                                   "birth": state.age, "next_raw": state.raw_draws + 1,
                                   "stage_sha256": menu.get("stage_sha256"), "qualified": len(pending.rows),
                                   "held_pair_count": len(space.held), "present_names": space.width,
                                   "native_single_old_spelling_mass": encoded(Fraction(9, space.denominator)),
                                   "native_single_fresh_spelling_mass": encoded(Fraction(space.width, space.denominator)),
                                   "qualified_spellings_in_raw_order": [
                                       {"payer": pair, "third": third, "knot": tuple(sorted((*pair, third))),
                                        "baseline_mass": encoded(space.baseline_mass((pair, third)))}
                                       for pair, third in pending.rows],
                                   "guide_mass": encoded(pending.mass)})
                maximum = budget["initial_max_panels" if phase == "initial" else "later_max_menu_sites"]
                if not pending.mass and node.probes >= maximum:
                    node.guided = True
                    enable_actual_only(state)
                    counts["guidance_budgets_exhausted"] += 1
                    ledger.append({"kind": "guidance_budget_exhausted", "phase": phase, "path": node.path,
                                   "birth": state.age, "raw_before": state.raw_draws, "probes": node.probes})

            if not node.guided and pending.mass:
                counts["guides"] += 1
                if bias == "defensive":
                    spelling, factor, proposal = boosted_offer(space, pending, node.rng)
                    node.guided = True
                    enable_actual_only(state)
                    if not act(node, spelling, factor, proposal):
                        break
                    continue

                # Both physical conditional branches are descendants of this exact
                # pre-draw history. Neither conditional sampler can discard a real offer.
                suffix = "split" + str(state.raw_draws + 1)
                children = {inside: f"{node.path}/{suffix}{'in' if inside else 'out'}" for inside in (True, False)}
                rngs = {branch: Random(seed_for(family_seed, child, "native")) for branch, child in children.items()}
                draws = stratified_offers(space, pending, rngs)
                ledger.append({"kind": "stratify", "phase": phase, "path": node.path, "raw_before": state.raw_draws,
                               "birth": state.age, "mass": encoded(node.weight),
                               "stratum_mass": encoded(pending.mass), "stratum": pending.description,
                               "children": [{"path": children[b], "fraction": encoded(f)} for b, _, f, _ in draws]})
                for inside, spelling, portion, proposal in draws:
                    child = node.inherit(children[inside], rngs[inside], node.weight * portion)
                    child.guided = True
                    enable_actual_only(child.agent)
                    if act(child, spelling, Fraction(1), proposal):
                        waiting.append(child)
                state.close()
                break

            spelling = space.baseline(node.rng)
            p = encoded(space.baseline_mass(spelling))
            proposal = {"kernel": "baseline", "baseline_mass": p, "proposal_mass": p}
            if not node.guided:
                proposal.update(stratum=pending.description, stratum_mass=encoded(pending.mass),
                                stratum_spellings=len(pending.rows))
            if not act(node, spelling, Fraction(1), proposal):
                break
    return successes, counts_row(counts, stop_reasons, stop_masses)


def next_population(phase, ready, count, family_seed, ledger):
    if not ready:
        return []
    mass = sum((node.weight for node in ready), Fraction())
    resampling = Random(seed_for(family_seed, phase, "resampling"))
    selected = resample_indices([node.weight for node in ready], count, resampling)
    population, records = [], []
    for ordinal, one in enumerate(selected):
        parent = ready[one]
        path = f"{parent.path}/{phase}-clone-{ordinal}"
        population.append(Strand(path, parent.agent.fork(), mass / count,
                                 Random(seed_for(family_seed, path, "native")), parent.agent.age, parent.agent.raw_draws))
        records.append({"child": path, "parent": parent.path, "mass": encoded(mass / count),
                        "parent_selection_probability": encoded(parent.weight / mass)})
    ledger.append({"kind": "resample", "after_phase": phase, "ready_mass": encoded(mass),
                   "ready_count": len(ready), "children": records,
                   "parent_masses": [{"path": node.path, "mass": encoded(node.weight)} for node in ready]})
    return population


def family(factory, bias, family_seed, *, limits, populations, budget, grade=None):
    """Each marked branch is counted before any weighted cloning at that stop."""
    require(bias in BIASES and tuple(limits) == PHASES and len(populations) == 4 and populations[0] == 1
            and all(type(k) is int and k > 0 for k in populations), "The family plan has an invalid bias, clock or population")
    require(set(budget) == {"initial_panel_size", "initial_stride", "initial_max_panels", "later_max_menu_sites"}
            and all(type(n) is int and n > 0 for n in budget.values()), "The guide probe budget must be finite and declared")
    first = factory()
    require(first.phase == PHASES[0] and first.raw_draws == 0, "The family starts after an upper raw offer")
    starts = [Strand("root", first, Fraction(1), Random(seed_for(family_seed, "root", "native")), first.age, first.raw_draws)]
    ledger, reports = [], {}
    for index, phase in enumerate(PHASES):
        began = perf_counter()
        incoming_mass = sum((node.weight for node in starts), Fraction())
        witnesses, activity = process_phase(phase, starts, bias, family_seed, *limits[phase], ledger, grade, budget)
        hit_mass = sum((node.weight for node in witnesses), Fraction())
        ready = [node for node in witnesses if node.agent.terminal_reason is None]
        ready_mass = sum((node.weight for node in ready), Fraction())
        require(0 <= ready_mass <= hit_mass <= (2 ** (index + 1) if bias == "defensive" else 1),
                "A family first-hit measure exceeded its analytic bound")
        accounted_mass = hit_mass + sum((Fraction(*v) for v in activity["terminal_mass_by_reason"].values()), Fraction())
        require(bias != "stratified" or accounted_mass == incoming_mass,
                "Reached stratified hits and terminal branches lost a part of the incoming measure")
        first_hit_stops = Counter(node.agent.terminal_reason for node in witnesses if node.agent.terminal_reason)
        reports[phase] = {"first_hit_mass": encoded(hit_mass), "ready_next_mass": encoded(ready_mass),
                          "incoming_mass": encoded(incoming_mass), "first_hit_terminal_reasons": dict(first_hit_stops),
                          "starts": len(starts), "process_seconds": perf_counter() - began, **activity}
        cloning = perf_counter()
        if index + 1 < len(PHASES):
            starts = next_population(phase, ready, populations[index + 1], family_seed, ledger)
        for node in witnesses:
            node.agent.close()
        reports[phase]["resample_and_close_seconds"] = perf_counter() - cloning
    return {"bias": bias, "family_seed": family_seed, "phases": reports, "ledger": ledger}


def assessments(families, bias, alpha=0.05):
    """Independent-root uncertainty, with exact bounded-family all-zero bounds."""
    require(families and all(f["bias"] == bias for f in families), "An error bar combines different study arms")
    count = len(families)
    outcome = {}
    for index, phase in enumerate(PHASES):
        values = [Fraction(*row["phases"][phase]["first_hit_mass"]) for row in families]
        bound = 2 ** (index + 1) if bias == "defensive" else 1
        mean = sum(values, Fraction()) / count
        variance_radius = bound * sqrt(log(2 / alpha) / (2 * count))
        active = sum(v > 0 for v in values)
        denom = sum(v * v for v in values)
        outcome[phase] = {"n_independent_root_families": count, "nonzero_families": active,
                          "mean": encoded(mean), "mean_decimal": float(mean),
                          "root_family_se": None if count == 1 else stdev(map(float, values)) / sqrt(count),
                          "mass_effective_family_count": float(sum(values) ** 2 / denom) if denom else 0.0,
                          "bounded_interval": [min(1, max(0, float(mean) - variance_radius)),
                                               min(1, float(mean) + variance_radius)],
                          "one_sided_all_zero_upper": min(1, bound * (1 - alpha ** (1 / count))) if not active else None,
                          "analytic_family_bound": bound}
    return outcome
