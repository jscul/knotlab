"""Exact size accounting and late factor inventories, without physical word arrays."""

import argparse
import json
from collections import Counter
from dataclasses import dataclass


DEPTHS = (4, 7)


def due(n):
    return n >= 4 and n % 2 == 0


def delayed_count(n):
    return max(0, (n-2)//2)


def public_frame(n, synchronized):
    comparisons = 1 + due(n)
    births = 33*comparisons + 2*(n > 1) + 2 + sum(DEPTHS)
    pending = n - delayed_count(n)
    latest_triple = (n + (delayed_count(n) if synchronized else 0)) % 2
    # Two prepared receivers, two new sending families, two reserves, two helpers.
    ready = 7 + sum(6+4*d for d in DEPTHS) + 24
    protected = ready + 6*pending + 3*latest_triple
    assert ready == 87
    return births, protected, latest_triple


def initial_width(opening):
    return 8 + 4*(8 + 39*opening)


@dataclass(frozen=True)
class Batch:
    groups: int = 0
    fives: int = 0

    @property
    def width(self):
        return 6*self.groups - self.fives

    def split(self, number):
        # A deterministic arithmetic control. Assign the available fives first.
        early_fives = min(self.fives, number)
        return Batch(number, early_fives), Batch(self.groups-number, self.fives-early_fives)


def synchronized(n_max, opening, divide=False):
    cohorts, original_groups, out = {}, {}, {}
    width = protected = initial_width(opening)
    for n in range(1, n_max+1):
        core, next_protected, triple = public_frame(n, True)
        if due(n):
            index = n//2  # First turnover after report j took place on date j+1.
            donor = cohorts[index]
            assert donor.groups > donor.fives
            cohorts[index] = Batch(donor.groups, donor.fives+1)

        retiring = protected + 4*core + due(n) - next_protected
        odd = int(n > 1)  # Newly retired eleven, whose five uses one new operand.
        assert retiring % 2 == odd
        new_work = (retiring + odd)//2
        predicted = (64 + 78*opening if n == 1 else
                     163 if due(n) else 92 if triple else 95)
        assert new_work == predicted

        inherited = Batch()
        index = (n-2)//2 if n % 2 == 0 else (n-1)//2
        if index > 0 and (divide or due(n)):
            if divide and n % 2:
                inherited, cohorts[index] = cohorts[index].split(original_groups[index]//2)
            else:
                inherited = cohorts.pop(index)
            if divide:
                groups = original_groups[index]
                assert inherited.groups == groups//2 + (groups%2 if n%2 == 0 else 0)
            else:
                assert inherited.groups == original_groups[index]

        cleanup = new_work + 3*inherited.groups
        fresh = Batch(cleanup, odd + inherited.fives)
        assert fresh.width == 3*retiring + 2*odd + 3*inherited.width + 2*inherited.fives
        cohorts[n] = fresh
        original_groups[n] = fresh.groups
        width_before_report = width + 4*(core-1)
        width += 4*(core + cleanup)
        assert width == next_protected + sum(batch.width for batch in cohorts.values())
        assert sum(batch.fives for batch in cohorts.values()) == n-1 + delayed_count(n)
        if due(n):
            assert width_before_report >= 3*out[(n-2)//2]["before_public_payment"]
        out[n] = {"core_births": core, "protected_names": next_protected, "protected_triple": triple,
                  "names_in_first_cleanup": retiring, "first_cleanup_births": new_work,
                  "older_turn_births": 3*inherited.groups, "all_births_this_occasion": core + cleanup,
                  "before_public_payment": width_before_report, "after_all_cleanup": width,
                  "cumulative_births": (width-8)//4, "fives": n-1+delayed_count(n)}
        protected = next_protected
    return out


def rapid(n_max, opening):
    width = initial_width(opening)
    out = {}
    for n in range(1, n_max+1):
        core, protected, _ = public_frame(n, False)
        pre = width + 4*core
        assert (pre - protected + n-1) % 2 == 0
        cleanup = (pre - protected + n-1)//2
        width = pre + 4*cleanup
        assert width == 3*pre - 2*protected + 2*(n-1)
        out[n] = {"after_all_cleanup": width, "cumulative_births": (width-8)//4,
                  "before_public_payment": pre-4,
                  "all_births_this_occasion": core + cleanup}
    return out


def history(raw_ones, n):
    r = [0]
    rounds = {}
    for i in range(1, n+1):
        b = int(i in raw_ones)
        interim = r[-1] ^ b
        rounds[i] = [(b, interim)]
        if due(i):
            b = r[(i-2)//2]
            rounds[i].append((b, interim ^ b))
        r.append(rounds[i][-1][1])
    return r, rounds


def ordinary_input_inventory(b, c):
    # One marked 33-birth comparison, outside the four ordinary ready groups.
    return Counter(opposite_pair=6+c, even_six=5-b, marked_ten=b, free=4+c,
                   mixed_three=2-c, mixed_four=1+b, mixed_five=4, mixed_six=8, guarded_eight=1-b)


def late_inventory(rounds, r, widths):
    out = Counter()
    collapsed = {}
    old_sizes = dict(opposite_pair=2, even_six=6, marked_ten=10, free=1, mixed_three=3,
                     mixed_four=4, mixed_five=5, mixed_six=6, guarded_eight=8)
    new_sizes = dict(even_six=6, from_even_six=18, from_marked_ten=30, from_four_or_five=12, from_mixed_six=18,
                     from_guarded_eight=24, from_receiver_twelve=36, ordinary_five=5, ordinary_six=6)
    for n in range(10, 17):
        work = Counter()
        for b, c in rounds[n]:
            work.update(ordinary_input_inventory(b, c))
        # Incoming public preparation removes the old A-side singleton, pair,
        # even six and mixed four. Two helpers give two mixed fours in their place.
        work.update(dict(free=-1, opposite_pair=-1, even_six=-1, mixed_four=1))
        # The public receipt and two ordinary helpers join the protected names.
        work.update(dict(mixed_six=-3))
        work["mixed_three"] += widths[n-1]["protected_triple"] - widths[n]["protected_triple"]
        if due(n):
            work.update(dict(opposite_pair=-1, mixed_three=1, mixed_six=1))  # G, and the released old receipt.
        assert min(work.values()) >= 0
        active, inactive = DEPTHS[r[n-1]], DEPTHS[1-r[n-1]]
        extra_names = (4+4*active) + (6+4*inactive) + 11 + 12
        assert sum(work[k]*old_sizes[k] for k in work) + extra_names == widths[n]["names_in_first_cleanup"]

        loose = work["free"] + work["mixed_three"] + work["mixed_five"]
        assert loose % 2 == 0
        cleaned = Counter(even_six=work["opposite_pair"]+work["mixed_three"]+1,
                          from_even_six=work["even_six"], from_marked_ten=work["marked_ten"],
                          from_four_or_five=work["mixed_four"]+work["mixed_five"],
                          from_mixed_six=work["mixed_six"]+1, from_guarded_eight=work["guarded_eight"],
                          from_receiver_twelve=1, ordinary_five=1, ordinary_six=1+loose//2)
        # The one independent even six, ordinary pair of groups (5,6), and
        # tripled mixed six from turning the receiver's eleven are included above.
        assert sum(cleaned[k]*new_sizes[k] for k in cleaned) + 3*((4+4*active)+(6+4*inactive)) == (
            widths[n]["names_in_first_cleanup"] + 4*widths[n]["first_cleanup_births"])
        cleaned.update({f"active_sender_depth_{active}": 1, f"separate_sender_depth_{inactive}": 1})
        out.update(cleaned)
        collapsed[n] = dict(sorted(cleaned.items()))
    return dict(sorted(out.items())), collapsed


def collision(widths):
    left, rounds_left = history({10, 11}, 22)
    right, rounds_right = history({12, 13}, 22)
    first = next(i for i in range(17, 23) if left[i] != right[i])
    assert first == 22 and (left[first], right[first]) == (1, 0)
    assert left[:10] == right[:10] and left[16] == right[16] == 0
    older_used = [(n-2)//2 for n in range(10, 17) if due(n)]
    assert all(left[j] == right[j] for j in older_used)
    assert all(2*i+1 > 16 for i in range(10, 17))
    a, ac = late_inventory(rounds_left, left, widths)
    b, bc = late_inventory(rounds_right, right, widths)
    assert a == b
    return {"raw_one_positions": [[10, 11], [12, 13]], "completed_width": widths[16]["after_all_cleanup"],
            "first_distinct_future_report": first, "future_reports_under_zero_inputs": [left[17:], right[17:]],
            "older_donors_used_during_these_seven_occasions": older_used,
            "late_factor_inventory": a, "late_inventory_by_occasion": [ac, bc]}


def responses():
    n = 16
    pending = n - delayed_count(n)
    futures = set()
    for word in range(1 << pending):
        desired = [0] * (n+1-pending) + [(word >> i) & 1 for i in range(pending)]
        raws = {i for i in range(1, n+1) if desired[i] ^ desired[i-1] ^ (desired[(i-2)//2] if due(i) else 0)}
        r, _ = history(raws, 2*n+2)
        assert r[:n+1] == desired
        futures.add(tuple(r[n+1:]))
    assert len(futures) == 1 << pending
    return {"pending_bits": pending, "distinct_zero_future_report_words": len(futures), "last_checked_report": 2*n+2}


def run(pilot):
    if pilot:
        return synchronized(5, False)
    out = {}
    for opening in (False, True):
        slow = synchronized(128, opening)
        split = synchronized(128, opening, divide=True)
        fast = rapid(128, opening)
        checkpoints = (1, 2, 3, 4, 5, 6, 8, 16, 32, 64, 128)
        schedules = {label: {n: {**rows[n], "largest_occasion_through_here": max(
            rows[i]["all_births_this_occasion"] for i in range(1, n+1))} for n in checkpoints}
            for label, rows in (("synchronized", slow), ("split", split), ("rapid", fast))}
        # The parity rule with an odd-report triple alone fails at the first delayed occasion.
        _, old_protected, _ = public_frame(4, False)
        wrong = slow[3]["protected_names"] + 4*slow[4]["core_births"] + 1 - old_protected
        assert (wrong + 1) % 2 == 1
        out["with_extra_opening" if opening else "ordinary_opening"] = {
            "schedules": schedules, "collision": collision(slow), "loose_names_are_odd_if_old_triple_rule_at_four": True}
    out["recurrence_future_classes_at_sixteen"] = responses()
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
