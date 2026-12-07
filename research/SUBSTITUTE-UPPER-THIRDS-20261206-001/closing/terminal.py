"""Check every finite premise of the arbitrary-panel terminal argument."""

from fractions import Fraction
from itertools import combinations
import json

from pysat.solvers import Minisat22

from elementary import forced_originals
from immediate import HERE, PREVIOUS, menus, prior, readout, save


def physical_union(stage,n):
    """Partition the upper-born distinctions by their written connections at fixed originals."""
    left={}
    def representative(v):
        left.setdefault(v,v)
        while v!=left[v]:
            v=left[v]
        return v
    for row in stage:
        grown=[v for v in row if v>=n]
        if grown:
            key=representative(grown[0])
            for v in grown[1:]:
                left[representative(v)]=key
    groups={}
    for v in sorted(left):
        groups.setdefault(representative(v),[]).append(v)
    return sorted(groups.values())


def grown_marks(source):
    rows=[]
    conditions=forced_originals(source)
    for ix,(pair,z,new) in enumerate(source.tape):
        if new:
            continue
        pre=source.base+menus.laws(source.tape[:ix])
        prepare=source.tape[ix-1]
        u,h=pair
        assert prepare[2] and prepare[1]==h and u in prepare[0]
        anchor,=set(prepare[0])-{u}
        assert all(anchor in row for row in pre[:-1] if u in row)
        assert [r for r in pre if h in r]==[menus.law(prepare)]
        rows.append({'age':ix+1,'old':z,'u':u,'newly_served_h':h,'previous_companion':anchor,
                     'both_rows':[menus.law(prepare),menus.law((pair,z,False))],
                     'originals_for_h_zero':conditions(h,0)})
    return rows


def a_full_check(source, age, row, old_marks):
    n=source.n
    real=source.base+menus.laws(source.tape[:age-1]); fresh=source.tape[age-2][1]
    y_l=source.tape[age-1][0][0]; y_r=source.tape[age-1][1]
    roots=[next(m for m in old_marks if m['newly_served_h']==v) for v in (y_l,y_r)]
    assert all(all(m['u'] in t for t in real if m['newly_served_h'] in t) for m in roots)
    assert min(source.tape[-2][0])>=n
    groups=physical_union(real,n)
    assert len(groups)==2 and [sum(m['newly_served_h'] in g for m in old_marks) for g in groups]==([1,1] if n==47 else [3,3])
    costs=tuple(sorted((y_l,y_r,fresh)))
    held=menus.holds(real)
    spellings=[(p,next(iter(set(costs)-set(p)))) for p in combinations(costs,2) if p in held]
    assert spellings==[(source.tape[-1][0],source.tape[-1][1])]
    # Witness both available values of h and the unique value of every earlier grown name.
    if n==47:
        raw=readout.parent_raw(n,source.base,source.leaves[0])
    else:
        raw=prior.read(prior.ARCHIVE_139)['three_complete_paid_receipts'][2]['winner']['raw']
    signs=[]
    for s in raw['signs']:
        state=int(s['original'],16); pins=readout.fixed_original(n,state)
        domains={}
        with Minisat22(bootstrap_with=readout.cnf(real)) as board:
            for v in range(n,fresh+1):
                domains[v]=[bit for bit in (0,1) if board.solve(assumptions=pins+(readout.lit(v,bit),))]
        assert all(len(bits)==(2 if v==fresh else 1) for v,bits in domains.items())
        assert domains[y_l]==domains[y_r]
        for name in (y_l,y_r):
            parent=next(m for m in old_marks if m['newly_served_h']==name)
            shortened=source.base+menus.laws(source.tape[:parent['age']-1]+source.tape[parent['age']:age-1])
            with Minisat22(bootstrap_with=readout.cnf(shortened)) as cut:
                assert not cut.solve(assumptions=pins+(readout.lit(parent['u'],domains[name][0]),))
                assert all(cut.solve(assumptions=pins+(readout.lit(name,bit),)) for bit in (0,1))
            signed=domains[name][0]
            assert all((state>>v&1)==b for v,b in forced_originals(source)(name,signed))
        signs.append({'signed_original':hex(state),'both_parent_sign':domains[y_l][0],'complete_grown_domains':domains})
    return {'required_earlier_marks':old_marks,'separate_upper_born_components':groups,'necessary_parents':(y_l,y_r),
            'newly_prepared_name':fresh,'only_possible_physical_row':costs,'held_spellings_for_this_row':spellings,
            'signed_reference_checks':signs,'earlier_count_in_each': [sum(m['newly_served_h'] in g for m in old_marks) for g in groups]}


def main():
    sources=prior.sources()
    previous=PREVIOUS/'prices/alternative_menu.json'
    assert prior.file_sha(previous)=='5ed5ec435c0ea1ae54624ba6b1fa7d08498c82603999301138a31f99530c5858'
    result=[]
    for entry in json.loads(previous.read_bytes())['rows']:
        n,age=entry['lower_names'],entry['age']
        source=sources[n]
        stage=source.base+menus.laws(source.tape[:age-1])
        assert prior.object_sha(stage)==entry['stage_sha256']
        held=sorted(menus.holds(stage)); width=len({v for row in stage for v in row})
        companions=prior.faithful.pair_families(stage)
        good=[p for p in held if not companions[p[0]]&companions[p[1]]]
        assert all((p in good)==(prior.faithful.fresh_refusal(stage,p) is None) for p in held)
        old_marks=[m for m in grown_marks(source) if m['age']<age]
        depth=2 if n==47 else 3
        needed=2**depth-2
        row=None
        if len(old_marks)==needed:
            assert age==len(source.tape)
            row=a_full_check(source,age,entry,old_marks)
        else:
            assert len(old_marks)<needed
        eligible=int(row is not None)
        result.append({'n_original':n,'age':age,'whole_depth':depth,'n_present':width,'H_held':len(held),
            'G_eligible_fresh':len(good),'fresh_rejected':[tuple(p) for p in held if p not in good],
            'earlier_independent_old_mark_minimum':needed,'earlier_old_marks_present':len(old_marks),
            'other_legal_old_on_designated_payer':entry['L'],'S_immediate_all_payers':eligible,
            'substitutes_immediate_all_payers':0,'old_qualifying_to_fresh_mass':str(Fraction(9*eligible,width*len(good))),
            'all_payer_raw_mass':str(Fraction(9*eligible,10*width*len(held))),
            'fraction_of_all_eligible_fresh_and_whole_depth_offers':str(Fraction(9*eligible,width*len(good)+9*eligible)),
            'terminal':row})
    save('terminal.json',result)
    for r in result:
        print(r['n_original'],r['age'],r['n_present'],r['H_held'],r['G_eligible_fresh'],r['S_immediate_all_payers'],
              r['old_qualifying_to_fresh_mass'],r['all_payer_raw_mass'])


if __name__=='__main__':
    main()
