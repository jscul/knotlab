# What Growth Reads of Its History

## Missing tables, menus, and the joins growth cannot use

**John Cullen · Prespatial Labs**

**Draft, not published** · 18 December 2026 · 17 pages

[Read the draft](what_growth_reads.pdf) · [LaTeX source](what_growth_reads.tex) · [Run the checks](replay.py) · [Cite this draft](CITATION.cff)

**If a growing logic reads only which words are missing, what can it see of its own history, and does any menu read
from that table grow something that could add up to a space?** In the eight-name law each birth takes two available names
and six fresh ones and places a knot that allows a word when its number of ones is odd or its letters are all alike.
Growth reads the table of missing words: which pairs may meet, and with what chance. This draft collects the answers for
four menus and two count weightings, with proofs, and states what stays open. A *hank* is a largest set of spent
names any two of which lie on one cycle of knots (the glossary's word; the literature's block, or biconnected component).

| Menu or weighting | What the table keeps | What growth does with it |
| --- | --- | --- |
| Two holders per spent name, any rule that passes the knot test | At most the labelled hank tree | Nothing inside a hank (a theorem) |
| A name stays available until a third knot takes it, the law's menu | Joins inside a hank | The menu fills: growth follows the blind process |
| Pairs weighted by counts of allowed joint states | (joins, two holders) | Every pair within 33/32 of every other, at every state |
| Pairs weighted by counts of missing words | (joins, three holders) | Spread up to 1.6 at four births; within 1 + 2.2·10⁻⁷ at the end of the samples. No growth weighted by counts was run |
| The flip menu (flipping both names keeps the table), odd or even rule | Joins inside a hank | On its own histories, only names with the same holders meet: doubled links |
| The flip menu, the other 86 count rules that pass the knot test | — | Empty from the seed |
| Flips of three names (THREE-FLIP) | — | Short cycles, but holder steps grow like a logarithm to 25,600 births: no dimension of four or less at these sizes (five or less over eight doublings); several ends undecided |

