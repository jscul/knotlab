# Referee R1 report: FIX-PATTERNS-20261210-001 (a set's words as a union of fixing patterns; pilot stop)

(Saved by the thread: the harness refused the referee's own write; the text is the referee's reply, unchanged.)

The harness would not let me write `report.md`, so this reply is the report. My scripts and their outputs are in `/home/jscul/p-vs-np-contact-first/research/FIX-PATTERNS-20261210-001/referee-R1/`.

## Verdict: confirmed with fixes

- **Numbers:** every number in the pilot table comes out exactly the same with my own reader.
- **Decomposition:** it is stated right.
- **The stop:** it holds up, but the sentence it rests on, "No simple statistic tracks S's bits within 0.3 bit", has to be narrowed. The pilot tried only two statistics.
- **A third statistic does track on the pilot history:** S's bits plus the mean number of free names over the distinct patterns stays within 0.3 bit, up to one constant.
- **It fails elsewhere:** I also checked five more histories, which the brief did not ask for. There the constant changes from history to history (4.6 to 6.9). Within three of the six histories it drifts by 0.7 to 1.05 bits. So it fails the line's test, and the stop stands.
- **Wording:** six fixes follow, two of them under the glossary rules.

## What I ran

My reader is `ref_read.py`, `ref_extra.py`, `ref_identity.py` and `ref_free.py`. It does not import `patterns.py`, `maximal.py` or `windows.py`.

- **Stage:** my own prefix rule (the longest prefix of start + accepted with at most N names). It gives 812, 1,615 and 3,212 knots at 300, 600 and 1,200 names, as the pilot has.
- **R:** found twice, with different solvers. One is a search over S's 16 names with assumptions (glucose4). The other enumerates with blocking clauses (minisat22). Both give the same words.
- **Patterns:** my own definitions of "forced to 0" and "forced to 1", plus the outside name's value for each knot holding two names of S. They are enumerated with blocking clauses, and each pattern's set is built from the stated rules over all 2^16 words of S.
- **Maximal sets:** for each set I take its rarest word and the larger sets holding that word, then test containment directly.
- **Limits:** every run took under 2 minutes on one core, under `prlimit --as=8589934592`.

## 1. Recompute on A_7000008, law's order

| Names | 300 | 600 | 1,200 |
|---|---:|---:|---:|
| Knots (one / two / three names of S) | 812 (95 / 6 / 0) | 1,615 (150 / 8 / 0) | 3,212 (235 / 8 / 0) |
| Names sharing a knot with S | 101 | 153 | 243 |
| S's words | 15,234 | 4,980 | 3,520 |
| S's bits | 2.105 | 3.718 | 4.219 |
| Distinct patterns | 78,754 | 45,058 | 27,048 |
| Distinct sets | 35,216 | 12,708 | 10,382 |
| Union equals R | yes | yes | yes |
| Union bound over distinct patterns (bits) | −4.263 | −1.538 | −0.664 |
| Its miss (bits) | 6.368 | 5.256 | 4.883 |
| Miss of the union bound over distinct sets (bits) | 5.566 | 3.713 | 3.584 |
| Maximal sets; do they cover R | 786; yes | 1,190; yes | 1,078; yes |
| Miss over the maximal sets (bits) | 1.121 | 0.500 | 0.324 |
| Median words / median fixed names of a maximal set | 16 / 12 | 4 / 14 | 2 / 15 |
| Mean fixed names (each distinct pattern counted once) | 12.44 | 14.16 | 14.46 |

Every value the pilot reports agrees to the last digit. I count a set's fixed names as the names that are constant across the set. `maximal.py` uses the forced names of the first pattern that gives the set. The medians come out the same either way.

**Direct checks:**
- **The rules give the right sets:** at each size I took 200 allowed words of the outside names. For each one I held it and found S's allowed words by brute force over all 2^16. They always equal the set built from the rules: 0 mismatches in 600.
- **Every pattern's set lies inside R.**
- **The note's count of knots holding two names of S is right.** On the 18 final stages of the fixed-names study it is 3 to 26 (A_7000019 has 26). Only W_8000017 has a knot within S, and only one.

**An identity that explains the miss (checked).**
- **The identity:** summing |P| over the distinct patterns gives exactly the number of distinct (pattern, S word) pairs over the allowed states.
- **Checked at 1,200 names:** a direct enumeration gives 103,838 pairs = 2^16.664, which matches the union bound's −0.664.
- **What it means:** the union bound misses by exactly log2(pairs / words). That is the number of bits of the pattern that S's word leaves open.
- **It is general:** the same holds for any information held from outside S, with each distinct value counted once. A union bound can track S's bits only when S's word nearly fixes what is held.
- **Here:** with the whole pattern held (about 40 forced-or-free and outside-value entries), S's word leaves 4.9 to 6.4 bits open.

