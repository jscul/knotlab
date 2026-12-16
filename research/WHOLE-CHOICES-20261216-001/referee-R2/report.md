# Independent referee report R2: the growth half of WHOLE-CHOICES-20261216-001

**Verdict: upheld with fixes.**

Every number I checked comes out exactly: the 70-payment preparation, both collections, both readers in all six orders, 36/187, 1/3772, 9/113050 with every part competing, the ordinary rule's failing payment, 4,426 and 148,208.

I wrote my own code from the stated law and checked it against literal tables of missing words. I searched every reachable part type up to a cap on part size, from the seed and from all 70 ranks of the preparation. No part goes against claim 1 or the three-issue criterion of claim 2.

I also read `transfer.md` step by step, and each step is valid for the stated class. None of the fixes below is a block. Two narrow how the scope or the hypotheses are stated; four are clarifications. The independent referee did not consult the advisor.

## Fixes

**F1. Narrowing: the scope of the negative result** (`decision.md`, "Growth using a joint restriction" and "Final report as sent").

The sentence "This is a **negative** result for matched transfer in this class." follows a foundations section whose "deliberate class of rules" allows other starting sizes and changing issue sizes. The three-issue proof covers much less: one original eight, with six fresh names at every payment (see F2).

Proposed wording: "This is a **negative** result for matched transfer in this class: one original eight, six fresh names at every payment, and one, two or three intact issues that make up a whole separate part. With three, whether some receiving pair was two names of one birth already fixes the answer."

In "Final report as sent", change "This holds through arbitrary earlier work." to "This holds through arbitrary earlier work from one original eight with six fresh names at every payment."

**F2. Narrowing: the proof's stated hypotheses** (`transfer.md`, end of "Why at least one pair must come from one birth").

The sentence "The proof uses the finite arity, the fact that each payment has exactly two earlier payers and the intact nature of every issue on this entire part." claims that less is needed than is actually used.

- The step "a_i ≥ 2, a_1+a_2+a_3 ≤ 8. At least two of the a_i equal two" needs every rule to have at most nine places. With ten places (issues of eight), the shared counts 2, 4, 4 are possible. Then the only connection of two names can be the one leading back to older growth, and the argument stops.
- Unlisted uses:
  - one original eight, in "All holders earlier than v … lie together in one component";
  - every permission part having an even number of names;
  - the issues making up the whole part, needed for the evenness of a_i.

FOUR-RECEIVERS takes this obstruction as its baseline, so the list should be exact.

Proposed wording: "The proof uses that every rule has eight places (the original eight, and two payers with six fresh names at each payment); that the history starts from one original eight, so all earlier rules are connected; that each payment has exactly two earlier payers; that every permission part has an even number of names; and that the three intact issues make up the whole part." The theorem as stated for issues of six stands.

**F3. Not a block: the ordinary-rule control** (`decision.md`; also `transfer.md`, "What is ruled out").

"The ordinary rule with explicit links and splitting instructions … fails a specified payment even when given the six singletons in one part" is correct; I recomputed it. But the failure comes at the first reading's third payment (local payment six). There the law acts the same on both preparations, so the control fails before the joint difference exists at payment eight.

The most generous repair, no splitting at all, follows the law on both preparations through payment seven. At payment eight it gives one part of 34 on both, where the law gives 6, 6, 22 on one side and 12, 22 on the other.

Proposed addition: "It fails during the first reading, where the law acts the same on both preparations. A rule that never splits follows both through payment seven and cannot separate them at payment eight without the old birth origins."

**F4. Not a block: the counts in the Checks paragraph** (`decision.md`).

"Reruns of the structural controls included 4,426 pair decisions and 148,208 lock settings." The counts are right, but both belong to the foundations controls (`controls.md`), not the growth half where the paragraph sits. Also, 148,208 is the number of settings enumerated, fixed by the sizes of the 16 small states (2·31 + 5·579 + 9·16,139); it is not a number of tests passed.

