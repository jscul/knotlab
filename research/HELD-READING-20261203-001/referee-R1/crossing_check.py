"""Check whether a height-two whole crossing can be held with the opposite C reading excluded.

The direct test uses projections of the tower and its three calculated top
readings, before choosing any knots to represent those readings. The second
test tries ordinary A/B gadgets together with a C holding based on equal A/B
pairs. If necessary, it includes every missing unsigned knot; this preserves
the state set. A missing mixed word cannot be repaired this way.
"""
import argparse
import json
import random
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from gate_core import Holdings, gate, tower, nae_clauses, raw_deletion_witnesses

HERE = Path(__file__).resolve().parent


def projections(knots, circuit=(), visible=None):
    names = sorted(set(a for t in knots for a in t)) if visible is None else visible
    clauses = list(nae_clauses(knots))
    for a, b, c, y in circuit:
        for i, j in combinations((a+1, b+1, c+1), 2):
            clauses.extend([[-i, -j, y+1], [i, j, -y-1]])
    with Solver(bootstrap_with=clauses) as s:
        rng = random.Random(457)
        n = s.nof_vars()
        col = [0] * n
        mask = 0
        def update():
            nonlocal mask
            for v in s.get_model():
                a = abs(v)-1
                col[a] = (col[a] << 1) | (v > 0)
            mask = mask*2+1
        for _ in range(72):
            s.set_phases([rng.choice((-1,1))*i for i in range(1,n+1)])
            assert s.solve()
            update()
        held = {tuple(sorted(t)) for t in knots}
        missing = []
        for a, b, c in combinations(names, 3):
            for vb, vc in product(range(2), repeat=2):
                if not vb and not vc and (a,b,c) in held:
                    continue
                bm = col[a] ^ col[b]
                cm = col[a] ^ col[c]
                if (bm if vb else mask ^ bm) & (cm if vc else mask ^ cm):
                    continue
                pins = [-(a+1), (b+1) if vb else -(b+1), (c+1) if vc else -(c+1)]
                if s.solve(assumptions=pins):
                    update()
                else:
                    missing.append(((a,b,c), (0,vb,vc)))
        return missing


def roots(height):
    layer = list(range(3**(height+1)))
    fresh = len(layer)
    circuit = []
    while len(layer)>3:
        next_layer = []
        for i in range(0,len(layer),3):
            circuit.append((*layer[i:i+3],fresh))
            next_layer.append(fresh)
            fresh+=1
        layer = next_layer
    return circuit,layer


def shadow(h):
    laws = tower(h)
    circuit, top = roots(h)
    missing = projections(laws,circuit,sorted(set(range(3**(h+1)))|set(top)))
    out = {}
    for s in product((0,1),repeat=3):
        flipped = {v for v,sign in zip(top,s) if sign}
        mixed = []
        for t, w in missing:
            word = [v^(x in flipped) for v,x in zip(w,t)]
            if len(set(word))>1:
                mixed.append([t,word])
        out[''.join(map(str,s))] = {'missing_mixed_word_pairs':len(mixed),'first':next(iter(mixed),None),
                                     'implied_unsigned_knots':len(missing)-len(mixed)}
    return out


def joint_laws(fresh_rows):
    height = 2
    base = tuple(tower(height))
    holder = Holdings(27)
    holder.hold(2,0)
    holder.hold(2,1)
    o = holder.next
    readings = [holder.outputs[2,i] for i in (0,1)] + [o]
    a0,b0=(o+1,o+10) if fresh_rows else (0,9)
    parts = [(a0+r,b0+r,o) for r in range(9)]
    for group, labels in enumerate(((0,1,4,5,6,0),(0,2,3,7,8,0))):
        for step,(a,b) in enumerate(zip(labels,labels[1:])):
            offset=(a0,b0)[(step+group)%2]
            parts.append((offset+a,offset+b,o))
    if fresh_rows:
        parts += [(a0+a,b0+b-9,c) for a,b,c in base]
        parts += [(r,r+9,o) for r in range(9)]
    return base + tuple(holder.births) + tuple(parts) + (tuple(readings),),readings


def joint_stage(fresh_rows):
    laws,readings=joint_laws(fresh_rows)
    return summarize(projections(laws)),readings