## 2. The decomposition, and whether "no simple statistic" is fair

**The decomposition is right.**
- A knot with one name s of S and outside names u, w forces s to the other value when the outside word makes u and w equal.
- A knot with two names of S refuses s = s′ = u's value.
- A knot within S refuses its two all-equal words.

Once the outside names are held, no other knot affects S, so P(b) is exact. The direct check above confirms it.

**The stop sentence is not a fair reading as worded.** The pilot tried two statistics: the union bound over all distinct patterns and the union bound over the maximal sets. It used one history, one order and three sizes. I tried four more:

**(a) Union bound over distinct sets.** It misses by 5.57, 3.71 and 3.58 bits, so it fails.

**(b) Patterns over a smaller set T of outside names.** I hold only T's word and let every other name vary. By the identity, the miss is the bits of T's word that S's word leaves open.

| Choice of T and stage | k=1 | k=2 | k=4 | k=8 | k=12 | k=16 |
|---|---:|---:|---:|---:|---:|---:|
| Names sharing the most knots with S, 1,200 names | 0.01 | 0.02 | 0.25 | 0.38 | 0.98 | 1.16 |
| Same, 600 names | 0.02 | 0.02 | 0.23 | 0.44 | 0.93 | 1.43 |
| Same, 300 names | 0.06 | 0.06 | 0.45 | 1.10 | 1.69 | 2.06 |
| k names chosen with equal weight (seed 0), 1,200 names | 0.86 | 0.52 | 0.64 | 3.63 | 4.23 | stopped at cap |

- **It can get within 0.3 bit:** with only a few of the most-shared names held, because S nearly fixes those names.
- **But these sets are not fixing patterns:** they have no forced-or-free form.
- **And they cost as much as R:** computing them takes the same enumeration as R itself, so they do not give the statistic the line wanted.

**(c) Patterns weighted by how many outside words give them.** Not run.
- **No counter:** it needs a count of allowed states for each pattern on a 1,200-name stage, and no model counter is installed (`.venv` has pysat and z3 only).
- **Different target:** a weighting would also measure something else. It gives a Shannon-type quantity, while S's bits count words with equal weight.

**(d) Mean free names over the distinct patterns, each counted once.** The thread missed this one on its own history. On A_7000008 in the law's order, over 13 prefixes from 150 to 1,200 names:

| Names | 150 | 200 | 250 | 300 | 400 | 500 | 600 | 700 | 800 | 900 | 1000 | 1100 | 1200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S's bits | 0.65 | 1.43 | 1.85 | 2.10 | 3.04 | 3.33 | 3.72 | 3.89 | 4.02 | 4.08 | 4.12 | 4.13 | 4.22 |
| S's bits + mean free names | 5.83 | 5.62 | 5.80 | 5.66 | 5.75 | 5.55 | 5.56 | 5.70 | 5.83 | 5.76 | 5.70 | 5.72 | 5.76 |
| Miss over the maximal sets | 1.29 | 1.41 | 1.44 | 1.12 | 0.79 | 0.67 | 0.50 | 0.46 | 0.49 | 0.56 | 0.43 | 0.39 | 0.32 |

- **It tracks here:** S's bits rise by 3.6 bits, while the sum stays within ±0.14 bit of 5.69. So with one constant, this statistic tracks S's bits on every prefix of the pilot history.
- **The maximal sets never get there:** their miss stays above 0.3 bit on all 13 prefixes.

