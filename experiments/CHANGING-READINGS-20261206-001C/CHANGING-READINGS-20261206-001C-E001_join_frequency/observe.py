"""Apply a frozen joint-reading observer on ordinary and historical physical tapes."""

from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import combinations
from time import perf_counter

from frame_audit import digest, ratio, require, weight


OUTCOMES = {"qualified", "absent", "unresolved"}
ONE, ZERO = Fraction(1), Fraction()


@dataclass(frozen=True)
class Prefix:
    events: tuple = ()
    width: int = 27
    raw: int = 0
    mass: Fraction = ONE
    first_hit: int | None = None
    first_unresolved: int | None = None
    earlier_upper_pairs: frozenset = frozenset()

    @property
    def age(self):
        return len(self.events)

    def advance(self, raw, event, mass):
        if event is None:
            require(raw[5] != "accepted", "An accepted raw spelling lost its birth receipt")
            return replace(self, raw=raw[0], mass=mass)
        require(raw[5] == event["verdict"] == "accepted" and raw[:5] == [
            event["raw_draw"], event["birth"], event["held_pair"], event["third"], event["knot"]],
            "An accepted event differs from its raw row")
        held = combinations((v for v in event["knot"] if v >= 27), 2)
        return replace(self, events=self.events + (event,), raw=raw[0], mass=mass,
                       width=self.width + (event["third"] == self.width),
                       earlier_upper_pairs=self.earlier_upper_pairs.union(held))


def outside_scope(prior, event):
    """Necessary conditions on the joined old outputs, allowing original readings."""
    law = event["knot"]
    earlier = tuple(v for v in law if 27 <= v < prior.width)
    if len(earlier) < 2:
        return "fewer_than_two_earlier_upper_operands"
    if event["third"] == prior.width:
        # The only payer would be the two old upper operands, so they already
        # occurred together in a written knot. The primary forbids that mix.
        return "fresh_closing_third_requires_previously_joint_payer"
    if all(p in prior.earlier_upper_pairs for p in combinations(earlier, 2)):
        return "all_possible_joining_pairs_occurred_together_before"
    return None


class Reading:
    def __init__(self, base, evaluate, limits, accepted_cap, raw_cap):
        self.base, self.evaluate, self.limits = base, evaluate, limits
        self.accepted_cap, self.raw_cap = accepted_cap, raw_cap
        self.results = {}
        self.activity = Counter()
        self.read_seconds = 0.0

    def in_window(self, prior):
        return prior.age < self.accepted_cap and prior.raw < self.raw_cap

    def score(self, path, prefix, following, event):
        """Score each accepted birth in the declared window, even after a known hit."""
        self.activity["observed_accepted_birth_occurrences"] += 1
        if reason := outside_scope(prefix, event):
            self.activity[reason] += 1
            return following
        self.activity["eligible_closing_occurrences"] += 1
        # Eligibility uses the sequence of actual accepted spells. Prior repeats
        # and refusals only control the phase clock. Hashing events includes
        # the actual payer and prevents borrowing a different chronological tape.
        cache_key = digest(following.events)
        if cache_key not in self.results:
            started = perf_counter()
            result = self.evaluate(self.base, prefix.events, event, limits=self.limits)
            self.read_seconds += perf_counter() - started
            require(isinstance(result, dict) and result.get("status") in OUTCOMES,
                    "The frozen observer did not classify a compared birth")
            self.results[cache_key] = {"birth": event["birth"], "actual_payer": event["held_pair"], "law": event["knot"],
                                       "first_observed_path": path, "stage_sha256": event["stage_sha256"], "read": result}
        result = self.results[cache_key]["read"]
        status = result["status"]
        self.activity[status] += 1
        if status == "qualified" and following.first_hit is None:
            return replace(following, first_hit=following.age)
        if status == "unresolved" and following.first_unresolved is None:
            return replace(following, first_unresolved=following.age)
        return following

    def record(self, path, prefix, raw, event, mass):
        require(raw[0] == prefix.raw + 1 and raw[1] == prefix.age + 1 and 0 <= raw[3] <= prefix.width,
                "A monitored physical prefix skips a raw clock, accepted clock, or held/fresh name")
        ahead = prefix.advance(raw, event, mass)
        return self.score(path, prefix, ahead, event) if self.in_window(prefix) and event is not None else ahead

    def finish(self, kind, leaves):
        terminal = ZERO
        lower = upper = ZERO
        rows = []
        for path, reason, candidate in leaves:
            censored = self.in_window(candidate)
            if kind == "native":
                require(not censored, "An ordinary native trial did not reach either registered cap")
            verified = candidate.first_hit is not None
            possible = verified or censored or candidate.first_unresolved is not None
            terminal += candidate.mass
            lower += candidate.mass * verified
            upper += candidate.mass * possible
            rows.append({"path": path, "reason": reason, "terminal_raw": candidate.raw, "terminal_accepted": candidate.age,
                         "target_first_verified": candidate.first_hit,
                         "target_first_unresolved": candidate.first_unresolved,
                         "earlier_observation_censor": censored,
                         "verified": verified, "possible": possible, "terminal_mass": ratio(candidate.mass)})
        return {"mode": kind, "accepted_cap": self.accepted_cap, "raw_cap": self.raw_cap,
                "analytic_bound": 1, "terminal_mass": ratio(terminal), "verified_mass": ratio(lower),
                "possible_mass": ratio(upper), "eligible_birth_counts": dict(self.activity),
                "distinct_classified_prefixes": len(self.results), "seconds_at_observer": self.read_seconds,
                "terminal_rows": rows, "accepted_birth_reads": self.results}


