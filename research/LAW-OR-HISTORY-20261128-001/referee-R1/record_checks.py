"""Check the freeze, the indexed prior work, and two explanations in the closing text."""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys

from population import JoinedCuts, Meetings, Projection, histories, is_bond
from knotlab.knots import check_knot
from knotlab.relations import Relation

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent.relative_to(ROOT)
FREEZE = '173036935'
CLOSE = '0d876a5f61'


def command(args, success=(0,)):
    run = subprocess.run(args, cwd=ROOT, text=True, capture_output=True, check=False)
    if run.returncode not in success:
        raise RuntimeError((args, run.returncode, run.stderr))
    return run.stdout + run.stderr, run.returncode


def prior_and_freeze():
    args = [sys.executable, '-B', 'scripts/track.py']
    gate, rc = command(args + ['objects-gate', str(STUDY / 'README.md')], (0, 1))
    query = 'projection on held distinctions not-all-equal minimal bonds knot trees odd cycles fixed values joining a cut'
    objects = json.loads(command(args + ['objects', query, '--until','2026-11-28','--exclude',STUDY.name,'--json'])[0])
    files = ['research/BOND-METRIC-20261118-001/bond_metric.md',
             'research/DISTANCE-INFO-20261117-001/distance_info.md',
             'research/NAE-GROWTH-20261119-001/nae_growth.md',
             'research/NAE-METRIC-20261118-001/nae_metric.md',
             'research/FREE-READ-20261118-001/free_read.md']
    search = ['rg','-n','-i','ties as bonds|three or more only|every knot tree|two holders|double meeting|both colours',*files]
    hits, _ = command(search)
    def gittext(rev, name):
        return command(['git','show',f'{rev}:{STUDY}/{name}'])[0]
    old = gittext(FREEZE,'README.md')
    new = gittext(CLOSE,'README.md')
    assert new.startswith(old)
    changed = command(['git','diff','--name-only',FREEZE,CLOSE,'--',str(STUDY/'lawhist.py'),
                       'research/RULER-GROWN-20261128-001/ruler_grown.py',
                       'research/RULER-GROWN-20261128-001/rounds.json.gz',
                       'research/FORBID-EDITS-20261126-001/forbid.py','tools/knotlab/knots.py'])[0]
    return {'freeze':FREEZE,'close':CLOSE,'frozen_readme_is_exact_prefix':True,
            'appended_lines':len(new[len(old):].splitlines()),'changed_reader_or_named_inputs':changed.splitlines(),
            'working_readme_matches_closing_readme':(HERE.parent/'README.md').read_text() == new,
            'index_gate_exit':rc,'index_gate_output':gate.splitlines(),'additional_query':query,
            'nearest_indexed': [r['id'] for r in objects['index']],
            'additional_search':search,'full_text_hit_lines':[line.split(':',2)[:2] for line in hits.splitlines()]}


def meetings_to(graph, u):
    dist = {u:0}
    todo = deque([u])
    while todo:
        k = todo.popleft()
        for other in graph.neighbours[k] - {graph.outside} - dist.keys():
            dist[other] = dist[k]+1
            todo.append(other)
    return dist


def check_round(round_data):
    m, t = round_data['m'],round_data['round']
    graph = Meetings(histories.build(m,t))
    names = histories.labels(m,t)
    colours = [(sum(q[1]) if q[0] == 'P' else 1 if q[0] == 'R' else q[2]+1) % 2 for q in names]
    counts = Counter()
    for a,b in graph.holders.values():
        if b != graph.outside:
            assert (colours[a] == colours[b]) == (a < m and b < m)
            counts['meetings_checked_for_colouring'] += 1
    maximum = max(p['W']+2 for p in round_data['pairs'])
    search = JoinedCuts(graph,maximum)
    formula = Projection(graph)
    distances = {u:meetings_to(graph,u) for u in histories.members(m,t)}
    first_exception = None
    cyclic_tie = None
    for p in round_data['pairs']:
        u,v = p['u'],p['v']
        near = distances[u][v]
        assert 2*p['s'] - near == int(names[u][0] == names[v][0] == 'E')
        counts[f'meeting_length_minus_twice_steps_{near - 2*p["s"]}'] += 1
        if near < 2*p['s'] and first_exception is None:
            first_exception = {'names':[names[u],names[v]],'s':p['s'],'meetings':near,'W':p['W']}
        # Check whether a valid cyclic set ties a cheapest path. Counts refer
        # to the joined set with the same members and the same total bond size.
        limit = p['W'] + 2
        for C,cut in search.candidates(u,v,limit):
            counts['joined_sets_at_or_below_path_cut_size'] += 1
            interior = [d for d,(a,b) in graph.holders.items() if a in C and b in C]
            c = len(interior) - len(C) + 1
            if c == 0 or len(cut) + c != limit:
                continue
            counts['cyclic_sets_with_cut_plus_cycle_count_equal_to_path_size'] += 1
            counts['cyclic_joined_sets_at_equal_size'] += 1
            for X in combinations(interior,c):
                choice = sorted(set(X) | cut)
                mask = sum(1 << d for d in choice)
                if is_bond(mask,formula.project(mask)):
                    counts['cyclic_bond_occurrences_at_equal_size'] += 1
                    if cyclic_tie is None:
                        cyclic_tie = {'pair':[u,v],'set':sorted(C),'distinctions':choice,'W':p['W']}
    search.close()
    formula.close()
    return {'m':m,'round':t,'counts':dict(counts),'first_short_meeting_path':first_exception,
            'first_cyclic_tie':cyclic_tie}


