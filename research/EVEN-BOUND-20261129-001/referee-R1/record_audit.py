"""Compare frozen texts and reproduce the prior-work search with both object indexes."""
import argparse
import hashlib
import json
import re
import shlex
import sqlite3
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import track

STUDY = HERE.parent.relative_to(ROOT)
FREEZE = 'e6f490793'
CLOSE = 'ad467fdffa'
EXTRA = 'minimal nonextendible partial binary assignments bond size versus pair steps even triangulations height extension'


def git(*cmd):
    return subprocess.check_output(['git', *cmd], cwd=ROOT)


def text_at(rev, name):
    return git('show', f'{rev}:{name}')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    result = {'freeze': git('rev-parse', FREEZE).decode().strip(),
              'close': git('rev-parse', CLOSE).decode().strip(), 'documents': {}}
    for name in [STUDY / 'README.md', STUDY / 'proof.md', STUDY / 'evenbound.py',
                 Path('research/KEPT-RULER-20261128-001/keptruler.py'),
                 Path('experiments/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.py'),
                 Path('experiments/KNOTS-ALONE-20261111-001A/KNOTS-ALONE-20261111-001A-E001_knots_alone_census/knots_alone.py')]:
        frozen, closed = text_at(FREEZE, name), text_at(CLOSE, name)
        result['documents'][str(name)] = {'freeze sha256': digest(frozen), 'close sha256': digest(closed),
                                          'equal': frozen == closed, 'frozen text is prefix': closed.startswith(frozen),
                                          'lines added net': len(closed.splitlines()) - len(frozen.splitlines())}
    readme = STUDY / 'README.md'
    call = subprocess.run([sys.executable, '-B', 'scripts/track.py', 'objects-gate', str(readme)],
                          cwd=ROOT, capture_output=True, text=True)
    result['current gate'] = {'exit': call.returncode, 'output': (call.stdout + call.stderr).strip()}
    past = sqlite3.connect(':memory:')
    past.row_factory = sqlite3.Row
    past.deserialize(text_at(FREEZE, 'research/tracking.db'))
    argparser = argparse.ArgumentParser()
    track.objects_arguments(argparser)
    original = track.prior_work_section(text_at(FREEZE, readme).decode())
    named = set(re.findall(r'(?<!`)`([^`\n]+)`(?!`)', original))
    result['four frozen search commands'] = []
    for command in track.prior_work_commands(original):
        args = argparser.parse_args(shlex.split(command)[2:])
        q = {'query': args.query}
        for label, db in [('freeze', past), ('current', None)]:
            top = [r['epic'] for r in track.search_objects(args, db)['index'][:3]]
            q[label + ' top three indexed epics'] = top
            q[label + ' unnamed'] = sorted(set(top) - named)
        args.exclude = [STUDY.name]
        top = [r['epic'] for r in track.search_objects(args)['index'][:3]]
        q['current excluding self, unnamed'] = sorted(set(top) - named)
        result['four frozen search commands'].append(q)
    past.close()
    cmd = [sys.executable, '-B', 'scripts/track.py', 'objects', EXTRA,
           '--until', '2026-11-29', '--exclude', STUDY.name, '--json']
    independent = json.loads(subprocess.check_output(cmd, cwd=ROOT))
    result['independent search'] = {'query': EXTRA, 'indexed': [
        {'object': r['id'], 'record': r['record']} for r in independent['index']]}
    (HERE / 'record_counts.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
