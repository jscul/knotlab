"""Produce omission trees and directional path certificates on the fixed native predecessor."""

from argparse import ArgumentParser
from collections import Counter
from gzip import compress
from hashlib import sha256
from itertools import product
from pathlib import Path
from subprocess import check_output
from time import perf_counter
import json

from pysat.solvers import Cadical195, Minisat22

from oracle import (ARCH, COARSE, ROOT, SEL, Oracle, fixture, independent_word, inputs, ids, mask, model_value,
                    paired, pins, raw_clauses, require, state_satisfies)


SCOPE='LAST-TWENTY-TWO-20261206-001A'
PROOF=ROOT/'proofs'/SCOPE/(SCOPE+'-P001_longer_words')
RECORD=ROOT/'research'/SCOPE


def digest(data):
    return sha256(json.dumps(data,separators=(',', ':'),allow_nan=False).encode()).hexdigest()


def write_once(path,value):
    data=(json.dumps(value,separators=(',', ':'),allow_nan=False)+'\n').encode()
    if path.suffix=='.gz':
        data=compress(data,mtime=0)
    path.parent.mkdir(parents=True,exist_ok=True)
    scratch=path.with_name('.'+path.name+'.partial')
    with scratch.open('xb') as f:
        f.write(data)
    try:
        path.hardlink_to(scratch)
    finally:
        scratch.unlink()
    return sha256(data).hexdigest()


def visible_unwritten(raw,active):
    # Group-constant completions cover all mixed words, and a missing aligned pair covers zero.
    held={raw[i-1] for i in ids(active)}
    ab={(a,b) for a,b,_ in held}
    ac={(a,c) for a,_,c in held}
    bc={(b,c) for _,b,c in held}
    by_left={a:{c for x,c in ac if x==a} for a,_ in ab}
    by_right={b:{c for x,c in bc if x==b} for _,b in ab}
    for a,b in sorted(ab):
        for c in sorted(by_left[a]&by_right[b]):
            if (a,b,c) not in held:
                yield a,b,c


def unfaithful(oracle,active):
    on=oracle.selectors(active)
    for triple in visible_unwritten(oracle.raw,active):
        q=[-v-1 for v in triple]
        if not oracle.fine.solve(assumptions=on+q):
            proof=oracle.fine.get_core()
            support=oracle.core([p for p in proof if p>SEL],[p for p in proof if abs(p)<=81])
            measured={x for x,_ in support['signed_pins']}
            require(measured<=set(triple) and measured<={x for i in support['support_positions'] for x in oracle.raw[i-1]},
                    'The ternary core depends on a name that can disappear with no proof knot removed')
            return {'kind':'faithfulness_forces_an_omission','missing_unwritten_physical_row':triple,**{k:v for k,v in support.items() if k!='kind'}}
    return None


def reachable(oracle,end):
    """Greedily strip only outside rows. All previously available equal words persist after deletions."""
    current=oracle.full
    chronology=[]
    while current!=end:
        changed=False
        stubborn=[]
        for i in tuple(ids(current & ~end)):
            after=current & ~(1<<(i-1))
            word=[-v-1 for v in oracle.raw[i-1]]
            if oracle.fine.solve(assumptions=oracle.selectors(after)+word):
                value=model_value(oracle.fine)
                require(state_satisfies(oracle.raw,after,value) and all(not(value>>v&1) for v in oracle.raw[i-1]),
                        'An admitted deletion lacks its required actual-capacity witness')
                chronology.append({'raw_position_removed':i,'equal_zero_and_complement_hex':paired(value)})
                current=after
                changed=True
            else:
                core=oracle.fine.get_core()
                reason=oracle.core([p for p in core if p>SEL],[p for p in core if abs(p)<=81])
                stubborn.append({'row_that_cannot_be_first':i,**reason})
        if not changed:
            proof_support=sorted({r for obstruction in stubborn for r in obstruction['support_positions'] if end&(1<<(r-1))})
            require({row['row_that_cannot_be_first'] for row in stubborn}==set(ids(current&~end)),
                    'The stalled-prefix proof omitted a possible first deletion')
            return {'kind':'required_earlier_removal_stalled','support_positions':proof_support,
                    'stalled_active_positions':tuple(ids(current)), 'no_first_omission':stubborn,'physical_deletions_until_stall':chronology}
    return {'kind':'actual_legal_removal_prefix','physical_deletions':chronology,'retained_positions':tuple(ids(end))}


