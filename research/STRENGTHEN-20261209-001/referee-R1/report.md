# Referee report R1: STRENGTHEN-20261209-001

The harness refused the referee's write of this file, so the thread saved this report from its reply. The referee's scripts and outputs are in this folder.

**Verdict: confirmed with fixes.**

Every count in `analysis.json` and in the finding's tables reproduces.
- **Trajectories.** I wrote my own reader. It makes one pass over the births with incremental MiniSat solvers and keeps a witness for each allowed word; the authors bisect with CaDiCaL. It gives the same trajectory, field for field, for all 1,259 law-A kinds and all 140 walk-law kinds, on every history of the rate sample. That includes the set-plus-writing-knot state before each write, the deletions at 150 names, and the word counts at the rate study's four reads.
- **Part 3.** My replay gives the same sample cells, forward cells and kind states, cell for cell, on all 146 law-A and all 41 walk-law histories.
- **Part 2.** My re-read gives the same form, end states, controls and gate verdicts on all 89 sets.

The fixes are about what the numbers are said to show.
- **The pin knot.** The gate's refusal of the knot on the three pinned names is not forced by the three-condition form. The study's own data hold a counterexample: the gate admitted that knot, the grower wrote it, and the form became a kind in one write. For 19 of the 83 sets, the knot would not make a kind at all.
- **The independence baseline.** The forward shares are compared with the share for losing one pair. But one loss in seven from 30 words, and one in five from free, lost two pairs or more. With the baseline taken at the number of pairs actually lost, "losses mostly break the fact" still holds, but the numbers change.
- **Scoring.** Five frozen predictions are scored wrongly, or on a quantity other than the one frozen.
- Smaller fixes follow.

## Fixes

