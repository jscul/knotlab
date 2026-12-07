"""Claim 2 side check: does the outputs' held pair (49,52) pay again for a further fresh name,
after the twelve births of the repeat receipt? Own SAT; same measured originals, new name last."""
import json
import nae
from nae import Stage, stage, lits, common_original, faithful

base, tape10, _, _ = nae.lowers()
V = 47
tape12 = tape10 + (((49, 53), 54, True), ((49, 52), 54, False))
words = ('0010111', '1101000')
out = []
for prep in ((49, 53), (49, 54), (52, 54)):
    tape = tape12 + ((prep, 55, True), ((49, 52), 55, False))
    axes = (3, 4, 7, 13, 19, 21, 55)
    before, after = stage(base, tape[:13]), stage(base, tape)
    held = any(set(prep) <= set(k) for k in stage(base, tape12))
    with Stage(before) as b, Stage(after) as a:
        signed = [b.allowed(axes, w) and not a.allowed(axes, w) for w in words]
    cuts = {}
    for lab, kw in (('lower_5', {'drop_lower': 5}), ('lower_2', {'drop_lower': 2}), ('lower_15', {'drop_lower': 15}),
                    ('lower_14', {'drop_lower': 14}), ('birth_4', {'drop_birth': 4}), ('birth_8', {'drop_birth': 8}),
                    ('birth_12', {'drop_birth': 12}), ('birth_10', {'drop_birth': 10})):
        er = stage(base, tape, **kw)
        with Stage(er) as e:
            plain = all(e.allowed(axes, w) for w in words)
        common = all(common_original(V, before, lits(axes, w), er, lits(axes, w)) is not None for w in words) if lab.startswith('birth') else None
        cuts[lab] = [plain, common]
    ok, info = faithful(after, 56, seed=5)
    row = {'prep_payer': prep, 'payer_held': held, 'signed_pair_lost': signed, 'cuts': cuts, 'faithful_after': ok}
    out.append(row)
    print(json.dumps(row))
(nae.HERE / 'repeat_more.json').write_text(json.dumps(out, indent=1) + '\n')
