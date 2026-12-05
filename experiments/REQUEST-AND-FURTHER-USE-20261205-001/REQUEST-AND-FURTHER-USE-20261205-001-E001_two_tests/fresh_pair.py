"""Matched held-pair payments for keeping or replacing the archived birth 51."""

from contextlib import ExitStack
from itertools import combinations, product

from branches import BIRTH_OFFSET
from request import actual


deep = actual.deep
read = deep.read
require = read.require

Q0 = (0, 3, 8, 15)
R = (0, 3, 32, 15)
R_EXCLUDED = ("0010", "1101")
N51, N51_PAYER = (7, 19, 32), (7, 19)
P, Q = 40, 41
PRIVATE = {P, Q}
NULL = (32, P, Q)
ARMS = ("true", "null")


def _map(names):
    return deep.mapped(names, P)


def _real_pairs(roster):
    return {pair for law in roster for pair in combinations(law, 2) if PRIVATE.isdisjoint(pair)}


def _donors(roster, pair):
    return [i for i, law in enumerate(roster) if all(v in law for v in pair)]


def _blocked(axes, words):
    return [tuple(-lit for lit in read.literals(axes, word)) for word in words]


class Control:
    """Select at birth 51, then retain each later real write on its drawn pair.

    Pass the mapping from ``branches.origin()`` to the constructor. ``advance``
    takes the real knot and its accepted offer, including ``absolute_birth``,
    and returns the two payment dispositions at that birth. Each arm stops at
    its first refusal. ``summary`` includes the selection and the gate receipts.
    ``compare`` queries signed real words at the latest lawful endpoint.
    """

    def __init__(self, origin):
        donor, births = read.laws_of(origin["donor"]), read.laws_of(origin["births"])
        self.physical = read.laws_of(origin["stage"])
        self.origin_index = len(self.physical) - 1
        self.age = BIRTH_OFFSET
        self.last_raw_draw = 0
        self.book = deep.paid.GateBook()
        self.first_refusal = dict.fromkeys(ARMS)
        self.steps = []
        self.selection = None
        self.attempts = []
        self.stages = {}

        event = origin["events"][-1]
        before = self.physical[:-1]
        self.roles = {"Q0": Q0, "R": R, "D": donor[5], "J": births[15],
                      "M": births[21], "K": births[29], "N51": births[-1]}
        require(len(births) == len(origin["events"]) == BIRTH_OFFSET and self.physical == donor + births
                and read.stamp(self.physical) == origin["reference"]["stage_sha256"] == event["stage_sha256"]
                and (self.roles["D"], self.roles["J"], self.roles["M"], self.roles["K"], births[-1])
                == ((2, 9, 22), (7, 15, 30), (13, 23, 30), (12, 23, 30), N51)
                and event["birth"] == BIRTH_OFFSET and tuple(event["knot"]) == N51
                and tuple(event["held_pair"]) == N51_PAYER
                and event["payer_roster_indices"] == _donors(before, N51_PAYER)
                and set().union(*before) == set(range(P)), "The fixed physical prefix for the birth-51 control differs")

        self.initial_gate = self.book.check(before)
        require(self.initial_gate["passes"], "The physical stage at birth 50 fails the whole-stage gate")
        used = set().union(*self.roles.values())
        self.eligible_pairs = sorted({pair for law in before for pair in combinations(law, 2)
                                      if pair[-1] < 27 and used.isdisjoint(pair)})
        for a, b in self.eligible_pairs:
            self._try(before, a, b)
            if self.selection:
                break

    def _try(self, before, a, b):
        shared = ((a, b, P), (a, P, Q))
        pairs = ((a, b), (a, P))
        prefix = before
        trial = {"pair": (a, b), "shared_steps": [], "arms": {}, "passes": False}
        self.attempts.append(trial)
        for width, (law, payer) in enumerate(zip(shared, pairs, strict=True), P):
            row = deep.paid_step(self.book, prefix, law, width, payer, "introduce_private_distinction")
            trial["shared_steps"].append(row)
            if not row["passes"]:
                return
            prefix += (law,)

        final = {"true": (N51, N51_PAYER), "null": (NULL, (P, Q))}
        for arm, (law, payer) in final.items():
            trial["arms"][arm] = deep.paid_step(self.book, prefix, law, Q + 1, payer, arm)
        if not all(row["passes"] for row in trial["arms"].values()):
            return

        self.selection = {"pair": (a, b), "shared_laws": shared, "shared_payers": pairs,
                          "final_writes": final, "private_names": (P, Q),
                          "lift": {"complement_of": {P: a, Q: 32}, "real_shift_boundary": P, "real_shift": 2}}
        for label, (law, _) in final.items():
            self.stages[label] = prefix + (law,)
            public = self._public(label)
            self._verify_projection(label)
            require(_real_pairs(public) == _real_pairs(self.stages[label]),
                    "The private writes give the control a new real paying pair")

        for bits in product((0, 1), repeat=3):
            state = sum(bit << v for v, bit in zip((a, b, 32), bits, strict=True))
            lifted = self._lift(state)
            require(deep.real_projection(lifted, P) == state and deep.law_holds(lifted, shared + (NULL,)),
                    "The lift fails to extend an assignment of the three real distinctions")
        self.selection["local_lift_words_checked"] = 8
        trial["passes"] = True

    def _public(self, label):
        if label == "true":
            return self.physical
        return self.physical[:self.origin_index] + self.physical[self.origin_index + 1:]

    def _lift(self, state):
        return deep.lift(state, self.selection["pair"][0], 32, P)

    def _verify_projection(self, label):
        """The retained real knots project exactly. The fixed lift fills every private knot."""
        public, paid = self._public(label), self.stages[label]
        shared = self.selection["shared_laws"]
        private_laws = shared if label == "true" else shared + (NULL,)
        require(tuple(law for law in paid if PRIVATE.isdisjoint(law)) == tuple(map(_map, public))
                and tuple(law for law in paid if not PRIVATE.isdisjoint(law)) == private_laws,
                "A paid arm no longer has its prescribed real roster and private writes")

    def _advance_arm(self, label, law, payer, width):
        if label not in self.stages:
            return {"status": "no_qualified_pair", "passes": False}
        if self.first_refusal[label] is not None:
            return {"status": "already_refused", "passes": False,
                    "first_refusal_birth": self.first_refusal[label]["birth"]}

        public = _map(payer)
        prefix = self.stages[label]
        real_donor_laws = [knot for knot in prefix if PRIVATE.isdisjoint(knot) and all(v in knot for v in public)]
        row = {"birth": self.age, "physical_knot": law, "drawn_real_pair": payer, "real_donor_laws": real_donor_laws,
               **deep.paid_step(self.book, prefix, _map(law), width + 2, public, "retain_real_write")}
        require(bool(real_donor_laws) == (row["funding"]["chosen"] == public),
                "The private writes change the availability of the drawn real pair")
        if row["passes"]:
            self.stages[label] += (_map(law),)
            self._verify_projection(label)
        else:
            self.first_refusal[label] = row
        return row

    def advance(self, law, event):
        """Keep the next physical offer and stop each paid arm at its first refusal."""
        law, payer = tuple(law), tuple(event["held_pair"])
        age = self.age + 1
        width = max(map(max, self.physical)) + 1
        stage = self.physical + (law,)
        donors = _donors(self.physical, payer)
        require(event["absolute_birth"] == age and event["birth"] == age - BIRTH_OFFSET
                and event["verdict"] == "accepted" and tuple(event["knot"]) == law
                and tuple(sorted((*payer, event["third"]))) == law and event["third"] <= width
                and event["raw_draw"] > self.last_raw_draw and event["stage_sha256"] == read.stamp(stage)
                and law not in self.physical and donors and event["payer_roster_indices"] == donors,
                "The retained write differs from the accepted physical offer")
        self.physical, self.age, self.last_raw_draw = stage, age, event["raw_draw"]
        arms = {label: self._advance_arm(label, law, payer, width) for label in ARMS}
        row = {"birth": age, "arms": arms, "both_arms_lawful": all(arm["passes"] for arm in arms.values())}
        self.steps.append(row)
        return row

    def _signed(self, label, axes, values, r_axes, r_words):
        raw, paid = self._public(label), self.stages[label]
        mapped_axes, mapped_r = _map(axes), _map(r_axes)
        panels = {}
        for mode, excluded in (("raw", ()), ("with_R_reimposed", r_words)):
            with ExitStack() as stack:
                left = read.Projection(stack, raw, deep.names_mask(raw), _blocked(r_axes, excluded))
                right = read.Projection(stack, paid, deep.names_mask(paid), _blocked(mapped_r, excluded))
                panels[mode] = {}
                for value in values:
                    physical, augmented = left.read(axes, value), right.read(mapped_axes, value)
                    require((physical is None) == (augmented is None), "A paid arm changes a signed real projection")
                    if physical is None:
                        panels[mode][value] = None
                        continue
                    lift = self._lift(physical)
                    projection = deep.real_projection(augmented, P)
                    require(deep.real_projection(lift, P) == physical and deep.law_holds(lift, paid)
                            and deep.law_holds(projection, raw) and read.bits(projection, axes) == value
                            and all(read.bits(state, r_axes) not in excluded for state in (physical, projection)),
                            "A signed state fails the real projection, its canonical lift, or the R exclusions")
                    panels[mode][value] = {"physical_state_hex": hex(physical), "canonical_paid_lift_hex": hex(lift),
                                           "paid_state_hex": hex(augmented), "projected_paid_state_hex": hex(projection)}
        return {"projection_equivalent": True, "modes": panels}

    def compare(self, axes, loss_words, blocked_R=(R, R_EXCLUDED)):
        """Read both signed losses, with and without the nominated R words blocked.

        ``axes`` and the axes in ``blocked_R`` use real distinction names.
        Each live arm returns exact SAT witnesses against its real reference.
        A stopped arm has no current endpoint and returns ``None``.
        """
        axes, values = tuple(axes), tuple(loss_words)
        r_axes, r_words = map(tuple, blocked_R)
        require(len(values) == 2 and values[0].translate(read.FLIP) == values[1]
                and all(len(value) == len(axes) and set(value) <= {"0", "1"} for value in values)
                and len(set(axes)) == len(axes) and set(axes) <= set().union(*self.physical)
                and (r_axes, r_words) == (R, R_EXCLUDED), "The endpoint loss or fixed R exclusion differs")
        arms = {label: self._signed(label, axes, values, r_axes, r_words) if self._alive(label) else None
                for label in ARMS}
        true, null = arms["true"], arms["null"]
        both_alive = true is not None and null is not None
        true_excludes = true is not None and not any(true["modes"]["raw"].values())
        both_restore = null is not None and all(null["modes"]["raw"].values())
        exclusive = both_restore and not any(null["modes"]["with_R_reimposed"].values())
        return {"birth": self.age, "axes": axes, "loss_words": values, "arms": arms,
                "both_arms_lawful": both_alive, "true_excludes": true_excludes,
                "both_restore": both_restore, "exclusive_via_R": exclusive,
                "passes": both_alive and true_excludes and exclusive}

    def _alive(self, label):
        return label in self.stages and self.first_refusal[label] is None

    def summary(self):
        """Return the selection, each arm's refusal or current receipt, and the gate certificates."""
        return {"birth": self.age, "roles": self.roles, "eligible_pairs": self.eligible_pairs,
                "attempts": self.attempts, "selection": self.selection, "stage_50_gate": self.initial_gate,
                "arms_lawful": {label: self._alive(label) for label in ARMS}, "first_refusal": self.first_refusal,
                "last_lawful_stage_sha256": {label: read.stamp(stage) for label, stage in self.stages.items()},
                "retained_steps": self.steps, "gate_certificates": self.book.proofs}
