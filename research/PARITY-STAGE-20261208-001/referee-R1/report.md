# Referee report R1: PARITY-STAGE-20261208-001

**Verdict: confirmed with fixes.**

**What holds.** I confirmed the 10-name claim in four independent ways:
- my own encoding;
- three other SAT solvers (CaDiCaL 1.5.3, Glucose 4 and Kissat 4.0.4; the authors used CaDiCaL 1.9.5);
- a search through 8 names that uses no SAT solver;
- DRUP certificates through 10 names, checked by my own checker.

The authors' encoding matches the gate, and their symmetry clause is sound.

**What goes further.** My encoding settles what the finding leaves open:
- Neither class occurs on 11 names. Two solvers agree, under two different symmetry breakings.
- The odd class does not occur on 12 names (CaDiCaL 1.5.3 in 730 s; Kissat 4.0.4 in 436 s).
- **The even class occurs on 12 names.** It is a faithful stage of 21 knots, and the pair law can grow it one write at a time.

The thread should replicate the stage and then report it.

## What I read

I read `instrument.md`, `parity_sat.py`, `search.py`, `orders.py`, `run.sh`, `finding.md`, and everything in `out/`. I also read `growth.py` and `gate_words.cpp`, the FOLLOW-FOUR decision, and the advisor's hivemind entries. The five frozen files match `frozen.sha256`. The freeze commit, 4155d9cd3f, comes before the runs.

## 1. The encoding

**My encoding (`ref.py`).** It keeps the whole solution set:
- one variable k_T for each three-name set T, and one variable s_x for each state x up to the global flip (x_0 = 0);
- s_x is true exactly when no written knot is all-equal on x;
- every not-all-equal class of every T needs a live state;
- the all-equal class of T needs a live state unless T is written;
- every state whose word on S is not allowed must be dead;
- every allowed word on S (first letter 0) needs a live state.

It does not forbid knots inside S, and by default it breaks no symmetry. It shares nothing with the authors' encoding, which uses one witness state per pair of a triple and a word.

**A search with no SAT solver (`exhaust.c`).** It is a depth-first search over every set of three-name sets, with knots inside S allowed and no symmetry broken. It prunes only on conditions that can never recover.

**The two methods agree on stage counts.** Each cell is "search with no SAT solver / SAT enumeration".

| Names | Three-matchings | B394 | Odd | Even |
|---:|---:|---:|---:|---:|
| 5 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| 6 | 32 / 32 | 0 / 0 | 0 / 0 | 0 / 0 |
| 7 | 1,584 / 1,584 | 0 / 0 | 0 / 0 | 0 / 0 |
| 8 | 142,336 (search only) | 6,432 / 6,432 | 0 / 0 | 0 / 0 |

The search gives identical counts under two variable orders.

**Decisions for the odd and even classes** (`out/cells.jsonl`, `out/drup.jsonl`):

| Names | Odd | Even | How |
|---:|---|---|---|
| 5 to 8 | none | none | Search with no SAT solver. Glucose 4 and CaDiCaL 1.5.3. DRUP checked at 8. |
| 9 | none | none | Glucose 4, CaDiCaL 1.5.3 and Kissat 4.0.4, with and without symmetry breaking. DRUP checked both ways. The search with no SAT solver hit its 20-minute cap and decided nothing. |
| 10 | none | none | CaDiCaL 1.5.3 with no symmetry breaking (130 s and 165 s), and with my lex-leader clauses (0.3 s and 0.6 s). DRUP checked with lex-leader. |
| 11 | none | none | CaDiCaL 1.5.3 and Kissat 4.0.4 with full lex-leader (6 to 17 s). CaDiCaL 1.5.3 with lex-leader on the outside names only (45 s and 41 s). |
| 12 | none (CaDiCaL 730 s, Kissat 436 s, lex-leader) | **found** (CaDiCaL 115 s, lex-leader) | |

Wherever both studies decided a cell (5 to 10 names), we agree.

**My lex-leader clauses.** For each adjacent swap of two outside names, I require the stage's vector of k_T to be lexicographically no greater than its image. When the class is unchanged by swaps inside S, I add the swaps inside S too. This is sound because the property is invariant under these swaps, and the lexicographically least stage of each orbit satisfies every such clause.

**Both symmetry breakings are sound** (`symcheck.py`, `out/symcheck.json`). I re-implemented the authors' clause ("a used outside name comes before an unused one") in my encoding. For the three-matchings class at 6 and 7 names, and the B394 class at 8, I enumerated every stage with that clause, with my lex-leader, and with neither. Closing each restricted set under the swaps it breaks gives back the full set exactly: 32, 1,584 and 6,432 stages.

