# Referee report R1: FIRST-FORCE-20261210-001

**Verdict: confirmed with fixes.**

Every count in the finding and in analysis.json reproduces exactly with my own reader. The reduction is right, with one exception: it holds on 686 of the 703 law-A relations, not all of them. The headline "removers hold the set's names about six times as often as their birth-order neighbours" is not supported as stated. It compares all removers with non-removers placed around the *last* remover only. When each remover is compared with the old writes next to it in birth order, the factor is about 3.7 (law A: 46% against 12%, interval 3.4 to 4.0), not 6. The enrichment is real and strong, but the stated factor is inflated by a mismatch in stage. Several wording and scoring fixes follow.

## What I did

I used my own code throughout: `ref_reader.py`, `ref_hist.py`, `ref_analyze.py`, `run_ref.sh` and `run_hist.sh`, with outputs in `out/` and `ref_analysis.json`. I did not import firstforce.py, analyze_ff.py or trajectory.py. I regrew every holding history with the frozen growers: 146 law-A and 41 walk-law histories. That is more than the brief's minimum of six and three.

- **Founding members.** I took every founding member of every new relation from the relation study's `rr_*.json`, with no cap: 1,670 law-A and 106 walk-law members, against the authors' capped 1,157 and 68.
- **A different method for finding removers.** The authors bisect on prefixes with cadical153. I scanned forward birth by birth with one incremental minisat22 solver. Each allowed word keeps a witness assignment, and a word is solved again only when the new knot's three names are equal under its witness.
- **Run size.** Two processes, each under `prlimit --as=8589934592`. The reader took about 6 minutes per process and the regrowth about 5.

## Numbered findings

**1. The reduction is right, with one exception.** Checked on all 1,670 law-A and 106 walk-law founding members:
- every set holds all 32 words at the start;
- every set holds exactly 24 words at its making birth, and the same 24 at 650 births;
- the missing words are exactly the 8 losing words: the pin relation (a ⊕ b fixed) times the parity a ⊕ t1 ⊕ t2 ⊕ t3 fixed;
- the words removed across all removers are exactly those 8 words;
- every removal takes whole complementary pairs, so 1 to 4 removers;
- the last removal falls at the making birth on every set;
- the code `relation[2]` equals a ⊕ b on the losing words, so 1 means an unequal pin;
- no remover holds three names of a set.

"A write removes a word exactly when that word forces the write's three names equal" is a definition, not a finding. A word that is allowed before the write and refused after it is one whose every extension makes the knot's names equal. The derivation is right to call it forced.

The exception: "the first-forcing write is the last of the set's removals" holds only when the relation's first forced birth is its making birth.
- On 17 of law A's 703 new relations (25 founding members; 23 in the authors' capped sample), the parity was first forced earlier, on another triple of the relation's names. The gaps run from 1 to 324 births.
- For these members, the first-forcing write is not the last remover. On 14 of the 25 it removed no word of the set at all.
- The walk law has 1 such relation.

So the study reads **the making write**. That write is the first-forcing write on 686 of 703 relations (97.6%). The finding's "No defect" line checks only "forced after the making birth" (0), not "before" (17).

**2. The removers reproduce exactly.**
- On all 1,157 law-A and 68 walk-law sets the authors read, my removers agree with theirs birth for birth, and so do the words each took and the words left after each. The same holds for every remover's features: names held, pin names, triple names, both pin names, steps from the set, the resolvent route and fresh birth.
- The matched non-removers also agree, birth for birth and feature for feature.
- analysis.json's tables reproduce to the last digit.
- My bootstrap of the last-remover difference gives 0.177 to 0.270, against their 0.175 to 0.27 (a different random seed).

**3. Uncapped, the counts shift a little.** The uncapped law-A figures:
- removers per set: 4 on 62% (68% capped), 3 on 471, 2 on 135, 1 on 25;
- the last remover took one pair on 85.6% (88%) and the whole parity on 1.5% (1.2%).