The capitalised labels name the program's study records: ODD-EXCEPTIONS-20261211-001 (a parity certificate for every
missing word), BEYOND-EIGHT-20261215-001 (the local tables), SHARING-LINKS-20261217-001 (the free-fermion form),
KEEP-LINKS-20261218-001 (a scan of the count rules), JUNCTION-ORDER-20261217-001 (the ring of a hank),
MENU-TREE-20261218-001 (the menu by propagation), LINK-COUNT-20261217-001 (counts of joint states), LAW-NOTE-20261218-001
(the refereed note behind sections 2 and 3), THIRD-HOLDER-20261123-001 and PRODUCTIVE-CHOICES-20261214-001 (earlier third
holders), READ-THE-NEXT-SIX-20261212-001 (joint births tested by existence), THIRD-KNOT-20261218-001 (three holders),
FLIP-MENU-20261218-001 (the flip menu), THREE-FLIP-20261218-001 (flips of three names),
BOND-WIDTH-20261211-001 (exponential bond balls) and COMBINE-AGAIN-20261215-001 (the law's engine).

### The results

1. **Two holders: local tables and nothing read inside a hank** (sections 2 and 3). A word is missing exactly when bits
   on the incidences of knots and hanks satisfy one small table at each knot and a parity at each hank (Theorem 2.4). For
   every rule with K2, ordered or not, count rule or not, the table is a function of the labelled hank tree
   (Theorem 3.1, ODD-EXCEPTIONS's theorem), so growth never reads which knots of a hank are joined. The law reads less
   still at spent knots with two odd hanks (Proposition 3.3), and its menu is propagation on the hank tree (Theorem 3.4).
2. **Three holders: the table reads joins** (section 4). Histories with equal hank data have different tables: at four
   births all 79 groups of THIRD-KNOT's coarse hank data and all 5 of its referee's fine hank data, one pair inside a
   single hank.
3. **Three holders: the menu fills** (section 5). In a history, two knots with all names available (Lemma 5.2) or two
   independent parity checks on knots with five names of their own (Lemma 5.3) make every pair legal, so the law's
   process picks what the blind process picks; 0 of 16 samples gain on it. Under the odd rule the menu account is a
   theorem (Proposition 5.4). Proposition 5.6 bounds the spread of missing-word counts by the share of allowed words,
   and Lemma 5.7 (new here) bounds that share by parity checks on knots with own names; at the end of the samples every
   pair weighs the same within 1 + 2.2·10⁻⁷. Joint-state counts are within 33/32 everywhere (Proposition 3.5).
4. **The flip menu** (section 6). It reads joins under the odd rule, but from the seed it lets only names with the same
   holders meet (Theorem 6.3), so every birth is a doubled link and each hank has as many knots as the cap
   (Corollary 6.4). Under every other count rule on eight places it is empty from the seed (Proposition 6.1).
5. **Flips of three names** (section 7). Only a three-name birth that spends both names merges classes of the quotient
   (Lemma 7.1, THREE-FLIP's T1). THREE-FLIP's refereed growth to 25,600 births adds about one holder step per doubling:
   fourth-power growth, G1's first benchmark, is excluded at these sizes, six or more dimensions cannot be told from a
   logarithm there, and the frozen ends rule is undecided (12 and 6 of 16 samples; 13 needed).

### Check the results

Download [replay.py](replay.py) and [variant.py](variant.py) into one folder and run the replay with Python 3.10 or later.
It uses only the standard library, reads no files and makes no network requests. Run it without `-O`, since the tests
are assertions.

```sh
python3 replay.py              # 10 to 20 minutes
python3 replay.py --quick      # 1 to 2 minutes: smaller censuses, no growth samples of the law, no probe to 200 births
python3 replay.py --only third # one part: local, freefermion, rules, rings, menu, counts, growth, third, flip, probe
```

Sections 2 and 3 use the law's engine (`words.py` of COMBINE-AGAIN, with the rule as a parameter), copied from the
note's replay. Sections 4 to 7 use THIRD-KNOT's engine `variant.py` for exact tables and linear algebra over the
two-element field for parity checks and syndromes. The script asserts every number the draft marks *computed (replay)*,
among them:

- the note's censuses (local tables on 55,555 histories, the free-fermion form, 544 groups under 88 knot rules, the menu
  on 1,492,433 pairs, the joint-state counts, the law's growth samples);
- the 2,112 cap-three histories through four births: the holder identity, Lemmas 5.2 and 5.3 against the exact menu,
  the menu account, the separations with coarse and fine hank data (79 and 5 groups), and Lemma 5.7 against the exact
  allowed share, plus Lemma 5.7 on 2,000 random systems that are not histories;
- the separating systems and histories, the two systems outside histories, and the count weights 1.5491 and 1.5974 of
  THIRD-KNOT's referee within the bounds 1.588 and 1.691;
- THIRD-KNOT's 16 samples at caps three and four pair for pair, and the bound on the allowed share at their end;
- the flip menu: Proposition 6.1 on the 88 knot rules, F equal to the syndrome rule on 922,413 pairs, the joins it reads,
  its own histories through six births at caps three and four, its 16 samples, and its emptiness under W0;
- the referee's probe of three-name flips (16 samples, holder steps at 25 to 200 births), and Lemma 7.1 at every birth
  of 32 samples of 100 births.

Numbers credited to a record and marked "not replayed" in the draft are that record's: the five-birth separations of
THIRD-KNOT's referee, the referee's one-check systems off the parity rule, FLIP-MENU's test of Sketch 6.5 on 2,023
starts and of the quotient on 985,806 cases, and THREE-FLIP's growth to 25,600 births (refereed; far beyond a replay's
size).

### Status

Sections 2 and 3 are the refereed note LAW-NOTE-20261218-001, shortened. Lemmas 5.2 and 5.3, Lemma 6.2, Theorem 6.3 and
Corollary 6.4 come from THIRD-KNOT and FLIP-MENU, each upheld by its own referee; Proposition 6.1 and the proof of
Corollary 6.4 (iii) are FLIP-MENU's referee's. Propositions 3.5, 4.1, 5.4 and 5.6 and Lemma 5.1 are proved here from
hand arguments in the records. Lemma 5.7 is new here. Sketch 6.5 is a sketch. Lemma 7.1 and section 7's growth results
are THREE-FLIP's, upheld by its referee. An AI advisor read the draft for counterexamples and found none, and an
independent AI referee upheld every statement with no Block; its fixes are in. Section 7 was filled in after that
review.

### Credit

John Cullen framed the research question and directed the program. AI systems did the proof work, computation and
internal review in the cited studies. Claude Code (Anthropic) drafted this synthesis and its replay. External
replication, human expert review and formal verification remain open.

Build the PDF by running `pdflatex -no-shell-escape what_growth_reads.tex` twice with TeX Live.