def disjoint_parts(height, all_inputs=False):
    base = tower(height)
    width = 3**height
    outputs = tuple(range(3*width,3*width+3))
    coupled_rows = sorted({a for a,b,c in base if c-2*width < 9})
    anchors = [(r,r+width,outputs[2]) for r in coupled_rows] + [outputs]
    choices = []
    if all_inputs:
        covers=[tuple(3*i+a for a in p)+tuple(3*j+b for b in q)
                for i,j in combinations(range(3),2)
                for p,q in product(combinations(range(3),2),repeat=2)]
        cycles=[tuple(range(13)),(0,*range(13,27))]
    else:
        covers=[[c-18 for a,b,c in tower(2) if a==i] for i in range(9)]
        cycles=[(0,1,4,5,6),(0,2,3,7,8)]
    m=len(covers)
    private=[]
    for g,o in enumerate(outputs):
        a0=outputs[-1]+1+2*m*g
        b0=a0+m
        rows=[(a0+r,b0+r,o) for r in range(m)]
        anchors.extend(rows)
        links=[]
        for grp, labels in enumerate(cycles):
            for step,(i,j) in enumerate(zip(labels,labels[1:]+labels[:1])):
                offset=(a0,b0)[(grp+step)%2]
                links.append((offset+i,offset+j,o))
        links.extend((a0+i,b0+i,width*g+c) for i,group in enumerate(covers) for c in group)
        choices.extend(links)
        private.append(rows+links)
    return base, tuple(anchors+choices), outputs,private


