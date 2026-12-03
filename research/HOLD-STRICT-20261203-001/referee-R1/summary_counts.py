"""Cross-check the saved referee counts against the five closed outputs."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def read(name, where=HERE):
    return json.loads((where / (name + '.json')).read_text())


def summarize():
    source = HERE.parent/'out'
    parts, through, upper = (read(k + '_counts') for k in ('parts','through','upper'))
    assert parts['parts'] == read('parts',source)
    assert all(parts['lost'][k] == v for k,v in read('lost',source).items())
    variants = through['variants']
    assert [d['written stage'] for d in variants.values()] == read('through',source)
    assert all(variants[k]['written stage gate diagnostics'] == v
               for k,v in read('through_closure',source).items())
    assert {k:v['upper.json fields'] for k,v in upper['builds'].items()} == read('upper',source)
    rows = read('search_counts')['rows']
    full = rows[-1]
    witness = read('strict_witnesses')
    alias = read('alias_counts')
    b = read('bound_counts')['stages']
    old = b['whole crossing, C output identified with input 000']
    c_only = b['C output identified with input 000']
    assert full['outside knots'] == witness['prefixes witnessed'] == 502
    assert full['needed'] == witness['tower deletion witnesses'] == len(witness['deletions']) == 216
    assert old['top laws individually needed'] == alias['necessary at top'] == 148
    assert old['prefixes passing'] == alias['births'] == 172
    assert c_only['prefixes passing'] == 61 and c_only['top laws individually needed'] == 152
    assert read('height_two_counts')['prefixes admitted'] == 175
    assert read('sample_counts')['totals']['rows'] == 9460
    return {
        'matching closed outputs':sorted(p.name for p in source.glob('*.json')),
        'question':'Tower laws individually needed at the original height-three top for a wholly held crossing.',
        'unrestricted minimum loss':216-full['needed'],
        'whole crossing with fresh outputs':{
            'births passed':len(witness['prefix']), 'tower laws necessary':full['needed'],
            'reading and output equations':full['held'],'top words':full['top words'],
            'original tower laws whose individual removal breaks C below the selected block':
                witness['beneath block among those'],
            'terminal triples certified':witness['triples'],'complete assignments in gate cover':len(witness['gate']),
            'one separate raw assignment per birth and per tower deletion':'strict_witnesses.json'},
        'C equality survives every tested individual deletion':{
            'sharp minimum with fresh C output':72,
            'sharp minimum for a C holding allowing an original output':216-c_only['top laws individually needed'],
            'loss in the whole crossing with C input 000 as output':216-old['top laws individually needed'],
            'whole crossing, tower laws needed to imply the omitted written join':
                alias['necessary for output implication without written knot']},
        'parts table':parts['parts'],
        'through table':[{'variant':k,'before':v['written stage']['tower laws needed'],
                          'after laying':v['after laying every implied knot']['tower laws needed'],
                          'gate after laying':v['after laying every implied knot']['gate'],
                          'unlaid knots before':len(v['unlaid knots']),
                          'other missing word pairs before':len(v['other missing words (one per complementary pair)'])}
                         for k,v in variants.items()],
        'three towers':{k:v['upper.json fields'] for k,v in upper['builds'].items()},
        'source and independent counts':{
            'conditional bound and exceptions':'bound_counts.json','published parts and both whole crossings':'parts_counts.json',
            'anchor ablations':'intervention_counts.json','own-group counterexample':'own_group_counts.json',
            'terminal gates and all four closures':'through_counts.json',
            'three separate towers':'upper_counts.json', 'constructions and controls':'search_counts.json',
            'independent old-output recount':'alias_counts.json',
            'fresh-output A substitutions':'output_implication_counts.json',
            'height-two comparison':'height_two_counts.json','earlier sample scope':'sample_counts.json',
            'gate controls':'gate_counts.json'}}


if __name__ == '__main__':
    print(json.dumps(summarize(),indent=2))
