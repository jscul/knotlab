# A tie at every height by one written rule: what grows

`TIE-EVERY-20261203-001`, on the coordinator's go-ahead of 3 December 2026 after the owner's "It's okay for us to write
rules ... We can experiment" (the advisor's direction 1 after `HELD-TIE-20261203-001`). An exploratory study of written
growth rules. Results in `decision.md`, outputs in `out/`.

## The question

At height 2 the 48-knot tied layer S2 (HELD-TIE; strict, through the registered gate, one shared-pair component, no
copy standing apart, but the three Q parts and nine larger parts standing apart) ties the copies of the first cover P6.
Laying the first cover beneath every knot (the written substitution) splits it again one height up. Which written rule
keeps the tie at every height, and what grows under it: does the tower stay strict, does it stay one piece, and do the
parts that stood apart still stand apart?

## The rules (written; scaffolds, A351)

| Rule | What each knot lays beneath it | Heights read | Program |
| --- | --- | --- | --- |
| Control: substitution | The first cover P6 (S2 (x) P6) | 3 | `run.py sub3` |
| A, the advisor's | P6, except one special knot that lays the seven-knot T7-form cover (slots 001, 012, 021, 022, 110, 112, 222) | 3, every one of the 48 choices of the special knot | `height3.py`, `ruleA_parts.py` |
| B | The whole tied layer S2 (S2 (x) S2: two heights a step) | 4 | `run.py B4` |
| B, other labelling | S2 relabelled to hold the founder (S2 (x) S2') | 4 | `run.py B4alt` |
| The paper's form | Read top-down: a copy of S2 under every law of the first cover (P6 (x) S2), no new tie | 3 | `run.py paper3` |

`rules.py` builds products of stages (A (x) B lays a copy of B beneath every knot of A) and reads whether the rest of
a stage restricts a part (exact: a state of the part with no extension, or every state shown to extend, with the
rest's assignment generalised to the shared values it needs). Readings: strictness (top bound, every knot needed,
every crossing bound at every layer), the registered gate (exact `Reader` above 100 distinctions), shared-pair
components, and A348's one-way reading on the parts beneath the first-level copies, the Q parts and every height-2 knot.

## Commands

```sh
cd research/TIE-EVERY-20261203-001
../../.venv/bin/python -B height3.py          # rule A, all 48 choices, and the control (about 3 minutes)
../../.venv/bin/python -B ruleA_parts.py      # rule A, parts, three choices
for s in sub3 paper3 B4 B4alt; do ../../.venv/bin/python -B run.py $s; done   # B4 and B4alt about 4 minutes each
../../.venv/bin/python -B diag4.py; ../../.venv/bin/python -B diag4b.py       # why every knot is spare under rule B
```

`height3.py`'s first step (height-2 parts by an outside assignment that ignores the part's values) finds none; that
test is too strong (the Q parts need the rest's assignment to follow the shared values), and `rules.reach` replaces it.
