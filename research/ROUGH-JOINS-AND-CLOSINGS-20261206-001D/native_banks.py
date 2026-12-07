"""Regenerate the two historically seeded eight-cause rank banks on each actual rough lower."""
import argparse
from pathlib import Path
from hashlib import sha256
import sys
from unittest.mock import patch
from matched_panels import HERE,read,save

SHARED = HERE.parent/'ROUGH-JOINS-AND-CLOSINGS-20261206-001A'
sys.path.insert(0,str(SHARED))
import screen_join
from role_inventory import cache_path,load_inventory


def run(tid):
    name=f'rough-{tid:02d}-80';inv=load_inventory(cache_path(name));frame=screen_join.RankFrame(inv.parents,inv.variants)
    prevfile=SHARED/'screens'/(name+'.json.gz');prev=read(prevfile)
    assert prev['role_cache_sha256']==sha256(cache_path(name).read_bytes()).hexdigest()
    assert prev['counts'].get('public_group_comparisons',0)==frame.total
    old=prev['matched_80_extra_nominal_bank'] or prev['primary_older_word_screen']
    seen={tuple(r['physical_variant_indices']) for r in old['full_physical_rows']}
    phases=[];new={}
    for epoch in (1,2):
        token=f'SIXTEEN-CAUSES-20261206-001A|new-eight-role-pairs|80|{epoch}'
        if frame.total==0 or (prev['primary_older_word_screen']['coverage'] in ('complete_structural_rank_census','exact_empty_structural_frame') and not prev['primary_older_word_screen']['counters'].get('signed_eight',0)):
            row={'coverage':'proved_empty','nominal_rank_seed':token,'draw_slots_run':0,'full_physical_rows':[], 'counters':{}}
        else:
            # Preserve the old physical input frame and reader. Only replace
            # the RNG key by the published new-eight epoch being replayed.
            with patch.object(screen_join,'nominal_token',return_value=token), screen_join.Section(tuple(map(tuple,inv.provenance['base']))) as board:
                row,_=screen_join.period(inv,board,prev['counts']['raw_eight_distinct'],frame,exact=False)
            assert row['nominal_rank_seed']==token and row['draw_slots_run']==8_000_000
        included=[]
        for candidate in row['full_physical_rows']:
            key=tuple(candidate['physical_variant_indices'])
            if key in seen:continue
            seen.add(key);new[key]={'origin':'new','rank_stream':epoch,'proof':candidate};included.append(key)
        # Each full proof is already present exactly once in old_roles or
        # new_roles. The ordered keys here preserve the individual epoch.
        row['full_physical_variant_ids']=[p['physical_variant_indices'] for p in row.pop('full_physical_rows')]
        row['first_new_physical_ids']=included
        phases.append(row)
        print(tid,epoch,row['counters'],len(included),flush=True)
    file=HERE/'native'/f'bank_{tid:02d}.json.gz';save(file,{'tape':tid,'base':inv.provenance['base'],
        'base_sha256':prev['base_sha256'],'role_cache_sha256':prev['role_cache_sha256'],
        'old_frame_sha256':sha256(prevfile.read_bytes()).hexdigest(),'nominal_size':frame.total,
        'old_roles':[{'origin':'old','proof':p} for p in sorted(old['full_physical_rows'],key=lambda p:tuple(p['physical_variant_indices']))],
        'new_roles':[new[k] for k in sorted(new)],'new_rank_banks':phases})

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--tape',type=int,required=True);run(p.parse_args().tape)
