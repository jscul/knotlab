# Another reading of the eight-knot pattern

One bare chain of eight three-place not-all-equal knots gives seven words on three composed readings. Each pair is free, each source law is individually needed, and no single eligible lower bond determines any of the three readings. The construction reads one already earned four-clause pattern again. The strict alternating form and the same-rule tower requirement in A332 remain separate tests. [Search and certificates](alt_second.json) · [Independent replay](alt_second_verified.json)

## The source and the readings

The 17 raw distinctions are 0 through 16. Source knot `K_i` holds `(2i, 2i+1, 2i+2)` under not-all-equal, for `i=0,…,7`. The first readings give 1 exactly when all distinctions on their carrier agree. These are the six agreement readings from the eight-knot explanation, with its ordering retained. [Eight-knot explanation](../../CHAIN-STEP-20261127-001/why_eight.md) · [Archived chain patterns](../out/twoup.json)

| Reading | Raw carrier | Reading | Raw carrier |
| --- | --- | --- | --- |
| A0 | (3,4,5) | A1 | (11,12,13) |
| B0 | (0,1,10) | B1 | (6,15,16) |
| C0 | (7,8,9) | C1 | (2,14) |

On these six readings, the four alternating clauses exclude 111 on `(A0,B0,C0)`, `(A0,B1,C1)`, `(A1,B0,C1)` and `(A1,B1,C0)`, respectively. The actual source allows 39 six-reading words. The four clauses alone allow 41. Both give exactly 000 through 110 on the following three readings, and all eight words occur when the six agreements are treated as free inputs. Here `=` is Boolean agreement and `majority` requires at least two 1s.

```text
a = A0 ∨ A1     b = B0 ∨ B1     c = C0 ∨ C1
d = A0 ∧ ¬A1    e = B0 ∧ ¬B1    f = C0 ∨ ¬C1

P = majority(a,b,c)
Q = ((b ∧ c) = a)
R = ((e = f) = d)
```

Why 111 is excluded follows directly from the formulas. `P ∧ Q = a ∧ b ∧ c`. With at least one 1 in each pair, a pair of two 1s already forces a forbidden alternating choice. On every remaining assignment each pair has exactly one 1. On those assignments `R` selects exactly the four alternating choices forbidden by the clauses. Its two Boolean agreements compute the parity of `d,e,f`. The inverse image of 111 has 14 six-reading words, including the four forbidden choices with exactly one 1 per pair. The original three “both/either” relations exclude 111 only with two 1s in at least one pair. The new inverse image is also different from every missing-word inverse image of a pair-gate bond on the six names. Thus the exclusion uses the alternating choices, and the formulas reveal precisely how they reuse the known pattern.

## What the intermediate readings earn

Each of `a,b,c,d,e,f` belongs to an intermediate ternary bond. The table gives five witnesses. Each uses one two-input reading from each original pair. Its exact seven-word image is the same on the raw chain and on the conjunction of the four clauses. Removing the indicated raw law or auxiliary clause restores its missing word. The five bonds use eight distinct readings, including the two companion “both” readings.

| Intermediate readings | Missing word | Auxiliary clauses individually needed | Raw source laws individually needed |
| --- | --- | --- | --- |
| `a, B0∧B1, c` | 111 | 0,1,2,3 | 0–7 |
| `A0∧A1, b, c` | 111 | 0,1,2,3 | 0–7 |
| `d, B0∧B1, c` | 111 | 0,1 | 0,1,2,3,4,7 |
| `A0∧A1, e, c` | 111 | 0,2 | 0,1,2,3,4,5,6 |
| `A0∧A1, b, f` | 110 | 1,2 | 0,1,2,5,6,7 |

Each of the eight certificate readings has a single-raw-flip witness at all five or six places of its two agreement carriers. No source knot can determine it. For the all-stage check on the eight-knot chain, any determining lower bond must cover these necessary places. The replay enumerated every disjoint candidate of three eligible agreement carriers of size two or three covering the places. It checked 144 qualifying bonds for each of the three `A` pair readings, 0 for each of the three `B` readings and 254 for both `C` readings. All determining counts were zero. As a positive control, the original bond on `A0,B0,C0` does determine `A0`.

For `P,Q,R`, the source certificate is stronger. Each of the 17 raw distinctions alone can change each reading between two allowed states. Hence a function of any single source knot, or of any triple of raw agreement carriers of size at most three, cannot determine a top reading. This argument also covers overlapping carriers of those sizes.