class Tree:
    def __init__(self,oracle,job,node_limit):
        self.oracle=oracle
        self.job=job
        self.limit=node_limit
        self.nodes=[]
        self.by_max={}
        self.summary=Counter()
        self.witness=None

    def close(self,node,result):
        node.update(result)
        self.summary[result['terminal']]+=1
        return True

    def branch(self,active):
        if active in self.by_max:
            index=self.by_max[active]
            return self.nodes[index].get('proves_empty',False),index
        index=len(self.nodes)
        if index>=self.limit:
            return False,None
        node={'omitted_physical_positions':tuple(ids(self.oracle.full&~active))}
        self.nodes.append(node)
        self.by_max[active]=index
        finished=self.decide(active,node)
        node['proves_empty']=finished
        return finished,index

    def decide(self,active,node):
        refusal=self.oracle.necessary(self.job,active)
        if refusal:
            return self.close(node,refusal)
        missing=self.oracle.original(self.job,active)
        if missing['kind']=='full_original_projection':
            node['complete_original_projection']=missing['complete_projection_proof']
            failure=unfaithful(self.oracle,active)
            if failure is None:
                physical=reachable(self.oracle,active)
                if physical['kind']=='actual_legal_removal_prefix':
                    self.witness={'physical':physical,'this_node':len(self.nodes)-1,'original_projection':missing,
                                  'raw_base_positions':tuple(ids(active)),'physical_rows':tuple(self.oracle.raw[i-1] for i in ids(active))}
                    node['stop']='reachable_original_full_with_frozen_source_necessary_conditions'
                    return False
                failure=physical
            splitting=failure
        else:
            coarse_and_source=self.oracle.relaxed_impossibility(self.job,pins(missing['signed_pins']))
            if coarse_and_source:
                node['physical_word_certificate']=missing
                return self.close(node,coarse_and_source)
            splitting=missing
        support=tuple(splitting['support_positions'])
        require(not (mask(support)&~active),'Omission split contains a row outside its maximum')
        alternatives=tuple(i for i in sorted(set(support)) if i not in self.job.protected)
        if not alternatives:
            return self.close(node,{'terminal':'no_permitted_omission_in_certified_support','obstruction':splitting})
        node['split_kind']=splitting['kind']
        node['obstruction']=splitting
        self.summary[splitting['kind']]+=1
        children=[]
        all_done=True
        for i in alternatives:
            child=active&~mask((i,))
            done,address=self.branch(child) if self.witness is None else (False,None)
            children.append({'omit_row':i,'node':address,'proves_empty':done})
            all_done &= done
        node['children']=children
        return all_done

    def prove(self):
        active=self.oracle.full&~mask(self.job.root_omissions)
        require(not self.job.protected_mask&~active,'A row already excluded by the archive entered the residual branch docket')
        closed,root=self.branch(active)
        identity=(self.job.source.left, self.job.source.right)
        return {'rank_in_50000':self.job.rank,'pair_compare_rank':self.job.pair_rank,'physical_role_ids':self.job.physical_spelling,
                'physical_original_measurements':self.job.axes,'protected_raw_positions':self.job.protected,
                'initial_wholly_measured_omissions':self.job.root_omissions,
                'physical_feeder_conditions':[{'payer':c.root_pair,'opposite':c.requested_opposite,'all_raw_donors':c.donor_positions} for c in self.job.conditions],
                'closed':closed,'node_count':len(self.nodes),'counts':dict(self.summary),'root_node':root,'nodes':self.nodes,
                'reachable_original_full':self.witness,'source_role_proofs':[item.archive for item in identity] if self.witness else None}


