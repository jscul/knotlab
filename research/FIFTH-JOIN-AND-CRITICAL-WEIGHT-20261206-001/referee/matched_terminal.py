"""Verify the native causal reach and distinguish completed negative trials from time limits."""
from collections import Counter,defaultdict
from itertools import combinations
import json
from pathlib import Path

from matched import C, ROOT, digest, read
from rational_tapes import bfs

HERE=Path(__file__).resolve().parent

def main():
    summary=read(C/'matched_results.json');our=read(HERE/'matched.json');end=read(C/'terminal.json')
    inputs=[C/f'{phase}_run_s{t:02d}/results.jsonl' for phase in ('source','paid') for t in (0,1)]
    ledgers={p.parent.name:{row['case']:row for line in p.read_text().splitlines() if (row:=json.loads(line))}
             for p in inputs}
    for p in inputs:assert end['archive_sha256'][str(p.relative_to(ROOT))]==digest(p)
    counted=Counter();reached=[]
    for row in summary['cells']:
        key=row['identity'];t=row['tape'];n=row['names'];local=our[key]
        assert ledgers[f'source_run_s{t:02d}'][key]['status']==row['source_ledger_status']=='ok'
        assert set(local['paid_allocations'])=={str(q['position']) for q in row['actual_paid_trials']}
        pp=C/'sources'/(key+'-pairs.json.gz');base=read(pp)['base'];adj=defaultdict(set)
        for r in base:
            for a,b in combinations(r,2):adj[a].add(b);adj[b].add(a)
        for q in row['actual_paid_trials']:
            i=q['position'];tag=key+f'-{i:04d}';e=ledgers[f'paid_run_s{t:02d}'][tag]
            assert e['status']==q['execution']
            actual=C/'paid'/key/f'{i:04d}.json.gz'
            own=local['paid_allocations'][str(i)];named={v for j in own['actual_cuts'] for v in base[j]}
            k=q['support_steps'];r=bfs(adj,(own['root'],))
            assert len(named)==k['distinct_names_in_sixteen_written_causes'] and max(r[v] for v in named)==k['ordinary_radius_from_shared_over_causes']
            if q['execution']=='ok':
                archive=HERE/'payments'/f'{n}-{t:02d}-{i:04d}.json'
                check=read(archive)
                assert q['scientific_result']==check['conditional_status'] and check['receipt_sha256']==e['result']['receipt_sha256']==digest(actual)
                if 'paid_fourth_replay' in check:
                    reached.append({'cell':key,'physical_width':check['paid_fourth_replay']['signed']['width'],'cause_names':len(named),
                                    'all_cause_names_within_steps':max(r[v] for v in named)})
                counted[check['conditional_status']]+=1
            else:
                assert not actual.exists() and not q.get('scientific_result') and e['status']=='timeout' and e['error']=='case exceeded 480 seconds'
                counted['timeout_without_completed_physical_result']+=1
    assert len(summary['cells'])==18 and sum(counted.values())==8
    return {'matched_terminal_sha256':digest(C/'terminal.json'),'matched_summary_sha256':digest(C/'matched_results.json'),
            'all_eighteen_source_cells_complete':True,'eight_nominations_by_physical_outcome':dict(counted),'actual_fourths':reached}
if __name__=='__main__':print(json.dumps(main(),indent=2))