Proposed wording: "Reruns of the foundations controls included 4,426 pair decisions, all agreeing with the minimum-word test, and an enumeration of 148,208 lock settings."

**F5. Not a block: no saved result for 9/113050** (`anonymous.md`).

The number exists only as an assertion in `latest.py`, and it rests on the argued step "payments outside the 18 contribute the same amount". I enumerated every legal first payment of the 300-name state. The outside contributions are equal (510561/104690000 on each side), and the difference is exactly 9/113050. Suggest saving the output and citing it.

**F6. Not a block: an optional addition to the two-issue row** (`decision.md` and `receivers.md` tables).

Every whole two-issue part I reached had **both** receiving pairs between births. This follows from the same block argument: a receipt paid by two names of one birth attaches only to that birth's rule, and that rule cannot be the other intact receipt. The authors may add "(both pairs necessarily between births)".

## What I checked and how

### 1. Representation and literal checks

Each living name belongs to a **cell**: the survivors of one birth, with the seed counted as one birth. Each **factor** holds some cells and the set T of tuples of cell classes on which the factor's restriction is missing. The classes are: all zero, all one, mixed of even weight, mixed of odd weight. The whole table is the product of the factors.

- **Why this is exact.** A payment reads only the payers' values and the class of what remains of their cells, and the class of a union is a function of the classes of its pieces.
- **Factors.** After each payment I split the touched factor into its finest product.
- **Cross-factor pairs.** A pair taken from two different factors is never legal; this follows from one-letter erasure.
- **Menus.** Always recomputed from T, never assumed.
- **Code.** `wlaw.py`.

**Literal checks** use the law as first stated (join, then forget the payers):

- **From the seed** (`referee_literal.py`): every history up to four payments (24 names), one representative pair per pair of cells, giving 203 states and 202 payments. Plus 20 random histories with arbitrary pairs (seed 20261216, 80 states).
  - Tables were equal at every state; menus and degrees agreed up to 20 names.
  - One-letter erasure held, cells were interchangeable, and the tables were products.
  - The "both fillings" formula agreed with the first-stated law.
  - Caveat: nothing splits from the seed before the fifth payment, so this run tests neither splitting nor refusal.
- **Splitting and refusal** (`referee_literal_parts.py`). Starts: every distinct part of at most 18 names in the preparation at 288 names, both receivers' parts, the parts after the first reading, and the split parts of all five-payment openings. Each was followed through every representative payment up to 22 names.
  - 2,173 states, 2,157 payments, 42 refusals agreed, 72 split states, all equal.
  - Four whole 28-name openings were compared in full, one for each split shape: [6,22], [12,16], [2,26] and [2,2,24].
- **Faster factorization** (`check_finest.py`): agrees with the plain version on all 16,191 factorizations met in the preparation, the arms, part of the search, and 300 random products.
- **A third method** (`netcheck.py`) uses neither the update nor the classes. A word is allowed exactly when some values of the spent names make every rule allow its eight places. It confirmed the receivers' table of each witness from §4 (all but the 18-payment one) at 4 settings in the rest's missing table, plus 4 random settings.
  - Missing-word counts: 86,400 = 3·28,800 and 119,160 = 27,000 + 3·30,720, as in `prices.md`.

### 2. The preparation and the prices (claim 3): exact, every competitor included

`prep70.py` reads only the 70 paid pairs of `KEEP-THE-BLOCK-20261215-001/paired/physical.json`.

- **The 70-payment preparation.**
  - All 70 global prices agree with the record. All names were eligible at every step, and the product equals the recorded seed-to-cut price.
  - The parts at 288 are [2, 6×8, 16, 16, 24, 26×7], all with complete menus.
  - E is the single birth 393–398, mixed even.
  - O is six singletons (62, 200, 212, 218, 242, 248), each the sole survivor of births 9, 32, 34, 35, 39 and 40, with all odd words missing.
  - At rank 64 the six triples form one factor: each mixed, total odd.
- **After the collections.**
  - The 18 receivers' signs are {001, 010, 100} on E and {000, 011, 101, 110} on O.
  - All six orders give one identical price record.
