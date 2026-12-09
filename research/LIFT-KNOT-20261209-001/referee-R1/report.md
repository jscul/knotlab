# Referee report R1: LIFT-KNOT-20261209-001 (the knot law carried onto the distinctions of pairs)

The harness refused my write of this file, so the thread saved this report from my reply. My scripts, their outputs and their logs are in this folder (listed under Files at the end).

I wrote all the code myself. It imports nothing from the study or from earlier referees, and from the archived module it uses only `growth.faithful`, as the brief allows. I read the stages, their stored write orders and the stored histories as data. My SAT solver is Glucose 4; the study used CaDiCaL. The affine hull of the solution set is my own. Every run was capped at 8 GB and used one or two cores. The longest, all 736 runs, took 232 seconds on two cores.

## Verdict: confirmed with fixes

Every computed number in the finding comes out the same with my own code, on all 736 runs, not only a sample. The refusals fall exactly where the incidence test says. On a faithful base that is a theorem for the first write, not only an observation. The dictionary reading holds on every grown run, with K and without it.

The fixes concern the reading, not the numbers:
- the headline contradicts the finding's own dictionary reading;
- "about the model" is not what varying the scaffolds shows;
- both halves of the result can be derived by hand, and the finding should say so;
- own mode gives no implied knot, and the finding does not say so;
- several points of scoring and description are wrong or incomplete.

## Fixes

1. **The headline contradicts the dictionary reading.** "That is the knot law one level up, on pair-choices instead of names" reads as a new law at a new level. The finding's own bullet, "A dictionary, not a second law (the advisor's reading, held)", says the opposite, and my checks support the bullet.
   - By the flip, K's not-all-equal is already a fact about the three distinctions uᵢ ⊕ r, for every r.
   - The six far names allow exactly the words whose distinctions some state of the base gives. This holds on 288 of 288 seen runs and 352 of 352 own runs.
   - They lose whatever K + r loses, so this is K's fact written on new names.
   - Suggested headline: "Legal writes carry a knot's fact, read on the three distinctions it makes with a fourth name, onto six fresh names, which then form an implied knot of the parity kind. It is the same fact as K, written on disjoint pairs, not a new law."
   - The answer to the instrument's question should have two parts. The form does reappear one level up, on every base that grows. The content is new only in form.

2. **"So the carrying is about the model (the gate and the pair law), not these choices" should be replaced.**
   - Varying the stage, the entrance and the base is not the evidence. Both halves of the result follow by hand for any faithful base (fix 3).
   - What is about the model is narrower: the archived gate admits such a lift write by write wherever the incidence test passes.
   - The copies are laid by a written writing step. Under A347 that is either written behaviour (a scaffold) or a sample with a legal growth. The finding should say which reading it takes and record it in `docs/ASSUMPTIONS.md`.
   - On either reading, nothing shows that the laws themselves would offer and grow these writes. The finding's "Not shown" list already says this.
   - "The pair law" is defined nowhere in the study. Define it or drop it.