def cycle_through_two_starts():
    # A cheapest path between two newest offshoots can be completed to an
    # odd cycle through two starts without taking the first sum or a third start.
    m, t = 3, 3
    names = histories.labels(m, t)
    graph = Meetings(histories.build(m, t))
    u, v = (names.index(('E', i, t)) for i in (0, 1))
    path, = histories.cheapest_paths(m, t, u, v)
    added = [names.index(('P', terms)) for terms in ((1,0,0),(1,1,0),(0,1,0))]
    chosen = set(path) | set(added)
    seam, = [d for d,ends in graph.holders.items() if set(ends) == {0,1}]
    cycle = [0, 1, names.index(('E',1,1)), added[2], added[1], added[0], names.index(('E',0,1))]
    assert all(y in graph.neighbours[x] for x,y in zip(cycle, cycle[1:] + cycle[:1]))
    assert {i for i in chosen if names[i][0]=='R'} == {0,1} and names.index(('P',(0,0,0))) not in chosen
    fixed = graph.cut(chosen) | {seam}
    formula = Projection(graph)
    mask = sum(1 << d for d in fixed)
    image = formula.project(mask)
    assert is_bond(mask, image)
    formula.check_certificates(mask)
    formula.close()
    return {'m':m,'round':t,'members':[names[u],names[v]],'cheapest_path':[names[k] for k in path],
            'added_knots':[names[k] for k in added], 'cycle':[names[k] for k in cycle],
            'fixed_meeting':[names[0],names[1]], 'cut_plus_fixed_meeting_size':len(fixed),
            'B_of_this_support':len(fixed)-1, 'W':histories.path_score(m,t,u,v), 'forbidden_rows':len(image)}


def three_new_members():
    # The unrestricted claim about holder count includes a first round with
    # more than one unordered pair. Read the two laws directly on that round.
    initial = ((0,1,2),)
    out = {}
    for law in ('nae','parity'):
        stage,status,births = histories.forbid.grown(initial,law,'ordinary')
        assert status == 'funded' and [b['parents'] for b in births] == [(0,)]*3
        graph = Meetings(stage)
        n = len(graph.holders)
        def allowed(assignment):
            for star in stage:
                ones = sum((assignment >> d) & 1 for d in star)
                if law == 'nae' and ones in (0,len(star)):
                    return False
                if law == 'parity' and ones % 2:
                    return False
            return True
        states = [word for word in range(1 << n) if allowed(word)]
        ds = tuple(f'd{d}' for d in initial[0])
        projected = frozenset(tuple(bool(w & (1 << d)) for d in initial[0]) for w in states)
        assert check_knot(Relation(ds,projected),ds[:-1],ds[-1]).is_knot
        pairs = list(combinations(range(1,len(stage)),2))
        assert len(pairs) == 3
        for u,v in pairs:
            assert (graph.neighbours[u] & graph.neighbours[v]) - {graph.outside} == {0}
            assert set(stage[u]) & set(initial[0]) and set(stage[v]) & set(initial[0])
        out[law] = {'stage':stage,'states':len(states),'parent_projection':sorted(projected),
                    'unordered_pairs':pairs,'s_at_every_pair':1,'canonical_B_at_every_pair':len(ds)-1}
    return out


if __name__ == '__main__':
    with gzip.open(HERE.parent/'rounds.json.gz','rt') as stream:
        rounds = json.load(stream)
    pilot = sys.argv[1:] == ['--pilot']
    result = prior_and_freeze()
    result['two_start_cycle'] = cycle_through_two_starts()
    result['ordinary_growth_from_one_three_place_knot'] = three_new_members()
    result['rounds'] = [check_round(r) for r in (rounds[:1] if pilot else rounds)]
    if pilot:
        print(result['rounds'])
    else:
        (HERE/'record_checks.json').write_text(json.dumps(result,indent=2)+'\n')
        print([r['counts'] for r in result['rounds']])
