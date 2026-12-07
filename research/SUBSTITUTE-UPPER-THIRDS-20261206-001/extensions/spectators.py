"""Paid wider measurements, including spectators born in an A454 continuation of the lower."""
from argparse import ArgumentParser
from dataclasses import replace
from pathlib import Path
import sys

from relay import old, grade_bare, HERE, stored
from enclosing import grade


def extended(src,count):
    n=src.n
    def new(v):
        return v+count if v>=n else v
    rows=list(src.base)
    pair=(4,45)
    extra=[]
    for z in range(n,n+count):
        assert sum(set(pair)<=set(r) for r in rows)==1
        row=tuple(sorted((*pair,z)))
        extra.append(row)
        rows.append(row)
        pair=(pair[1],z)
    def ren(b):
        return replace(b,moves=old.menus.translate(b.moves,new),axes=tuple(map(new,b.axes)),output=new(b.output),
                       leaf_checks=tuple((a,e,tuple(map(new,scope)),words,cut) for a,e,scope,words,cut in b.leaf_checks))
    leaves=tuple(map(ren,src.leaves))
    root=None if src.root is None else old.update_root(src.root,old.menus.translate(src.tape,new),None,new)
    return old.Source(n+count,tuple(rows),old.menus.translate(src.tape,new),leaves,root,
                      src.anchors or ((35,44),(36,37)))


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--names',type=int,choices=(47,139),required=True)
    p.add_argument('--append',type=int,default=6)
    p.add_argument('--index',type=int,default=2)
    p.add_argument('--age',type=int)
    p.add_argument('--w',type=int)
    args=p.parse_args()
    n=args.names
    src=extended(old.sources()[n],args.append)
    age=args.age or len(src.tape)
    z=n+args.index
    assert n<z<src.n
    w=args.w if args.w is not None else (3 if n==47 else 57)
    call=(grade_bare if n==47 else grade)
    res=call(src,age,z,w,wide=True)
    res['first_lower_source_names']=n
    res['actual_added_original_knots']=src.base[-args.append:]
    path=HERE/f'spectators_{n}add{args.append}_a{age}_z{z}_w{w}.json.gz'
    stored(path,res)
    print(res['status'],res.get('first') if not isinstance(res.get('first'),dict) else str(res['first'])[:240],
          res['elapsed'],path.name,res.get('paid',{}).get('decoded_comparisons'))
