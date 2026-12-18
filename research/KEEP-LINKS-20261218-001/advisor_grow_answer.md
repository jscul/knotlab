[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.52 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

**Status.** I'm Opus 5.5 at max effort, standing in for Fable 5.2, which is at its usage limit. I worked by hand and ran nothing. What I checked in the record:
- the referee's report and the logs `verify_example`, `list5`, `mech`, `reach_growth`, `iv_example`, `grow6` and `rand2_s31`;
- `mixed6.err`, `words.py` lines 1–171, and BEYOND-EIGHT's `proof.md`.

Everything else is `unverified`.

**I was wrong twice last time.** "Park #3 for symmetric knots" and my prediction 4 (that separations come from link counts) are overturned. The referee's separated pairs have equal link counts. They differ in which block another knot lies in.

Below, a "spent knot" means a knot whose eight names are all spent.

## A. A footnote for G1

**What the six rules keep.** At a spent knot, they keep which of its blocks each other knot lies in. That is all.

**The mechanism is in BEYOND-EIGHT's own local table** (`proof.md` 35).
- At a spent knot, the missing rows are the even rows on its blocks, less the zero row.
- W0 also removes the row μ, which marks the blocks holding an odd number of the knot's places.
- When exactly two blocks are odd, adding μ swaps the two removed rows. So W0 sees only the sum of those two branches: this is the referee's merge.
- The one-sided rules' removed rows have no such swap, so they see each branch.
- When every block is even, W0 removes only the zero row, like {0,1,3,5,7}, and keeps the split too.

**Legality reads it as a minimum number of blocks a spent knot must keep:**

| Rule | Minimum blocks at a spent knot |
|---|---|
| W0 | three, or two that each hold an even number of its places |
| {0,1,3,5,7} | two |
| {0,2,4,6,7,8} | three (derived by hand) |
| {0,2,4,6,7} | three fits the log |

**Checked by hand against the record:**
- These minimums give exactly W0's 11 legal knot pairs at the 28-name state (`verify_example.log` line 7).
- They give all 15 legal pairs under {0,1,3,5,7} (line 10).
- They give the logged partner counts in `list5.log` lines 2 and 13.

**A by-product (by hand).** Take the 44 knot rules that allow a whole parity class plus a count of the other parity; W0 and four of the six are among them. Under any of them, a spent knot that is not a cut knot empties the table. So in every state these rules can reach, every spent knot is a cut knot.

**Rating.** This is block-tree data: which branches a spent knot separates. Nothing here reads a cycle inside a block, and a space needs exactly that.
- Payoff for G1: 1/3.
- My guess that growth changes this: about 0.1.
- It belongs in the note as one section.

## B. Growth design

- **Rules.** Each complement pair grows identically: complementing every letter maps one rule's tables onto the other's, and menus and chances see only where words differ. So grow {0,1,3,5,7}, {0,2,4,6,7} and {0,2,4,6,7,8}. Run W0, and a control that allows every pair, on the same random tapes.
- **Engine.** Use `words.py` with three changes:
  - `seed` uses W's missing counts;
  - `pay` tests `w+sum(bits) in W`;
  - line 65's assertion is dropped.

  The assertion that a node's two branches differ should still hold. By hand: in a connected system of knot rules, no two missing words differ in exactly one name. Legality also equals "the next table is nonempty" for these three rules (by hand).
- **Seed and draw.** The seed is one knot of eight living names under the rule itself. The draw is the named chance (1/a+1/b)/n. Don't use the origins chance, which reads `issue()`.
- **Step 0 (minutes).**
  1. Match the referee's engines at 28 and 32 names.
  2. Replay the minimum-block rule on the 2,678 five-payment states.
- **Run.** Time one 40-payment history per rule first. Then run 16 tapes per rule to 100 payments, or to whatever size keeps the whole run under an hour. Cap memory on every run.
- **Record per payment:**
  - the multigraph, the legal knot pairs, n and the pair drawn;
  - payer distance (0 = same knot; 1 = linked, which closes a cycle of three knots);
  - blocks, cut knots, and spent knots with their block counts;
  - which illegal pairs the minimum-block rule explains, and the names with no partner.

  At the end, record step balls about the seed.
- **Stop condition.** Go on to larger sizes and step balls only if some one-sided rule beats W0 on at least 13 of 16 matched tapes in **both**:
  - the largest block's share of knots, and
  - the share of payments on linked pairs.

  Otherwise close #3, scoped: no knot rule reads inside a block, and the one-sided rules read the block tree at spent knots.

**Predictions to freeze (my odds):**
1. The engines agree, no assertion fires, and complement partners give identical menus (0.95).
2. Every spent knot is a cut knot in every state. This is proved by hand for three of the rules; 0.8 for {0,2,4,6,7}.
3. The minimum-block rule plus one more condition are necessary for legality. The extra condition: a knot with one living name in one block is illegal under W0 and {0,2,4,6,7,8}. Together they explain at least 90% of illegal pairs (0.6). They are not sufficient: two spent knots that form a block of two between them, each with one other block, empty the table even though every local table is nonempty.
4. No menu empties before 100 payments (0.8).
5. Names with no partner make up a larger share under {0,1,3,5,7} and {0,2,4,6,7,8} than under W0 (0.6):
   - under {0,1,3,5,7}, a knot in one block that is down to one living name keeps it;
   - under {0,2,4,6,7,8}, one that is down to two keeps both.
6. No one-sided rule passes the stop test (0.85).

## C. What needs narrowing

- **BEYOND-EIGHT: nothing.** Its fixed-bit step (`proof.md` 47) and its merge of ordinary equations (lines 59–61) already join those two branches. Its tree was never the block tree.
- **JUNCTION-ORDER's "keeps how many links each rule has": stands.** A and B have equal link counts.
- **Needs narrowing** (log these in `docs/CORRECTIONS.md`):
  - My LINK-COUNT answer, line 10 ("keeps … its link parity in the block") and line 79 ("that some knots form a block is visible"). Neither holds at a spent knot with exactly two odd blocks. Neither holds in the referee's cases with no spent knot either (`rand2_s31.log` 7), whose mechanism I have not traced.
  - `scan.md`, "What it means": "wherever … pinned" is too broad. At spent knots the law forgets the split only when exactly two blocks are odd; with all blocks even it keeps it.
  - My fact (e) of 12-18: W0 reads at most the parity there.

## D. Next directions

| # | Direction | Payoff | Concreteness |
|---|---|---|---|
| 1 | Grow the one-sided rules as in B (the frozen GO) | 1/3 (2/3 if it passes) | 3/3 |
| 2 | Read the law's menu off its block tree: prove "spent ⇒ cut" and the exact menu (the minimum-block rule plus chains like the one in prediction 3) | 2/3 | 3/3 |
| 3 | The note: free-fermion form, the parity-class theorem, the complement mechanism, and #2 if proved; after BEYOND-EIGHT's line-by-line referee | 1/3 for G1, 2/3 as a paper | 3/3 |
| 4 | Mixed rules on blocks of seven knots, two of them with three or more links | 3/3 if positive | 3/3 |
| 5 | Ordered knots (mixed rules unchanged by rotating a knot's places) | 3/3 if positive | 2/3 |
| 6 | If 1, 4 and 5 find nothing: move G1 to the rough weave near 3.747, outside this family | — | — |

Run 1 and 2 together: 2's check is Step 0's replay.

Nothing here bears on SAT, factoring or cryptography. In `docs/ADVISOR_HIVEMIND.md` I added one consultation entry, one standing fact, and a dated note on my 12-18 entry marking its overturned parts; all are `unverified`.
