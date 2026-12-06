"""Prospective source selection on a fixed lower layer. No sampler enters a menu."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from copy import deepcopy
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
SOURCE_CAP = 64
FORMATION_CAP = 64


def historical(name, path):
    spec = spec_from_file_location(name, ROOT / "experiments" / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PRIOR = "FROM-UNSELECTED-LAYERS-20261205-001"
MENU = "GROWN-RECURSION-20261205-001B"
legacy = historical("j_formation_predecessor", f"{PRIOR}/{PRIOR}-E001_free/source.py")
logic = historical("j_signed_menu_predecessor", f"{MENU}/{MENU}-E001_free/menu.py")
transfer = legacy.transfer_adapter()
require = legacy.require
Arm = legacy.Arm
stamp = logic.stamp
WORDS = logic.WORDS


def held(roster):
    return {p for knot in roster for p in combinations(knot, 2)}


def on_word(solver, axes, word):
    return solver.solve(assumptions=logic.pins(axes, word))


def read_mask(board, axes):
    return logic.whole_mask(board, axes)


def public_window(core):
    return {"physical": (), "intact": (), "omit_M": (len(core.base) + core.M["birth"] - 1,),
            "omit_D": (core.M["D_index"],), "omit_J": (len(core.base) + core.M["J"] - 1,)}


def without(stage, omit):
    return tuple(law for index, law in enumerate(stage) if index not in omit)


def make_panels(axes, new_name):
    for slot in range(4):
        yield slot, axes[:slot] + (new_name,) + axes[slot + 1:]


def allowed_source_word(qwords, target, slot):
    matches = [word for word in qwords if word[:slot] + word[slot + 1:] == target[:slot] + target[slot + 1:]]
    return matches[0] if len(matches) == 1 else None


def options_on_prefix(source, counts):
    """Every successful old closing law occurs in the intersection of three forced-name sets.

    In the physical sector a new NAE law removes a word only if all three operands
    always equal the holder. The same is required in either deletion sector after
    just Q is reinstated. In each unrestricted deletion at least one mixed state
    must remain. Three unchanged original coordinates align the two signs uniquely.
    """
    stage, width, q, qwords = source.stage, source.width, source.Q, source.qwords
    possible = defaultdict(set)
    with ExitStack() as work:
        physical = logic.solver(work, stage)
        bare = {label: without(stage, source.cuts[label]) for label in ("omit_D", "omit_J")}
        reopen = {label: logic.solver(work, raw) for label, raw in bare.items()}
        if any(not on_word(board, q, word) for board in reopen.values() for word in qwords):
            counts["irreversible_Q_closure"] = 1
            return possible
        blockers = [tuple(-v for v in logic.pins(q, word)) for word in qwords]
        reinstated = [work.enter_context(Minisat22(bootstrap_with=logic.cnf(raw) + blockers))
                      for raw in bare.values()]
        existing = set(stage)
        for h in sorted(source.born):
            for slot, axes in make_panels(q, h):
                counts["holder_slot_panels"] += 1
                if read_mask(physical, axes) != 65535:
                    continue
                for bit in "01":
                    word = logic.at(qwords[0], slot, bit)
                    given = logic.pins(axes, word)
                    co_operands = set(logic.forced_names(physical, axes, word, slot, width))
                    for board in reinstated:
                        if len(co_operands) < 2:
                            break
                        if board.solve(assumptions=given):
                            co_operands.intersection_update(logic.forced_names(board, axes, word, slot, width))
                    for a, b in combinations(sorted(co_operands), 2):
                        law = tuple(sorted((a, b, h)))
                        if law in existing or not any(pair in source.pairs for pair in combinations(law, 2)):
                            continue
                        counts["forced_law_readings"] += 1
                        opposite = logic.flip(bit)
                        if not all(any(board.solve(assumptions=given + (logic.lit(v, opposite),))
                                       for v in (a, b)) for board in reopen.values()):
                            continue
                        possible[law].add((h, slot, min(word, logic.flip(word))))
    return possible


def exact_losses(source, law, possible=None, *, full=False, prior_cache=None):
    """Exact physical tables, deletion/reinstatement, and complete-original siblings."""
    stage = source.stage
    if prior_cache is None:
        prior_cache = {}
    raw = {role: without(stage, source.cuts[role]) + (law,) for role in ("omit_D", "omit_J")}
    blockers = [tuple(-v for v in logic.pins(source.Q, w)) for w in source.qwords]
    targets = [(h, slot, axes) for h in sorted(set(law) & source.born.keys())
               for slot, axes in make_panels(source.Q, h)]
    if possible is not None:
        allowed = {(h, slot) for h, slot, _ in possible}
        targets = [row for row in targets if row[:2] in allowed]
    if not targets or max(law) == source.width:
        return len(targets), []
    result = []
    with ExitStack() as stack:
        before, after = (logic.solver(stack, row) for row in (stage, stage + (law,)))
        cuts = {role: logic.solver(stack, row) for role, row in raw.items()}
        blocked = {role: stack.enter_context(Minisat22(bootstrap_with=logic.cnf(row) + blockers))
                   for role, row in raw.items()}
        for h, slot, axes in targets:
            cache_key = ("before", axes)
            if cache_key not in prior_cache:
                prior_cache[cache_key] = read_mask(before, axes)
            if prior_cache[cache_key] != 65535:
                continue
            mask = read_mask(after, axes)
            if mask.bit_count() != 14:
                continue
            words = tuple(word for index, word in enumerate(WORDS) if not mask & (1 << index))
            require(words[1] == logic.flip(words[0]), "Unsigned NAE loss")
            if possible is not None and (h, slot, words[0]) not in possible:
                continue
            signed = {}
            for word in words:
                aligned = allowed_source_word(source.qwords, word, slot)
                units = logic.pins(axes, word)
                returning = {}
                for role in cuts:
                    open_here = cuts[role].solve(assumptions=units)
                    state = logic.model(cuts[role]) if open_here else None
                    bypass = blocked[role].solve(assumptions=units)
                    returning[role] = {"restores": open_here, "bypass": bypass,
                                       "only_Q": open_here and not bypass and aligned is not None}
                    if full:
                        returning[role].update(state=None if state is None else hex(state),
                                               bypass_state=hex(logic.model(blocked[role])) if bypass else None)
                    if returning[role]["only_Q"]:
                        require(legacy.read.bits(state, source.Q) == aligned,
                                "A returning signed state violates the three-coordinate alignment")
                sibling = logic.at(word, slot, logic.flip(word[slot]))
                flip_key = ("only_holder_flip", axes, word)
                if flip_key not in prior_cache:
                    prior_cache[flip_key] = all(
                        not before.solve(assumptions=units + logic.pins(k, logic.at(z*3, k.index(h), logic.flip(z))))
                        for k in stage if h in k for z in "01")
                solo = prior_cache[flip_key]
                if full:
                    cohort = legacy.read.support_counts(stage, stage + (law,), (1 << source.width) - 1,
                                                         axes, word, slot)
                    survives = cohort["all_supports_survive"]
                elif solo:
                    # The closing law is monochrome on every lost-word state.
                    # Flipping h therefore satisfies it while preserving every old law.
                    survives = True
                    cohort = {"proof": "uniform_single_holder_flip"}
                else:
                    key = ("support", axes, word)
                    if key not in prior_cache:
                        prior_cache[key] = logic.projected(stage, units)
                    origins = prior_cache[key]
                    survives = all(after.solve(assumptions=logic.original_pins(u) + logic.pins(axes, sibling))
                                   for u in origins)
                    cohort = {"proof": "complete_original_assignments", "count": len(origins), "sha256": stamp(origins)}
                signed[word] = {"Q_word": aligned, "cuts": returning, "all_siblings": survives, "cohort": cohort}
            result.append({"holder": h, "holder_birth": source.born[h], "slot": slot, "axes": axes,
                           "words": words, "before_mask": 65535, "after_mask": mask, "signed": signed,
                           "all_siblings": all(z["all_siblings"] for z in signed.values()),
                           "only_Q": all(c["only_Q"] for z in signed.values() for c in z["cuts"].values())})
    return len(targets), result


def local_fork(source, law, payer, panel, gate, *, full=False):
    """Matched fresh true/neutral forks on held original anchors, chosen without a later read."""
    n, stage = source.width, source.stage
    third, = set(law) - set(payer)
    excluded = set(source.Q) | set(panel["axes"]) | set(law)
    for role in ("omit_D", "omit_M", "omit_J"):
        excluded.update(stage[source.cuts[role][0]])
    anchors = sorted(p for p in source.pairs if p[1] < 27 and excluded.isdisjoint(p))
    failures = []
    for rank, (a, b) in enumerate(anchors, 1):
        context = stage
        paid = {}
        steps = (("first", (a,b,n), (a,b)), ("second", (a,n,n+1), (a,n)),
                 ("true", law, payer), ("neutral", (third,n,n+1), (n,n+1)))
        for role, knot, pair in steps:
            require(knot not in context and any(set(pair) < set(k) for k in context),
                    "A declared private sponsor has no donor")
            check = gate.check(context + (knot,))
            if not check["passes"]:
                failures.append({"rank": rank, "anchors": (a,b), "at": role, **check})
                break
            paid[role] = check
            if role in ("first", "second"):
                context += (knot,)
        else:
            selection = {"rank": rank, "anchors": (a,b), "private_names": (n,n+1), "true_knot": law,
                         "null_knot": (third,n,n+1), "drawn_third": third}
            result = {"passes": True, "selection": selection, "eligible_count": len(anchors),
                      "stage_keys": {role: check["gate_key"] for role, check in paid.items()}}
            if full:
                result["failures"] = failures
                result["steps"] = paid
                private = ((n,a,1),(n+1,third,1))
                layouts = {"bare_R": Arm("bare_R", stage, (), ()),
                           "fresh_true": Arm("fresh_true", context + (law,), ((n,2),), private),
                           "fresh_null": Arm("fresh_null", context + ((third,n,n+1),), ((n,2),), private)}
                result["layouts"] = {role: arm.export() for role,arm in layouts.items()}
                result["projection"] = {role: transfer.layout_proof(arm, stage+(law,), stage+(law,) if role=="fresh_true" else stage)
                                        for role,arm in layouts.items()}
            return result
    return {"passes": False, "status": "no_lawful_local_anchors", "eligible_count": len(anchors),
            "attempts_sha256": stamp(failures), "failures": failures if full else []}


class Source:
    """Watch one actual history through its first qualifying source. No lookahead."""

    def __init__(self, base, *, historical_actual_only=False, archived_window=None):
        self.core = legacy.Source(base)
        self.historical_actual_only = historical_actual_only
        require(archived_window is None or historical_actual_only and archived_window == 81,
                "Only the documented M18-to-99 historical calibration can extend the normal window")
        self.window = FORMATION_CAP if archived_window is None else archived_window
        self.born = {}
        self.R = None
        self.actual = []
        self.issued = []
        self._origin = None
        self._clear_prefix()

    def _clear_prefix(self):
        self._menu = None
        self._proofs = None
        self._routes = {}
        self._checked_layouts = set()
        self._pairs = None
        self._bare_D_pairs = None

    @property
    def M(self):
        return self.core.M

    @property
    def phase(self):
        return "enrolled" if self.R else "R" if self.M else "M"

    @property
    def age(self):
        return len(self.core.births)

    @property
    def stage(self):
        return self.core.stage

    @property
    def width(self):
        return legacy.width(self.stage)

    @property
    def Q(self):
        return tuple(self.M["Q"])

    @property
    def qwords(self):
        return tuple(self.M["Q_words"])

    @property
    def cuts(self):
        return public_window(self.core)

    @property
    def pairs(self):
        if self._pairs is None:
            self._pairs = held(self.stage)
        return self._pairs

    @property
    def book(self):
        if self._proofs is None:
            self._proofs = logic.gate_book()
        return self._proofs

    def route(self, payer):
        core = self.core
        if core.request_seen is not None:
            return tuple(core.request_seen["payer"])
        if self._bare_D_pairs is None:
            self._bare_D_pairs = held(without(self.stage, self.cuts["omit_D"]))
        return None if payer in self._bare_D_pairs else payer

    def arms(self, demand):
        """Before the next write, construct exactly the source-history version selected by its real payer."""
        if demand in self._routes:
            return self._routes[demand]
        core = self.core
        result = {"physical": Arm("physical", self.stage, (), ())}
        failed = []
        state = core.switches.after["paid"]
        for name, label in (("intact","keep_M_K"), ("omit_M","omit_M"), ("omit_D","omit_D"), ("omit_J","omit_J")):
            if name == "omit_D" and demand is not None:
                continue
            if state[label] is None:
                failed.append({"role": name, "reason": "previous_chronological_failure",
                               "birth": core.switches.first_failure[label]["birth"]})
                continue
            if name == "omit_J":
                g = core.introducing.g
                result[name] = Arm(name, state[label], ((g,1),), ((g,core.founder["founder_payer"][0],1),))
            else:
                result[name] = legacy.request.baseline_arm(name, state[label], core.prepared["context"])
        if demand is not None:
            live = core.shadows.get(demand, {})
            for name in ("requested_intact", "omit_D"):
                if name not in live or live[name].first_failure:
                    failure = live.get(name).first_failure if name in live else None
                    failed.append({"role": name, "reason": "request_comparison_unavailable", "request": demand,
                                   "birth": failure["birth"] if failure else self.M["birth"]})
                else:
                    result[name] = live[name]
        self._routes[demand] = (result, failed)
        return result, failed

    def paid(self, law, payer, panels, *, full=False):
        """The same physical spelling selects the demand route and pays every incoming real arm."""
        demand = self.route(payer)
        arms, failures = self.arms(demand)
        if failures:
            return [], {"status": "previous_payment_failure", "details": failures}
        if demand not in self._checked_layouts:
            cuts = {role: self.cuts.get(role, ()) for role in arms}
            logic.verify_maps(self.stage, cuts, arms, self.width)
            self._checked_layouts.add(demand)
        valid, witness = logic.paid_spelling(law, payer, tuple(arms), arms, self.book, {})
        if not valid:
            return [], witness
        wins, rejected = [], []
        for panel in panels:
            fork = local_fork(self, law, payer, panel, self.book, full=full)
            if not fork["passes"]:
                rejected.append((panel["holder"], panel["slot"], fork))
                continue
            row = {"holder": panel["holder"], "holder_birth": panel["holder_birth"], "slot": panel["slot"],
                   "axes": panel["axes"], "words": panel["words"], "local": fork,
                   "D_route": demand, "paid": witness}
            if full:
                row["signed"] = panel["signed"]
            wins.append(row)
        return wins, {"status": "no_local_match", "panels": rejected} if not wins else None

    def menu(self):
        if self._menu is not None:
            return self._menu
        require(self.phase == "R" and self.age < self.M["birth"] + self.window,
                "A formation menu is only defined in its fixed post-M window")
        counts = Counter()
        receipt = {"phase": "R", "before_birth": self.age, "current_birth": self.age, "next_birth": self.age+1,
                   "source_birth": self.M["birth"], "pre_stage_sha256": stamp(self.stage),
                   "Q": self.Q, "Q_words": self.qwords, "postmark_holders": tuple(sorted(self.born)),
                   "distinct_held_pairs": len(self.pairs), "width": self.width,
                   "old_payable_aliases": len(self.pairs)*(self.width-2)-3*len(self.stage),
                   "qualified": [], "qualified_spellings": 0, "exact_raw_mass": [0,1],
                   "refused_signed_spellings": [], "pure_signed": [], "counts": {}}
        core = self.core
        receipt["ancestral_funding"] = {
            "baseline_first_failure": {label: row["birth"] for label, row in core.switches.first_failure.items()
                                       if label in ("keep_M_K","omit_M","omit_D","omit_J")},
            "D_requested_pair": core.request_seen["payer"] if core.request_seen else None,
            "first_D_request_birth": core.request_seen["birth"] if core.request_seen else None,
            "D_supplement_ready": {",".join(map(str,p)): bool(arms) and
                                   all(arm.first_failure is None for arm in arms.values())
                                   for p, arms in core.shadows.items()},
        }
        fixed_failures = [name for name in ("keep_M_K", "omit_M", "omit_J") if name in core.switches.first_failure]
        if core.request_seen is not None:
            _, errors = self.arms(tuple(core.request_seen["payer"]))
            fixed_failures += [x["role"] for x in errors]
        closed_signs = sorted(set(core.first_Q_closures) & {"omit_D","omit_J"})
        if fixed_failures or closed_signs:
            receipt["permanent_zero"] = {"failed_fixed_roles": sorted(set(fixed_failures)),
                                         "closed_signed_Q_roles": closed_signs}
        elif self.born:
            viable = options_on_prefix(self, counts)
            if counts["irreversible_Q_closure"]:
                receipt["permanent_zero"] = {"closed_signed_Q_roles": True}
            counts["structural_knots"] = len(viable)
            prior_cache = {}
            for law, possible in sorted(viable.items()):
                _, rows = exact_losses(self, law, possible, prior_cache=prior_cache)
                panels = [row for row in rows if row["all_siblings"] and row["only_Q"]]
                if not panels:
                    continue
                receipt["pure_signed"].append({"knot": law, "panels": [
                    {"holder": row["holder"], "slot": row["slot"], "axes": row["axes"], "words": row["words"]}
                    for row in panels]})
                for payer in combinations(law,2):
                    if payer not in self.pairs:
                        continue
                    wins, refusal = self.paid(law, payer, panels)
                    if wins:
                        summaries = [{**{k:v for k,v in w.items() if k not in ("paid","local")},
                                      "anchors": w["local"]["selection"]["anchors"],
                                      "anchor_rank": w["local"]["selection"]["rank"]} for w in wins]
                        third, = set(law) - set(payer)
                        receipt["qualified"].append({"knot": law, "payer": payer, "third": third,
                                                     **summaries[0], "panels": summaries})
                    else:
                        receipt["refused_signed_spellings"].append({"knot": law, "payer": payer, **refusal})
        qualified = len(receipt["qualified"])
        mass = Fraction(9*qualified, 10*len(self.pairs)*self.width)
        counts["pure_signed_readings"] = sum(len(x["panels"]) for x in receipt["pure_signed"])
        counts["qualified_reading_spellings"] = sum(len(x["panels"]) for x in receipt["qualified"])
        counts["gate_certificates"] = len(self._proofs.proofs) if self._proofs else 0
        receipt.update(counts=dict(counts), qualified_spellings=qualified, exact_raw_mass=[mass.numerator,mass.denominator])
        receipt["menu_sha256"] = stamp(receipt)
        self._menu = receipt
        self.issued.append({"age": self.age, "sha256": receipt["menu_sha256"], "qualified_spellings": qualified,
                            "exact_raw_mass": receipt["exact_raw_mass"], "permanent_zero": receipt.get("permanent_zero")})
        return receipt

    def prove_accepted(self, knot, payer):
        """Check the actual old write independently of structural enumeration, also after payment stops."""
        law, pair = tuple(knot), tuple(payer)
        require(self.phase == "R" and pair in self.pairs and set(pair) < set(law) and law not in self.stage,
                "Invalid realized formation write")
        proofs = {}
        panel_count, rows = exact_losses(self, law, full=True, prior_cache=proofs)
        panels = [row for row in rows if row["all_siblings"] and row["only_Q"]]
        wins, refusal = self.paid(law,pair,panels,full=True) if panels else ([], None)
        return {"panels": panel_count, "exact": len(rows), "candidates": rows, "qualified": wins, "refusal": refusal}

    def observe(self, birth, knot, stage, *, offer):
        law, stage = tuple(knot), legacy.read.laws_of(stage)
        require(self.R is None and birth == self.age+1, "The actual source history passed its stop")
        if self.M is None:
            require(birth <= SOURCE_CAP, "Initial source enrollment exceeded its cap")
            return self.core.observe(birth,law,stage,offer=offer)
        require(birth <= self.M["birth"]+self.window, "The source mark window exceeded its cap")
        previous, width = self.stage, self.width
        payer = legacy.validate_accepted(previous,law,stage,offer,birth)
        require(self.historical_actual_only or self._menu is not None,
                "The prospective formation menu must be issued before this draw")
        observed = self.prove_accepted(law,payer)
        wins = observed.pop("qualified")
        if self._menu is not None:
            spelling = next((row for row in self._menu["qualified"] if row["knot"]==law and row["payer"]==payer),None)
            key = lambda row: (tuple(row["axes"]),tuple(row["words"]),row["holder"],row["slot"])
            require(sorted(map(key,wins)) == sorted(map(key,spelling["panels"] if spelling else ())),
                    "Independent scored actual panels and the pre-offer menu differ")
        best = min(wins,key=lambda row:(row["holder"],row["slot"],row["words"][0])) if wins else None
        if best is not None:
            gate_keys = {row["gate_key"] for row in best["paid"].values()}
            gate_keys.update(best["local"]["stage_keys"].values())
            gate_keys.update(row["gate_key"] for row in best["local"]["failures"])
            observed["selected_gate_proofs"] = {key: self.book.proofs[key] for key in sorted(gate_keys)}
        route = self.route(payer)
        self.core.stage = stage
        self.core.births.append(law)
        self.core.events.append(deepcopy(offer))
        self.core._advance_ancestry(birth,law,payer,previous,offer)
        require((tuple(self.core.request_seen["payer"]) if self.core.request_seen else None) == route,
                "The hypothetical spelling and the physical chronology selected different D arms")
        self._clear_prefix()
        if max(law)==width:
            self.born[width]=birth
        observed.update(birth=birth,knot=law,payer=payer,third=offer["third"],mark=None)
        if best is not None:
            self._enroll(best,law,payer,offer,birth,route,observed)
        self.actual.append(observed)
        return self.R

    def _enroll(self, best, law, payer, offer, birth, route, observed):
        arms, failed = self.arms(route)
        require(not failed, "A pre-offer qualified mark lost its actual chronological setup")
        cuts = {name: self.cuts.get(name,()) for name in arms}
        for name, arm in arms.items():
            require(stamp(arm.stage) == best["paid"][name]["after_sha256"],
                    "A paid mark's actual and pre-offer append orders differ")
        local = best["local"]
        layouts = {name: arm.export() for name,arm in arms.items()} | local["layouts"]
        index = len(self.stage)-1
        cuts.update(bare_R=(index,), fresh_true=(), fresh_null=(index,))
        for role, layout in layouts.items():
            arm = Arm(role, **layout)
            transfer.layout_proof(arm,self.stage,without(self.stage,cuts[role]))
        aligned = {w: {"R":w,"Q":allowed_source_word(self.qwords,w,best["slot"])} for w in best["words"]}
        config = {"birth": birth,"R":best["axes"],"R_words":best["words"],"Q":self.Q,"Q_words":self.qwords,
                  "N":law,"N_payer":payer,"N_third":offer["third"],"g":best["holder"],"source_holder":best["holder"],
                  "replaced_slot":best["slot"],"alignment":aligned,"M":self.M["birth"],"J":self.M["J"],
                  "D_index":self.M["D_index"],"D":self.core.base[self.M["D_index"]],"base_count":len(self.core.base),
                  "stage_sha256":stamp(self.stage),"frozen_D_route":{"kind":"baseline_lower" if route is None
                    else "first_request_shadow","requested_pair":route,
                    "trigger_birth":self.core.request_seen["birth"] if self.core.request_seen else None}}
        self.R = {"phase":"R","birth":birth,"knot":law,"payer":payer,"third":offer["third"],
                  "holder":best["holder"],"holder_birth":best["holder_birth"],"slot":best["slot"],
                  "axes":best["axes"],"words":best["words"],"stage_sha256":stamp(self.stage)}
        observed["mark"] = self.R
        observed["signed"] = best["signed"]
        matched = {}
        for word, signed in best["signed"].items():
            states = {}
            for role in ("omit_D","omit_J","bare_R","fresh_true","fresh_null"):
                arm = Arm(role, **layouts[role])
                if role in signed["cuts"]:
                    real = int(signed["cuts"][role]["state"],16)
                    expected = word
                else:
                    before = role != "fresh_true"
                    cohort = signed["cohort"]
                    sample = cohort["example_surviving_original"]["before_lost" if before else "after_sibling"]
                    real = int(sample["actual_state_hex"],16)
                    expected = word if before else cohort["sibling_word"]
                paid_state = arm.lift(real)
                require(transfer.deep.law_holds(paid_state,arm.stage)
                        and legacy.read.bits(paid_state,arm.names(range(self.width))) == legacy.read.bits(real,range(self.width))
                        and legacy.read.bits(paid_state,arm.names(best["axes"])) == expected,
                        "A restored complete physical state failed its corresponding paid comparison")
                states[role] = {"real":hex(real),"paid":hex(paid_state),"R_word":expected}
            matched[word] = states
        observed["matched_complete_states"] = matched
        observed["matched_local"] = {k:v for k,v in local.items() if k!="layouts"}
        observed["paid_endpoint"] = best["paid"]
        self._origin = {"birth":birth,"stage":self.stage,"base":self.core.base,"births":tuple(self.core.births),
                        "events":tuple(self.core.events),"configuration":config,"source":config,"cuts":cuts,
                        "paid":layouts,"paid_layouts":layouts,"primary_paid":tuple(layouts),
                        "source_stage_sha256":stamp(self.stage),"marker":self.R,
                        "matched_local":local["selection"]}

    def origin(self):
        require(self.R is not None, "No receiving mark has been enrolled")
        return deepcopy(self._origin)

    def receipts(self):
        return {"M":self.M,"R":self.R,"phase":self.phase,"birth":self.age,"stage_sha256":stamp(self.stage),
                "actual":self.actual,"issued":self.issued,"historical_actual_only":self.historical_actual_only,
                "ancestral":self.core.receipt()}
