"""Repeat the switched-pair weighting check with independently chosen rivals."""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from random import Random

from law import IllegalMove, State
from short_tapes import Actual, HERE, Row, STUDY, read_json


RIVAL_SEED_OFFSET = 7919


def choose_rival(rng, names, paid):
    names = sorted(names)
    rival = tuple(sorted(rng.sample(names, 2)))
    while rival == paid:
        rival = tuple(sorted(rng.sample(names, 2)))
    return rival


def switched(actual, birth, rival):
    row = actual.rows[birth - 1]
    part = actual.moves[birth - 1].old
    replay = State.from_parts((part,))
    replay.step(*rival, row.fresh)
    rival_only = set(rival) - {row.x, row.y}
    assert rival_only
    missing = min(actual.first_use.get(name, len(actual.rows) + 1) for name in rival_only)
    assert missing > birth
    family = part.name_mask | row.fresh_mask
    links = {}
    reason = "rival name used" if missing <= len(actual.rows) else "open at tape end"
    end = missing if missing <= len(actual.rows) else None
    retained = 0
    for k in range(birth + 1, missing):
        row = actual.rows[k - 1]
        if not (family & (1 << row.x)):
            assert not (family & (1 << row.y))
            continue
        assert family & (1 << row.y)
        try:
            row.pay(replay)
        except IllegalMove:
            assert replay.part_of(row.x) is not None and replay.part_of(row.y) is not None
            assert not replay.can_meet(row.x, row.y)
            reason, end = "illegal birth with both inputs present", k
            break
        family |= row.fresh_mask
        retained += 1
        if k in actual.losses:
            # The switched payment can leave an offered pair in a replay part
            # untouched by k. Count every replay part. A survivor pair offered
            # after k was offered before k because parts never join again.
            restored = actual.restoration(replay.parts, k)
            if restored:
                links[k] = restored
    if reason == "rival name used":
        used = actual.rows[end - 1]
        assert rival_only.intersection((used.x, used.y))
    return {"rival": rival, "ending_birth": end, "reason": reason,
            "retained_family_births": retained, "links": links}


def deepest(rows, closed_only=False):
    depth = {birth: 1 for birth in rows}
    for birth, row in sorted(rows.items()):
        if closed_only and row["ending_birth"] is None:
            continue
        for target in row["links"]:
            assert birth < target
            depth[target] = max(depth.get(target, 1), depth[birth] + 1)
    return max(depth.values(), default=0)


def totals(rows):
    counts = Counter(row["reason"] for row in rows.values())
    closed = [row for row in rows.values() if row["ending_birth"] is not None]
    return {
        "replays": len(rows),
        "closed": len(closed),
        "closed_links": sum(len(row["links"]) for row in closed),
        "all_links": sum(len(row["links"]) for row in rows.values()),
        "retained_family_births": sum(row["retained_family_births"] for row in rows.values()),
        "reason_counts": dict(counts),
        "deepest_all": deepest(rows),
        "deepest_closed_only": deepest(rows, closed_only=True),
    }


def tape(seed, limit):
    data = read_json(STUDY / "results" / "tapes" / f"tape_name_{seed}.json")
    actual = Actual.play(tuple(Row.read(data["rows"])))
    assert {str(k): n for k, n in actual.losses.items()} == data["losses"], seed
    rng = Random(RIVAL_SEED_OFFSET + seed)
    rows = {}
    for birth in tuple(actual.losses)[:limit]:
        row = actual.rows[birth - 1]
        names = actual.moves[birth - 1].old.names
        rival = choose_rival(rng, names, tuple(sorted((row.x, row.y))))
        rows[birth] = switched(actual, birth, rival)
    return {"totals": totals(rows), "rows": rows}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(range(101, 111)))
    parser.add_argument("--per-tape", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    tapes = {seed: tape(seed, args.per_tape) for seed in args.seeds}
    summary = Counter()
    reasons = Counter()
    for study in tapes.values():
        for key in ("replays", "closed", "closed_links", "all_links", "retained_family_births"):
            summary[key] += study["totals"][key]
        reasons.update(study["totals"]["reason_counts"])
    result = {
        "rival_seed_offset": RIVAL_SEED_OFFSET,
        "closed_mean": summary["closed_links"] / summary["closed"] if summary["closed"] else None,
        "totals": dict(summary),
        "reason_counts": dict(reasons),
        "by_tape": tapes,
    }
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        assert args.output.resolve() == HERE / "switched_results.json"
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
