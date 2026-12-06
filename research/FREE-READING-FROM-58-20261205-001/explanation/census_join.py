"""Recheck every jointly passing static alternative through the frozen chronological reader."""
from collections import defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
ROOT = RESEARCH.parents[1]
SCOPE = RESEARCH.name
FAMILY = Path(SCOPE) / (SCOPE + '-E001_free')
sys.path.insert(0, str(ROOT / 'experiments' / FAMILY))
import physical
import reading

SEAL = 'da45a66aab45f7ddc8043217a3207efe41bd1021'
CODE = '8f5cc760a88a1c6fb9822229ea841f6e4620b9c9'


def sealed(path):
    return subprocess.check_output(['git','show',f'{SEAL}:{path}'],cwd=ROOT)


def run():
    eng=physical.registered()
    exp=ROOT/'experiments'/FAMILY
    eng.check_seal(CODE,(exp/'physical.py',exp/'reading.py',exp/'job.py',exp/'run.py'))
    source=physical.fixed()
    signed_file=RESEARCH/'one_birth/signed_counterfactual.json'
    payment_file=RESEARCH/'one_birth_payment/result.json'
    raw=json.loads(signed_file.read_bytes())['summary']['raw_complete_cases']
    options=json.loads(payment_file.read_bytes())['evidence']['options']
    by_law=defaultdict(list)
    for row in options:
        by_law[row['stream'], row['before_actual_birth'], tuple(row['knot'])].append(row)
    assert len(by_law)==217 and len(options)==234
    histories=[]
    short=[]
    for candidate in raw:
        stream, age, law=candidate['stream'],candidate['before_birth'],tuple(candidate['law'])
        for option in by_law[stream,age,law]:
            if not option['all_eleven']:
                continue
            tape=json.loads(sealed(Path('artifacts')/FAMILY/'streams'/f'stream-{stream}'/'physical.json'))
            state=source['stage']; cursor=reading.start(source['base'],source['births'],source['events'])
            start=age-59
            for event in tape['accepted_events'][:start]:
                knot=tuple(event['knot']);state=state+(knot,)
                assert cursor.observe(event['birth'],knot,state,offer=event) is None
            actually_drawn=tape['accepted_events'][start]
            assert actually_drawn['birth']==age and tuple(actually_drawn['knot'])!=law
            pair=tuple(option['payer']); third,=set(law)-set(pair)
            support=[i for i,knot in enumerate(state) if set(pair)<=set(knot)]
            held_pairs={p for knot in state for p in combinations(knot,2)}
            width=max(max(knot) for knot in state)+1
            # The old-name branch draws uniformly over all names, including the two endpoints.
            assert support and max(law)<width and law not in state
            tip=state+(law,)
            alternative={'absolute_birth':age,'birth':age,'held_pair':pair,'third':third,'knot':law,
                         'verdict':'accepted','stage_sha256':eng.digest(tip),'payer_roster_indices':support,
                         'provenance':'Verified unoffered alternative at the recorded prefix. No RNG event or raw draw number.'}
            decision=cursor.observe(age,law,tip,offer=alternative)
            assert decision and decision['birth']==age and decision['holder']==candidate['panel']['holder']
            tip_loss=next(loss for loss in cursor.losses if loss['birth']==age and loss['slot']==candidate['panel']['slot']
                          and loss['holder']==candidate['panel']['holder'])
            last_lines=cursor.steps[-1]['arms']
            assert tip_loss['primary'] and len(last_lines)==11 and all(row['passes'] for row in last_lines.values())
            pp=candidate['panel'];stats={}
            for word,detail in tip_loss['signed'].items():
                expected=pp['signed'][word]['counts']
                got={k:len(vals) for k,vals in detail['original_restorations'].items()}
                assert got=={'bare_K':expected['restorations']['omit_58'],'omit_D':expected['restorations']['omit_D'],'omit_J':expected['restorations']['omit_J']}
                assert detail['intact_siblings']['cohort']==expected['intact_support']==expected['preserved_sibling']
                assert detail['intact_siblings']['all_survive'] and detail['restored_works_intact']['counts']['same_original_and_h_forces_g_flip']==expected['immediate_same_h_switches_44']
                assert detail['restored_works_intact']['counts']['all_intact_completions_force_g_flip']==expected['44_forced_even_when_h_released']
                stats[word]={'original_siblings':expected['preserved_sibling'],'immediate_returns':got['bare_K'],
                             'fixed_new_holder_forces_44':expected['immediate_same_h_switches_44'],'lower_returns':got['omit_D'],'introducing_returns':got['omit_J']}
            cut_raw=actually_drawn['raw_draw']-1
            info={'stream_zero_based':stream,'before_actual_birth':age,'unoffered_knot':law,'payer':pair,'third':third,
                  'actually_drawn':{'payer':actually_drawn['held_pair'],'third':actually_drawn['third'],'knot':actually_drawn['knot']},
                  'new_holder':tip_loss['holder'],'holder_birth':tip_loss['holder_birth'],'target':tip_loss['axes'],'lost':tip_loss['words'],
                  'fixed_input_counts':stats,'names':width,'held_pairs':len(held_pairs),
                  'raw_offer_probability':str(Fraction(9,10*width*len(held_pairs))),
                  'raw_probability_given_this_pair':str(Fraction(9,10*width))}
            short.append(info)
            histories.append({'case':info,'lower':source['base'],'actual_upper_prefix':source['events']+tuple(tape['accepted_events'][:start]),
                              'verified_unoffered_tip':alternative,'inherited_source':source['reference'],'fresh_seed_of_observed_prefix':tape['seed'],
                              'observed_raw_prefix_on_fresh_stream':tape['raw'][:cut_raw],
                              'replay_result':decision,'canonical_relation':tip_loss['canonical'],
                              'all_chronological_payments_after_the_mark':cursor.steps,'signed':tip_loss['signed'],
                              'paid_and_literal_tables':tip_loss['paid_and_literal_tables']})
    distinct=lambda row:(row['stream_zero_based'],row['before_actual_birth'],tuple(row['unoffered_knot']))
    assert len(short)==4 and len({distinct(row) for row in short})==3
    data={'scope':'Static replay of verified unoffered alternatives through the actual frozen reader. These alternatives are excluded from the freely sampled histories. The raw proposal masses are conditional on the given fixed physical prefix and are not probabilities for a whole history.',
          'science_seal':SEAL,'code_seal':CODE,'new_random_draws':0,
          'input_hashes':{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [signed_file,payment_file]},
          'counts':{'stages_and_knots':len(by_law),'payer_choices':len(options),'physical_legal_knots':sum(any(x['physical'] for x in opts) for opts in by_law.values()),
                    'all_eleven_payable_knots':sum(any(x['all_eleven'] for x in opts) for opts in by_law.values()),
                    'raw_signed_cases':len(raw),'all_eleven_signed_knots':len({distinct(row) for row in short}),
                    'all_eleven_signed_payer_choices':len(short),'sampled_witnesses':0},'passing':short}
    (HERE/'census_join.json').write_text(json.dumps(data,indent=2)+'\n')
    blob=json.dumps(histories,separators=(',',':')).encode()
    (HERE/'legal_continuations.json.gz').write_bytes(gzip.compress(blob,mtime=0))
    print(json.dumps(data['counts']))
    for c in short:
        print(c['stream_zero_based']+1,c['before_actual_birth'],c['unoffered_knot'],c['payer'],c['held_pairs'],c['names'],c['raw_offer_probability'])


if __name__=='__main__':
    run()
