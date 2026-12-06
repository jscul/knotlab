"""Check the separating repeat and the eventual source closure on the seventh sealed stream."""

import argparse
from itertools import product

from pysat.solvers import Minisat22

from flip import M, Q, Q_WORDS, helpers, origin, record, require, write_receipt
from reached import FAMILY


SEALED = "c35ee4534c1badeaa9ecb8d5e8bd1fcae1f826d7"
K, LOSS = 46, 94
CUTS = ("M", "MK", "D", "J")
PORTS = {"separating_write_25": (8, 28, 30), "separating_write_38": (1, 28, 29),
         "repeat_46": (4, 13, 29), "loss_94": (14, 38, 40)}


def exact_ports(s, solver, stage, units, ports):
    cells = {}
    for values in product("01", repeat=len(ports)):
        w = "".join(values)
        v = s.state(solver, units + s.pins(ports, w), stage)
        if v is not None:
            cells[w] = hex(v)
    return cells


def source_ports(s, st, additional=()):
    width = max(map(max, st)) + 1
    result = {}
    axes = dict(PORTS)
    axes.update(additional)
    for q in Q_WORDS:
        units = s.pins(Q, q)
        domains = s.projected(st, units)
        row = {"originals": {hex(u): hex(domains[u]) for u in sorted(domains)}, "panels": {}}
        with Minisat22(bootstrap_with=s.cnf(st)) as sol:
            for name, names in axes.items():
                if max(names) < width:
                    row["panels"][name] = exact_ports(s, sol, st, units, names)
        result[q] = row
    a, b = (result[q] for q in Q_WORDS)
    require({hex(s.ORIGINAL_MASK ^ int(u,16)) for u in a["originals"]} == b["originals"].keys(),
            "complement source originals differ")
    for key in a["panels"]:
        require({s.complement(w) for w in a["panels"][key]} == b["panels"][key].keys(), "unequal signed port query")
    return result


def nominated_holders(s, histories):
    names = range(27, max(map(max, histories["intact"])) + 1)
    result = {q: {} for q in Q_WORDS}
    for arm in ("MK", "D", "J"):
        stage = histories[arm]
        with Minisat22(bootstrap_with=s.cnf(stage)) as solver:
            for q in Q_WORDS:
                fixed = s.pins(Q, q)
                for h in names:
                    values = "".join(bit for bit in "01" if s.state(solver, fixed + s.pins((h,), bit), stage) is not None)
                    result[q].setdefault(h, {})[arm] = values
    for h in names:
        for q in Q_WORDS:
            arms = result[q][h]
            arms["shared_bits"] = "".join(sorted(set.intersection(*(set(arms[a]) for a in ("MK", "D", "J")))))
        for arm, vals in result[Q_WORDS[0]][h].items():
            require("".join(sorted(s.complement(vals))) == result[Q_WORDS[1]][h][arm], "candidate signs differ")
    return result


