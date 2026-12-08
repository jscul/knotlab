"""Compare the referee's black-box rerun of the frozen reader with the committed census file."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
a = json.loads((HERE / 'repro_run_47_s4.json').read_text())
b = json.loads((HERE.parent / 'census/run_47_s4_b3000.json').read_text())
out = {}
out['closings_equal'] = a['closings'] == b['closings']
out['n_closings'] = (len(a['closings']), len(b['closings']))
diff = [(x, y) for x, y in zip(a['closings'], b['closings']) if x != y]
out['closing_diffs'] = diff[:5]
out['old_writes_equal'] = a['old_writes'] == b['old_writes']
out['n_old_writes'] = (len(a['old_writes']), len(b['old_writes']))
strip = lambda ws: [{k: v for k, v in w.items() if k != 'seconds'} for w in ws]
out['windows_equal_except_seconds'] = strip(a['windows']) == strip(b['windows'])
(HERE / 'compare_repro.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps(out, indent=1))
