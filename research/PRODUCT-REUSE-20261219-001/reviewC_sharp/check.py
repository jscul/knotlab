"""Small independent physical word checks and a local reduced-row control."""

import argparse
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2] / 'NEEDED-CHOICES-20261219-001' / 'referee'))
from check_matched import Family,Section


def pay(f,a,i,b,j,label):
    f.pay((a,i),(b,j),label)


def opening():
    f=Family('R')
    pay(f,'R',0,'R',1,'X')
    return f


def read_odd(f,g):
    p,q=g+'P',g+'Q'
    pay(f,g,0,g,1,p)
    pay(f,g,2,g,3,q)
    pay(f,g,4,p,0,g+'I')
    pay(f,g,5,q,0,g+'J')


def available(section,label,sign):
    return [bool(row & section.supported(label,sign)) for row in section.by_source]


def simple_table(widths,previous=None):
    # Explicit missing words on all letters, kept in group order R, X, Y.
    # For the second draw restore the other two R in both orientations.
    result=set()
    if previous is None:
        for word in range(1<<sum(widths)):
            r,x=word&15,word>>4
            if r not in (0,15) and x not in (0,63) and word.bit_count()%2==1:
                result.add(word)
        return result
    for word in range(1<<sum(widths)):
        r,x,y=word&3,(word>>2)&63,word>>8
        if y in (0,63):
            continue
        minipair=1^(y.bit_count()%2)
        if all((r|(a<<2)|((a^minipair)<<3)|(x<<4)) in previous for a in (0,1)):
            result.add(word)
    return result


def pair_menu(words,n):
    return sum(any((w^((1<<i)|(1<<j))) in words for w in words)
               for i,j in combinations(range(n),2))


def four_used_controls():
    # Includes a fourth original used alone, a simultaneous third/fourth,
    # a payment touching neither original holder before the fourth was spent,
    # and a single payment on the fourth and fifth X.
    chosen=[
        [('X',0,'X',1,'P'),('X',2,'X',3,'J')],
        [('X',0,'X',1,'P'),('X',2,'P',0,'Q'),('X',3,'Q',0,'J')],
        [('X',0,'X',1,'P'),('P',0,'P',1,'V'),('X',2,'X',3,'J')],
        [('X',0,'X',1,'P'),('X',2,'P',0,'Q'),('X',3,'X',4,'J')],
    ]
    data=[]
    for pattern in chosen:
        f=opening()
        for p in pattern:
            pay(f,*p)
        remaining_x=len(f.groups['X'])
        if remaining_x==2:
            # Use exactly three J, including a payment through another issue.
            pay(f,'J',0,'J',1,'VJ')
            pay(f,'J',2,'VJ',0,'WJ')
        s=Section(f)
        def meets(a,b):
            return 0 in s.two(s.labels.index(a),s.labels.index(b))
        assert meets('R','X') and meets('R','J')
        pay(f,'R',2,'R',3,'candidate')
        odd=available(Section(f),'candidate',1)[0]
        if remaining_x==2:
            assert odd
        data.append({'remaining_X':remaining_x,'remaining_J':len(f.groups['J']),
                     'R_meets_X_and_J':True,'R_double_supports_odd':odd})
    return data


def other_witnesses():
    f=opening()
    read_odd(f,'X')
    pay(f,'R',2,'R',3,'D1')
    first=Section(f)
    assert available(first,'D1',0)[0] and not available(first,'D1',1)[0]
    assert 0 in first.two(first.labels.index('R'),first.labels.index('R'))
    pay(f,'R',4,'R',5,'D2')
    second=Section(f)
    for d in ['D1','D2']:
        assert available(second,d,0)[0] and not available(second,d,1)[0]
    f=opening()
    pay(f,'R',2,'X',0,'U')
    pay(f,'X',1,'X',2,'T')
    read_odd(f,'U')
    read_odd(f,'T')
    s=Section(f)
    for h,row in enumerate(s.by_source):
        pair=[s.labels.index(g) for g in ('R','X')]
        for i,rc in enumerate(s.alphabets[pair[0]]):
            for j,xc in enumerate(s.alphabets[pair[1]]):
                present=bool(row&s.mask[pair[0]][i]&s.mask[pair[1]][j])
                required=(xc.sample not in (0,7) and (h==1 or rc.sample not in (0,7))
                          and (rc.sample.bit_count()+xc.sample.bit_count())%2==(1^h))
                assert present==required
    assert 0 in s.two(s.labels.index('R'),s.labels.index('X'))
    assert 1 in s.two(s.labels.index('R'),s.labels.index('X'))
    pay(f,'R',3,'X',3,'D')
    d=Section(f)
    assert available(d,'D',0)==[True,True] and available(d,'D',1)==[False,True]
    # Sharpen the fourth-U deadline. The three disjoint V readers are exactly
    # odd sign tests at a common word; pull these tests back separately.
    f=opening()
    pay(f,'R',2,'X',0,'U')
    for k in range(3):
        pay(f,'X',1+k,'U',k,f'V{k}')
    pay(f,'R',3,'U',3,'D')
    sharp=Section(f)
    required=sharp.every
    for k in range(3):
        required &= sharp.supported(f'V{k}',1)
    even=[bool(row&required&sharp.supported('D',0)) for row in sharp.by_source]
    odd=[bool(row&required&sharp.supported('D',1)) for row in sharp.by_source]
    assert even==[True,True] and odd==[False,True]
    return {'two_direct_children_both_even':True,'one_payer_child_even_at_both':True,
            'one_payer_child_odd_by_entrance':available(d,'D',1),
            'candidate_spends_fourth_U_even_by_entrance':even,
            'candidate_spends_fourth_U_odd_by_entrance':odd}


def check_sites(maxwidth):
    total=0
    for n in range(3,maxwidth+1):
        allwords=set(range(1<<n))
        even={w for w in allwords if not w.bit_count()%2}
        rows={'P_even':even,'P_odd':allwords-even,'Q':{w for w in allwords if w.bit_count()==n-1}}
        if n>=4:
            rows['T']=even-{0}
            for weight in range(4,n+1,2):
                rows[f'C{weight}']=even-{0,(1<<weight)-1}
        for tag,allowed in rows.items():
            flexible=tag!='Q' and not (n==4 and tag=='C4')
            for i,j in combinations(range(n),2):
                mask=(1<<i)|(1<<j)
                kinds={((w>>i)^(w>>j))&1 for w in allowed if (w^mask) in allowed}
                assert kinds==({0,1} if flexible else {1}),(n,tag,i,j,kinds)
                total+=1
    return total


def run(pilot):
    first=simple_table([4,6]); result={'first_rows':len(first),'first_pairs':pair_menu(first,10)}
    assert result=={'first_rows':432,'first_pairs':45}
    if pilot:
        result['local_site_pairs']=check_sites(4)
        return result
    second=simple_table([2,6,6],first)
    result.update(second_rows=len(second),second_pairs=pair_menu(second,14))
    assert result['second_pairs']==91
    result['local_site_pairs']=check_sites(9)
    result['fourth_x']=four_used_controls()
    result.update(other_witnesses())
    p0=Fraction(6,45)*Fraction(25,91)
    p2=Fraction(comb(6,5),comb(10,5))+Fraction(comb(6,4),comb(10,4))**2
    result.update(P_zero_lower=str(p0),P_two_upper=str(p2),mean_upper=str(1+p2-p0))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    start=time.perf_counter()
    data=run(parser.parse_args().pilot)
    data['seconds']=round(time.perf_counter()-start,5)
    print(json.dumps(data,indent=2))
