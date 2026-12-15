"""Named six-service examples with three issue-replacement doubles inserted."""

from collections import Counter
from fractions import Fraction
import json

from early import BASE, SLOT, legal, local, pb, physical_cases
from links import row


def check(side):
    actual, rich, rivals, early = physical_cases(side)
    original = (12, 16 if side == "U" else 21)
    last = (19, 25) if side == "U" else (25, 33)
    early_watch = pb((13, 26) if side == "U" else (13, 16))
    old_tail = [(21, 22) if side == "U" else (16, 22), (17, 23), (18, 24)]

    def shifted(pair):
        return pb(tuple(n + (18 if n >= 33 else 0) for n in pair))

    later_watch = shifted(last)
    w = actual[-1].fresh
    rows = [row(SLOT + 1 + i, w[2*i:2*i+2]) for i in range(3)]
    rows += [row(SLOT + 4 + i, shifted(p)) for i,p in enumerate(old_tail)]

    def replay(tape, price=False):
        before = local(tape)
        pay = Fraction(1)
        for index, r in enumerate(rows):
            if not legal(before, (r.x, r.y)):
                return {"outcome": "suffix failed", "failed_at": index+4}
            if price:
                assert all(n >= BASE for n in before[r.x])
                pay *= Fraction(2, (18 + 4*index)*(len(before[r.x])-1))
            tape += (r,)
            after = local(tape)
            if index == 2:
                assert set(w).isdisjoint(after)
            if index == len(rows)-1:
                result = {"before": legal(before, later_watch), "after": legal(after, later_watch)}
                if price:
                    result["conditional_six_draws"] = str(pay)
                return result
            before = after

    actual_result = replay(actual, price=True)
    assert early_watch in early
    assert actual_result["before"] and not actual_result["after"]
    opening_restores = legal(local(rich), early_watch)
    assert opening_restores
    rich_tail = replay(rich)
    ways = Counter()
    example = {}
    for rival, cut, pair, _, pure in rivals:
        if not pure:
            continue
        outcome = replay(rival)
        stage = outcome.get("outcome")
        if stage is None:
            stage = ("old watch missing" if not outcome["before"] else
                     "later watch saved" if outcome["after"] else "later watch lost")
        key = stage + (" with earlier watch" if legal(cut,early_watch) else " without earlier watch")
        ways[key] += 1
        example.setdefault(key,[n-BASE+9 for n in pair])
    assert "later watch saved with earlier watch" in ways
    assert "later watch lost with earlier watch" not in ways
    assert ("later watch lost without earlier watch" in ways) == (side=="U")
    # Conditioning on the proper even family at launch only. All other
    # services of that family count as failure in this specified order.
    named_probability = Fraction(1,15*45*91)*Fraction(actual_result["conditional_six_draws"])
    return {"third": original, "later_watch": [n-BASE+9 for n in later_watch],
            "actual": actual_result, "incoming_change": rich_tail, "earlier_saved_by_incoming": opening_restores,
            "specified_nine_services": str(named_probability), "separation_free_rivals": dict(ways),
            "first_named_by_outcome": example}


if __name__ == "__main__":
    print(json.dumps({s: check(s) for s in ("C","U")}, indent=2))