At the intermediate level the checker tested every triple of signed two-input “both”, “either” or agreement readings on any of the 15 pairs of the six names, ignoring permutations and complementary outputs, which preserve determination. Of 1,875 candidates on disjoint pairs, 402 were ternary bonds. Of 65,650 candidates with overlap, 11,996 were bonds. All three top readings varied within a fixed word at each of these bonds. They also differed from every single signed threshold or signed agreement on any subset of the six names. The wider intermediate check covers these six agreement readings. At lengths nine through eleven the replay additionally checked all three original roles for every archived pattern on the full chain, obtaining zero determining relations in 54, 135 and 252 reading-to-relation comparisons. Ternary pair-gate bonds using other raw agreements were outside that intermediate check.

## Removing source laws and removing auxiliary clauses

The raw test deletes a single not-all-equal condition while keeping the 17 distinctions and all reading formulas. Each deletion adds 4,374 raw states. The numbers attaining top 111 for `K_0,…,K_7` are **224, 232, 232, 94, 94, 238, 238, 246**. For example, the raw word `11100011001000100`, in distinction order 0 through 16, violates only `K_0`. Its six agreements give `111001` and its top word is 111. The output records a raw witness for each deletion.

The auxiliary test instead removes one of the four implied constraints in a model of six free inputs. Each deletion restores the top word 111. For example, removing only `(A0,B0,C0)` permits `101010` on the six names, which gives 111. A raw law deletion may open multiple lower constraints, so the two tests certify different statements. Each of the four clauses has an explicit source explanation on three or five of the eight raw laws. [Raw and auxiliary deletion witnesses](alt_second.json) · [Lower clause explanations](../../CHAIN-STEP-20261127-001/why_eight.md)

| Bare chain length | Allowed raw states | Allowed top words | Additional top 111 after deleting a knot outside the eight-knot prefix |
| --- | ---: | ---: | ---: |
| 8 | 13,122 | 7 | No outside knot |
| 9 | 39,366 | 7 | 0 |
| 10 | 118,098 | 7 | 0 |
| 11 | 354,294 | 7 | 0 |

Each extra knot allows three extensions of every state of the prefix. The extra knots likewise multiply the number of restored raw states by three per knot after a deletion inside the prefix. The direct chain replay checked each deletion at every listed length.

## What the construction settles

The extra relation passes the allowed-state test and has source-sensitive readings beyond each single tested lower relation. Its values are still chosen functions of the same six named agreements. In particular, `P,Q` use the same three “either” readings, and that triple is free. The relation is a productive alternative reading of the eight-knot pattern, with an explicit description in the inherited four clauses. An account of a further tower step needs a separate criterion for how new readings arise and how the same rule carries forward.

The search gives a further bounded obstruction. Among the signed two-input gates on each original pair, the six appearing in any exact intermediate seven-word relation with all four auxiliary clauses individually needed are all invariant under interchanging their inputs. Any composition of those gates is then constant across all eight words with one 1 per pair. Four of those words satisfy the clauses, so a missing top word from such a composition cannot select the other four. This explains why the witness uses signed intermediate readings supported by only two of the four clauses. It only obstructs compositions trying to select the alternating one-per-pair words under this intermediate gate roster. It leaves other readings, other intermediate relations and growth open.

The checked parity identity suggests a direct comparison for a later study. Ask whether one fixed reading rule selects the alternating choices on the next layer without the signs and formulas chosen here. A comparator that only knows the count of 1s in each pair cannot distinguish the four allowed from the four forbidden choices in the smallest case.

## Replay

From the repository root, run the prefix first and then the full search. The search uses 12,850 distinct masks in its declared grammar, narrowed to 2,996 candidates by the gates and the strongest locality check. It stops at the first passing triple, so there is no count of all witnesses. The independent replay builds the chain one knot at a time and evaluates the displayed formulas directly on every resulting state. The canonical check uses the resulting exact three-reading relation.

```sh
ulimit -v 2097152
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ref=research/TWO-UP-20261130-001/referee-R1
.venv/bin/python -B "$ref/alt_second.py" --limit-masks 120 --limit-pairs 7140 --output "$ref/alt_second_pilot.json"
.venv/bin/python -B "$ref/alt_second.py"
.venv/bin/python -B "$ref/alt_second_verify.py" --through 8 --output "$ref/alt_second_verify_pilot.json"
.venv/bin/python -B "$ref/alt_second_verify.py"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf '~P ~Q ~R' --loops P Q --contact R --json
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf '~P ~Q R' --loops P Q --contact R --json
```

The 120-mask prefix took 1.40 seconds and the search took 1.31 seconds. Each peaked at 78,340 KiB. The direct eight-knot check took 2.26 seconds at 34,560 KiB, followed by the full direct replay in 5.01 seconds at 66,996 KiB. The bound for both was 2 GiB. The source is fixed in these checks, and the run makes no frequency claim.