def calibration(frame,upper,jobs):
    chron=perf_counter()
    original=fixture()
    where=next(row for row in jobs if row.rank==original['rank'])
    proof=original['certificate']
    raw=tuple(frame.raw[i-1] for i in proof['support'])
    word=pins(proof['pins'])
    independent_word(frame.raw,proof['support'],word)
    axes=tuple(n for n,_ in proof['pins'])
    for j in range(4):
        with Minisat22(bootstrap_with=raw_clauses(row for i,row in enumerate(raw) if i!=j)) as control:
            require(all(control.solve(assumptions=pins(zip(axes,value,strict=True))) for value in product((0,1),repeat=5)),
                    'An archived single-omission control failed to reopen an old reading')
    old_branch=mask(range(1,len(frame.raw)+1))&~mask(original['omitted_raw_positions'])
    with Oracle(frame.raw,upper) as measured:
        a=perf_counter()
        require(measured.necessary(where,old_branch) is None,'The archived longer-word subcase changed eligibility')
        require(measured.simpler(where,old_branch) is None,'The archived subcase should have no two-knot certificate')
        require(not measured.fine.solve(assumptions=measured.selectors(old_branch)+list(word)),
                'The archived word is unexpectedly allowed at its published maximum')
        found=measured.core([SEL+i for i in proof['support']],word)
        exact_time=perf_counter()-a
        require(set(found['support_positions'])==set(proof['support']) and tuple(map(tuple,proof['pins']))==found['signed_pins'],
                'The old archived four-knot subcase did not reproduce its recorded word')
        # The archived source itself supplies an independently approved individually free reading.
        earliest=frame.residual[0]
        earlier=earliest.left
        require(len(earlier.measured)>0,'Missing closed positive source controls')
        with Minisat22(bootstrap_with=raw_clauses(frame.thinned)) as old:
            axe=tuple(sorted(earlier.measured))
            for digits in product((0,1),repeat=len(axe)):
                require(old.solve(assumptions=pins(zip(axe,digits,strict=True))),'An earlier certified individually open panel failed')
    return {'archived_rank':where.rank,'previously_checked_maximum_omissions':original['omitted_raw_positions'],
            'four_row_support':found,'each_of_4_row_omissions_all_32_words':True,
            'full_old_individual_panel_checked':earliest.left.role_id,'full_old_panel_word_count':1<<len(axe),
            'known_whole_branch_query_seconds':exact_time,'elapsed_seconds':perf_counter()-chron,'new_scientific_branches':0}


def check_freeze(revision):
    """Bind this run to the exact checked-in proof scope registration."""
    paths=(RECORD/'plan.md',RECORD/'preregistration.md',PROOF/'manifest.json')
    found=[]
    for path in paths:
        if not path.exists():
            continue
        frozen=check_output(['git','show',revision+':'+str(path.relative_to(ROOT))],cwd=ROOT)
        require(frozen==path.read_bytes(),'Local proof scope differs from the given frozen commit')
        found.append((str(path.relative_to(ROOT)),sha256(frozen).hexdigest()))
    require(found,'The proof scope has no frozen local activation record')
    return {'revision':revision,'files':found}


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--calibration',action='store_true')
    ap.add_argument('--release')
    ap.add_argument('--batch-start',type=int,default=0)
    ap.add_argument('--batch-end',type=int,default=22)
    ap.add_argument('--nodes',type=int,default=100_000)
    ap.add_argument('--output',type=Path,default=RECORD/'certificate')
    args=ap.parse_args()
    frame,upper,jobs=inputs()
    if args.calibration:
        print(json.dumps(calibration(frame,upper,jobs),indent=2))
        return
    require(bool(args.release),'A frozen release is required before reaching any new branch')
    seal=check_freeze(args.release)
    require(0<=args.batch_start<args.batch_end<=len(jobs) and args.nodes>0,'Invalid exact batch boundaries')
    overall=perf_counter()
    reports=[]
    with Oracle(frame.raw,upper) as oracle:
        boot=calibration(frame,upper,jobs)
        for index in range(args.batch_start,args.batch_end):
            job=jobs[index]
            clock=perf_counter()
            out=Tree(oracle,job,args.nodes).prove()
            out.update(ordinal=index,elapsed_seconds=perf_counter()-clock)
            path=args.output/f'case-{job.rank}.json.gz'
            checksum=write_once(path,out)
            item={k:out[k] for k in ('rank_in_50000','closed','node_count','counts','elapsed_seconds')}
            item.update(has_reachable_full=out['reachable_original_full'] is not None,certificate_sha256=checksum)
            reports.append(item)
            print(json.dumps(item,separators=(',',':')),flush=True)
            if item['has_reachable_full']:
                break
        summary={'seal':seal,'raw_292_sha256':frame.raw_hash,'input_archive':frame.archive_source,'batch':[args.batch_start,args.batch_end],
                 'maximum_nodes_per_case':args.nodes,'first_archived_word_control':boot,'forecasts_and_terminal_states':reports,
                 'oracle_stats':dict(oracle.stats),'elapsed_seconds':perf_counter()-overall}
        path=args.output/f'batch-{args.batch_start:02d}-{args.batch_end:02d}.json'
        checksum=write_once(path,summary)
        print(json.dumps({'receipt_sha256':checksum,'reached':len(reports),'closed':sum(x['closed'] for x in reports),
                          'seconds':summary['elapsed_seconds']}),flush=True)


if __name__=='__main__':
    main()
