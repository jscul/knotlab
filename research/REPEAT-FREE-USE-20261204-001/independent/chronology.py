"""An independent replay of the raw draws and whole-stage prefix certificates."""

from collections import Counter
from itertools import combinations
from random import Random

from pysat.solvers import Cadical195, Glucose4

from starting_layer import admitted, clauses, exact, names, pins, require, satisfying_state, whole_gate


def check_raw_trace(base,births,seed,rows,refusals):
    """Restore the frozen 0.9-weight stream with no calls past the last accepted draw."""
    held=set(base)
    pairs={pair for k in base for pair in combinations(k,2)}
    known=set(names(base))
    width=max(known)+1
    archive={row["raw_draw"]:row for row in refusals}
    require(len(archive)==len(refusals),"The raw refusal ledger repeats a draw")
    next_guard=max(width,max((max(row[4]) for row in rows),default=-1)+2)
    rng=Random(seed)
    clock=0
    counts=Counter()
    used=set()
    with Cadical195(bootstrap_with=list(clauses(base))) as solver:
        for draw,row in enumerate(rows,1):
            require(clock<len(births),"The issued raw trace extends after the last frozen accepted birth")
            before=clock+1
            pair=rng.choice(sorted(pairs))
            third=rng.randrange(width) if rng.random()<0.9 else width
            law=tuple(sorted((*pair,third)))
            repeat=third in pair or law in held
            status="repeat" if repeat else "accepted" if law==births[clock] else "rejected"
            require(row[:6]==[draw,before,list(pair),third,list(law),status],"A frozen proposal differs by raw draw, sampled pair, third or disposition")
            counts[status]+=1
            if status=="repeat":
                require(row[6] is None and draw not in archive,"A repeated law has been treated as a new refused proposal")
                continue
            counts[f"{status}_{row[6]}"]+=1
            if status=="accepted":
                require(draw not in archive and set(law)-known in (set(),{width}),"An accepted law is reported refused or introduces an unavailable name")
                held.add(law)
                known.update(law)
                pairs.update(combinations(law,2))
                width=max(known)+1
                for c in clauses((law,)):
                    solver.add_clause(c)
                clock+=1
                continue
            receipt=archive[draw]
            require(receipt["next_birth"]==before and tuple(receipt["offer"])==law and receipt["gate_reason"]==row[6],
                    "A refusal certificate is tied to a different parent or offer")
            triple=tuple(receipt["missing_triple"])
            word=receipt["missing_word"]
            literals=pins(triple,word)
            require(set(triple)<=known|set(law) and tuple(receipt["sat_assumptions"])==literals
                    and (triple not in held|{law} or word not in ("000","111")),
                    "A claimed missing word is not a required projection at this offered stage")
            guard=next_guard+draw
            for c in clauses((law,)):
                solver.add_clause((-guard,*c))
            require(solver.solve(assumptions=literals) and not solver.solve(assumptions=literals+(guard,)),
                    "A recorded rejection does not remove a measurable required word at its actual parent")
            solver.add_clause((-guard,))
            used.add(draw)
    require(clock==len(births) and used==set(archive),"A recorded accepted birth or refused offer was left unreplayed")
    return {"raw_clock":len(rows),"accepted_clock":len(births),"dispositions":dict(counts),"refusal_certificates_checked":len(used),
            "raw_trace_digest":exact.stamp(rows),"last_raw_proposal":rows[-1] if rows else None,"rng_state_sha256":exact.stamp(rng.getstate())}


def all_accepted_gates(base,births):
    """Use the final faithful state space plus checked predecessor equal words."""
    terminal=whole_gate(base+births)
    require(terminal["passes"],"The sealed end of the actual history is unfaithful")
    prefix=list(base)
    grown=set(names(base))
    pairs={pair for k in base for pair in combinations(k,2)}
    certificates=[]
    with Glucose4(bootstrap_with=list(clauses(base))) as solver:
        for age,knot in enumerate(births,1):
            fresh=set(knot)-grown
            require(knot not in prefix and fresh in (set(),{max(grown)+1}) and pairs.intersection(combinations(knot,2)),
                    "An accepted knot repeats, introduces a non-next distinction, or lacks a held pair")
            if not fresh:
                require(solver.solve(assumptions=pins(knot,"000")),"An all-held candidate is already implied before its reported birth")
                state=satisfying_state(solver)
                require(all(admitted(state,p) for p in prefix) and exact.as_word(state,knot)=="000",
                        "An independent required predecessor certificate fails its finite roster")
                certificates.append((age,hex(state)))
            for c in clauses((knot,)):
                solver.add_clause(c)
            grown.update(knot)
            pairs.update(combinations(knot,2))
            prefix.append(knot)
    return {"initial_and_accepted_stages":len(births)+1,"all_held_predecessor_certificates":len(certificates),
            "predecessor_witness_digest":exact.stamp(certificates),"terminal_gate":terminal,"base_and_births_sha256":exact.stamp(base+births)}
