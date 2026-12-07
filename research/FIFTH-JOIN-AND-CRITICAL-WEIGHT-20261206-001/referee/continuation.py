"""Replay the raw old/new lottery and all physical first-attainment prefixes to 1,280."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json

from saved_fifths import D, ROOT, digest, read
from rational_tapes import Replay, MASK, mix


def main():
    p=D/'growth/w100-s00-through1280.json.gz'
    issued=read(p);key='ROUGH-CLOSING-WEIGHTS-20261206-001A|accretion|tape_00'
    rng=int.from_bytes(sha256(key.encode()).digest()[:8],'big')
    assert issued['weight']==[1,1] and issued['seed']==rng
    whole=issued['checkpoints']['1280']['base'];board=Replay();h=0xcbf29ce484222325
    board.write((0,1,2),1)
    for v in (0,1,2):h=((h^v)*0x100000001b3)&MASK
    events=Counter();bound={}
    for age,(written,rec) in enumerate(zip(whole[1:],issued['raw_receipts'],strict=True),2):
        new,old=len(board.singles.ordered),len(board.old_options.ordered);t=new+old
        assert [new,old]==rec['menu'] and age==rec['writing']
        words=[]
        while not words or words[-1]<(1<<64)%t:
            rng=(rng+0x9e3779b97f4a7c15)&MASK
            words.append(mix(rng))
        rank=words[-1]%t
        assert [f'{v:016x}' for v in words]==rec['raw_words_hex'] and rank==rec['chosen_rank']
        if rank<new:
            a,b=board.singles.ordered[rank];row=(a,b,len(board.born));pay=[(a,b)]
        else:
            row=board.old_options.ordered[rank-new]
            center,=[v for v in row if board.center_rows.get(v)==row]
            pay=[pair for pair in combinations(row,2) if center in pair and board.pairs[pair]==1]
        assert (rank<new)==rec['written_new_name'] and row==tuple(written) and pay==list(map(tuple,rec['authentic_paying_pairs']))
        events[len(pay)]+=1
        board.write(row,age)
        for v in row:h=((h^v)*0x100000001b3)&MASK
        n=len(board.born)
        if str(n) in issued['checkpoints'] and n not in bound:
            hit=issued['checkpoints'][str(n)]
            assert hit['first_age']==age and hit['base']==whole[:age]
            assert sha256(json.dumps(whole[:age],separators=(',',':')).encode()).hexdigest()==hit['base_sha256']
            if n<1280:
                assert hit['base_sha256']==hit['identical_archived_hash']
            bound[n]={'writes':age,'literal_original_sha256':hit['base_sha256']}
    assert h==issued['terminal_raw_write_hash'] and len(bound)==3
    return {'receipt_sha256':digest(p),'seed':issued['seed'],'exact_raw_paid_writes_after_seed':sum(events.values()),
            'writes_with_payer_multiplicity':dict(events),'nested_checkpoints':bound,'ordered_write_hash':h}
if __name__=='__main__':
    print(json.dumps(main(),indent=2))