**4. "Six times" compares removers with writes from a later stage.** Holding a name of the set gets much rarer as a history grows, for removers and non-removers alike.
- The frozen control (2 old writes before and 2 after the *last* remover) is matched to the last remover only. Earlier removers sit at earlier births, where any write holds one of the set's names more often.
- Law A (capped sample, old writes only), share holding a name of the set:

  | Remover rank | Median birth | Removers | Their own 4 birth-order neighbours | Factor |
  |---|---:|---:|---:|---:|
  | 1st | 264 | 68% | 18% | 3.7 |
  | 2nd | 357 | 50% | 13% | 4.0 |
  | 3rd | 465 | 36% | 10% | 3.6 |
  | 4th | 545 | 25% | 7.7% | 3.3 |

- By birth of the remover: births 0–149, 75% against 32%; births 450–650, 34% against 8%.
- Pooled and matched to each remover, removers hold a name of the set on 45.9% and their neighbours on 12.3%. That is a factor of 3.7, with a bootstrap interval over histories of 3.4 to 4.0 (difference 0.31 to 0.36).
- All old writes within 10 births give the same: 12.6% (factor 3.7, 3.4 to 3.9).
- The finding's 48% against 7.9% (6.1, interval 5.3 to 7.2) also counts the 4.85% of removers that are fresh births. These hold a set name by construction, and the control excludes fresh births.
- Walk law: the finding's style gives 63% against 6.3% (10 times). Matched to each remover it is 60% against 18.7%, about 3.2 times (2.5 to 4.2).
- "Within 1 step: 93% against 74%" becomes 93% against 80% when matched to each remover. Two or more steps: 6.6% against 20%.
- For the **last** remover, the frozen comparison is fair:
  - 30.2% against 7.9% (factor 3.8, 3.1 to 4.7);
  - the controls before and after give similar rates (7.3% and 8.8%).

**5. The sample cap matters for the walk law, not for law A.**
- **Law A.** The last remover holds a name of the set on 30.2% capped, 27.8% uncapped and 30.0% by relation.
- **Walk law.** It is 35.3% capped and 51.9% uncapped, because one relation on history 8,000,351 has 34 founding members. By relation it is 39.1%.
- **Effect.** The cap gives large relations less weight by set. By relation is the stable unit, and it is the unit the frozen predictions and the stop rule name. analysis.json never computes it. It changes no conclusion.

**6. The defect check on fresh births is hard-coded, not computed.**
- `analyze_ff.py` line 64 writes `'a fresh birth as the last remover of a set whose first change was not a birth': 0` as a constant.
- The claim it stands for is true. All 276 law-A and 20 walk-law fresh-birth removers (uncapped) have the newborn in the set and are the set's first change. The one fresh-birth last remover in the capped sample is a one-write kind.
- It must be computed, not asserted.

**7. "No description covers 60%" is literally false.** The intended reading holds, though.
- Holding a name of the set or of its first neighbours ("within 1 step") covers 88% of law A's last removers, both by set and by relation.
- That description does not separate them from the controls, which reach 74%.
- Among descriptions that do separate them, none reaches 60%. Holding a name of the set is 30%, and that or the resolvent route is 48% (31% of controls).
- So the stop rule fires in the sense intended, but the sentence must say which descriptions it means.
- "No single move makes them" is also too broad:
  - every remover is the same move by definition (finding 1);
  - only name-level flags were read;
  - no class-level or forcing-level description was tested.

**8. Other statements.**
- **"Holding both pin names never occurs among the non-removers."** This is an artifact of where the control was taken. Around each remover it occurs on 0.43% of law-A neighbours and 1.0% of walk-law neighbours. It is still about 30 times rarer than among removers (14%).
- **The mechanism in parentheses is borne out.** Every remover holding both pin names is under an equal pin: 860 of 860 uncapped.
- **"The resolvent route is not a mechanism" holds** under the stage-matched control: 20% of removers against 25% of neighbours (law A), and 3% against 7% (walk law).
- **"Which writes touch a set is then a matter of how often the law draws a pair or a third among its names" is not measured.** Read literally, it cuts against the result: the neighbours in birth order measure how often the law draws the set's names, and removers exceed that by about 3.7 times. Mark it as a reading or drop it.
- **The headline leaves out that 70% of first-forcing writes hold no name of the set.** The finding's own subject is the first-forcing write. Its strong 48% applies to all removers.

