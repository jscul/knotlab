# What the Law Can See

## Missing tables, the menu and what growth reads in an eight-name law

**John Cullen · Prespatial Labs**

**Draft, not published** · 18 December 2026 · 12 pages

[Read the draft](what_the_law_can_see.pdf) · [LaTeX source](what_the_law_can_see.tex) · [Run the checks](replay.py) · [Cite this draft](CITATION.cff)

**If a growing logic reads only which words are missing, what can it see of its own history?**
In the eight-name law each birth spends two available names, adds six and places a knot that
allows a word when its number of ones is odd or its letters are all alike. Which pairs may meet,
the chance of each, and the next table all depend on the present only through the table of
missing words. The draft shows that this table is at most a function of the history's labelled
hank tree, for every rule that passes the knot test on its own places. Growth therefore never
reads which knots of a hank are linked. A *hank* (a proposed word, not yet in the glossary) is
a largest set of spent names any two of which lie on one cycle of knots; a spent name on no
cycle is a hank alone. It is the literature's block, or biconnected component.

| Feature of the history | What growth can read |
| --- | --- |
| Each knot's available names | At most these |
| Which knots share a hank, and how many places each has there | At most these; under the law at most the parity of each count, and at some spent knots not even the hank |
| Which knots of a hank are linked; the hank's ring | **Nothing**, under any rule that passes the knot test |
| Whether a pair may meet | Decided by propagating forced bits on the hank tree |
| Counts of full allowed states | Never read; they do see the links |

The capitalised labels below name the program's study records: ODD-EXCEPTIONS-20261211-001 (a
parity certificate for every missing word), BEYOND-EIGHT-20261215-001 (the local tables),
SHARING-LINKS-20261217-001 (the free-fermion form), KEEP-LINKS-20261218-001 (a scan of the 510
rules fixed by counts, and their growth), JUNCTION-ORDER-20261217-001 (the ring of a hank),
MENU-TREE-20261218-001 (the menu by propagation), LINK-COUNT-20261217-001 (counts of full states)
and COMBINE-AGAIN-20261215-001 (the law's engine).

### The results

1. **Local tables** (Theorem 1). A word is missing exactly when bits on the incidences of knots
   and hanks satisfy one small table at each knot and a parity at each hank. This is the first
   section of BEYOND-EIGHT's reduction, which uses ODD-EXCEPTIONS's one-exception lemma.
   Nothing else from that reduction is used.
2. **Free fermions** (Theorem 2). Every missing table is the pattern of nonzero principal
   Pfaffians of one skew matrix, read from one missing word. Every table is therefore an even
   delta-matroid.
3. **Labelled hanks** (Theorems 3 and 4). For rules whose missing words share one parity this
   follows from the single-exception argument. ODD-EXCEPTIONS's certificate gives it for every
   rule with K2, ordered or not and whether or not it depends only on counts. Both results are
   already in ODD-EXCEPTIONS. The 42 knot rules that KEEP-LINKS left "scanned only" are covered.
   A rule with K2 is the literature's co-independent delta-matroid (Feder, 2001).
4. **What the law forgets beyond the hanks** (Proposition 1). At a spent knot with exactly two
   odd hanks, the law's two constant exceptions make its table read those hanks only through
   their sum. The two rules that keep only one constant exception, {0,1,3,5,7} and {1,3,5,7,8},
   keep the difference by Proposition 1. Four further rules changed at one end of the counts
   keep it too, shown by computation. In their own growth, under KEEP-LINKS's draw (16 samples of
   100 births each), these rules seldom make such knots.
5. **The menu** (Theorem 5). A pair may meet exactly when propagation of forced bits on the
   hank tree finds no contradiction: this is the consistency check of a Berge-acyclic system.
6. **Full states.** Counting full allowed states once each, linked pairs of knots agree at least
   1,074 more times than they disagree, and unlinked pairs at most 82. The law never makes this count.

### Check the results

Download [replay.py](replay.py) and run it with Python 3.10 or later. It uses only the standard
library, reads no files and makes no network requests. Run it without `-O`, since the checks
are assertions.

```sh
python3 replay.py            # about five minutes
python3 replay.py --quick    # under a minute: censuses through five births, no growth samples
python3 replay.py --only menu   # one part: local, freefermion, rules, rings, menu, counts, growth
```

The engine is the law's `words.py` (COMBINE-AGAIN-20261215-001) with the knot rule as a
parameter, as in KEEP-LINKS's `words_w.py`. With the law's rule every function is the original.
The script asserts every number the draft marks *computed (replay)*:

- the local-table count against the law on all 55,555 histories through six births;
- the free-fermion pattern on every word of 23 states, and exchange on 3,686,400 pairs;
- 544 groups of histories with one labelled hank tree, each with one table under all 88 knot rules;
- 3,665 random systems of K2 rules not fixed by counts, with a control;
- the histories A and B of KEEP-LINKS under all 88 knot rules, and the 32-name legality example;
- the menu against propagation on 1,492,433 candidate pairs, and the 13-birth example;
- the full-state counts of the seven 20-name hank-of-four histories;
- 16 growth samples of 100 births for the law and two one-sided rules (KEEP-LINKS's draw).

Numbers credited to a record and marked "not replayed" in the draft are that record's: the
SHARING-LINKS checks at 24 names and on the 80-birth history, the KEEP-LINKS scan counts, and the
MENU-TREE referee's runs.

### Status

Every statement has a proof in the draft, and the draft's own referee upheld each one. Lemma 0,
Lemma 2, Theorem 3 and Theorem 4 come from ODD-EXCEPTIONS, reviewed in its audit. Theorem 1 is
BEYOND-EIGHT's first section, re-derived by MENU-TREE's referee. Theorem 2 and Lemma 3 come from
SHARING-LINKS and Theorem 5 from MENU-TREE, each upheld by its own referee. Corollary 2 and
Proposition 1 are new here. The draft states no conjecture.

### Credit

John Cullen framed the research question and directed the program. AI systems did the proof
work, computation and internal review in the cited studies. Claude Code (Anthropic) drafted this
synthesis and its replay. An independent AI referee within the project upheld every statement. External replication, human
expert review and formal verification remain open.

Build the PDF by running `pdflatex -no-shell-escape what_the_law_can_see.tex` twice with TeX Live.