3. **State the derivations, and present the 736 runs as their check.**
   - **(a) The refusal rule is exact for the first write.** Take a faithful stage B, a held pair (y, z) and a fresh name w. Then B + (y, z, w) is faithful exactly when no pair (a, b) outside {y, z} has both (a, b, y) and (a, b, z) written. The proof:
     - *Triples without w lose nothing:* every state of B extends by setting w = ¬y.
     - *Triples (y, a, w) and (z, a, w) keep all their words:* the word they need on (y, a, z) is never all-equal, and a faithful B allows every other word.
     - *A triple (a, b, w) can lose a word only if B forces y = z = γ at some values of a and b.* In a faithful B, (a, b, y) forces y only when it is written and a = b = ¬γ, and the same holds for z. That is exactly an incidence failure.
     - *Conversely,* if (i, j, y) and (i, j, z) are written, then i = j forces y = z = ¬i, which forces w = i. So (i, j, w) never shows i = j ≠ w, and the stage is no longer faithful.
   - **(b) The whole copy then passes, by the two-name lemma.** The lemma is "Combining two faithful rosters along a pair" in `ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/extension.md`.
     - It applies because every prefix of a stored order is faithful and passes the copy's own incidence condition (attachability conditions (i) and (ii)).
     - Copies laid earlier never contain the later pair's uᵢ, or in own mode the later pair, so they cannot break its incidence.
   - **(c) The far names' words follow by projection.**
     - Each copy's four names carry exactly the eight even words; I checked all 16 stages.
     - Each copy meets the rest of the stage only at its entrance pair.
     - So the far names allow exactly the words whose distinctions some state of the base gives.
     - With the base filter (K + r miss exactly K's four words), that means exactly the 16 all-equal words are missing and every five-name part is free. The count 16 is fixed by that filter.
   - Prediction 2, "a run grows exactly when the incidence test passes", is therefore a theorem for these copies. The runs check it rather than discover it.

4. **Own mode gives no implied knot, and the finding should say so.** The bullet "On K's own pairs too", under a headline about an implied knot, suggests own mode gives one as well. It does not.
   - On all 352 own runs, every five-name part misses 8 words.
   - The six names carry a forced six-name parity, which lies in the span of the three copy parities.
   - With K deleted they still miss 32 words. This holds on all 10 bases whose stage stays faithful without K.
   - The advisor predicted "each five-name part missing 8" before the freeze, with credence 0.95 (the hivemind entry for this study). It holds and should be reported.

5. **Correct the scoring of the predictions.**
   - **(a) The K-deleted prediction concerns seen mode only.** In own mode the six names are never full, whatever happens to K.
     - The finding should add that the stage without K stays faithful on all four bases that still miss 8 words.
     - The prediction's condition ("wherever the stage stays faithful") therefore does not excuse them, and "fails" is the right score.
   - **(b) "An earliest base on all four histories" was known before the freeze.** The instrument itself notes "held in the timing check". Score it as "known before the freeze", not "holds".
   - **(c) Score or list the advisor's predictions that the frozen table dropped.** They were recorded before the freeze in `docs/ADVISOR_HIVEMIND.md`, line 341:
     - "the seen control refused at the copy's first write" (0.95) held: all 32 frozen-control runs were refused at write 0;
     - "own mode, each five-name part missing 8" (0.95) held, on 352 of 352 runs;
     - "the label as in (b)" (`kinds.structure`, 0.95) was not run.
   - The same entry warned that `bases.py` does not screen the incidence condition. So the frozen control's failure was foreseen and not fixed before the freeze. The finding should say this where it reports the post-run control.

6. **Correct the description of the bases.**
   - Walk-law seed 3 has no valid (K, r) at 300 births; its earliest is at 321. The 300-birth bases are therefore 3 + 3 + 1 + 0, and the finding gives only the first three counts.
   - Walk-law seed 1's earliest base and its 300-birth base carry the same (K, r) = ((1, 12, 22), 13). The nine grown bases therefore carry eight distinct (K, r), on seven distinct stages.

7. **Sharpen the K-deleted explanation.** "Those bases also forbid 'all four equal' on K + r without K" is correct, and it can be said more exactly.
   - The four bases are all law A: seed 0 at 59 births, seed 0 at 300 births (draw 2), and seed 2 at 300 births (draws 0 and 1).
   - On each, the base without K is faithful and misses exactly 0000 and 1111 on K + r.
   - So K + r without K is itself a four-name not-all-equal implied knot, and K narrows it. None of the three walk-law bases shows this.
   - A side note the finding need not carry: on law A seed 2's 300-birth draw 2, K = (11, 12, 13) is implied by the rest of the base.
     - Deleting K still leaves 000 and 111 missing on (11, 12, 13), and the base without K is not faithful.
     - Only own-mode runs grew on that base, so no claim depends on it.

8. **Words.**
   - "Pair-choices" is a word of the record's own making. The guide keeps "choice" for the owner's sense and only in his words (INTUITIONS lesson 1.1), because lesson 4.2 uses "choice" for a kind of rule.
   - In the record's own words, say "the distinction of the pair (uᵢ, r)", or put a new word to the advisor first.
   - "Dictionary" is the advisor's image. It is fine as long as it is marked as an image.

9. **Report the wider control check (optional).**
   - I reran the post-run control on all 16 stages and both entrances. All 32 runs grew and stayed faithful. On every one the six far names missed nothing and every part was free.
   - Its triple is the first in `control2.py`'s search order.
   - The finding should keep saying that this control was chosen after the run, with an added incidence filter.

## What I checked

### 1. Recomputation

**Scope.** I recomputed all 352 seen runs, all 352 own runs and all 32 frozen-control runs.

**How each copy is laid.** Each copy follows its stored order. Every write is checked for:
- at most one fresh name;
- paying a pair held in the whole current stage, with neither name of the pair fresh;
- not repeating a knot already written;
- `growth.faithful` on the whole stage after the write.

**What I computed after each grown run.**
- The allowed words on the six far names.
- Every five-name part.
- The affine hull of the solution set, compared with the span of the three copy parities {e₀, e₁, f₀, f₁}.
- The dictionary's prediction, built from the base's own states on K + r (on K in own mode).
- The same quantities with K deleted, plus whether the stage and the base stay faithful without K.

**Agreement with the study.** All 736 runs match the study's stored records:
- grown or not;
- the far names and the missing count;
- the parts;
- the forced dimension and its span;
- the K-deleted count;
- faithfulness;
- for refusals, the failing pair and the write.

**Seen mode.**
- 288 runs grew, and all are faithful.
- Each misses exactly the 16 all-equal words, with every five-name part free.
- Each has exactly three independent forced parities, spanning the same space as the three copy parities.
- The dictionary holds on all 288.

**Own mode.**
- All 352 runs grew, and all are faithful.
- Each allows exactly the 24 words whose three distinctions have weight two.
- Each has a forced space equal to the span of the three copy parities.
- Every five-name part misses 8 words.
- The dictionary holds on all 352.

**The bases.**
- Every base file is an exact prefix of its stored history.
- In each, K is written, every (uᵢ, r) is held, and K + r miss exactly 0000, 0001, 1110 and 1111.
- My own prefix-by-prefix search finds the same earliest prefixes (59, 87, 127 and 321) with the same (K, r).
- It finds 11, 7, 1 and 0 valid (K, r) at 300 births.
- The frozen control's triple (1, 3, 9) with r = 0 is not written, every (v, 0) is held, and its four names allow all 16 words.

### 2. Refusals

**The refusals in the study.**
- All 64 seen refusals and all 32 frozen-control refusals come from the gate, at write 0 of a copy.
- In each case the copy was being laid on the first pair, in laying order, that fails the incidence test:
  - (15, 4) on law A seed 2's earliest base, through the pair (1, 7);
  - (12, 22) on its 300-birth draw 2, through the pair (1, 2);
  - (1, 0) on the frozen control, where (3, 0) also fails.
- In each case the earlier copies, on passing pairs, were laid in full.
- For every failing pair (i, j), my own reading after the refused write shows (i, j, w) missing the words with i = j ≠ w, as fix 3(a) says.

**The incidence test beyond the study's pairs.**
- I compared the incidence test with the gate's verdict on a first write (y, z, fresh) for every held pair of the seven distinct base stages: 2,478 pairs.
- They agree on all of them: 310 pairs fail both and 2,168 pass both.
- I also laid 288 whole copies on pairs that pass, and every write was admitted. These were the 21-knot stage and the 13-name stage, entered through (0, 3), on 12 passing pairs per base file drawn with seed 1.
- The walk-law bases fail incidence on many more of their held pairs than the law-A bases: 105 of 462 at 300 births, against 20 of 550 and 26 of 542.

### 3. The dictionary, K deleted, and the controls

**The dictionary** holds on all 640 grown runs (288 seen and 352 own).

**K deleted, seen mode.**
- The six names are full on five bases: law A seed 0 at 300 births (draws 0 and 1), both walk-law seed 1 bases, and walk-law seed 3.
- They miss 8 words on the other four, where K + r without K miss exactly 0000 and 1111.
- The stage and the base stay faithful without K on all nine.
- The dictionary computed from the base without K holds on all nine.

**The post-run control.**
- Its triple is (2, 9, 46) with r = 0. The triple is not written, every pair (v, 0) is held, the four names are free and every incidence test passes.
- Laid on all 16 stages through both entrances, the six far names miss nothing, with every part free, on 32 of 32 runs.

**The stages.** All 16 stages hold exactly the eight even words on names 0 to 3.
- Each holds exactly two complementary pairs of those names.
- Each is faithful.
- Each fixes only the parity x₀ ⊕ x₁ ⊕ x₂ ⊕ x₃.

### 4. Overclaims and scoring

Fixes 1, 2, 4, 5 and 7 cover these.

**The frozen table's outcomes are right as stated,** apart from fixes 5(a) and 5(b):
- 288 of 288 grown seen runs exact;
- the incidence prediction holds on all 736 runs;
- seen mode grows on 9 of 11 bases;
- own mode grows on 11 of 11;
- 352 of 352 own runs as expected;
- the K-deleted prediction fails on 4 of 9 bases.

**The frozen files** match `frozen.sha256`, and the bases were written after the freeze commit.

## What I could not check

- **The two-name lemma.** I did not re-derive it line by line. Fix 3(b) relies on it. I checked it only through runs: 640 grown runs and 288 sampled whole copies, all admitted.
- **The gate itself.** I used `growth.faithful` as the gate, as the brief allows. I did not check faithfulness on the large stages with an independent reader, since a full scan would need millions of SAT calls. My own reading of the triple (i, j, w) on the refused writes agrees with the gate.
- **The stored write orders.** I took them as data. Their attachability rests on the PARITY-ATTACH referee, including the route condition (iii), which neither `lift.py` nor my laying checks. A defective order would have shown up as a refusal, and none did.
- **Whether the laws would grow these lifts.** I did not check whether law A or the walk law would offer these writes (their routes and chances), or grow such a configuration unprompted.
- **The advisor's label prediction** (`kinds.structure`). Neither the study nor I ran it.
- **The timing check before the freeze.** It is not preserved, so I could not see what it showed.
- **"6 up to relabelling."** I took this from the PARITY-ATTACH referee and did not check it myself.

## Files

All are in this folder:
- `ref_core.py`: loading, laying, missing words, incidence and the affine hull.
- `ref_runs.py`, `ref_runs_all.json`, `tally.py` and `tally.log`: all 736 runs and their tally.
- `ref_bases.py`, `ref_bases.json` and `ref_bases.log`: the bases and the earliest prefixes.
- `ref_incidence.py`, `ref_incidence.json` and `ref_incidence.log`: the incidence test against the gate on all held pairs.
- `ref_control.py` and `ref_control.json`: the post-run control on all stages, and the implied K.
- `stages_check.log`: the check of the 16 stages.

I committed nothing, edited nothing outside that directory and stopped no other process.
