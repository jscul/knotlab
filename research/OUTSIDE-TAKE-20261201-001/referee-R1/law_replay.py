"""Replay the five meeting rules from the census and check each step against the recorded engine."""
import argparse
import gzip
import hashlib
import json
import os
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import random
import resource
import sys
import time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CENSUS = ROOT / 'research/FORBID-EDITS-20261126-001/starts.json'
ENGINE = ROOT / ('experiments/PARTS-MEET-AGAIN-20261124-001A/'
                 'PARTS-MEET-AGAIN-20261124-001A-E001_meet_again')
FORMS = {'MO': ('OLDEST', 0), 'MN': ('NEWEST', 0), 'MC': ('BY-COUNT', 0),
         'M1': ('OLDEST', 1), 'N1': ('NEWEST', 1)}
SEED = 20261202


@dataclass(frozen=True)
class Setting:
    choice: str
    floor: int
    take: str = 'MET'
    treatment: str = 'CANCEL-OFFSHOOT'
    release: str = 'RELEASE'


def decode(raw):
    """The census lists pair multiplicities in name order, followed by loose counts."""
    count, shared, loose = raw
    knots = [[] for _ in range(count)]
    next_id = 0
    for left, right, multiplicity in shared:
        for knot in (left, right):
            knots[knot].extend(range(next_id, next_id + multiplicity))
        next_id += multiplicity
    for knot, size in zip(knots, loose):
        knot.extend(range(next_id, next_id + size))
        next_id += size
    return knots


def meetings(stage):
    holders = {}
    for knot, distinctions in enumerate(stage):
        for d in distinctions:
            holders.setdefault(d, set()).add(knot)
    others = [set().union(*(holders[d] for d in distinctions)) - {i}
              for i, distinctions in enumerate(stage)]
    return holders, others


def groups_for(members, others):
    """Compute pairwise joinability, then directly generate its maximal compatible member sets."""
    members = set(members)
    witnessed = [neighbours & members for neighbours in others]
    possible = {k: set() for k in members}
    pairs = set()
    for block in witnessed:
        for a, b in combinations(sorted(block), 2):
            pairs.add((a, b))
            possible[a].add(b)
            possible[b].add(a)

    big = []
    def extend(current, later, earlier):
        if not later and not earlier:
            if len(current) >= 3 and all(not current <= witness for witness in witnessed):
                big.append(tuple(sorted(current)))
            return
        pivot = max(later | earlier, key=lambda k: len(later & possible[k]))
        for knot in sorted(later - possible[pivot]):
            neighbours = possible[knot]
            extend(current | {knot}, later & neighbours, earlier & neighbours)
            later.remove(knot)
            earlier.add(knot)
    if members:
        extend(set(), set(members), set())
    for group in big:
        pairs.difference_update(combinations(group, 2))
    return sorted(big) + sorted(pairs)


def take_candidates(stage, holders, others, parents, take):
    held = set().union(*(stage[p] for p in parents))
    if take == 'Q':
        options = held if len(parents) == 1 else set()
    elif take == 'NONE' or (take == 'MET-OFFSHOOT' and len(parents) > 1):
        options = set()
    elif take == 'HELD':
        # Allow a parent-held shared distinction at either a join or an offshoot.
        options = held
    else:
        common = set.intersection(*(others[p] for p in parents))
        options = set().union(*(stage[i] for i in common)) - held
        if take == 'HELD-IF-MET':
            options = held if any(len(holders[d]) >= 2 for d in options) else set()
    return tuple(sorted(d for d in options if len(holders[d]) >= 2))


def choose(candidates, choice, arity):
    if not candidates:
        return None
    position = {'OLDEST': 0, 'NEWEST': -1, 'BY-COUNT': arity % len(candidates)}[choice]
    return candidates[position]


def step(stage, metadata, barred, setting):
    holders, others = meetings(stage)
    loose = {k: sorted(d for d in row if len(holders[d]) == 1 and d not in barred)
             for k, row in enumerate(stage)}
    members = sorted(k for k in loose if loose[k])
    groups = groups_for(members, others)
    owing = Counter(k for g in groups for k in g)
    short = {k for k in members if len(loose[k]) < owing[k]}
    cancelled = [g for g in groups if not short.isdisjoint(g)]
    kept = [g for g in groups if short.isdisjoint(g)]
    used = Counter()
    scheduled = []
    stalled = bool(short and setting.treatment == 'STALL')
    if not stalled:
        for group in kept:
            given = tuple(loose[p][used[p]] for p in group)
            scheduled.append((group, given))
            used.update(group)
        cancelled_debt = Counter(k for g in cancelled for k in g)
        for p in members:
            if p in short and setting.treatment == 'CANCEL-RETIRE':
                barred.update(loose[p])
            if p in short and setting.treatment != 'CANCEL-OFFSHOOT':
                continue
            reserved = cancelled_debt[p] if setting.release == 'HOLD' and p not in short else 0
            for d in loose[p][used[p] + reserved:]:
                scheduled.append(((p,), (d,)))

    new = []
    next_id = max(holders) + 1
    for parents, given in scheduled:
        candidates = take_candidates(stage, holders, others, parents, setting.take)
        taken = choose(candidates, setting.choice, len(stage[parents[0]]))
        inputs = list(given) if taken is None else [*given, taken]
        fresh_count = max(3 - len(inputs), setting.floor)
        fresh = list(range(next_id, next_id + fresh_count))
        next_id += fresh_count
        new.append(dict(parents=list(parents), given=list(given), options=list(candidates),
                        take=taken, fresh=fresh, inputs=inputs))
    for b in new:
        stage.append(b['inputs'] + b['fresh'])
        metadata.append(['offshoot' if len(b['parents']) == 1 else 'join',
                         len(b['inputs']), len(b['fresh'])])
    final_holders, _ = meetings(stage)
    stopped = all(len(owners) > 1 or d in barred for d, owners in final_holders.items())
    return dict(groups=groups, short=sorted(short), cancelled=cancelled, births=new, stopped=stopped,
                stalled=stalled, distinctions=len(final_holders), most=max(map(len, final_holders.values())))


