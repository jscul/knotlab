"""Check the producer's five specific terminal transcripts and both denominators from ABC."""

from fractions import Fraction
from functools import lru_cache
from gzip import open as gzopen
from hashlib import sha256
import json

from physical_menu import Physical, RESEARCH, Table


def fingerprint(rows):
    return sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()


def as_fraction(ab):
    return Fraction(int(ab[0]),int(ab[1]))


def run():
    law=Table()
    @lru_cache(maxsize=2048)
    def menus(rows):
        return Physical(rows).offers(law)[0]
    directory=RESEARCH/'RANDOM-ORDER-WEAVE-20261206-001A'
    with gzopen(directory/'bfs/ABC.json.gz','rt') as f:sr=json.load(f)['earliest_terminal']
    with gzopen(directory/'matchings/results.json.gz','rt') as f:large=json.load(f)
    jobs=[]
    for case in large['cases']:
        jobs.append((case['source'],case['archived_knots'],case['literal_minimum_witness']))
    seed=[]
    for s in sr['paid_tail']:
        seed.append({'before':s['number_of_knot_written']-1,'payer':s['payer'],'third':s['third'],
                     'write':s['knot'],'menu_size':s['menu_size'],'distinct_writes':s['distinct_literal_writes'],
                     'paying_sites_for_this_write':len(s['same_write_alternative_payers']),
                     'next_sha256':s['after_roster_sha256']})
    jobs.insert(0,('ABC',1,{'chronological_from_ABC':seed}))
    out=[]
    for name,t0,case in jobs:
        rows=((0,1,2),);chain=(Fraction(1),)*3; given=None
        for s in case['chronological_from_ABC']:
            if len(rows)==t0: given=chain
            m=menus(rows); written=tuple(s['write']); p=tuple(s['payer']);z=s['third']
            assert len(rows)==s['before'] and (p,z,written) in m
            distinct={t for _,_,t in m}; choice=sum(t==written for _,_,t in m)
            assert (len(m),len(distinct),choice)==(s['menu_size'],s['distinct_writes'],s['paying_sites_for_this_write'])
            chain=(chain[0]/len(m),chain[1]/len(distinct),chain[2]*choice/len(m))
            rows=tuple(sorted((*rows,written)))
            assert fingerprint(rows)==s['next_sha256']
        end=Physical(rows); m,scans=end.offers(law,True)
        assert not m and end.faithful()
        if name=='ABC':
            assert list(chain)==[as_fraction(sr['conditional_payer_probabilities'][key]) for key in
                    ('exact_payer_third_sequence_under_action_uniform','literal_write_sequence_under_row_uniform','literal_write_sequence_under_action_uniform')]
        else:
            assert rows==tuple(map(tuple,case['terminal_full_roster']))
            assert {p for p,_,_ in scans}=={tuple(x['payer']) for x in case['every_terminal_payer']}
            for j,k in enumerate(('unconditional_path_paid','unconditional_path_uniform_writes','unconditional_same_roster_path_under_paid_weighting')):
                assert chain[j]==as_fraction(case[k])
            assert chain[0]/given[0]==as_fraction(case['conditional_path_paid'])
            assert chain[1]/given[1]==as_fraction(case['conditional_path_uniform_writes'])
        out.append({'start':name,'actual_source_knots':t0,'terminal_knots':len(rows),'terminal_names':len(end.counts),
                    'final_actual_singly_held_all_idle':len(scans),'full_transcript_sha256':fingerprint(rows),
                    'conditional_paid_history_mass':str(chain[0]/given[0]),
                    'unconditional_paid_history_mass':str(chain[0]),
                    'unconditional_written_history_mass':str(chain[1])})
    return {'all_five_from_ABC':out,'independent_full_intermediate_menus_reused':menus.cache_info().hits,
            'independent_distinct_full_intermediate_menus':menus.cache_info().currsize}


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
