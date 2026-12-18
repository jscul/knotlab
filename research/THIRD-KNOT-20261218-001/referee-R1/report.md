# Referee R1: THIRD-KNOT-20261218-001 (a name taken by a third knot)

**Verdict: the STOP is upheld. There is no Block.** Every number I recomputed with code of my own matches the finding
exactly. Lemmas A and B are correct; I found no counterexample to either in the variant's histories. Growth under the
variant is the blind draw on 15 of 16 tapes (16 of 16 at cap four), as claimed. I recommend four narrowings before the
record is used. One is about the reading of (a), one about the post hoc account, one about Lemma A's scope, and one
missing citation:

1. **(a) is mostly about one choice in the reading of hanks.** The finding reads hank data with every spent name anonymous. A
   name that is a cut point of the incidence graph is then recorded without the knots that hold it. Add those holders
   to the data (a reading 2, still blind to which knots inside a hank are joined) and 74 of the 79 five-knot groups
   split. The finding's own smallest pair is one of them. The separation survives in every group that remains: 5 of 5
   at five knots, and 748 of 748 at six knots over all 81 subtrees. So (a) holds, but its headline count and example
   show where a spent name lands, not how knots inside one hank are joined.
2. **The post hoc account is not a general fact about systems.** In systems that are not histories I found a state with
   two independent checks and an incomplete menu (56 of 105 pairs illegal, confirmed by brute force). The parity rule
   also fails on 9 of 2,173 one-check systems with nonempty tables. The Result paragraph's "whenever the holders carry
   two independent parity checks, every pair ... may meet" and the G1 section's "two checks make every pair legal" must
   be restricted. Either say "on every history computed" or give the lemmas' conditions.
3. **Lemma A says "any holder cap" but its proof uses the history structure.** A born knot takes two names, so two knots
   share at most two names (the finding says four, which also suffices). Two full knots on the same eight names give an
   illegal pair (brute force). State Lemma A for histories of the variant.
4. **Prior work not cited:** PRODUCTIVE-CHOICES-20261214-001, `third/proof.md`, "A third holder under two exterior
   readings". It is a different variant: there a spent, hidden name is taken a third time, and the projected relation
   becomes full. The finding should cite it once and say how the two differ.

| Claim | Verdict | Note |
| --- | --- | --- |
| 1. Variant defined; cap 2 reproduces words.py | Upheld | Unambiguous; my engine equals words.py on all 203 law histories through four births (tables by count, menus name by name) |
| 2. (a) Equal labelled hank data, different tables | Upheld; narrowed (item 1) | All counts reproduced; under reading 2 the separation survives in every group that remains |
| 3. (b) One-letter differences; L1 vs L2; L1 frozen | Upheld | The L1/L2 table is reproduced to the unit; the hand argument checked; L1 is frozen in the preregistration |
| 4. Lemma A | Upheld for histories; scope narrowed (item 3) | Line-by-line below |
| 4. Lemma B | Upheld | Line-by-line below; needs no history structure |
| 4. 1,599 of 1,600 certified; 15 of 16 identical; 0 of 16; cap 4 the same | Upheld | My own certification; my replays equal the author's recorded pairs on all 64 tapes |
| 5. Post hoc account labelled post hoc, computed not proved | Upheld; narrowed (item 2) | Labelled correctly in the finding; holds on every history I computed; fails in general systems |
| 6. Deviations disclosed; frozen STOP unchanged | Upheld | The STOP holds without the post-freeze lemmas (at most 3 of 16 could have counted) |