def saved():
    archive = {}
    for form in FORMS:
        by_start = {}
        for file in sorted((HERE.parent / 'out/run').glob(form + '_*.jsonl')):
            with file.open() as inp:
                for line in inp:
                    rec = json.loads(line)
                    assert rec['start'] not in by_start
                    by_start[rec['start']] = rec['rounds']
        archive[form] = by_start
    return archive


def pm_check(stage, our, rec, pm_state):
    assert stage == pm_state.places
    assert our['groups'] == [tuple(g) for g in rec['groups']]
    assert our['short'] == rec['short']
    assert our['cancelled'] == [tuple(g) for g in rec['cancelled']]
    assert our['stopped'] == rec['stopped']
    assert len(our['births']) == len(rec['births'])
    for a, b in zip(our['births'], rec['births']):
        assert (a['parents'], a['given'], a['inputs'], a['fresh']) == (
            b['parents'], b['loose'], b['inputs'], b['fresh'])
        assert ([a['take']] if a['take'] is not None else []) == b['rule_takes']


def add_counts(totals, our):
    totals['stages'] += 1
    totals['rounds_with_short_members'] += bool(our['short'])
    totals['cancelled_groups'] += len(our['cancelled'])
    for b in our['births']:
        role = 'offshoot' if len(b['parents']) == 1 else 'join'
        totals[role + '_births'] += 1
        totals[role + '_takes'] += b['take'] is not None
        totals[role + '_takes_multiple_candidates'] += len(b['options']) > 1
        totals[role + '_zero_fresh'] += not b['fresh']
        if role == 'offshoot':
            totals['offshoots_from_short_member'] += b['parents'][0] in our['short']


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


def run(count):
    sys.path.insert(0, str(ENGINE))
    import pm
    start_time = time.monotonic()
    raw_starts = json.loads(CENSUS.read_text())
    panel = sorted(random.Random(SEED).sample(range(len(raw_starts)), 1000))[:count]
    archive = saved()
    pilot = count != 1000
    out_path = HERE / ('stages_pilot.jsonl.gz' if pilot else 'stages.jsonl.gz')
    summary = {}
    labels = Counter()
    with gzip.GzipFile(filename=str(out_path) + '.part', mode='wb', compresslevel=4, mtime=0) as out:
        for form, (choice, floor) in FORMS.items():
            counts = Counter()
            groups = Counter()
            setting = Setting(choice=choice, floor=floor)
            pm_law = pm.Law(take='MET', choice=choice, ration=f'FLOOR{floor}', treatment=setting.treatment)
            for i in panel:
                stage = decode(raw_starts[i])
                n_start = len(stage)
                metadata = [None] * n_start
                barred = set()
                pm_state = pm.from_stars(stage)
                recorded = archive[form].get(i)
                takes = 0
                for t in range(1, 7):
                    our = step(stage, metadata, barred, setting)
                    other = pm.round_step(pm_state, pm_law)
                    pm_check(stage, our, other, pm_state)
                    add_counts(counts, our)
                    if t == 1 and our['births']:
                        counts['funded_starts'] += 1
                    counts['maximum_knots'] = max(counts['maximum_knots'],len(stage))
                    counts['maximum_distinctions'] = max(counts['maximum_distinctions'],our['distinctions'])
                    counts['maximum_holders'] = max(counts['maximum_holders'],our['most'])
                    takes += sum(b['take'] is not None for b in our['births'])
                    origin = 'unstarted'
                    if recorded is not None:
                        row = recorded[t-1]
                        assert (t, len(our['births']), len(stage), our['distinctions'], our['most'],
                                takes, False, our['stopped']) == (
                            row['round'], row['births'], row['knots'], row['distinctions'],
                            row['most holders'], row['outside takes so far'],row['residual stall'],row['stopped'])
                        origin = 'time' if row.get('not read') == 'time' else 'read'
                    groups[origin] += 1
                    labels[origin] += 1
                    feed = dict(form=form, start=i, round=t, n_start=n_start, stage=stage, origin=origin, births=metadata)
                    out.write((json.dumps(feed, separators=(',',':')) + '\n').encode())
                    if our['stopped'] or not our['births']:
                        break
                assert recorded is None or len(recorded) == t
            summary[form] = dict(counts=counts, stages_by_origin=groups, starts=len(panel))
    os.replace(str(out_path) + '.part', out_path)
    info = dict(census=len(raw_starts), census_sha256=hashlib.sha256(CENSUS.read_bytes()).hexdigest(),
                seed=SEED, starts_per_form=len(panel), pairwise_engine_checks=sum(labels.values()),
                archived_stage_metadata_checks=labels['read']+labels['time'], stages_by_origin=labels,
                forms=summary, elapsed_seconds=round(time.monotonic()-start_time,3),
                maximum_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    write_json(HERE / ('law_pilot.json' if pilot else 'law_counts.json'), info)
    print(json.dumps({k:v for k,v in info.items() if k!='forms'}),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--starts', type=int, default=1000)
    args = parser.parse_args()
    run(args.starts)
