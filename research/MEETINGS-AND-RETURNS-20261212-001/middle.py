"""Additional control requested by the recovery review. Keep only the middle old row odd."""
import argparse
import json
from repairs import check as q


def test(old, trials, wait, allowance):
    cnf = q.Clauses(0)
    middle = old.effective[1]
    assert len(middle) == 8

    def response(rows):
        ids = q.state(cnf, rows)
        cnf.rows.extend([[ids[n] for n in middle], [-ids[n] for n in middle]])
        return ids

    initial = response(old.effective)
    q.constrain_readiness(cnf, old, initial)
    paths = {}
    for pair, reading in trials.items():
        previous = initial
        paths[pair] = []
        for _ in range(wait + 1):
            current = response(reading.effective)
            q.limit_changes(cnf, previous, current, allowance)
            paths[pair].append(current)
            previous = current
        q.constrain_readiness(cnf, reading, previous)
    with q.Solver(name="cadical195", bootstrap_with=cnf.rows) as solver:
        if not solver.solve():
            return None
        model = q.solution(solver)
    start = q.values(model, initial)
    q.ensure_physical(old.effective, start)
    assert q.ready(old, start) and sum(start[v] for v in middle) % 2
    answers = {pair: q.row_summary(start, [q.values(model, ids) for ids in path], trials[pair], allowance, False)
               for pair, path in paths.items()}
    assert all(1 not in stop["physical_constant_rows_zero_based"] for path in answers.values() for stop in path)
    return {"initial_ones": [i for i in start if start[i]], "paths": answers}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    short = parser.parse_args().pilot
    old, trials, _, _ = q.fixture()
    for allowance, needed in [(2, 3), (3, 2), (4, 0)]:
        for delay in range(min(2, needed + 1) if short else needed + 1):
            result = test(old, trials, delay, allowance)
            print(json.dumps({"allowance": allowance, "wait": delay, "solution": result}), flush=True)
            assert (result is None) == (delay < needed)