**The authors' encoding matches the gate.** I checked it by reading the code:
- One witness per word with first letter 0 is enough, because of the flip.
- The all-equal witness is required only for unwritten sets; the guard clause reads "k_T or the witness".
- Each missing word on S gets one clause per completion. Together these say exactly that every state with that word breaks some knot.
- Forbidding knots inside S loses nothing, because any such knot would remove an allowed word. My encoding leaves them free and gets the same answers.
- No class clause can come out empty by mistake. On five or more names, every state has three equal names, so a clause is empty only when every all-equal set of a completion lies inside S. That is a real impossibility, and my search, which allows knots inside S, agrees.

**The controls, checked with my encoding and `growth.faithful`.**
- **Three-matchings class.** There is exactly one stage on 5 names: name 4 knotted with all six pairs of S. Both readers find it faithful, and it has a grown order.
- **B394 class.** There is none on 7 names or fewer. There are 6,432 on 8 names, so 8 is its least size. The stage my solver found is faithful, and so are all 400 stages in a seeded sample.
- **The advisor's 22-name stage.** It has exactly the odd words on S, with every part free. Both readers refuse it. Its only failures are (5, 15, 16), (5, 17, 18) and (5, 19, 20), each missing 011 and 100. This matches the FOLLOW-FOUR record.
- **My reader against the gate.** My brute-force reader agrees with `growth.faithful` on all 3,384 stages I tried, including 1,002 it refuses (`gatecheck.py`).

## 2. Is "none on at most 10 names" justified?

**Yes, by the stored outputs.** Every cell from 5 to 10 names records `"sat": false`, and every log prints `unsat` with no traceback. The two 11-name logs are empty. Their stop files were written exactly one hour after the 10-name cells ended (16:48 to 17:48 and 16:54 to 17:54), so these were timeouts, not crashes. However, `run.sh` writes the same line for a timeout and for a failure (fix 5).

**No gap in the encoding.** The encoding asks for witnesses on sets that include names in no knot, which the gate never reads. Those witnesses always exist:
- A set with two free names is trivially free.
- For a set (a, b, x) with x free, you only need a = b in some state and a ≠ b in another. Both follow from faithfulness on (a, b, c) for any name c that is in a knot, whether that set is written or not.

Fixing S as the first four names is a relabeling. So "none on at most N names" covers every stage. The class clauses are exact, not too strong.

**Solver error is very unlikely.** Two encodings, four solvers and the search with no SAT solver agree through 8 names. Solvers and checked certificates agree through 10. My DRUP checker (`drup.py`) is a forward reverse-unit-propagation (RUP) checker that ignores deletions, which is sound. It rejects made-up proofs on a satisfiable formula, cut-short proofs, and 17 of 20 proofs with one flipped literal. The other three are expected to pass, because a lemma with a flipped literal can still follow from the earlier clauses.

**Counterexample attempt.** I found none on 10 names or fewer. Beyond 10, I found this stage.

### The even-class stage on 12 names

These are its 21 knots in a grown order:

(0,3,10), (0,3,11), (0,8,11), (0,8,9), (0,9,10), (2,9,10), (1,2,9), (1,2,7), (1,6,9), (1,6,11), (1,7,11), (2,5,7), (2,5,10), (3,4,10), (3,4,6), (3,4,7), (3,7,11), (4,5,7), (4,5,10), (6,8,9), (6,8,11).

- **The words on S are exactly the even words**, so every three-name part of S is free. There is no knot inside S. All 12 names are used. 66 of the 4,096 states are allowed.
- **Three readers accept it.** My numpy reader, my bitmask reader and `growth.faithful` all accept it. A plain-Python reread, with no numpy and no solver, finds no set with wrong words. `growth.faithful` also accepts it under 10 seeded relabelings (`out/even12.json`, `out/even12_plain.json`).
- **The authors' even pair rule holds.** Names 7 and 9 each hold the pair (1, 2), names 10 and 11 each hold (0, 3), and no other outside name holds a pair of S.
- **The pair law can grow it** (`out/even12_replay.json`).
  - Each knot after the first holds a pair already held, and every prefix passes `growth.faithful`.
  - I relabeled names by first appearance, as the generator numbers fresh names. That gives 9 fresh births and 11 old births after the start knot.
  - No prefix triggers the generator's three-knot refusal (`bad_fan`), which I re-implemented from its docstring.
- **It fixes exactly one four-name parity.** {0, 1, 2, 3} is the only four-name set with a fixed parity. Names 0 and 3 are equal exactly when names 1 and 2 are equal, and no other pair is tied to that equality. This fits the advisor's reading that a full class is a tie between two disjoint pairs.
- **The authors' search would have found it.** All outside names are used, so their symmetry clause holds. Their encoding is exact, so their 12-name cell would have been satisfiable. Their series never got there because it stopped at the one-hour cap on 11 names.

