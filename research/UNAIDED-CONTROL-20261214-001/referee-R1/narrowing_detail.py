"""Read the missed narrowing on both the physical incidence and the literal rule."""
import json
from narrowing import Random, State, choose, read_menus
from replay_literal import LiteralDiagram, SEED


def literal_menus(diagram, root, unpaid, closure):
    return {n:sorted(p for p in unpaid if p == n or diagram.meet(root, (p, n)))
            for n in sorted(closure)}


state = State.seed()
rng = Random(2)
closure = set()
tape = [tuple(range(1, 9))]
diagram = LiteralDiagram()
root = diagram.primitive(SEED)
live = set(SEED)
for birth in range(1, 17):
    pair = choose(rng, state, 'pairs')
    fresh = tuple(range(9 + (birth - 1)*6, 9 + birth*6))
    before = sorted(closure)
    if birth == 4 or set(pair) <= closure:
        closure.update(fresh)
    closure.difference_update(pair)
    if birth == 16:
        before_menus = read_menus(tape)
        before_literal = literal_menus(diagram, root, live, before)
        assert all(before_menus[n] == sum(1 << p for p in partners) for n, partners in before_literal.items())
    move = state.step(*pair, fresh)
    knot = (*pair, *fresh)
    tape.append(knot)
    assert diagram.meet(root, pair)
    root = diagram.exists(diagram.and_(root, diagram.primitive(knot)), set(pair))
    live.difference_update(pair)
    live.update(fresh)
    if birth == 16:
        after = read_menus(tape)
        after_literal = literal_menus(diagram, root, live, closure)
        assert all(after[n] == sum(1 << p for p in partners) for n, partners in after_literal.items())
        assert all(set(partners) == closure for partners in after_literal.values())
        print(json.dumps(dict(seed=2, draw='pairs', birth=birth, origin=4, tape=[r[:2] for r in tape[1:]],
                              payers=pair, parts_before={n:len(p) for n,p in before_literal.items()},
                              parts_after={n:len(p) for n,p in after_literal.items()},
                              literal_closure_menus_before=before_literal, literal_closure_menus_after=after_literal,
                              old_part=len(move.old), successors=[len(p) for p in move.parts]), indent=1))
