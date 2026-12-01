# When grown bound triples share exactly one block under the newest choice

(Retitled after the referee; first titled "Why grown bound triples never share exactly one block, which every second
layer needs".)

`ONE-BLOCK-20261201-001`, on the coordinator's go-ahead after the outside-take referee.

**Background.** In the tower with one reading rule, every top forced by crossing strict not-all-equal triples on
otherwise free readings needs two first-layer bound triples sharing exactly one block, with the other four blocks
apart (the sign; checked over every set of crossing triples, `OUTSIDE-TAKE-20261201-001/out/sign_needed.json`). Under
the meeting rule's registered forms, no stage of the six-round sample has the sign. The outside-take referee found that
the carriers' shape cannot explain this, and that a changed release rule grows the sign by round 6 (census entry 1297).

**The question.** Is the six-round none a property of growth under the registered rule, or of six rounds? Direction 1
(why) and direction 2 (rounds 7 to 12, as a background check) of the outside-take study.

**Status: an exploratory check, not frozen.** No predictions were registered before the run; the counts below are
reported as found. The run was registered as a long check (`docs/LONG_RUNNING.md`, ONE-BLOCK-LATER).

**Method.**
- `gen_stages.py`: the meeting rule, newest eligible distinction, fresh distinctions only as the arity needs, short
  members cancelled with offshoots, release (MN of the outside-take study; register entry A336), run by the recorded
  engine to round 12 on the 245 census starts that carry a first layer by round 6 (the outside-take referee's completed
  panel; `out/mn_positive_starts.json`); rounds 7 to 12 kept. Also the changed-release history (by-count choice, HOLD)
  on census entry 1297, rounds 1 to 12.
- `reader.py` with `first_layer_search.cpp`: the outside-take referee's exact strict reader, copied unchanged (it reads
  stages of at most 63 distinctions). It lists every strict bound triple and counts sign pairs.
- `screen_seeded.py`: on every stage with the sign, an exhaustive search for any set of crossing bound triples that
  binds the top on free readings, seeded by each sign pair (every binding set contains one). It records covering and
  Pasch candidates, any binding set, and the largest set of mutually compatible crossing triples. `screen_later.py`
  runs the outside-take study's own screen and exact check on the same stages.
- Controls (`seeded_controls.py`, `out/seeded_controls.json`): the 36-knot two-layer stage gives 128 binding sets and up
  to six compatible triples; the five-knot stage gives none; two copies of it sharing a block give 8 sign pairs, at most
  two compatible triples and no binding set. The bare chain the newest choice settles into on a lone line of births
  (`chain_sign.py`) has no sign pair at any length from 7 to 40 laws.

**Scaffolds:** the law and its settings (A336), the 245 starts selected by the six-round result, rounds to 12, the
reader's 63-distinction cap, the crossing reading on free readings (A334).

**Rerun.** Build the reader first: `c++ -std=c++20 -O3 -march=native -fPIC -shared first_layer_search.cpp -o
first_layer_search.so` in this folder. Then `gen_stages.py out/later_stages.jsonl.gz`, `reader.py` on it in chunks
with `--max-n 63` into `out/later/`, then `screen_later.py`, `screen_seeded.py`, `seeded_controls.py`,
`chain_sign.py`, `hold_witness.py`, `pairs_anatomy.py` and `shared_holders.py`, all with the repository's `.venv`.
