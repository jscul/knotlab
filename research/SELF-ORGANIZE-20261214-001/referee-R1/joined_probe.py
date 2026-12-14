"""A fixed common continuation after two joins, tested directly against the primitive."""
import argparse
from itertools import product
import json
from counterexample import Decisions, seed, birth, ROOT


def build(first_way, second_way):
    tape = []
    def pay(x, y):
        first = 9+6*len(tape)
        tape.append(tuple(sorted((x,y))))
        return tuple(range(first,first+6))
    def prepare_tester(u):
        # The sole remaining original name and a name from the second six are the test.
        v = pay(u[0],u[1])
        w = pay(u[2],u[3])
        pay(u[4],v[0])
        return u[5],w[0]
    def seal(u):
        x, y = prepare_tester(u)
        pay(x,y)
    def vary(u, way):
        v = pay(u[0],u[1])
        pay(u[2],u[3] if way == "A" else v[0])
    old = pay(1,2)
    issues = [pay(x,y) for x,y in zip(range(3,7),old[:4])]
    s,t,z,w = issues
    seal(z)
    seal(w)
    vary(s,first_way)
    vary(t,second_way)
    join = pay(s[4],t[4])
    other = pay(s[5],t[5])
    seal(other)
    pair = prepare_tester(join)
    return tape,pair,join


def verify(first_way, second_way, steps=None):
    d = Decisions()
    stage = seed(d)
    tape, pair, join = build(first_way,second_way)
    steps = len(tape) if steps is None else steps
    for i, payment in enumerate(tape[:steps],1):
        assert d.shares_word_after_flip(d.negate(stage.allowed),payment), (i,payment)
        stage = birth(d,stage,payment)
    root = d.negate(stage.allowed)
    legal = d.shares_word_after_flip(root,pair) if set(pair) <= set(stage.live) else None
    if steps == len(tape):
        assert legal == (first_way == "A" or second_way == "A")
    return dict(ways=first_way+second_way, tape=tape[:steps], join=join, probe=pair,
                live=len(stage.live),missing_words=d.word_count(root,stage.live),
                legal=legal)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps",type=int)
    parser.add_argument("--ways", default="AA AB BA BB")
    args = parser.parse_args()
    print(json.dumps([verify(*ways, args.steps) for ways in args.ways.split()],indent=2))
