"""Causal continuation after a substituted third: physical and signed controls."""
from argparse import ArgumentParser
from contextlib import nullcontext
from dataclasses import replace
from itertools import product
from pathlib import Path
from time import perf_counter
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'
sys.path.insert(0, str(OLD))
import same_payer_replay as old

R = sys.modules['readout']


def move(a, b, third, fresh=False):
    return tuple(sorted((a,b))), third, fresh


def plan(tape, n, age, z, w):
    i = age-1
    (x,h),y,was_fresh = tape[i]
    assert not was_fresh and tape[i-1][1:] == (h,True) and x in tape[i-1][0]
    width = n+sum(row[2] for row in tape[:i])
    assert 0 <= z < width and z not in (x,h,y)
    k,c = width,width+1
    added = (move(x,h,z), move(x,h,k,True), move(h,k,w), move(h,k,c,True), move(k,c,y))
    def name(v):
        return c if v == h else v+2 if v >= width else v
    def mark(mark):
        return mark+4 if mark >= age else mark
    def transport(row):
        pair,third,fresh = row
        if set(pair)=={x,h}:
            return move(k,c,name(third),fresh)
        return move(*(name(v) for v in pair),name(third),fresh)
    actual = tape[:i]+added+tuple(map(transport,tape[i+1:]))
    return actual, name, mark, (x,h,y), (k,c)


def extra_axis(axes,words,z,bit):
    if z in axes:
        return axes,words
    return (*axes[:-1],z,axes[-1]),tuple(word[:-1]+str(bit^i)+word[-1] for i,word in enumerate(words))


def local_target(leaf, age):
    if age == leaf.mark:
        return leaf.axes,leaf.losses
    return next((axes,words) for start,stop,axes,words,cuts in leaf.leaf_checks if stop==age)


def forcing_bit(own, outer):
    axes,loss=own
    names,word=outer
    shared=[(v,int(loss[0][axes.index(v)])^int(word[0][names.index(v)])) for v in axes[:-1] if v in names[:-1]]
    assert shared and len({q for v,q in shared})==1
    return int(loss[0][-1])^shared[0][1]


def lift_branch(leaf, n, age, z, w, with_sub=True, wide=False):
    tape,name,mark,intended,helpers = plan(leaf.moves,n,age,z,w)
    def after(v, end):
        return name(v) if end >= age else v
    checks = tuple((mark(a),mark(b),tuple(after(v,b) for v in axes),words,cuts)
                   for a,b,axes,words,cuts in leaf.leaf_checks)
    axes,losses=tuple(map(name,leaf.axes)),leaf.losses
    if wide:
        own=local_target(leaf,age)
        axes,losses=extra_axis(axes,losses,z,forcing_bit(own,(leaf.axes,leaf.losses)))
        checks=tuple((a,b,*extra_axis(xs,ws,z,int(ws[0][-1])),cs) if b==mark(age) else (a,b,xs,ws,cs)
                     for a,b,xs,ws,cs in checks)
    ancestors = tuple(sorted({mark(i) for i in leaf.ancestors}|({age} if with_sub else set())))
    return replace(leaf,moves=tape,output=name(leaf.output),axes=axes,
                   losses=losses,mark=mark(leaf.mark),ancestors=ancestors,leaf_checks=checks),intended,helpers


def comp_json(row):
    if isinstance(row, (set, frozenset)):
        return sorted(row)
    raise TypeError(str(type(row)))


def stored(path, result):
    raw = json.dumps(result, separators=(',',':'), default=comp_json).encode()
    with path.open('wb') as stream:
        with gzip.GzipFile(fileobj=stream, mode='wb',mtime=0) as packed:
            packed.write(raw)


def signed_table(stage, axes):
    with R.Exact(stage) as q:
        return {''.join(w):q.model(R.units(axes,''.join(w))) for w in product('01',repeat=len(axes))}


