# Strict majorities on every funded stage

Every one of the 12,319 funded stage occurrences from the 1,000 sampled census starts, three forms and six rounds was checked. Every strict roster admits an allowed state with all three majorities zero. Complementing every distinction gives all three majorities one. The two equal words already settle the triple, including cases in which only some laws would have been needed. The word argument uses the supports of the stage and makes no assumption about the birth order. [Stage counts](strict_counts.json)

| Form | Author's final reads | Over the time limit | Over 22 distinctions on saved starts | Stages on cut-off starts | Funded total | With three strict nonlocal blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Oldest shared distinction | 2,202 | 315 | 387 | 1,374 | 4,278 | 4,088 |
| Newest shared distinction | 2,423 | 336 | 439 | 1,080 | 4,278 | 4,091 |
| Oldest with the fresh-count cut on joins of three or more parents | 2,557 | 285 | 233 | 688 | 3,763 | 3,566 |

Among the author's 7,182 final reads there are 6,793 stages with at least one roster passing the strictness, disjointness and nonlocality requirements. These stages supply 1,261,572,635 unordered strict rosters before applying nonlocality to individual rosters. On the full sample there are 1,239,902,303,407,756,914,925,971 such structural rosters. The full count includes the 1,068-distinction stage and weights stages by how many rosters they offer. The stage count gives each funded occurrence one vote. The same start can contribute through several rounds and forms. Of the 713 funded starts in each form, at least one fully nonlocal roster occurred on 713, 713 and 701 starts in the order in the table. [Opportunity counts by form and saved-stage status](strict_opportunities.json)

## Deciding every roster

Three unsigned majorities are zero exactly when each of their blocks has a pair fixed to zero. There are 27 choices of three such pairs. A prescription fixes six distinct raw distinctions to zero and leaves every other value free. A roster excludes 000 if and only if **every one** of these 27 prescriptions fails to extend to an allowed state.

1. Represent each imposed not-all-equal law by the two clauses forbidding its two constant words. Add one marker per raw variable, with the clause that a true raw variable requires its marker to be true. Setting precisely the prescribed markers to false now asks whether all six raw distinctions can be zero.
2. A law with four distinctions private to the current remaining laws can be removed. A strict roster fixes at most three distinctions to zero on this law, leaving a private distinction free. A satisfying assignment of the remaining laws can be extended when this law is restored. Restore the laws in reverse removal order.
3. Eliminate each remaining raw variable by resolving every clause containing its positive literal with every clause containing its negative literal. Retain the clauses omitting the variable, discard tautologies and subsumed clauses. This computes existential projection. The surviving variables are positive markers only. A marker never disappears in a later resolution, so clauses with more than six distinct markers can be discarded as soon as they arise. So can clauses with more than three markers from one imposed law. Every tested prescription satisfies those clauses.
4. After elimination, a prescription fails exactly when it contains all members of one surviving marker clause. To search the possible rosters, start with three empty blocks. Choose a two-zeros-per-block prescription not yet excluded by the assigned members. Any successful completion must place all members of at least one surviving clause among those six zero positions. Try every such clause and every allowed placement of its new members. Require disjoint blocks and at most one member from each original law in a block. If all 27 prescriptions are already excluded, complete every spare place in every admissible way. Permuting blocks or their places preserves the test and permits duplicate partial assignments to be skipped.
5. One short count can end this search sooner. A clause with zero through six members can exclude at most 27, 18, 12, 8, 4, 2 or 1 of the prescriptions, respectively. Each block with zero, one or two prescribed members leaves three, two or one choices for its omitted place. If the sum of the bounds is below 27, some prescription extends.

A positive candidate undergoes all eight signed majority-word queries. For each block and imposed law, the code also looks for two allowed states which agree throughout the law and give opposite majorities for that block. Last it deletes each individual law and tests the equal word again. No candidate on the grown sample reached any of these final tests. Across the 12,319 occurrences, 8,733 distinct sets of laws with the given distinction names were checked. A negative result can be shared by identical sets of laws regardless of their order. [Implementation](strict_recount.py)

## Checking reading opportunities

A block is structurally eligible when its three distinctions are pairwise compatible, meaning that no imposed law mentions both members of a pair. For an independent stage-level check of nonlocality, enumerate disjoint eligible blocks, and use two copies of the stage to search for the pair of allowed states described above. Accept the first roster whose three blocks all pass. Exhausting the rosters decides an absence. Every stage with any structural roster had a fully nonlocal roster. [Implementation](strict_opportunities.py)

