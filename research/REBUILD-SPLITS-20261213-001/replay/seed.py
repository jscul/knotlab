"""KnotLab control on the one physical seed of all the replays."""
from itertools import product
import json
import os
import subprocess
import sys


letters = list("abcdefgh")
cnf = ";".join(" ".join("~"*i + n for i,n in zip(bits,letters))
               for bits in product(range(2),repeat=8) if sum(bits) in (2,4,6))
p = subprocess.run([sys.executable,"-B","-m","knotlab","check","--cnf",cnf,
                    "--loops",*letters[:-1],"--contact",letters[-1],"--json"],
                   check=True,env=dict(os.environ,PYTHONPATH="tools"),stdout=subprocess.PIPE)
result = json.loads(p.stdout)
assert set(result.pop("allowed")) == {f"{n:08b}" for n in range(256)
                                      if n in (0,255) or n.bit_count()%2}
assert result["is_knot"] and result["minimum_width"] == 8
print({k:v for k,v in result.items() if isinstance(v,(bool,int,str))})