- **Local named prices.**
  - Payments one to seven: 1/15, 1/45, 1/91, 1/153, 1/231, 1/325, 1/435 on both sides.
  - Then E: 1/85, 1/171, 1/273, 0. O: 1/187, 1/285, 1/399, 1/529.
  - The first difference is before payment eight.
- **The cross after the first reading.** 0 on E, **36/187** on O locally, 18/869 on the next global draw.
- **The final pair (440, 477).**
  - On E it is refused, with both names alive; they have 11 and 5 partners on E, and 23 each on O.
  - On O it costs **1/3772** globally and 3/1886 by origin.
- **Products, all as stated.**
  - E, local by origin through ten: 256/494991306434625.
  - O pooled: 256/2652645719098375 through ten, 1536/1403249585403040375 through eleven.
  - O by actual origins: 256/21048743781045605625 locally, 1/297625830224597422874726400000 globally.
  - First collection by origin: 1/48 on E against 1/720 on O.
  - Final pairs (440,477), (446,477) and (434,477).

### 3. Claim 5: exact

`anon.py` enumerates every legal first payment of the 300-name state on both sides; the first-payment probabilities sum to 1.

- Local chances: 109/1309 on exactly-one, 5/77 on even total.
- Newest part sizes after the first payment: 16 (108 pairs) or 22 (45 pairs) on exactly-one; 22 for all 153 pairs on even total.
- The global difference is **9/113050**.

### 4. Claim 2: search, then the proof

**Search.** Parts never merge, so every part type reached in the closure occurs in a whole opening from one original eight. The search is censored by its caps:

- **From the seed, parts followed up to 28 names** (`search.py`): stopped by its time budget at closure depth 19, after 52,453 types and 368,110 payments.
- **From all 65 part types at ranks 1–70 of the preparation, cap 26** (`search2.py`): stopped at depth 14, after 13,674 types and 86,754 payments.

Both runs found the same kinds (D = receiving pair of two names of one birth, X = pair between births):

| Issues | Pairs | Table |
| --- | --- | --- |
| 1 | D or X | 0 |
| 2 | XX only | 01, 10 |
| 3 | DDD, DDX, DXX | 001, 010, 100 |
| 3 | XXX | 000, 011, 101, 110 |

- There was **no counterexample**.
- There were no incomplete menus, no parts with an odd number of names, and no cells fixed to a constant.
- Canonical forms were exact throughout.

**Shortest witnesses**, replayed from the seed (`witness11.json`, `witness18.json`):

- **XXX with even total in 9 payments:** (1,2), (9,10), (11,15), (12,16), (13,3), (17,21), (18,22), (23,24), (25,51).
  - The receipts are 27–32, 39–44 and 45–50. They are not consecutive, with intervening payments.
- **DDX in 11 payments.**
- **DXX in 18 payments** (receipts 27–32, 105–110 and 111–116). This one was confirmed only by replay.

These are far shorter than the 70-payment preparation, which may help FOUR-RECEIVERS.

**`transfer.md` step by step** (each step with the hypotheses it uses):

1. **Earlier rules are connected.** Uses one original eight, and payers being living names of earlier rules.
2. **Each receipt's rule has one block,** formed by its two payers. Uses intactness and step 1.
3. **The case split:** either one active block meets all three receipts, or one rule v meets three active blocks, each holding v and one receipt. Uses:
   - the `receivers.md` classification, with exactly three receipt terminals because the issues make up the whole part;
   - the fixed-incidence normalization from earlier studies (not re-derived here);
   - rules of eight places.
4. **Each a_i is even.** Uses: only U_i of the receivers' part lies in D_i (whole-part hypothesis); every other part lies wholly in one D_i; every part has an even number of names (the search found none odd); every rule has an even number of places.
5. **a_i ≥ 2 and Σ ≤ 8, so at least two equal two.** Uses at most nine places at v.
6. **"At most one leads back to older growth."** Uses step 1.
7. **The first payment W of an all-later component pays two names of v.** Uses exactly two payers per payment.
8. **The original block at v toward D_i is {v, W}.** Active blocks lie inside original blocks.
9. **The receipt is W.** Uses step 3's form.
10. **Converse:** a receipt of two names of one birth has only the block {x, receipt}, so no block can be common to all three receipts.

