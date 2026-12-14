"""One changed earlier input at a time, keeping the 16 parent offers matched."""
import argparse
import json
from pathlib import Path
import sys

replays = Path(__file__).resolve().parents[1] / 'replay'
sys.path.insert(0, str(replays))
import many

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('word', choices=['0001', '0010', '0100', '1000'])
word = parser.parse_args().word
base = json.loads((replays / 'many.json').read_text())['cases']['0000']
row = many.run_word(tuple(map(int, word)), omissions=False)
final = row['final']
assert json.loads(json.dumps(final['named_report_pairs'])) == base['final']['named_report_pairs']
assert final['permitted_reports'] == [int(word, 2)]
assert tuple(row['continued_candidate']) == (int(word, 2),)
assert len(row['all_named_payments']) == 200
print(json.dumps({'word': word, 'permitted': final['permitted_reports'],
                  'paid': final['named_report_pairs'][int(word, 2)],
                  'continued': row['continued_candidate'],
                  'matched': len(final['named_report_pairs'])}, indent=1))