def grade_bare(source,age,z,w,wide=False):
    t0 = perf_counter()
    branch,intended,helpers = lift_branch(source.leaves[0],source.n,age,z,w,wide=wide)
    n = source.n
    extras = {'n':n, 'age':age, 'z':z, 'w':w, 'changed_upper':branch.moves,'axes':branch.axes,
              'losses':branch.losses,'original_cuts':branch.cuts,'ancestor_marks_including_substitute':branch.ancestors}
    def done(status, **kw):
        return extras | kw | {'status':status, 'elapsed':round(perf_counter()-t0,4)}
    raw = R.parent_raw(n,source.base,branch)
    if not raw['passes']:
        return done(raw['stage'],raw=raw)
    if not (raw['table']['before_full'] and raw['table']['after_count']==(1<<len(branch.axes))-2 and raw['table']['newly_excluded_exactly_signed_pair']):
        return done('other_words_lost',raw=raw)
    base, tape, axes = source.base, branch.moves, branch.axes
    before,after = base+old.menus.laws(tape[:-1]),base+old.menus.laws(tape)
    assert tuple(sorted(intended)) not in after
    displaced = signed_table(after,intended)
    assert all(displaced.values())
    payer,last,fr = tape[-1]
    assert not fr and branch.output in payer
    x, = set(payer)-{branch.output}
    public=4
    independent=[]
    for word in branch.losses:
        pins={public:int(word[axes.index(public)])}
        if age==source.leaves[0].mark:
            if z<n:
                pins[z]=int(word[-1])
            if w<n:
                pins[w]=1-int(word[-1])
        independent.append(R.four_to_three(n,before,after,(x,last),branch.output,int(word[-1]),pins))
    if not all(t['passes'] and t['complete_original'] != raw['signs'][i]['original'] for i,t in enumerate(independent)):
        return done('distinct_four_to_three',raw=raw,independent=independent,displaced=displaced)
    # Reimpose each logical first-parent slice on the appropriate erased roster.
    restores = []
    for row in raw['signs']:
        pins = R.units(axes,row['word'])
        for label,(cut,birth) in raw['interventions'].items():
            erased = R.literal_stage(base,tape,cut,birth)
            own = [(start,stop,sc,loss) for start,stop,sc,loss,cuts in branch.leaf_checks
                   if cut in cuts or birth==stop]
            if own:
                _,_,sc,loss = own[0]
                with R.Exact(erased,R.reimpose(sc,loss)) as bound:
                    bypass = bound.model(pins)
                restores.append((row['word'],label,sc,loss,bypass))
                if bypass:
                    return done('source_only_reimposition',raw=raw,first=restores[-1])
    observer=old.EarlierWords()
    with old.exact_only(observer), (old.declared_anchors(source.anchors) if source.anchors else nullcontext()):
        native=old.faithful.NativeReplay(base)
        actual=native.replay(tape)
        if not actual['passes']:
            return done('native',raw=raw,first=actual['first_refusal'])
        out=old.matched_width.paid_controls(native,n,base,tape,axes,raw['signs'],raw['interventions'])
    if not out['passes']:
        return done('paid_'+out['stage'],raw=raw,first=out.get('failed_role'),paid=out)
    assert 'birth_'+str(age) in out['earlier_forks']
    return done('paid',raw=raw,independent=independent,displaced=displaced,
                source_only_reimposition=restores,paid=out,actual_receipt=actual,
                old_prebirth_certificates=list(observer.rows.values()))


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--age',type=int,default=10)
    p.add_argument('--z',type=int,default=19)
    p.add_argument('--w',type=int,default=3)
    a=p.parse_args()
    source=old.sources()[47]
    res=grade_bare(source,a.age,a.z,a.w)
    path=HERE / f'bare_a{a.age}_z{a.z}_w{a.w}.json.gz'
    stored(path,res)
    print(res['status'],res.get('first'),res['elapsed'],path.name, res.get('paid',{}).get('decoded_comparisons'))
