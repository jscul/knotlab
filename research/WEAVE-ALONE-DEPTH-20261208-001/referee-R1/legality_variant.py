"""Referee R1, claim 1 variant: judge each archived birth on the lower plus only the births judged legal so far, with fresh
names relabelled to the next name of that stage (a birth naming a name whose own birth was refused is illegal)."""
from pathlib import Path
import json
from a454 import Stage, is_offer, srt

HERE = Path(__file__).resolve().parent
src = json.loads((HERE / 'data/sources.json').read_text())
for n, s in src.items():
    base = [srt(k) for k in s['base']]
    st = Stage(base)
    name = {v: v for v in range(int(n))}
    out = []
    for i, (p, z, fresh) in enumerate(s['tape'], 1):
        if any(v not in name for v in p) or (not fresh and z not in name):
            out.append((i, 'names a refused birth'))
            continue
        if fresh:
            k = srt((name[p[0]], name[p[1]], st.names))
        else:
            k = srt((name[p[0]], name[p[1]], name[z]))
        ok = is_offer(st, k)
        out.append((i, ok))
        if ok:
            if fresh:
                name[z] = st.names
            st.add(k)
    print(n, out)
