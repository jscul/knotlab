"""Check the top directly on raw stages and classify every grouping of a fixed set of nine blocks."""
import argparse
import json
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
from pysat.solvers import Solver

WORD6 = {1, 2, 3, 4, 5, 6}
HERE = Path(__file__).resolve().parent


def laws_for_control(kind):
    upper = [(i, 3 + i, 6 + (i + d) % 3) for d in (0, 1) for i in range(3)]
    used = [0] * 9
    laws = []
    for a, b, c in upper:
        if kind == 'six' or kind == 'tie':
            if kind == 'tie' and a == 2:
                continue
            for d in (0, 1):
                for r in range(3):
                    laws.append((3*a+r, 3*b+r, 3*c+(r+d)%3))
        else:
            for r, s in product((0, 1), repeat=2):
                laws.append((3*a+used[a]+r, 3*b+used[b]+s, 3*c+used[c]+(r^s)))
            for i in (a,b,c):
                used[i] += 1
    if kind == 'tie':
        for r in range(3):
            x, y = 6+r, 15+r
            a,b,c,d = range(27+4*r,31+4*r)
            laws.extend(((x,y,a),(x,y,b),(a,b,c),(a,b,d),(c,d,x)))
    return laws


def unsigned(words, subset):
    return {sum(((w >> place) & 1) << i for i,place in enumerate(subset)) for w in words}


def top_word(word, grouping):
    return sum((sum((word >> i) & 1 for i in part) >= 2) << j for j,part in enumerate(grouping))


def partitions(items):
    if not items:
        yield ()
        return
    first = items[0]
    for a,b in combinations(items[1:],2):
        rest = tuple(i for i in items[1:] if i not in (a,b))
        for others in partitions(rest):
            yield ((first,a,b),) + others


def analyze_nine(words):
    triples = [t for t in combinations(range(9),3) if unsigned(words,t) == WORD6]
    crossings_per = {}
    actual = free = improper = 0
    for p in partitions(tuple(range(9))):
        if {top_word(w,p) for w in words} != WORD6:
            continue
        actual += 1
        crossing = [t for t in triples if all(len(set(t) & set(g)) == 1 for g in p)]
        crossing_key = str(len(crossing))
        crossings_per[crossing_key] = crossings_per.get(crossing_key,0) + 1
        if len(crossing) != len(triples):
            improper += 1
        free_words = [i for i in range(512) if all(len({(i >> x) & 1 for x in t}) > 1 for t in crossing)]
        free += {top_word(i,p) for i in free_words} == WORD6
    return {'proper_ternary_NAE_projections': triples, 'distinct_partitions':280,
            'top_NAE_partitions': actual,'top_NAE_partitions_by_crossing_triples':crossings_per,
            'crossing_relations_alone_suffice':free,'top_NAE_partitions_with_noncrossing_NAE_projection':improper}


