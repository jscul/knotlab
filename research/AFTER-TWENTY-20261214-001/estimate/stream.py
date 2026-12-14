"""Feed every size-bounded description in the previous generator's order."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'OFFERED-RETURNS-20261214-001'/'sizes'))
from sizes import all_shapes,append_shape
s=int(sys.argv[1])
buffer=bytearray()
for count,row in enumerate(all_shapes(s),1):
    append_shape(row,buffer)
    if len(buffer)>2**18:
        sys.stdout.buffer.write(buffer)
        buffer.clear()
sys.stdout.buffer.write(buffer)
assert count=={6:7,8:29,10:129,12:730,14:4501,16:30360,18:215939,20:1603414}[s]