def native(base, tape, evaluate, limits):
    monitor = Reading(base, evaluate, limits, tape["accepted_cap"], tape["raw_cap"])
    live = Prefix()
    accepted = iter(tape["accepted_events"])
    for raw in tape["raw"]:
        event = next(accepted) if raw[5] == "accepted" else None
        live = monitor.record("root", live, raw, event, ONE)
    require(next(accepted, None) is None and live.age == tape["accepted_count"] and live.raw == tape["raw_count"],
            "The ordinary observer changed the frozen physical tape")
    return monitor.finish("native", [("root", tape["terminal_clock"], live)])


def archived(body, evaluate, limits, accepted_cap, raw_cap):
    """Keep legacy clones/weights and right-censor unrelated legacy stops."""
    monitor = Reading(body["real_start"], evaluate, limits, accepted_cap, raw_cap)
    ready, closed = {}, []
    paths = {"root": Prefix()}
    for row in body["ledger"]:
        kind = row["kind"]
        if kind == "resample":
            total = sum((ready[p["path"]].mass for p in row["parent_masses"]), ZERO)
            require(total == weight(row["ready_mass"]), "The old ready pool has a different mass")
            for child in row["children"]:
                path = child["child"]
                require(path not in paths and weight(child["mass"]) == total / len(row["children"]),
                        "An old clone did not inherit the registered ready pool")
                paths[path] = replace(ready[child["parent"]], mass=weight(child["mass"]))
            for parent in row["parent_masses"]:
                ready.pop(parent["path"])
            continue
        path = row["path"]
        state = paths[path]
        if kind == "raw":
            require(state.mass == weight(row["prior_mass"]) and state.mass * weight(row["multiplier"]) == weight(row["mass"]),
                    "One retained trajectory changed the chosen-offer importance multiplier")
            paths[path] = monitor.record(path, state, row["raw"], row["accepted_event"], weight(row["mass"]))
        elif kind == "stratify":
            require((row["birth"], row["raw_before"], weight(row["mass"])) == (state.age, state.raw, state.mass),
                    "An old split was moved from its actual logged predecessor")
            paths.pop(path)
            require(sum((weight(c["fraction"]) for c in row["children"]), ZERO) == 1, "The old split omits a complement")
            for child in row["children"]:
                paths[child["path"]] = replace(state, mass=state.mass * weight(child["fraction"]))
        elif kind in ("stop", "first_hit"):
            paths.pop(path)
            birth, raw = (row["birth"], row["raw_clock"]) if kind == "stop" else (row["mark"]["birth"], row["raw_clock"])
            require((birth, raw, weight(row["mass"])) == (state.age, state.raw, state.mass),
                    "An earlier unrelated terminal is attached to another real trajectory")
            if kind == "first_hit" and row["ready_for_next"]:
                ready[path] = state
            else:
                why = row["reason"] if kind == "stop" else "legacy_mark/" + row["terminal_reason"]
                closed.append((path, why, state))
        else:
            require(kind in ("initial_probe_panel", "prospective_menu_readout", "guidance_budget_exhausted"),
                    "The archived observation includes an unseen event type")
    require(not paths and not ready and closed, "One archival branch still awaits terminal accounting")
    out = monitor.finish("archive", closed)
    bound = 1 if body["bias"] == "stratified" else 16
    require(0 <= weight(out["verified_mass"]) <= weight(out["possible_mass"]) <= weight(out["terminal_mass"]) <= bound,
            "The archive lost the terminal family mass bound")
    require(bound != 1 or weight(out["terminal_mass"]) == 1, "The split archive must preserve unit terminal mass")
    return out | {"analytic_bound": bound, "earlier_archive_bias": body["bias"]}