**9. Prediction scoring is right, with one cell to qualify.** These are scored correctly:
- held: the resolvent route (21% and 5%), the walk law's last remover holding a name of the set (35% by set, 39% by relation), and within 1 step on at least 90% (93%);
- missed: law A's last remover holding a name of the set (30%, also 30.0% by relation), two or more steps (11.8%, also 11.5% by relation), and the factor of at least 5 (3.8).

The cell to qualify is "The founder's last remover takes one pair". It is scored by set (88%), but the cell names the founder.
- 186 of 703 relations have several founding members sharing the earliest first change.
- Under the relation study's founder rule, depending on how those ties are broken, the share is 89.3% to 90.9%. That sits on the edge of 60–90%.
- Say which unit was scored.
- The whole-parity cell holds either way: 1.2% by set, 0.4% by founder.

**10. Wording.**
- **No words from a two- or three-dimensional space** appear in the finding or the instrument.
- **"Touch" (twice, line 33) for "holds a name of"** misuses the program's guarded word for shared contact.
- **"Distance 0 / 1 / 2 or more"** appears unqualified in the tables and predictions. The glossary allows unqualified "distance" only in the owner's own words.
- **"Bond distance" names the wrong measure.** The study counts steps over co-knotted pairs. The glossary calls that "steps apart" and keeps "bond distance" for the size of the smallest bond read from the allowed states (lesson 4.6). The level-and-locality study uses the same term the same way, so this needs a decision on the glossary's side.
- **"Removals are local"** should be pinned to its measured sense: holding a name of the set, about 3.7 times the stage-matched rate.

## Required fixes

1. **The title and first section.** Say the study reads the making write, which is the first-forcing write on 686 of 703 law-A relations (and 45 of 46 walk-law ones). On the 17 others the parity was forced earlier on another triple, and the first-forcing write is not the set's last remover. Add the "first forced before the making birth" count beside the existing check.
2. **The headline factor.** Replace "about six times (48% against 7.9%)" with the comparison matched to each remover:
   - 46% against 12%, about 3.7 times (interval 3.4 to 4.0), for law A;
   - 60% against 19%, about 3.2 times, for the walk law.

   Alternatively, keep only the frozen last-remover comparison: 30% against 7.9%, 3.8 times (3.1 to 4.7). Either way, report "within 1 step" against the matched 80%, not 74%, and say that the share drops with birth for removers and neighbours alike.
3. **The first-forcing write's own share.** State that 70% of first-forcing (making) writes hold no name of the set.
4. **The stop-rule sentence.** Name the descriptions it means: no flag that separates removers from their neighbours covers 60%, while "within 1 step" covers 88% of last removers and 74% of neighbours. Change "no single move makes them" to "no single name-level pattern among those read".
5. **"Holding both pin names never occurs among the non-removers."** Qualify it: it is 0.43% of each remover's neighbours.
6. **Compute the fresh-birth defect count** in analyze_ff.py instead of hard-coding 0 (it is 0; see finding 6).
7. **Report by relation** the cells the instrument names by relation (law A 30.0%, walk law 39.1%), and give the uncapped counts or say why by set is used. State the unit for the founder cell (89.3% to 90.9% by founder), and for "1 in 80" (1 in 83 capped by set, 1 in 67 uncapped, 3 of 703 by founder).
8. **Wording.**
   - Replace "touch" with "hold a name of".
   - Qualify every "distance".
   - Use "steps apart" for the co-knotted step count, or record why "bond distance" is kept.
   - Mark "a matter of how often the law draws…" as a reading, or drop it.

## What I could not check

- **The relation study's inputs.** I took its relations, founding members, making births and first forced births from `rr_*.json` (refereed there). I did not rebuild them.
- **Class-level descriptions.** I did not test, for example, whether the making write holds a name tied in a class with a set name, or a name of another relation under the same pin. So "no single move" is checked only for the name-level flags.
- **Controls beyond stage.** I did not build a control matched on how many knots the set's names hold. The stage-matched control already measures how often the law draws the set's names, but not why removers exceed it.
- **The scaffolds.** I did not test other growers, the unselected arm histories, another end than 650 births, or the instrument's argument that writes with free pairs act only through the non-affine part. That argument is not claimed in the finding.
- **Bootstrap seeds.** I did not test interval sensitivity to the bootstrap seed beyond using my own seed (7).
