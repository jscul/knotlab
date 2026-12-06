"""Reverse direction: strip possible one-row names out of each donor, then match the actual rooted core."""

from collections import Counter
from gzip import open as gzopen
from itertools import combinations
import json
import sys
from struct import iter_unpack

from cover import initial_boards
from physical_menu import DICTIONARY, Physical, rooted


def donors():
    with gzopen(DICTIONARY,'rt') as src:
        keys=json.load(src)['allowed_third_images']
    out=[]
    for code in keys:
        ns=[v for v, in iter_unpack('>H',bytes.fromhex(code))]
        rows=tuple(tuple(ns[i:i+3]) for i in range(1,len(ns),3)); count=Counter(v for r in rows for v in r)
        leaves={v:r for r in rows if not {0,1}<=set(r) for v in r if v>=2 and count[v]==1}
        out.append((ns[0],rows,leaves))
    assert len(out)==461
    return out


def study(board, source, depth, limit=None):
    slots={p for p in board.singles if all(board.counts[v]==3 for v in p)}
    cuts=[(p,(),board) for p in board.singles]
    for e in sorted(slots):
        z=board.next
        new=Physical((*board.rows,tuple(sorted((*e,z)))))
        cuts.extend(((v,z),e,new) for v in e)
    seen=Counter(); witnesses=[]
    for root,necessary,base in cuts[:limit]:
        seen['tested_payers']+=1
        names,rows=base.view(root); key,maps=rooted(rows,root)
        assert key is not None
        allowed=slots-{root}
        if necessary: allowed={e for e in allowed if not set(e)&set(necessary)}
        for nn,full,leaves in source:
            k=nn-len(names)
            if not 0<=k<depth-bool(necessary) or len(full)-len(rows)!=k: continue
            seen['donors_of_matching_sizes']+=1
            for subset in combinations(leaves,k):
                gone=[leaves[v] for v in subset]
                if len(set(gone))!=len(gone): continue
                core=tuple(r for r in full if r not in gone)
                if len({v for r in core for v in r})!=len(names): continue
                seen['distinct_leaf_choices_tried']+=1
                reduced,dd=rooted(core,(0,1))
                if reduced!=key: continue
                seen['matching_rooted_cores']+=1
                for physical in maps:
                    back={i:v for v,i in physical.items()}
                    for donor in dd:
                        occupied=set(necessary); placed=[]
                        for z,r in zip(subset,gone):
                            other=set(r)-{z}
                            if not other<=donor.keys(): break
                            e=tuple(sorted(back[donor[v]] for v in other))
                            if e not in allowed or occupied&set(e): break
                            occupied.update(e);placed.append(e)
                        else:
                            seen['possible_physical_donors']+=1
                            witnesses.append([root,necessary,placed])
    return {'strict_depth_cutoff':depth,'counts':dict(seen),'physical_embedding_witnesses':witnesses}


if __name__=='__main__':
    source=donors();pilot='--pilot' in sys.argv
    print(json.dumps([{'initial_knots':len(b.rows),'initial_fork_payer':p,**study(b,source,k,8 if pilot else None)}
                      for (p,b),k in zip(initial_boards(),[6,6,14,14])],indent=2))
