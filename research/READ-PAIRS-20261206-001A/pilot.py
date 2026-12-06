"""Price the exact census without tallying action agreement on archived histories."""

from collections import Counter
import json
from resource import getrusage,RUSAGE_SELF
from time import perf_counter,process_time

from histories import families
from rooted import canonicalize, induced_views, name_graph


def synthetic_controls():
    mirror = ((0,1,2),(0,2,3),(1,2,4))
    remap = {0:2,1:0,2:1,3:4,4:3}
    other = tuple(sorted(tuple(sorted(remap[x] for x in row)) for row in mirror))
    shape = canonicalize(mirror,(0,1))
    equal = canonicalize(other,tuple(sorted((remap[0],remap[1]))))
    assert shape.key == equal.key
    assert len(shape.maps) == 2
    assert len(shape.action_images((3,))) == 2
    assert shape.action_images((3,)) == equal.action_images((remap[3],))
    assert len(shape.action_images((3,4))) == 1
    half = canonicalize(((0,1,2),(2,3,4)),(0,1))
    assert half.branch == 'incidence_partition'
    assert len(half.maps) == 4 and len(half.action_images((3,))) == 2


def main():
    synthetic_controls()
    wall = perf_counter()
    cpu = process_time()
    measured,pairs,steps = [],Counter(),Counter()
    for family, spellings in families(32,32):
        stage = spellings[0]
        graph = name_graph(stage.n,stage.rows)
        oracle = stage.choices()
        for p in stage.singly_held:
            pairs[family] += 1
            for panel,_,width in induced_views(stage.rows,graph,p,10):
                panel.action_images(oracle.get(p,()))
                steps[family] += 1
        if stage.written in (8,18,32):
            cache = canonicalize.cache_info()
            measured.append({'cohort':family,'written':stage.written,'payer_rows_once':pairs[family],
                             'radius_cells_once':steps[family],'cache_misses':cache.misses,'cache_size':cache.currsize,
                             'total_wall_seconds':perf_counter()-wall,'total_cpu_seconds':process_time()-cpu,
                             'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss})
    print(json.dumps({'pilot':measured,'synthetic_controls': ['old target moved by root-preserving automorphism',
                                                            'disconnected written-pair fallback']},indent=2))


if __name__ == '__main__':
    main()
