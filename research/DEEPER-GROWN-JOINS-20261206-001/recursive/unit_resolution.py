"""Trace unit resolution in the two fixed tapes, with both missing words pinned."""
from pathlib import Path
import json
from check import CASE, base_input, fixture, laws


def trace(tape, axes, word):
    signed = {v:int(bit) for v,bit in zip(axes,word,strict=True)}
    derived = []
    while True:
        changed = False
        for index, row in enumerate(tape):
            for bit in (0,1):
                if any(v in signed and signed[v]!=bit for v in row):
                    continue
                unset=[v for v in row if v not in signed]
                if not unset:
                    return {"initial_maximum_clause_width":3,"steps":derived,"conflict":{"knot_index":index,"row":row,"forbidden_sign":bit}}
                if len(unset)==1:
                    v=unset[0]
                    signed[v]=1-bit
                    derived.append({"name":v,"value":1-bit,"knot_index":index})
                    changed=True
        if not changed:
            raise ValueError("No unit consequence leads to a conflict")


def run():
    import gzip
    c=json.loads(gzip.decompress(CASE.read_bytes()))["cases"][0]
    base, upper, axes, signs, cuts, _, _=fixture()
    leaves={"one_supplied_copy":(base_input()+laws(c["steps"]),c["axes"],c["relation"]["lost"]),
            "two_supplied_copies":(base+laws(upper),axes,signs)}
    return {name:{word:trace(tape,axes,word) for word in signs} for name,(tape,axes,signs) in leaves.items()}


if __name__=='__main__':
    print(json.dumps(run(),indent=2))