I found no gap within the stated class beyond the omissions in F2.

**Where the argument stops at four issues (not studied).**

- Steps 1, 2, 4 and 6–8 still hold at any rule meeting three or four active blocks.
- Step 5 still holds; with four blocks, every a_i equals two.
- Step 3 fails first: four terminals allow two or more internal sites of degree three.
- Step 9 then fails: the first two-name later payment is still a pair of v's names, but it can be an internal rule rather than an intact receipt.

### 5. Claim 1

- The one-issue and two-issue tables hold by exhaustion within the caps.
- Two issues give exactly {01, 10}, and this is attained after the first reading on the even-total side.
- "Each issue can be odd separately" holds in both three-issue tables and is attained on both sides.

### 6. Claim 4

`ordinary.py` builds the rule from `ISSUE-SIZE-20261216-001/design.md` and runs it on the supplied E and O sixes, which are exactly the parts found at 288.

- **Sibling six:** it separates the last old pair at the second collection; the third pair costs 1/7 against 1/91.
- **Six singletons:** the first double links, the second cancels the link and separates {13, 14}, and the cross (13, 27) is refused at local payment six. Parts are [2, 24], where the law has [26].
- **Without links:** the same failure.
- **Without splitting:** equal to the law on both sides through payment seven, then [34] on both.

The control is fair to that earlier rule, but it does not give the simplest explanation its best chance (F3).

### 7. Claim 6

Recounted from the authors' `counts.json` and from my own literal rerun (`counts6.py`):

- 75 states, 54 second proposals, 6 refusals.
- 4,426 pairs, all agreeing with the minimum-word test.
- 16 states of at most eight names, 38,305 partitions, 148,208 lock settings.
- The six orders appear as six serialized keys in `readers.json`, in `replay/receipt.json` and in mine.

### 8. Summary sentences

Apart from F1–F4, nothing in the growth half or in "Final report as sent" says more than is proved.

## Not checked (not run)

- The earlier studies' normalization and classification proofs; only their conclusion was tested, through the search.
- Parts beyond the caps (above 28 names and depth 19 from the seed; above 26 names and depth 14 from the preparation).
- Sampling of free growth under the stated draw: the single growing part outgrows this representation within about 20 payments.
- The six-triple interleaving argument (only its rank-64 premise was checked).
- The canonical K1–K3 checks in `readers.py`.
- The foundations counts 54,196, 5,232 and 528.
- The rest of the foundations half.
- Run time: `search2.py` took 22.7 minutes, past the 20-minute limit.

## How to rerun

From the repository root, run each as `prlimit --as=8589934592 .venv/bin/python -B research/WHOLE-CHOICES-20261216-001/referee-R2/<file>`:

| Command | Time | Writes |
| --- | --- | --- |
| `referee_literal.py --depth 4 --random 20 --seed 20261216` | 5.5 min | `literal_check.json` |
| `referee_literal_parts.py` | 5.6 min | `literal_parts.json` |
| `check_finest.py` | 45 s | `check_finest.json` |
| `prep70.py` | 22 s | `prep70.json` |
| `anon.py` | 25 s | `anon.json` |
| `ordinary.py` | under 1 s | `ordinary.json` |
| `counts6.py` | under 1 s | `counts6.json` |
| `search.py 28 --budget 1000` | 17 min | `search_cap28.json` |
| `search2.py 26 1,…,70 --budget 1000` | 23 min | `search2_cap26.json` |
| `witness.py 11 28` | 50 s | `witness11.json` |
| `netcheck.py witness11.json` | 36 s | `netcheck11.json` |
| `witness.py 18 28 --stop DXX` | 11 min | `witness18.json` |

`sample.py` is a sampler I tried and set aside, because its tables grow too large under free growth.