The structural count treats the three blocks as unordered. Here is the inclusion–exclusion calculation used to cover even the largest stage. Let B be the number of eligible blocks, b(x) the number containing x, and d(x,y) the number containing both x and y. Put d(x,x) = 0. For an eligible block A, the number of eligible blocks avoiding it is

```text
N(A) = B − Σ[x in A] b(x) + Σ[xy in A] d(x,y) − 1.
```

Let F = Σ N(A)/2 count unordered pairs of disjoint blocks. For a set T, let F(T) count those pairs whose union contains T. If D is the number of disjoint three-block rosters, then

```text
3D = B F − Σ[x] b(x) F({x}) + Σ[xy] d(x,y) F({x,y}) − Σ[A] F(A).
```

Each eligible first block counts a pair precisely when the pair avoids it. Each three-block roster is counted three times. The code evaluates the small intersections in this identity without listing the pairs themselves. For a compatible pair xy, write M for its set of common compatible distinctions, h = d(x,y) = |M|, and e for the number of compatible pairs in M.

- F({x}) is the sum of N(A) over blocks A containing x.
- F({x,y}) is the sum of N(A) over blocks containing xy plus the number of pairs placing x and y in separate blocks. To find this latter count, multiply (b(x) − h)(b(y) − h), subtract Σ[u] d(x,u)d(y,u), add Σ[u in M] (d(x,u) + d(y,u) − 1), and add e. The middle terms remove intersections at one other distinction, and e restores pairs whose two other distinctions coincide.
- F(A) includes N(A) pairs with A itself as a block. For each way to write A = {x,y,z}, with xy together and z in the other block, add (h − 1)(b(z) − d(z,x) − d(z,y) + 1), subtract Σ[u in M] d(z,u), and add twice the number of members of M compatible with z. This counts the admissible choices that use different distinctions in the two blocks.

Summing the last two expressions permits the use of counts per compatible pair. In particular, summing d(z,u) over ordered z,u in all the common sets M gives 2 Σ[zu] d(z,u)e(zu). The code uses exact integer arithmetic. All 40 deterministic pair-deletion fixtures agreed with direct counting, and five complete compatibility relations gave 280 times the number of nine-element subsets, as required. The two positive controls had exactly two and four structural rosters. [Counting code](strict_rosters.cpp) · [Opportunity controls](strict_opportunity_controls.json)

## Controls and reproduction

Explicit enumeration on 60 fixtures tested 51,086 permitted zero prescriptions and 4,481 structural rosters. All projected decisions agreed with direct extension on raw states. Of 216 rosters excluding 000, 16 qualified. One control produced 166 rosters taking all six desired words with a majority exposed at a single law. Another produced 34 taking only two words, also with a local reading. The word sets, locality decisions and single-law deletion lists agreed for all 216. The fixtures include funded stages, positive and negative controls, a dispensable law with four private distinctions, repeated laws, and a cover that can be completed with a spare member in each block. On the five-law control there are 114 states and two passing rosters. On the six-law control there are 130 states and four. Every imposed law is needed for each of these six positive rosters. [Independent truth tables](strict_crosscheck.py) · [Truth-table results](strict_crosscheck.json) · [Control words and needed laws](strict_controls.json)

Run the following commands from the repository root. The short and full runs use the same interpreter, thread settings, memory cap and search rules. The packing count compiles a local integer helper into a temporary directory under this referee folder and removes that directory when the command finishes.

```sh
ulimit -v 2000000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=research/HOLDER-LAW-20261201-001/referee-R1
.venv/bin/python -B "$d/strict_recount.py" --limit 20 --output "$d/strict_pilot.json"
.venv/bin/python -B "$d/strict_recount.py" --output "$d/strict_counts.json"
.venv/bin/python -B "$d/strict_recount.py" --controls --output "$d/strict_controls.json"
.venv/bin/python -B "$d/strict_crosscheck.py" --limit 4 --output "$d/strict_crosscheck_pilot.json"
.venv/bin/python -B "$d/strict_crosscheck.py" --output "$d/strict_crosscheck.json"
.venv/bin/python -B "$d/strict_opportunities.py" --controls --output "$d/strict_opportunity_controls.json"
.venv/bin/python -B "$d/strict_opportunities.py" --limit 30 --output "$d/strict_opportunity_pilot.json"
.venv/bin/python -B "$d/strict_opportunities.py" --output "$d/strict_opportunities.json"
```

The full strict search took 53.94 seconds. The opportunity count and nonlocality checks took 4.06 seconds including compilation. A separate method gives a shorter, checkable reason for the absence of a strict triple on all 32 stages with at least 50 distinctions. [Large-stage extension argument](strict_large.md)
