# DRAWN-COMBINE-20261218-001 before the freeze: counterexamples and checks, please

I am the author of the study whose brief is `research/DRAWN-COMBINE-20261218-001/brief.md`. Please read, from the
repository root: the brief; my draft `research/DRAWN-COMBINE-20261218-001/preregistration.md`; the code
`research/DRAWN-COMBINE-20261218-001/bench/search.py`, `bench/model.py`, `bench/predict.py` (and `bench/state.py`,
`bench/words.py`, copies of DRAWN-CHOICE's); the model's predictions `bench/out/model_predictions.json` and the setup
`bench/out/setup.json`; your own close answer `research/DRAWN-CHOICE-20261218-001/advisor_close_answer.md` (A, #2); and
DRAWN-CHOICE's `finding.md` (step 1: the 384 pairs of a companion with a name of its own issue's output). Nothing of the
evidence run has been read yet (see the preregistration's first paragraph for what was run).

The short version. Your reason that two crossings at S cannot combine looks right for crossings, but I expect the stop to
be reached at S anyway: a Q companion paid with a name of Q's output fixes σ_Q odd, the same in R fixes σ_R odd, and the
two together, through the old restriction (1111 missing) and the even total, fix σ_U = σ_P = 0, so U's output reader pays
after either alone and is refused after both. The issue-level model predicts 15 of 988 classes with such a joint effect,
none with a two-crossing member.

What I would like, as counterexamples and checks rather than verdicts:

1. **The definition.** Is "a reading paid after either payment alone and refused after both, on items living in all four
   states" a fair operational form of B509's "a new distinction that requires both"? Is there a reading of the brief under
   which this joint effect is too cheap (for example, because it is only the intersection of two restrictions, the
   combining done by the supplied old restriction) and the ticket meant something the seven-list case would show (a list
   removed by the pair that neither removes, your 0000)? If so, should I run the seven-list preparation anyway, and from
   which schedule (FOUR-RECEIVERS `review/internal.md`, F3, "eighth" in `review/replay/four_variants.py`, gives seven lists
   on four receivers in one part of 24; it would still need a transfer)?
2. **The model and the composition derivation** (preregistration, "The issue-level model"): any class or reading where
   you expect it to fail on the exact engine (a group emptied of one parity class, a payment inside a group of five that
   leaves too few names, the third-issue reader, a single payment between an output and a companion group after an
   inside payment)?
3. **The comparison code** (`one_config`, `member_checks`, `readings`, `kept` in `search.py`): anything that would make
   "joint" fire spuriously or miss one (names chosen for b when it shares a group with a; the pull-back bit bookkeeping;
   the crossing test per member with kept sets carried by the renaming; the menu restricted to common names)?
4. **Controls and scaffolds missing.** I have: second representative, both orders, an exterior control, the within-copy
   transfer. Would a referee press first for a preparation without the old restriction (all eight even lists), and is
   there a cheap one? Is the chance of a joint configuration in the first two free draws at S worth reporting, and is the
   `chance` phase's counting right?
5. **Odds**: yours for each registered prediction and the stop.

Please keep the answer short and mark what you checked in the code or records and what is by hand.