1. **"The three-condition form never reaches it because the gate refuses the one knot that would" claims more than the study shows, in two ways.**
   - *The refusal is not forced by the form.* Law-A history 7,000,049 made the kind {6, 8, 12, 28, 80} in one write: the knot (28, 47, 80) at birth 249.
     - Just before that write, the six names {6, 8, 12, 28, 47, 80} are exactly in the three-condition form: 56 words, every part free, three conditions. The missed words are those with 28 = 80, 28 ≠ 47 (two pins sharing 28) and 6 ⊕ 8 ⊕ 12 ⊕ 80 = 0.
     - The archived gate admits (28, 47, 80) on that prefix, and the grower wrote it.
     - Afterwards {6, 8, 12, 28, 80} is a kind (`one_write_form.py`, `out/one_write_form.json`).
     - This is the only case in Part 1's union states that went from a 56-word implied knot to the kind.
     - So the census at 150 names sees only the forms that lasted. A form whose pin knot is admitted can be made into a kind and then leaves the census. The 83 refusals describe the forms that lasted to 150 names, not the form itself.
   - *What does force the refusal on these sets.* I derived this and checked it on every distinct pin knot.
     - Let the pins be (a, b) and (a, c), with signs not both "equal", and let K = (a, b, c).
     - Let Q be the equality inside {a, b, c} that, together with K, forces both pins: a = b for (equal, unequal), a = c for (unequal, equal), and b = c for (unequal, unequal).
     - Both pins imply Q, and Q with K implies both pins. So on the stage plus K, Q holds exactly when both pins hold.
     - Take any name y outside {a, b, c} whose relation to a is forced under both pins. After K, it is forced under Q alone, so the three-name set made of Q's two names and y loses a word.
     - A faithful stage forces no name's relation to Q's names under Q alone, except the third names of knots written on Q's pair. So the gate must refuse K whenever some name is forced under both pins but not under Q.
     - Such names exist on all 17 distinct law-A pin knots whose signs make a kind, and on the walk law's one.
     - My whole-stage scan finds every lost word this predicts, and no other lost words on Q's pair.
     - The scan also finds many other lost three-name sets (up to 453 on one stage). I confirmed all 165 on law-A history 7,000,074 with a second solver. So the predicted words are a sufficient cause of the refusal, not the whole effect.
   - *When the refusal is permanent.* On 15 of those 17 law-A pin knots, and on the walk law's one, some forced name y is equal to Q's names under both pins.
     - The word K then removes on (Q's pair, y) has Q's names equal and y different. No knot can excuse that word, because a knot only excludes "all three equal".
     - So K is refused at every later faithful stage on which both pins can still hold together, which includes as long as the form stands.
     - For those sets, "not written by 650 births" is forced while both pins can hold together, not merely observed.
   - *The eq/eq sets.* 19 of the 83 sets with shared pins have both pins "equal".
     - For them, writing K removes every word with a = b = c, and no five-name part becomes a kind: 0 of 19 in my read after K, against 64 of 64 for the other signs.
     - The instrument's "in most sign cases" is right. The finding's "the one knot ... that would make a kind on five of its names" holds for 64 of the 83.
   - *Suggested wording.* "On every one of the 83 sets, the gate refuses the knot on the three pinned names at 150 names (on 64 of them it would make a kind), and none was written. The refusal is not forced by the form: on law-A history 7,000,049 that knot was admitted and written, making a kind in one write. On these stages it follows from names forced under both pins." Then move this question out of "Not shown".

2. **The forward shares are compared with the wrong independence baseline.**
   - The shares 10/15, 6/14 and 3/13 are exact for losing one pair, from every start set with that word count. I checked this by exhaustive enumeration (`ladder.py`), and the six-name form's 12/28 is also exact.
   - But the forward reads count every loss between 100 and 150 names, and many lost two pairs or more. Under law A that is 1,973 of 13,556 losses from 30 words and 183 of 1,937 from 28 words.
   - Under equal chances per pair, a two-pair loss keeps every part free far less often: 30/105 from 30 words, 9/91 from 28 and 1/78 from 26.
   - **Baseline at the number of pairs actually lost:**

     | From | Law A | Walk law | Finding uses |
     |---:|---:|---:|---:|
     | 30 words | 61% | 57% | 67% |
     | 28 words | 40% | 38% | 43% |
     | 26 words | 22% | 14% | 23% |

   - **Single-pair losses only,** the share that keeps every part free:

     | From | Law A | Walk law | Equal chances |
     |---:|---:|---:|---:|
     | 30 words | 5,162 of 11,583 (45%) | 743 of 1,759 (42%) | 67% |
     | 28 words | 404 of 1,754 (23%) | 41 of 196 (21%) | 43% |
     | 26 words | 1 of 54 | 0 of 4 | 23% |

   - The reading holds under both corrections. Losses keep the fact less often than equal chances per pair give, and from 30, 28 and 26 words most losses constrain a part.
   - Replace the table's Independence column with one of these comparisons.
   - The first row ("32 words, first loss: 84%") needs the same note. At the observed numbers of pairs lost, equal chances would give 92% under law A and 84% under the walk law (observed 69%). A single pair lost from free always leaves an implied knot.

3. **The rate ladder matches independence in its ratios but not in its levels. Say both, and give the free cell's uncertainty.**
   - **Ratios.** With equal chances p per pair, the rates are 40p⁴, 10p³, 3p² and p, each times (1 − p)¹² for the other pairs. The ratios 30:free, 28:30 and 26:28 are then 1/(4p), 3/(10p) and 1/(3p).
     - The free sets' own first losses give p: 26,321 of 173,502 lost a pair by 150 names (law A), so p ≈ 1.0%.
     - At that p the ratios are 24, 29 and 33. The observed ones are 23, 23 and 26.5. No rung leads by more than arithmetic; if anything, slightly less.
     - Within the most populated exposure band (60) the law-A rungs give 27 and 23, the same ladder.
   - **Levels.** At that same p, independence gives rates 15 to 24 times higher than observed at every rung. Observed over independence is 0.068, 0.065, 0.051 and 0.042 from free, 30, 28 and 26 words.
     - The common factor cancels in the ratios.
     - It is the same fact as fix 2: when a set loses words, it seldom loses exactly a kind's pairs.
   - **The free cell rests on one kind under each law.** The exact 95% interval for one event is 0.025 to 5.6 events, so law A's 30:free ratio lies somewhere between about 4 and 900.
     - "About 25-fold per missed pair" is supported by the 28:30 and 26:28 ratios, which rest on 46 and 105 kinds. The first step rests on one event.
     - The walk law's ratios (62, 13 and 27) are not "about 25-fold" and should not be read as one ladder.
   - **By exposure band.** My replay stores each sampled set's band with its forward read; the study's output does not.
     - Under law A, 30-word sets lose a further pair by 150 names on 16.6% of sets, against 16.4% for free sets of the same band losing their first: 13,556 losses observed against 13,417 expected, about 1.3 standard deviations. Equal chances would give slightly less, since 30-word sets have 15 pairs left, not 16.
     - Under law A, 28-word and 26-word sets lose further words less often than free sets of their band lose a first: 13.2% against 17.3%, and 4.5% against 17.9%.
     - This supports "does not lead beyond arithmetic" under law A more directly than the pooled ratios.
     - **Under the walk law, 30-word sets do lose a further pair more often:** 18.6% against 15.5% band-matched (2,274 against 1,900). That is a lead toward further loss, not toward the kind, since most of those losses break the fact (33% kept). The finding should mention it.

4. **Five frozen predictions are scored wrongly, or on a quantity other than the one frozen.**
   - **"One write from free, walk law: none (0.3)"** is scored "occurred". The walk law had no one-write kind (0 of 140), so it holds.
   - **"26:28 between 15 and 200 (0.65)"** is scored "fails (27)". The ratio is 3.78 × 10⁻⁴ / 1.43 × 10⁻⁵ = 26.5, inside the range, so it holds.
   - **"Free numerator, law A: empty (0.2) / 1 to 8 (0.65)"** is scored as one outcome, "law A 1 (holds)". Score both: "empty" fails and "1 to 8" holds.
   - **"A 30-word set loses a further pair by 150 more often than a free set of its band loses its first (0.8)"** is scored on pooled shares (17% against 15%).
     - The study's output keeps no band with the forward reads, so it could not score the prediction as frozen.
     - Pooling favours the 30-word sets, which carry more knots.
     - Band-matched, from my replay: under law A it holds only by 16.6% against 16.4%, within noise. Under the walk law it clearly holds (18.6% against 15.5%).
   - **"3–12% of law-A kinds changed by 650; at least 90% of first changes leave 22 words"** is scored "8.3% / 97%".
     - 101 kinds changed (8.0%). 104 is the number of changes, since three kinds changed twice (to 22 words, then 20).
     - All 101 first changes leave 22 words (100%).
     - Both parts still hold. The Part 1 table's "104 (8.3%)" should read "101 (8.0%; 104 changes)".

5. **Part 1's prose is wrong in two places.**
   - **"All but nine ... were first an implied knot of four conditions (30 of 32 words)".** 989 of the 1,250 were. 185 went first to 28 words and 76 to 26 words, losing two or three pairs in their first write. The table has the right numbers.
   - **"Each step is one write removing one or two complementary pairs", and the headline's "one missed pair at a time".** 104 of law A's 4,430 writes removed three or four pairs (95 removed 6 words and 9 removed 8), and 11 of the walk law's 472 writes removed three. One pair at a time covers 89% of law A's writes and 84% of the walk law's. Say "one write at a time, usually one pair (89%)".

6. **Seven of the nine one-write kinds were made at the birth of one of their own names.**
   - In seven of law A's nine one-write cases, the writing knot is a fresh birth that brings in a name of the set: history 7,000,207 twice and history 7,000,017 five times. Before the write, the set counted as free only because one of its names did not yet exist.
   - Of the other two, only the one on 7,000,049 came through the six-name form with its pin knot.
   - More broadly, every fresh-birth writing knot (361 under law A, 38 under the walk law) brings in a name of the set and is the set's first change.
   - So "made in one write from a free set" mostly means "made with its fifth name". Split the nine as 7 births and 2 writes among existing names, and note that a set with an unborn name counts as free.

7. **"A non-fact did better" is not what the controls show.**
   - The controls are not non-facts. At 150 names, 14 of 79 are implied knots: 9 of four conditions, 4 of five, and 1 non-affine at 58 words. The finding's own Part 2 caveat says so.
   - None of the controls' five-name parts at 24 words or fewer at 650 births is a kind; every such part has a constrained part (`control_parts.py`). Five of the eight controls were already at 24 on those parts at 150 names, and only three reached 24 after 150. "Reached 24 words or fewer" measures tightening, not reaching the kind.
   - "Matched exposure" overstates the match. The control matches only the replaced name's knot count at 150 names, not the set's.
   - On the 79 paired sets, 57 sets and 57 controls changed, which is what "changed as often" says.
   - Suggested wording: "Matched controls, one name changed, changed as often (57 of 79 each). No set or control had a five-name part become a kind."

8. **Words.**
   - The headline calls the kind "the rare end of that ladder" without naming the weighting, which the glossary rule requires. Add "under the rate sample's weighting (these growers at 9/10)".
   - "Strengthening into a fact is selected against": nothing here selects. Say what was measured: "a set that loses words keeps every part free less often than equal chances per pair give".
   - "Many strengthening knots lie away from the set": say "hold no name of the set".
   - Exposure is the sum of the names' knot counts, so a knot holding two names of the set counts twice. The instrument's "knots on their names" should say so.

## What I checked

- **Freeze.** The four frozen files match `frozen.sha256` and are unchanged since the freeze commit 6a7115620d.
- **Item 1: trajectories, on every history rather than a sample.**
  - My reader (`ref_traj.py`) regrows each history with the frozen growers and checks the 150-name stage against the rate study's name and knot counts: 146 of 146 and 41 of 41 match.
  - It follows every kind from the single knot to 650 births.
  - The comparison (`compare_traj.py`) is exact on every field: births, words, implied-knot flags, conditions, words lost, writing knots, names in the set, fresh births, and the set-plus-knot state before each write.
    - Law A: 1,259 of 1,259 kinds (4,534 changes, 4,430 of them by 150 names).
    - Walk law: 140 of 140 kinds (495 changes, 472 by 150 names).
  - My counts at the reads of 40, 70, 100 and 150 names equal the stored direct counts for every kind at every read (1,259 × 4 and 140 × 4).
- **Forced cells, derived and checked.**
  - Allowed words only shrink, and a part's words are a projection of the set's, so a part free at 150 names was free earlier.
  - The global flip makes missed words come in complementary pairs. Two missed words are w + span{11111}, and four are w + span{11111, w ⊕ x}. Both are affine, so 30 words is always four conditions and 28 always three. Six missed words are never affine.
  - A knot on three names of the set would constrain a four-name part.
  - A kind's eight missed words are maximal.
    - They form a coset a + V, where V has dimension 3, contains 11111 and contains no single-name word.
    - The five single-name words cannot all lie in one or two of V's three other cosets: their sum, 11111, lies in V, and five is odd.
    - So every other word differs in one name from a missed word, and any later loss constrains a four-name part.
  - In the data: no constrained part before 150 names; every 30-word state has four conditions and every 28-word state three; no 26-word state is affine; no writing knot holds three names of a kind; no change after 150 names leaves an implied knot.
  - The exhaustive enumeration adds two facts: there are 40 kinds on five names, and every 26-word implied knot (160 of them) is a kind missing one pair.
- **Item 2.**
  - The set-plus-writing-knot state before each write (4,430 and 472 writes) and the deletions at 150 names (a fresh solver for each deleted knot) equal the study's on every kind.
  - All 130 law-A cases where that union was an implied knot have six names, so the knot holds two names of the set.
  - The table's union and deletion counts, and the finding's 42%, 3%, 62%, 13% and 22%, are right.
- **Item 3.**
  - My replay of the seeded sample (`ref_sample.py`, compared by `compare_sample.py`) reproduces the sample cells, the forward cells, and the kinds' states and exposures at 100 names exactly, on 146 law-A and 41 walk-law histories (320 and 61 kinds). Every one of those kinds reads 24 words at 150 names.
  - My re-tally of the study's output (`ref_aggregate.py`) gives the finding's Part 3 tables to the digit, and the rates by exposure band.
  - The case-control estimator is a ratio of totals over histories. It is correct as stated, apart from the exposure definition in fix 8.
- **Item 4.** For all 84 law-A and 5 walk-law sets (`ref_forward.py`, `check_forward.py`):
  - The form holds exactly at 150 names: the eight missed words are where both pins hold and the parity takes the other value.
  - The five-name parts at 650 births, the controls' states at 150 names and the controls' parts at 650 all equal the study's.
  - The archived gate refuses the pin knot on all 83 sets with shared pins: 25 distinct pin knots under law A and one under the walk law.
  - My own whole-stage scan of three-name sets also refuses every one; it samples solutions, then checks by SAT each pattern not seen. The same scan finds no lost words on the stages without the knot.
  - No pin knot is written by 650 births.
  - I also read each set after writing its pin knot, and the forced relations under each pin and under both pins (fix 1).
- **Item 5.**
  - "Facts strengthen only by the known single-write step" is fair, but it is forced. Every change is one write, and a write removes a word exactly when that word already forced the knot's names equal. It is a description, not a finding. The informative results are the one-write share, the union states, the deletions, and the forward and rate comparisons.
  - "The weaker fact does not lead the stronger beyond arithmetic" is supported under law A, and better than the finding argues it. The ratios are at or below independence at the free sets' own p, and by band the weaker facts lose further words no more often than free sets lose a first (fix 3).
  - Under the walk law, 30-word sets do lose a further pair more often than band-matched free sets, though not toward the kind.
  - Both comparisons are still against a crude null: one p for every pair, history and band.
- **The other prediction outcomes in the finding are right.**
  - Part 1: through a constrained part, 0. One write from free, 0.71% (9 kinds). Through weaker implied knots, 99.3%. Writes per kind, 3.52 and 3.37.
  - Words per write: 2 words on 88.9% (fails) and 4 words on 8.8% (fails). 6 or 8 words on 2.3%.
  - Writing knot names: none on 41.7% (fails), two on 22.6%. First state 30 words on 78.6% (fails).
  - Part 3: the rates are ordered. 28:30 = 23.3 (fails). 30:free = 23.3. A 26-word set becomes a kind at 1 in 2,645. From 30 words, 39% kept.
  - Part 2: 71.4% changed (fails). Controls 72.2%, within 15 points. Sets not above controls. No part at 24, no two-condition six-name fact, no pin knot written.

## What I could not check

- **The rate study's kind lists.** They define Part 1's population and Part 3's numerator. I used the stored lists. The rate study's referee found its reader lost no set on 98 histories, but noted one skip rule that could in principle lose a set.
- **How many forms the census missed because they did not last.** I found one form that became a kind through its pin knot, by reading Part 1's union states. I did not search every history for forms at earlier births.
- **A full derivation of the refusal.** I derived a sufficient cause, which held in every case, and the condition under which it makes the refusal permanent. Most lost words on these stages lie elsewhere, and I did not explain them.
- **The timing outputs and the observations seen before the freeze.** I did not rerun them.

## Files

All are in `research/STRENGTHEN-20261209-001/referee-R1/`:
- `ref_traj.py` is my trajectory reader. Outputs: `out/traj_A1.json`, `out/traj_A2.json`, `out/traj_walk.json`. `compare_traj.py` compares them with the study's and writes `out/compare_traj.json`.
- `ref_sample.py` replays Part 3, storing the exposure band with each forward read. Outputs: `out/sample_A1.json`, `out/sample_A2.json`, `out/sample_W0.json`. `compare_sample.py` writes `out/compare_sample.json`.
- `ref_forward.py` and `check_forward.py` re-read Part 2 and run the gate, my own scan and the refusal-mechanism test. Outputs: `out/fwd_A.json`, `out/fwd_walk.json`, `out/check_forward.json`.
- `verify_lost.py` re-checks one stage's lost words with a second solver.
- `one_write_form.py` writes the counterexample on history 7,000,049 to `out/one_write_form.json`.
- `control_parts.py` writes the controls' parts at 24 words or fewer to `out/control_parts.json`.
- `ladder.py` writes the exhaustive independence shares on five names to `out/ladder.json`.
- `ref_aggregate.py` writes my re-tally of the study's output, with the pairs-lost baseline, to `out/aggregate.json`.
