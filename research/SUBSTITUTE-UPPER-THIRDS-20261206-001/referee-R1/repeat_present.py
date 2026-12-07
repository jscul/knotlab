"""Claim 2 side check: an already present third g on (49,52) after the ten archived births.
Own SAT. Categories in the author's order: signed pair (both words allowed before, absent after),
exact table (only that pair lost), sibling at a common complete original."""
import json
from collections import Counter
from itertools import product
import nae
from nae import Stage, stage, lits, common_original

base, tape10, _, _ = nae.lowers()
V = 47
ledger = {r['third']: r['status'] for r in json.loads((nae.STUDY / 'repeat/ledger.json').read_text())[1:]}
rows = {}
for g in range(54):
    if g in (49, 52) or g in (3, 4, 7, 13, 19, 21):
        continue
    tape = tape10 + (((49, 52), g, False),)
    axes = (3, 4, 7, 13, 19, 21, g)
    words = ('0010111', '1101000')
    before, after = stage(base, tape10), stage(base, tape)
    with Stage(before) as b, Stage(after) as a:
        signed = all(b.allowed(axes, w) and not a.allowed(axes, w) for w in words)
        if signed:
            allw = [''.join(p) for p in product('01', repeat=7)]
            lost = [w for w in allw if b.allowed(axes, w) and not a.allowed(axes, w)]
            full_before = all(b.allowed(axes, w) for w in allw)
    if not signed:
        mine = 'signed_pair_fails'
    elif not full_before or set(lost) != set(words):
        mine = 'other_words_lost_or_table_not_full'
    else:
        sib = all(common_original(V, before, lits(axes, w), after, lits(axes, w[:-1] + str(1 - int(w[-1])))) is not None for w in words)
        mine = 'sibling_fails' if not sib else 'passes_table_and_sibling'
    rows[g] = {'mine': mine, 'author': ledger[g]}
print(Counter((r['mine'], r['author']) for r in rows.values()))
(nae.HERE / 'repeat_present.json').write_text(json.dumps(rows, indent=1) + '\n')