Code: `referee-R1/code/` (my engine `eng.py` reads a word through its count of ones at each knot, which is all W0
reads; nothing from the author's `variant.py` or `systems.py` is imported). Outputs: `referee-R1/out/`. Every run was
capped at 8 GB and lasted under 4 minutes.

## 1. The engine (claim 1)

- **Definition.** The variant is unambiguous as written: a name is available with one or two holders and is spent at
  three; the table is the set of words on the available names that no assignment of the spent names completes under
  W0 at every knot; L1 is the law's menu. A birth may take two names of one knot, as in the law.
- **My engine.** The engine computes, for each knot, which counts of ones its spent names can reach together, by
  enumerating the spent names. The available names enter through their holder classes. The menu is decided class by
  class: two names may meet when some rest of the word makes (00, 11) or (01, 10) both missing.
- **Against brute force** (every word, every spent assignment): six variant histories of two births (18 to 20
  available names) and 60 random general systems with random count rules. Missing counts, menus pair by pair and
  one-letter differences all agree (`out/test_brute.txt`).
- **Against words.py at cap 2:** all 203 law histories through four births agree, with missing counts equal to the
  diagram's path counts and menus equal name by name (`out/test_law.txt`). The author reports 2,881 through five
  births; I did not repeat that depth.
- **Cap 3 against the author's numbers.** Every count below agrees with the finding to the unit, which cross-checks
  `variant.py` at cap 3.

## 2. (a) Separation

**Systems** (`code/sysenum.py`, `out/sys5.json`, `out/sys6d2.json`, `out/sys6d3_sample20000_seed7.json`):

| Knots | Spent names per knot | Systems | Groups ≥2 (author's reading) | Separating | Groups ≥2 (reading 2) | Separating |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 1–3 | 16 | 1 | 1 | 1 | 1 |
| 4 | 1–3 | 445 | 48 | 44 | 28 | 28 |
| 5 | 1–3 | 16,402 | 1,092 | 1,052 | 1,032 | 1,032 |
| 6 | 1–2 | 7,935 | 432 | 432 | 331 | 331 |
| 6 | 1–3, 20,000 of 788,910 (my seed 7) | 20,000 | 1,338 | 1,228 | 1,535 | 1,414 |

- The first four rows reproduce the finding exactly. The last is my own sample; the author's seed-1 sample gave 1,215 of 1,326.
- The advisor's four-knot example: equal hank data under both readings, 12,050,680 missing words each, different
  tables. The three-knot example: 22,950 missing words against none. Both confirmed.
- These systems include spent names with two holders. Restricted to systems where every spent name has three holders
  (the variant's kind), reading 2 still separates 11 of 11 groups at five knots and 1 of 1 at six (one or two per knot).

**The variant's histories** (`code/hist.py`, `out/hist4.jsonl`, `out/analyze_hist4.txt`, `code/sep5.py`,
`out/sep5_all81.txt`):

- **Histories.** One per choice of holder classes, lowest names, legal under L1. There are 1, 1, 6, 81 and 2,023 of them at
  zero to four births, as in the finding.
- **Four births.** No shared hank data through three births. At four births, 79 groups have two or more members and
  all 79 separate; 3 also separate by menu. All as claimed.
- **Five births, all 81 subtrees** (the author ran 12 of 81). 80,614 histories. Under the author's reading, 5,144 groups
  have two or more members (16,199 histories) and **all 5,144 separate**. The cut hid nothing.
- **Reading 2.** Cut names carry their holder sets. At four births only 5 groups of two or more remain (21 histories),
  and in each group every member has a different table. At five births, 748 of 748 separate (2,696 histories).
- **The finding's smallest pair.** (1,2),(3,4),(5,1),(3,5) against (1,2),(3,4),(5,3),(1,5) is split by reading 2: name 1
  is held by knots {0,1,3} in one and {0,1,4} in the other.
- **A reading-2 pair (inside one hank).** (1,2),(3,4),(1,3),(2,4) against (1,2),(3,1),(4,2),(3,4):
  - In both, four spent names, each with three holders, make one hank. The seed has four places in it and each other
    knot two. The available names are equal with equal holders.
  - Which born knots are joined differs: {1,3}, {1,4}, {2,3}, {2,4} against {1,2}, {1,3}, {2,4}, {3,4}.
  - The tables differ name for name, with 190,576,656 missing words each.
  - This is exactly what Theorem 4 forbids under two holders, so it is the right example for "the table sees inside a hank".

Recommended wording: "the table reads which knot of the hank each cut name reaches, and in a few cases (5 groups at
five knots) which knots inside one hank are joined".

## 3. (b) One-letter differences and the two legalities

- Two missing words that differ in one letter appear at every state after the first birth (2,111 of 2,111).
- L1 against L2 over all 2,117 candidate births from states with up to three births:

  | Names the birth spends | Both hold | L1 fails, L2 holds | L1 holds, L2 fails |
  | --- | --- | --- | --- |
  | none | 844 | 6 | 0 |
  | one | 935 | 0 | 0 |
  | two | 332 | 0 | 0 |

  This is identical to the finding.
- **Checked by hand.**
  - With fresh count w = 1..5, W0 allows exactly a complementary pair of (x, y) letters. At w = 0 the allowed
    letters are {00, 01, 10}, and at w = 6 they are {01, 10, 11}. So when the birth spends both names, L1 ⇔ L2.
  - When it spends one name y, every (w, x) admits exactly one y letter or two, and w can be chosen to single out
    either letter. So L2 ⇔ the table is nonempty.
  - When it spends none, setting w + x + y = 2 breaks the new knot, so L2 always holds.
- L1 is frozen in the preregistration ("Frozen legality: L1"), with its reason given.

## 4. Lemmas A and B, line by line

**Lemma A.**
- *"A full knot whose letters have an even count other than 0 and 8 is broken whatever the spent names are."* Correct:
  all eight of its letters are in the word.
- *(i)* If the knot holds neither x nor y, flipping x and y leaves it broken. If it holds both, four ones with x = 1,
  y = 0 keep the count 4 after the flip. Correct.
- *(ii), "shared names at most four".* True, but loose. In a variant history the later of two knots holds six fresh
  names the earlier cannot hold, so they share at most its two taken names. The proof needs only that each knot keeps
  at least three of its names outside the shared set and away from x and y. With at most four shared names this holds.
- *Same z.* u: K1 at count 2 (broken), K2 at 3. After the flip: K1 at 3, K2 at 4 (broken). Both words are missing. Correct.
- *Different z.* u: K1 at 2 (broken). After the flip: K2 at 4 (broken). Correct.
- *"Two full knots give (i) or (ii) for every pair."* Correct.
- **Hidden hypothesis.** The bound on shared names uses the history structure. Without it the lemma is false:
  - Take two full knots on the same names 1..8, each name with two holders (available at cap 3).
  - Add a knot holding y = 9 and seven spent names, which are also held by a fourth knot with one available name.
  - The pair (1, 9) cannot meet (`code/lemA_general.py`; brute force in `code/verify_cex.py`, `out/verify_cex.txt`:
    16 of 45 pairs illegal).
  - This system is no history of the variant, so the tapes are unaffected. The statement should read "in a history of
    the variant (each born knot takes two old names), under W0 and any cap".

**Lemma B.**
- *Rows non-constant on λ ⇒ odd ⇒ f(u) ≡ |λ|.* Correct. Under W0 an allowed non-constant row is odd. Summed over λ,
  every spent name cancels (λ is a check), and an available name counts by its number of holders in λ.
- *Three own names per knot of λ, other than x and y.* Five own names suffice. Setting one own name to 0 and another to
  1 makes every completion non-constant on λ. A third own name at one knot sets f(u) ≢ |λ|, so u is missing. Correct.
- *Flip.* If λ holds x and y an even number of times in total, f and the forcing letters are unchanged, so the flipped
  word is missing. Correct.
- *Two independent checks.* "The number of times λ holds x and y" is linear in λ over the two-element field. On a
  space of dimension two it vanishes on some nonzero λ, and sums of rich-knot checks are rich-knot checks. Correct.
- **Scope.** Lemma B uses no history structure.

**Counterexample search** (`code/stress.py`):

- **Histories** (none found):
  - every history through four births (2,112 states);
  - 400 random histories to six knots and 600 to seven (2,400 and 4,200 states visited), drawn on the exact L1 menu.
    The weighting: a uniform legal holder-class pair, restricted with chance 0.9 or 0.95 to pairs that take a name with
    two holders, which makes poor knots;
  - at every state: Lemma A ⇒ complete, Lemma B ⇒ complete, c ≥ 2 ⇒ complete, and the parity rule at c = 1.
- **General systems:** 2,993 random systems, then 4,867 more with nonempty tables (1,125 empty ones skipped), with spent names of two to four holders, `out/stress_general_*`.
  - Lemmas A and B never failed. Lemma A's history hypothesis was not stressed, since the generator never makes two
    knots share many names.
  - The account failed (item 2):
    - one system with c = 2 and 56 of 105 pairs illegal. Its checks are {a full knot} and three knots, one of which
      holds no own name. Brute force confirms it;
    - 9 one-check systems with nonempty tables off the parity rule.
  - A knot whose places are nearly all spent can take a constant row, and then the checks no longer bind. Direction 3
    of the finding names this gap correctly.

## 5. (c) Growth against the blind draw

`code/grow_ref.py`, `out/grow_ref_cap3.jsonl`, `out/grow_ref_cap4.jsonl`.

- **Replay.**
  - I replayed all 16 blind tapes with Python's `random.Random(seed)`, the same calls as described.
  - I certified each state with my own checks: two full knots, or checks on rich knots of dimension at least two.
  - Where neither held, I used my exact menu.
  - I replayed the named draw at uncertified states.
- **Agreement with the records.** My pairs equal the author's recorded pairs on all 16 blind and 16 variant tapes at
  cap 3, and on all 32 at cap 4.
- **Certification, cap 3.** Two full knots certify 1,565 states and the rich checks 34 more. One state is uncertified:
  tape 9 at birth 4, after (8,5), (6,5), (6,8). There c = 1 and the exact menu has 90 of 253 pairs illegal. The chance of
  a linked birth is 0.5524 under the named draw against 0.7826 under the blind draw. All as claimed.
- **Agreement with the blind draw.** On 15 of 16 tapes the variant drew the blind tape's pair at every birth. Tape 9
  ends with short share 0.43 against 0.46 and linked share 0.14 against 0.18. **0 of 16** tapes are above the blind
  draw. The mean short share is 0.405 against 0.407.
- **Cap 4.** All 1,600 states are certified, and 16 of 16 tapes are identical.

## 6. Does "growth is blind" depend on L1 against L2, or on the draw?

`code/press.py`, `out/press.txt`.

- **Not on L1 against L2.**
  - L2 is a superset of L1: every L1-legal birth is L2-legal (section 3). So L2 is complete wherever L1 is.
  - At tape 9's one incomplete state, all 90 L1-illegal pairs spend no name, and L2 allows them all (0 illegal).
  - Under L2 all 16 tapes would equal their blind tapes. L1 is the less blind of the two.
- **Not on which menu-reading draw.**
  - The named draw is (1/a + 1/b)/n, picking a name with a partner and then a partner. On a complete menu it is
    uniform over pairs.
  - The same holds for any draw that is a function of the menu and treats names alike, including the sum over issuing
    knots. The identity with the blind draw is a consequence of completeness, not a coincidence of seeds.
- **It does depend on the reading being existential.** Weigh a pair instead by how many pairs of missing words differ
  exactly there (the finding's direction 2, a hand-set weighting and a scaffold). This draw is not blind:
  - On the finding's smallest equal-hank pair, the weights differ for 8 of 26 holder-class pairs. On the reading-2
    pair they differ for 4 of 15. So the weights read the wiring.
  - Within one state they vary by a factor of up to 1.55 to 1.6. This is far from the 1 + 7×10⁻⁶ of the law's
    full-state counts.
  - At three early tape states the mean weight is highest for d = 0 (a doubled link). It is slightly higher for d = 1
    than for d = 2. Such a draw would favour doubled links, not obviously short cycles.
  - This is three states, a pointer only.
- **Conclusion.** "Growth is blind" holds for every legality read as "some missing words exist", and for every draw
  that reads only the menu. It is not a statement about the table, which does read the wiring.

## 7. Deviations and the frozen stop (claim 6)

- **The pilot** before the freeze is disclosed in the preregistration's "What was run before this freeze". It changed
  the predictions but not the brief's stop rule.
- **Lemmas after the freeze.** The original tapes 4, 8 and 13 stopped "not run" at births 14, 14 and 15
  (`bench/out/grow/`). Every original tape is a prefix of its rerun. Without the post-freeze lemmas, 13 tapes are
  complete and each equals its blind tape. The other three could add at most 3, and 3 < 13. So the STOP does not depend
  on the post-freeze lemmas.
- **The five-birth cut** (12 of 81 subtrees) hid nothing: all 81 give 5,144 of 5,144 (section 2). The finding's six
  "five-birth menu separations in the sample" were not recounted.
- **Process gaps** (not blocks):
  - The preregistration was never committed. Its file was edited after the runs, when the appendix was added, so the
    freeze time (06:46:16Z) cannot be checked from the record. It rests on the author's statement; the earliest
    evidence file, `sep_sys_example.jsonl`, is dated 06:47Z.
  - The deviation numbers differ between the preregistration (1 lemmas, 2 cut, 3 post hoc) and the finding (1 advisor,
    2 pilot, 3 lemmas, 4 cut, 5 sample). `run_growB.sh` calls the rerun "deviation 2".
  - The finding's deviation 5, the six-knot sample, was preregistered and is not a deviation.

## 8. Prior work, words, publication hold

- **Prior work.** `track.py objects` (to 2026-12-18, excluding this record) for "third holder", "holder cap", "name taken
  a second time" and others finds:
  - **PRODUCTIVE-CHOICES-20261214-001/7**, "A first third use needs more than a change in the number of holders"
    (`research/PRODUCTIVE-CHOICES-20261214-001/third/proof.md`). It is not cited, but it should be. A spent name is
    taken a third time while hidden; one reuse makes the projected relation full (K1 fails), and showing names held an
    odd number of times gives four readings. The variant here keeps the name visible until its third holder, so the
    two results do not conflict.
  - **HOLDER-LAW-20261201-001** (a holder-adding growth law; holders reach eight) is related, not overlapping.
  - **THIRD-HOLDER-20261123-001** is cited by the brief.
  - Lemma B's mechanism, odd rows summed over a set of knots that holds each spent name evenly, is the parity sum of
    ODD-EXCEPTIONS's Lemma 2 and of PRODUCTIVE-CHOICES's "original one-bit bound". A line crediting it would help.
- **Intuition (not evidence).**
  - The checks are the dual code of the holder incidence over the two-element field (the literature's parity checks).
  - A word is missing when its syndrome cannot be repaired, and a pair may meet when flipping it leaves some syndrome
    unchanged.
  - With one check, the menu is the syndrome test of a single parity-check code: x and y may meet exactly when they
    have equal parity. With two checks, some nonzero check always vanishes on the pair, so an existence reading sees
    nothing.
  - The cheapest test of the general account is to restrict it to checks whose knots can be forced non-constant. That
    is Lemma B, and my counterexample violates exactly that condition.
- **Words.**
  - "Full knot", "own name", "rich" and "check" are new words, chosen without the advisor, which the words rule
    requires; "check" is marked as the literature's parity check.
  - "Block" and "vertices" appear once, as the literature's terms.
  - "Almost always" and "rare states" in the G1 section name their weighting only in the following sentence. Put it
    in place: "under the uniform draw on these tapes, 1 of 1,600 states".
  - No words from a space of two or three dimensions are used for the program's objects.
- **Publication hold.** Deciding words with three holders is a general constraint problem. The study decides small
  cases exactly and certifies large ones by two parity lemmas. Nothing here amounts to an efficient general method
  for SAT, factoring or cryptography. Agreed.

**Corrections:** none found against a claim that has left its session. Items 1 to 3 are narrowings of this unrefereed
finding, to fix before it is used. The finding's own candidate, that the LAW-NOTE close called a third holder "the one
open route", stands as the author put it: a Narrowing, for the orchestrator to log.
**Goals:** none moved by the referee. The finding's G1 checkpoint ("the third exit opens the table and closes the
menu") is supported, with "closes the menu" read as "for every existence reading".
**Assumptions:** none added. Of the finding's proposed scaffold entries, the hank reading for three holders should
record both readings, the author's and reading 2.
**Scaffolds:**
- My reading 2 of hank data is itself a scaffold; (a) holds under both readings.
- The draw weightings of my stress tests are scaffolds of the samples only.
- The count-weighted draw of section 6 is a hand-set weighting.
- No claim above about Lemmas A and B or the tapes depends on any of these.