**Extra check (beyond the brief's input): the same sum in the law's order on five more histories.**

| History (knots holding two names of S at 1,200) | Prefixes (names) | S's bits + mean free names |
|---|---|---|
| A_7000005 (9) | 300, 400, 600, 800, 1000, 1200 | 5.27, 5.37, 5.04, 5.03, 5.12, 5.06 |
| A_7000019 (26) | 300, 400, 600, 800, 1000, 1200 | 6.87, 6.88, 6.83, 6.73, 6.82, 6.81 |
| A_7000009 (7) | 300, 800, 1200 | 5.86, 5.39, 5.14 |
| W_8000013 (3) | 300, 600, 800, 1200 | 5.68, 4.63, 4.86, 4.77 |
| W_8000011 (19) | 300, 800, 1200 | 6.06, 5.06, 5.13 |

- **No shared constant works:** the constant runs from 4.6 to 6.9 across histories.
- **A constant per history is not enough either:** the sum drifts by 0.72, 1.05 and 1.00 bits on A_7000009, W_8000013 and W_8000011, mostly between 300 and 800 names.
- **A variant does worse:** using the mean log2 of the pattern sets' sizes instead of free names spans 5.17 to 5.62 on A_7000008.

On this evidence the stop is right. But the pilot alone could not have shown it, because on the pilot history a simple statistic did track.

**Suggested wording:**

> "Neither union bound tried tracks S's bits within 0.3 bit. Over all patterns it misses by 4.9 to 6.4 bits, which is exactly the bits of the pattern that S's word leaves open. Over the maximal sets it misses by 0.32 to 1.44 bits on 13 prefixes. A third statistic, S's bits plus the mean free names per distinct pattern, holds within ±0.14 bit on this history. Its constant differs across histories (4.6 to 6.9), and it drifts by up to 1.05 bits within three of six (referee)."

## 3. Wording and overclaims in instrument.md

1. **"Overlap" is used in a second sense.** The rows "Patterns' overlap (bits)" and "Overlap of the maximal sets (bits)" use it for log2 Σ|P| − log2|R|. The glossary's one meaning of overlap is knots sharing a distinction. Use another word, such as "the union bound's miss", and define it as the bits of the pattern that S's word leaves open (the identity above).
2. **"Neighbours."** In "The neighbours nearly fix S" and "the neighbours' words": the glossary keeps "neighbours" for a board's cells and for states in the flip graph. Write "the names sharing a knot with S".
3. **"About 240 names … fixes 14 to 15 of its 16 names."**
   - **The count:** names sharing a knot with S number 101, 153 and 243 at 300, 600 and 1,200 names, so "about 240" holds only at 1,200.
   - **The fixed names:** these are means over distinct patterns, each counted once: 12.4, 14.2 and 14.5. The standing rule asks for that weighting to be named. It is not a share of outside words.
4. **"The decomposition is exact."** The union equals R by construction:
   - each P(b) is exactly S's words allowed with b held;
   - every allowed word of S comes with some b.

   So the check tests the reader, not the stage. Say "checked" rather than presenting it as a finding.
5. **"It does not compress … they come close to listing R word by word."**
   - **True for:** the distinct patterns and the distinct sets.
   - **The maximal sets are fewer than the words at every size:** 786 for 15,234 at 300, 1,190 for 4,980 at 600, and 1,078 for 3,520 at 1,200. Their median size is 16 words at 300 and 2 at 1,200.
   - **So "close to listing R word by word" holds at 1,200** (and roughly at 600) but not at 300. State it per size.
   - **Soften "small only because the sets nearly list the words":** it is an untested causal reading. State the counts instead.
6. **"No simple statistic tracks S's bits within 0.3 bit."** Narrow it as in section 2.

**Minor points:**
- **"A set P(b) fixed by its pairs"** clashes with "fixed names" in the same note; write "given by two-name conditions".
- **The union-bound row** should be labelled "over the distinct patterns, each counted once".

I found no other words from a two- or three-dimensional space used for the program's objects. "Knot" is used throughout, never "junction".

## What I could not check

- **Weighted patterns:** not run, since there is no model counter.
- **Other orders and stages counted once:** the other orders (random peeling, the pair rule) and the stages counted once were not run, by me or by the thread. So whether the free-names sum holds along other orders is not run.
- **The other 12 histories:** the free-names sum was not run on the other 12 of the study's 18 histories.
- **The identity at 300 and 600:** its direct enumeration ran only at 1,200 names. At 300 and 600 it rests on the matching union-bound values.
- **The authors' scripts:** I did not re-run them. I compared their outputs in `pilot/*.json` with mine.

## Files

All in `/home/jscul/p-vs-np-contact-first/research/FIX-PATTERNS-20261210-001/referee-R1/`:
- **Scripts:** `ref_read.py`, `ref_extra.py`, `ref_identity.py`, `ref_free.py`
- **Recompute:** `read_300.json`, `read_600.json`, `read_1200.json`
- **Other statistics:** `extra_1200.json`, `extra_600_300.json`, `extra_grid.json`
- **Identity check:** `identity_1200.json`
- **Free-names checks:** `free_A_7000005.json`, `free_A_7000019.json`, `free_W_8000013.json` and `free2_<history>.json` for six histories (A_7000005, A_7000008, A_7000009, A_7000019, W_8000011, W_8000013)
- **Run logs:** `extra_grid.log`, `extra_600_300.log`, `free_others.log`, `free_more1.log`, `free_more2.log`