class RawReader:
    def __init__(self, laws):
        self.laws = [tuple(v+1 for v in law) for law in laws]
        n = max(max(law) for law in self.laws)
        self.names = n
        self.selectors = list(range(n+1,n+len(laws)+1))
        self.number = n+len(laws)
        self.base = []
        for on,law in zip(self.selectors,self.laws):
            self.base += [[-on,*law],[-on,*[-v for v in law]]]
        self.solver = Solver(bootstrap_with=self.base)
        self.memo = {}

    def close(self):
        self.solver.delete()

    def majority(self, bits):
        key = tuple(sorted(bits))
        if key in self.memo:
            return self.memo[key]
        self.number += 1
        out = self.number
        for x,y in combinations(bits,2):
            self.solver.add_clause([-x,-y,out])
            self.solver.add_clause([x,y,-out])
        self.memo[key] = out
        return out

    def block(self,b):
        return self.majority([i+1 for i in b])

    def bits_to_lits(self,ids,word):
        return [q if word >> i & 1 else -q for i,q in enumerate(ids)]

    def words(self,ids):
        return [w for w in range(1 << len(ids))
                if self.solver.solve(assumptions=self.selectors+self.bits_to_lits(ids,w))]

    def strict(self,block):
        return all(len(set(v+1 for v in block) & set(k)) <= 1 for k in self.laws)

    def local(self, bit, law):
        for pos in range(1,(1 << len(law))-1):
            args=self.selectors+self.bits_to_lits(law,pos)
            if self.solver.solve(assumptions=args+[bit]) and self.solver.solve(assumptions=args+[-bit]):
                return False
        return True

    def exact(self, grouping, locality=True):
        used=[v for g in grouping for b in g for v in b]
        assert len(grouping)==3 and all(len(g)==3 and all(len(b)==3 for b in g) for g in grouping)
        assert len(set(used))==27 and all(self.strict(b) for g in grouping for b in g)
        top=[self.majority([self.block(b) for b in group]) for group in grouping]
        words=self.words(top)
        if set(words)==WORD6:
            needed=[i for i in range(len(self.selectors)) if self.solver.solve(
                assumptions=self.selectors[:i] + self.selectors[i+1:] + [-self.selectors[i]] + [-t for t in top])]
            local=[(i,j) for i,t in enumerate(top) for j,law in enumerate(self.laws) if self.local(t,law)] if locality else None
        else:
            needed=local=None
        return {'top_words':words,'needed_laws':needed,'top_read_at_one_law':local}


def canonical(grouping):
    return tuple(sorted(tuple(sorted(tuple(sorted(b)) for b in group)) for group in grouping))


def orbit():
    groupings=set()
    for switches in range(512):
        names=list(range(27))
        for x in range(9):
            if switches >> x & 1:
                names[x], names[x+9] = names[x+9],names[x]
        g=[[[names[i] for i in range(b,b+3)] for b in range(j,j+9,3)] for j in range(0,27,9)]
        groupings.add(canonical(g))
    return groupings


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--controls',default='six,four,tie')
    p.add_argument('--archived',type=int,default=16)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    began=perf_counter()
    blocks=[tuple(range(i,i+3)) for i in range(0,27,3)]
    grouping=[blocks[i:i+3] for i in range(0,9,3)]
    result={}
    for kind in args.controls.split(','):
        laws=laws_for_control(kind)
        reader=RawReader(laws)
        middle=reader.words([reader.block(b) for b in blocks])
        fixed=reader.exact(grouping)
        assert all(reader.strict(b) for b in blocks)
        audit={'laws':len(laws),'middle_image_size':len(middle),'fixed':fixed,'on_fixed_nine':analyze_nine(middle)}
        if kind=='six':
            archived=json.loads((HERE.parent/'out'/'controls.json').read_text())['six']['two-layer checks']
            groupings=orbit()
            fixed_laws={tuple(sorted(k)) for k in laws}
            for x in range(9):
                swap=lambda v: x+9 if v==x else x if v==x+9 else v
                assert {tuple(sorted(swap(v) for v in k)) for k in laws}==fixed_laws
            assert len(groupings)==256
            assert {canonical(row['upper blocks']) for row in archived} <= groupings
            archive_rows=[]
            for row in archived[:args.archived]:
                matter=reader.exact(row['upper blocks'])
                assert matter['top_words']==sorted(WORD6) and matter['needed_laws']==list(range(36)) and matter['top_read_at_one_law']==[]
                archive_rows.append({'needed_count':len(matter['needed_laws']),'local_count':0,'top_words':matter['top_words']})
            audit.update({'archived_screen_finished':False,'archived_candidates':len(archived),'distinct_archived_groupings':len({canonical(r['upper blocks']) for r in archived}),
                          'archived_direct_checks':archive_rows,'independent_exact_groupings_by_raw_exchanges':len(groupings)})
        if kind in ('six','four'):
            assert fixed['top_words']==sorted(WORD6) and fixed['top_read_at_one_law']==[] and len(fixed['needed_laws'])==len(laws)
        if kind == 'tie':
            audit['middle_pair_on_blocks_2_and_5']=sorted(unsigned(middle,(2,5)))
        result[kind]=audit
        reader.close()
    result['seconds']=round(perf_counter()-began,3)
    args.output.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