## 3. Overclaims and how the predictions score

**Two statements in the finding need narrowing.**
- **The B394 control.** "Found at 8 names, faithful but with no grown order" is true only of the one stage the authors' solver returned. Of the 6,432 B394 stages on 8 names, 3,552 have an order the pair law can grow. I rechecked all 3,552 orders prefix by prefix with `growth.faithful` (`out/orders_ref.json`). `search.py` turns off the instrument's rule to block and look further for the controls. As worded, the sentence suggests B394 cannot be grown on 8 names.
- **The control cells are not stored.** `out/` holds only the odd and even cells, so the reported control results have no stored record. My reproduction agrees with them.

**The predictions:**

| Prediction | Credence | Finding | With the referee's runs |
|---|---:|---|---|
| Three-matchings control found at 5 names | 0.97 | holds | holds (the only stage on 5 names) |
| No odd stage on 7 or fewer names; no even on 6 or fewer | 0.97 | holds | holds (odd: none on 12 or fewer; even: none on 11 or fewer) |
| This search finds an odd / an even stage | 0.05 / 0.06 | neither | The frozen search found neither. An even stage exists on 12 names; the search missed it because of the hour cap at 11. |
| Either class on 12 names or fewer | 0.17 | undecided | holds (even, 12 names) |
| Decides 9 names within the hour / 10 names | 0.55 / 0.25 | both hold | agreed |
| A found stage breaks none of the three rules; has an order | 0.95; 0.50 | no stage | void for the frozen search; both hold for the 12-name stage |
| A faithful full class exists at some size | 0.80 | undecided | holds |
| A reachable full class within 30 names | 0.25 | undecided | holds, reading "reachable" as an order the pair law can grow at cadence one from a supplied start knot |

## Fixes

1. **Decide the open rows before closing.** Replicate the 12-name even stage with the kinds tool and the thread's own order search. Then report three results: no stage on 11 names for either class, none on 12 for the odd class, and the even class on 12 names with a grown order. Retitle the finding, replace the "11: over the hour, undecided" row, and rescore the predictions. Mark which cells come from the frozen series and which from the referee's encoding.
2. **Narrow the B394 sentence.** Say the stage found has no grown order, that 3,552 of the 6,432 stages on 8 names do, and that there are none on 7 names or fewer.
3. **Store the control cells** (three-matchings at 5, B394 at 8) in `out/`, or cite this reproduction.
4. **Say why "none" covers every stage.** Any four names can be S by relabeling. Sets with a name in no knot add nothing. The class itself rules out knots inside S.
5. **Distinguish timeouts from failures in `run.sh`.** Record the exit code (124 for a timeout) instead of "over the cap or failed", or state in the finding that the timestamps show timeouts.
6. **Update `docs/LONG_RUNNING.md`.** It still lists PARITY-STAGE-20261208-001-RUN as running.
7. **Describe the certificates accurately.** If you cite my certificates, say they are DRUP proofs for my encoding, checked by my own checker. "No certificate" still holds for the frozen run itself.
8. **Record the 12-name result's scaffolds:**
   - the supplied start knot;
   - cadence one;
   - S as the first four names;
   - the lex-leader clauses, which are a solver aid, sound by argument and by the closure check;
   - the order found being one of possibly many.

## What I could not check

- **The authors' code, run.** I did not run their encoding or `search.py`, and I did not import their modules, as the brief requires. I checked their encoding by reading it and by an independent encoding that agrees on every cell we both decided.
- **An independent proof checker.** drat-trim is not installed, so only my own checker verified the certificates, and they cover 8 to 10 names. At 11 names the check did not finish in 20 minutes (even), and I did not try it for odd. There is no certificate for 12 names.
- **9 names without a solver.** The search with no SAT solver did not finish within 20 minutes at 9 names (odd).
- **11 names without lex-leader.** My encoding with the authors' symmetry clause in place of lex-leader did not finish 11 names (even) within 20 minutes. So the 11- and 12-name decisions rest on my lex-leader clauses. The closure check verifies those at 6 to 8 names. Using lex-leader on the outside names only gave the same 11-name answers.
- **The kinds tool on the 12-name stage.** It is the authors' module, so I used three readers of my own instead.
- **Other 12-name stages.** I did not count the even stages on 12 names or look past the first one found.
- **Law A and the walk law.** I did not check whether the stage arises under those laws' particular weightings. I only showed that an order exists under the pair law.
- **Claims from other studies.** I did not check the "1,075 native sets" count, the derivation of the advisor's three pair rules, or anything in FOLLOW-FOUR beyond the 22-name stage.
