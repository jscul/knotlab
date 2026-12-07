"""Exact bond witnesses and ordinary steps at a fixed set of actual root names."""

from hashlib import sha256
from pathlib import Path
import subprocess
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'research/ROUGH-CLOSING-WEIGHTS-20261206-001B'))
from panel import Roster, costs, distances, first_names, read_tape


def marks(tape):
    def rank(v):
        return sha256(f'FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001B|roots|{tape:02d}|{v}'.encode()).digest()
    return (0,1,2,*sorted(sorted(range(3,64),key=rank)[:5]))


def rooted(exe, table, roots, order, timeout=60):
    n=len(table)
    data='\n'.join([f'{n} {order} {len(roots)}',' '.join(map(str,roots)),
                    *(' '.join(map(str,row)) for row in table)])
    proc=subprocess.run([str(exe)],input=data,text=True,capture_output=True,check=True,timeout=timeout)
    result={x:{} for x in roots}
    for row in proc.stdout.splitlines():
        x,y,b,*witness=map(int,row.split())
        assert x in result and y!=x and len(set(witness))==len(witness)==b+1
        assert witness[0]==x and y in witness and y not in result[x] and 2<=b<order
        assert sum(table[witness[i-1]][v] for i,v in enumerate(witness))==3*(b-1)
        result[x][y]={'b':b,'cyclic_witness':witness}
    return result


def profiles(roster, result, order):
    records={}
    for x, measured in result.items():
        lengths=distances(roster.graph,[x])
        b=[None]*len(lengths)
        b[x]=0
        for y,v in measured.items():
            b[y]=v['b']
            assert 2*lengths[y]<=3*(b[y]-1)
        assert {v for v,h in enumerate(b) if h is not None and h<=2}==roster.graph[x]|{x}
        records[x]={
            'bond': [sum(z is not None and z<=r for z in b) for r in range(order)],
            'step': [sum(z<=r for z in lengths) for r in range(order)],
            'bond_outside_step':[sum(z is not None and z<=r<d for z,d in zip(b,lengths)) for r in range(order)],
            'step_outside_bond':[sum(d<=r and (z is None or r<z) for z,d in zip(b,lengths)) for r in range(order)],
            'step_to_selvage':min(lengths[v] for v in roster.boundary),
            'steps':lengths,'witnesses':measured,
        }
    return records