def proof(s, rows, births):
    low, high = Q_WORDS
    wanted = {25: (8,28,30), 29: (14,16,32), 38: (1,28,29), 46: (4,13,29),
              49: (21,25,40), 50: (14,28,30), 63: (8,19,28), 71: (32,36,38),
              84: (10,23,36), 94: (14,38,40)}
    require(all(births[i - 1] == law for i, law in wanted.items()), "changed local law")
    tr = lambda w, sign: set(w if sign == low else [s.complement(x) for x in w])
    def seen(age, arm, q, role):
        return set(rows[age][arm][q]["panels"][role])
    def inputs(age, arm, q):
        return {int(u, 16) for u in rows[age][arm][q]["originals"]}
    for q in (low, high):
        for age in (25, 37):
            require(seen(age,"M",q,"repeat_46") == seen(age,"J",q,"repeat_46") == tr(["110","111"],q),
                    "early post-25 full differences already determined the later repeat")
        for age in (38,45):
            require(seen(age,"M",q,"repeat_46") == tr(["111"],q)
                    and seen(age,"J",q,"repeat_46") == tr(["110","111"],q), "38 did not separate the repeat's operands")
        require(seen(46,"M",q,"repeat_46") == set() and seen(46,"J",q,"repeat_46") == tr(["110"],q),
                "repeat outcome differs")
        src = {0x97ee30, 0x9fee30}
        retained_mk = {0x9fee30}
        retained_d = {0xbfe032}
        if q == high:
            src = {s.ORIGINAL_MASK ^ u for u in src}
            retained_mk = {s.ORIGINAL_MASK ^ u for u in retained_mk}
            retained_d = {s.ORIGINAL_MASK ^ u for u in retained_d}
        require(inputs(46,"J",q) == inputs(46,"MK",q) == inputs(62,"MK",q) == inputs(93,"J",q) == src
                and inputs(63,"MK",q) == inputs(93,"MK",q) == retained_mk, "source-loss timing changed")
        for arm in ("MK", "J"):
            require(seen(49,arm,q,"loss_94") == seen(83,arm,q,"loss_94") == tr(["101","111"],q)
                    and seen(84,arm,q,"loss_94") == seen(93,arm,q,"loss_94") == tr(["111"],q)
                    and not inputs(94,arm,q), "closure signature differs")
            for u in inputs(93,arm,q):
                fixed = s.word(u, (14,16,10,23,21,25))
                require(fixed in tr(["111100"],q), "incompatible source original")
        require(inputs(93,"D",q) == inputs(94,"D",q) == retained_d
                and seen(93,"D",q,"loss_94") == tr(["100","101","110","111"],q)
                and seen(94,"D",q,"loss_94") == tr(["100","101","110"],q), "lower control no longer retains mixed alternatives")
    return wanted


def run():
    refs = {}
    s = helpers(refs)
    base, prefix = origin(s, refs)
    path = FAMILY / "stream-6"
    tape = record(SEALED, path / "N.json", refs)
    source = record(SEALED, path / "source.json.gz", refs)
    stop = record(SEALED, path / "stop.json", refs)
    require(tape["seed"] == stop["seed"] == 202612052383006 and stop["end"] == K + 96 and stop["stop"] == "no_N"
            and source["K"]["birth"] == K and source["counts"]["N_actual_payment_and_Q_live_prefixes"] == 47,
            "different terminal window")
    births = prefix + tuple(map(tuple, tape["births"][:LOSS-M]))
    require(len(births) == LOSS and all(e["absolute_birth"] == i and e["stage_sha256"] == s.digest(base + births[:i])
                for i, e in enumerate(tape["accepted_events"][:LOSS-M], M+1)), "physical prefix hashes disagree")
    index = s.cut_indices(base, LOSS, M, K, 13, 20)
    proof_laws = {"old_32": (14,16,32), "old_40": (21,25,40), "joint_63": (8,19,28),
                  "old_38": (32,36,38), "fixed_36_at_84": (10,23,36)}
    ages = (24, 25, 37, 38, 45, 46, 49, 50, 62, 63, 71, 83, 84, 92, 93, 94)
    raw = {i: s.rosters(base, births[:i], index) for i in ages}
    rows = {i: {arm: source_ports(s, raw[i][arm], proof_laws.items()) for arm in CUTS} for i in ages}
    evidence = proof(s, rows, births)
    holders = {i: nominated_holders(s, raw[i]) for i in (46, 50, 92, 93)}
    require(holders[46]["0110"][28]["shared_bits"] == holders[46]["0110"][29]["shared_bits"] == ""
            and holders[46]["0110"][30]["shared_bits"] == "1" and holders[50]["0110"][30]["shared_bits"] == ""
            and holders[92]["0110"][31]["shared_bits"] == "0" and holders[93]["0110"][31]["shared_bits"] == "",
            "conditional holder predictions differ")
    return {"outcome": SEALED, "group": 6, "Q": Q, "signed_words": Q_WORDS, "K": K, "Q_closed_at": LOSS,
            "joint_and_J_and_D_live_paid_interval": [47, 93], "declared_laws": evidence,
            "source_projections": rows, "common_holder_values": holders, "archives": refs}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    write_receipt("seventh.json", run(), a.write)
