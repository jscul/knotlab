"""Combine all native paid orders at the first terminal size, using verified donor exclusion."""
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import cache
from math import factorial,prod
from pathlib import Path
import gzip
import json

HERE=Path(__file__).resolve().parent


@cache
def specified(bits):
    # The earliest edge of the random permutation of a path determines two residual paths.
    if not bits:
        return Fraction(1)
    return sum((specified(bits[:max(0,i-1)])*specified(bits[i+2:])
                for i,wanted in enumerate(bits) if wanted), Fraction(0))/len(bits)


def exact(q):
    return [str(q.numerator),str(q.denominator)]


def number(q):
    return Fraction(int(q[0]),int(q[1]))


def scientific(q):
    with localcontext() as c:
        c.prec=13
        return '{:.9E}'.format(Decimal(q.numerator)/Decimal(q.denominator))


def main():
    with gzip.open(HERE/'results.json.gz','rt') as f:
        run=json.load(f)
    excluded=json.loads((HERE/'first_donor.json').read_text())
    assert excluded['inherited_dictionary_sha256']==run['full_language_sha256']
    cases=[];combined=[Fraction(0),Fraction(0)];all_checked=[Fraction(0),Fraction(0)]
    for c in run['cases']:
        minimum=c['min_matching_size'];d=excluded['four_starts'][c['source']]
        assert d['minimum'] is None and d['complete_through']>=minimum-1
        paths=[]
        for cycle,chunk in c['connected_components']:
            assert not cycle
            paths.append([tuple(p) for p in chunk])
        choices=[r for r in c['all_tested_sets'] if len(r['native_pairs'])==minimum]
        assert len(choices)==c['maximal_sets_by_size'][str(minimum)]
        mass=Fraction(0);allmin=Fraction(0);orders=0
        for r in choices:
            selected={tuple(p) for p in r['native_pairs']}
            p=prod(specified(tuple(e in selected for e in component)) for component in paths)
            assert p>0
            allmin+=p
            if r['terminal']:
                orders+=factorial(minimum)
                mass+=p
        w=c['literal_minimum_witness']
        prefix=[number(w['unconditional_path_paid'])/number(w['conditional_path_paid']),
                number(w['unconditional_path_uniform_writes'])/number(w['conditional_path_uniform_writes'])]
        origin=[q*mass for q in prefix]
        for i in range(2):combined[i]+=origin[i]
        min_or_all=mass
        if c['small_exact_all_exception_only_terminal_mass_by_size'] is not None:
            full_small=c['small_exact_all_exception_only_terminal_mass_by_size']
            small=full_small[str(minimum)]
            assert mass==number(small['actual_paid_action_mass'])==number(small['distinct_written_knot_mass'])
            assert orders==small['paid_orders_count']
            min_or_all=sum((number(x['actual_paid_action_mass']) for x in full_small.values()),Fraction(0))
            assert min_or_all==sum((number(x['distinct_written_knot_mass']) for x in full_small.values()),Fraction(0))==1
        for i in range(2):all_checked[i]+=prefix[i]*min_or_all
        cases.append({'source':c['source'],'minimum_added_births':minimum,'minimum_matchings':len(choices),
                      'native_paid_histories_ending_at_minimum':orders,'all_minimum_matching_mass':exact(allmin),
                      'actual_minimum_terminal_mass_conditional_on_start':exact(mass),
                      'distinct_written_minimum_terminal_mass_conditional_on_start':exact(mass),
                      'conditional_minimum_terminal_decimal':scientific(mass),
                      'unconditional_archived_paid_prefix_then_any_minimum_terminal':exact(origin[0]),
                      'unconditional_archived_same_written_prefix_then_any_minimum_terminal':exact(origin[1]),
                      'unconditional_paid_decimal':scientific(origin[0]),'unconditional_written_decimal':scientific(origin[1])})
    result={'cases':cases,'sum_disjoint_seed_path_lower_bound_paid':exact(combined[0]),
            'sum_disjoint_seed_path_lower_bound_distinct_written':exact(combined[1]),
            'sum_paid_decimal':scientific(combined[0]),'sum_distinct_written_decimal':scientific(combined[1]),
            'archive_lower_bound_all_small_and_minimum_large':{'paid':exact(all_checked[0]),
                'distinct_written':exact(all_checked[1]),'paid_decimal':scientific(all_checked[0]),
                'distinct_written_decimal':scientific(all_checked[1])}}
    (HERE/'masses.json').write_text(json.dumps(result,indent=2)+'\n')
    for c in cases:
        print(c['source'],c['native_paid_histories_ending_at_minimum'],c['actual_minimum_terminal_mass_conditional_on_start'],c['unconditional_paid_decimal'])
    print('disjoint lower bounds',result['sum_paid_decimal'],result['sum_distinct_written_decimal'])


if __name__=='__main__':
    main()