def crossing_witness(height, all_inputs=False):
    base, outside, outputs,private = disjoint_parts(height,all_inputs)
    laws = base+outside
    good = gate(laws)
    if not good.ok:
        return {'height':height,'refusal':vars(good)}
    independent_missing=projections(laws)
    assert not independent_missing
    width = 3**height
    real = {x for t in base for x in t}
    deletion = set(raw_deletion_witnesses(laws,range(len(laws))))
    spares = [i for i in range(len(base),len(laws)) if i not in deletion]
    # Every mixed word and all non-law equal words have witnesses at the
    # terminal stage. A future law can require an extra equality witness.
    # A deletion witness supplies it at every earlier prefix; check the rest.
    selectors = [max(max(t) for t in laws)+2+i for i in range(len(laws))]
    rules = [[-s,*c] for s,t in zip(selectors,laws) for c in nae_clauses((t,))]
    prefix_queries=0
    with Solver(bootstrap_with=rules) as sat:
        for i in range(len(base),len(laws)):
            assert real.intersection(laws[i]), i
            real.update(laws[i])
            for j in spares:
                if j>i and real.issuperset(laws[j]):
                    assert sat.solve(assumptions=selectors[:i+1]+[-(x+1) for x in laws[j]]), (i,j)
                    prefix_queries+=1
    # Independent deterministic majority circuits on the three blocks.
    fresh=max(max(t) for t in laws)+2
    top=[]
    majority=[]
    for g in range(3):
        members = list(range(width*g+1,width*g+10))
        for _ in range(2):
            following=[]
            for i in range(0,len(members),3):
                r=fresh;fresh+=1
                for a,b in combinations(members[i:i+3],2):
                    majority.extend([[-a,-b,r],[a,b,-r]])
                following.append(r)
            members=following
        top+=members
    with Solver(bootstrap_with=list(nae_clauses(laws))+majority) as sat:
        discrepancies=[sat.solve(assumptions=[r,-(x+1)]) for r,x in zip(top,outputs)]
        words=[''.join(map(str,words)) for words in product((0,1),repeat=3)
               if sat.solve(assumptions=[r if v else -r for r,v in zip(top,words)])]
    assert not any(discrepancies) and len(words)==6
    # Dropping the joining knot leaves the crossing bound by the old tower.
    join=tuple(outputs)
    with Solver(bootstrap_with=nae_clauses(t for t in laws if t!=join)) as sat:
        assert not sat.solve(assumptions=[-(x+1) for x in outputs])
    # All tower laws can be removed together for the selected crossing.
    with Solver(bootstrap_with=list(nae_clauses(outside))+majority) as sat:
        assert not sat.solve(assumptions=[-r for r in top])
    circuit,root_ids=roots(height)
    # Keep every circuit variable outside the encoded stage and its selectors.
    n0=3*width
    shift=selectors[-1]+1
    renamed=lambda x: x+1 if x<n0 else x+shift
    old_top=[renamed(x) for x in root_ids]
    full_top_rules=[]
    for a,b,c,r in circuit:
        for u,v in combinations((renamed(a),renamed(b),renamed(c)),2):
            full_top_rules.extend([[-u,-v,renamed(r)],[u,v,-renamed(r)]])
    with Solver(bootstrap_with=rules+full_top_rules) as sat:
        words_of_tower=[''.join(map(str,w)) for w in product((0,1),repeat=3)
                        if sat.solve(assumptions=selectors+[r if v else -r for r,v in zip(old_top,w)])]
        needed=[i for i in range(len(base)) if sat.solve(
            assumptions=selectors[:i]+selectors[i+1:]+[-r for r in old_top])]
    # Input restriction: 110 / 011 / 000 has positive recursive reading
    # but no all-one four-leaf witness of the type these nine pairs enforce.
    diagnostic={}
    if all_inputs:
        retained=[]
        for g in range(3):
            with Solver(bootstrap_with=nae_clauses(private[g])) as sat:
                count=0
                for w in product(range(2),repeat=9):
                    read=sum(sum(w[i:i+3])>=2 for i in (0,3,6))>=2
                    pins=[(g*width+i+1)*(1 if v else -1) for i,v in enumerate(w)]
                    count+=sat.solve(assumptions=pins+[(outputs[g]+1)*(1 if read else -1)])
                retained.append(count)
        assert retained==[512]*3
        diagnostic['nine_bit_inputs_admitted_by_each_private_part']=retained
        private_vars=[{v for t in part for v in t} - set(range(3*width)) - set(outputs)
                      for part in private]
        assert all(a.isdisjoint(b) for a,b in combinations(private_vars,2))
        coupled=[t for t in outside if not any(set(t) & group for group in private_vars)]
        actual={x:r for x,r in zip(outputs,top)}
        # A constant word on one coupling would disprove preservation of
        # original states even if all three private parts accepted every input.
        with Solver(bootstrap_with=list(nae_clauses(base))+majority) as sat:
            for t in coupled:
                pins=[actual.get(x,x+1) for x in t]
                for sign in (-1,1):
                    assert not sat.solve(assumptions=[sign*v for v in pins])
        assert len(coupled)==19
        diagnostic['public_knots_entailed_by_original_laws_with_calculated_outputs']=len(coupled)
    else:
        input_pins=[x+1 if v=='1' else -(x+1) for x,v in enumerate('110011000')]
        with Solver(bootstrap_with=rules) as sat:
            assert sat.solve(assumptions=selectors[:len(base)]+input_pins)
            assert not sat.solve(assumptions=selectors+input_pins)
        diagnostic['A_word_allowed_before_and_excluded_after']='110011000'
    return {**diagnostic,'tower_height':height,'layer':2,'reading_indices':[0,width//9,2*width//9],
            'tower_laws':len(base),'outside_births':len(outside),'held_distinctions':len(real),
            'terminal_gate':good.ok,'unexpected_word_pairs_by_second_checker':len(independent_missing),
            'verified_legal_prefixes':len(outside),
            'additional_prefix_queries_for_implied_future_laws':prefix_queries,
            'written_knots_implied_by_others':len(laws)-len(deletion),
            'output_mismatches_possible':discrepancies,'words':words,'joining_knot_implied':True,
            'selected_crossing_bound_with_every_tower_law_removed':True,
            'whole_tower_top_words':words_of_tower,'tower_laws_needed_at_whole_tower_top':len(needed)}


def summarize(missing):
    out={}
    for name in ('mixed','unsigned'):
        rows=[(t,w) for t,w in missing if (len(set(w))!=1)==(name=='mixed')]
        out[name]={'pairs':len(rows),'first_eight':rows[:8]}
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true')
    args=p.parse_args()
    if args.pilot:
        now=perf_counter()
        print(shadow(1),perf_counter()-now)
    else:
        out={'order_of_signs':'A, B, C; 1 exchanges the values of that calculated reading',
             'tower_and_three_top_readings_height_2':shadow(2),
             'two_groups_by_recursive_gadgets_third_by_nineteen_births':joint_stage(False),
             'separate_pairs_for_C':joint_stage(True),
             'whole_crossings':[crossing_witness(h) for h in (2,3)],
             'whole_crossing_with_all_inputs':crossing_witness(3,True)}
        (HERE/'crossing_counts.json').write_text(json.dumps(out,indent=2)+'\n')
