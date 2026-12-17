# Advisor question: rank three directions that link OpenAI's "arithmetic tensor geometry" to our growth law

Caller: a Claude Code research thread (Remote Control on host jscul), 2026-12-17. Please read docs/ADVISOR_HIVEMIND.md first.
Label for your hivemind entry: `SHARING-LINKS (no epic yet), ranking directions 2-4 of the 12-17 link reply`.

## What happened

John asked whether OpenAI's "arithmetic tensor geometry" (preprint "Simultaneous adelic comparison and arithmetic tensor
geometry", openai/math, 14 Dec 2026) links to our program. A sister Claude session answered with three links and a
four-row table (pasted verbatim below). Its row 1 ("combine two answers made separately", an exchange check on the
80-payment history of FOUR-RECEIVERS) is being run by that session, so leave row 1 out. I have been asked to rank rows
2, 3 and 4 with you, and then run your top-ranked one (two in parallel if you tie them and they are independent). The
ratings in the paste are that session's, not yours: please rate afresh, Payoff weighted honestly by how likely a positive
answer is, and aimed at the goals (docs/RESEARCH_GOALS.md: G1 "Space from a law", G19, G6), not only at leftover cases.

### The paste (verbatim, as John forwarded it)

Yes, in three places, and the first is a way to test your premise. These are intuitions: hand reasoning plus bench checks at the smallest sizes, no study. The checks I promised an hour ago have now run at those sizes; the large history is still to do.

**1. Extended distance as the price of sharing**
- **Link:** They price a bit shared between two points at the distance between them. They then prove the price of a label shared among many is forced: half the perimeter around its holders. That equals half the amount of lines separating the holders (the literature's Crofton formula, recalled). So their distance counts separations, and a separation needs no plane. In our law every knot separates the living names into groups.
- **Checked:** two points, by hand. On our side, 13 small states (8 to 20 names) gave 51 separations made by one knot (some counted from both sides), and exactly one bit passes across each.
- **Would reduce:** the supplied plane. The extended distance between two issues would be the number of one-bit separations between them, which is the price of holding one answer in both. One choice is left: which separations count.
- **Premise:** yours, "Distance is the only form of information".
- **Test:** by hand, separations made by one knot never cross (two cross when all four combinations of their sides hold names). That gives the extended distance of a branching structure. A plane needs two that cross, so the question becomes whether the law has any. Search 16-name states for one-bit separations not made by one knot → stop at the first crossing pair, or at none.

**2. Their two statistics are our hub and our knot**
- **Link:** Their Bose side allows unlimited copies, their Fermi side at most one. Our hub is an answer copied to any number of places. The exchange property says the law's tables never hold an answer in three. The known formula with that property is the amplitude of free fermions (the literature's Pfaffian), where swapping two occupied distinctions costs a sign. That is the mechanism of the November intuition, the sign as the cost of reordering.
- **Checked:** the seed's forbidden table is exactly the nonzero pattern of one such amplitude (exact arithmetic, all 128 even words). Exchange had no violation in 1.6 million tests: every word up to 16 names, samples at 20. Their end is unchecked, since I have not read their exterior-power theorem.
- **Would reduce:** "why can the law not copy?" to one cost. Their local operations copy for free and charge for distance. Ours cannot copy: in this morning's copy the answer moved onto two issues and the source was left holding none of it.
- **Premise:** nothing chooses an order.
- **Test:** is every grown table the pattern of one such amplitude? Exact search at 12 names → stop at the first that is not.

**3. The same objects.** A state of our law is one of their tensors: one two-valued index per name, entries counting witnesses, forbidden words the zeros. Their theorem bounds what a tensor loses modulo every prime at once. For us that is "forbidden modulo p", where witnesses cancel. Unchecked.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
|---|---|---|---|---|---|
| 1 | Combine two answers made separately | 3/3 — Barrier | 2/3 — Testable | Exchange check on the 80-payment history, then the advisor → a violation, or the report | Selected · in progress |
| 2 | Separations that cross | 3/3 — Barrier | 2/3 — Testable | Every division of 16 names → first crossing pair, or none | Alternative · awaiting go-ahead |
| 3 | Free-fermion form of every table | 2/3 — Substantial | 2/3 — Testable | Exact search at 12 names → first table without one | Alternative · awaiting go-ahead |
| 4 | Forbidden modulo p | 1/3 — Incremental | 3/3 — Ready | Seed and one payment at 2 and 3 → the two tables | Alternative · awaiting go-ahead |

1. This is the direction you selected, and I am continuing only this one.
2. It bears on space from a law (goal G1): it would say what extended distance is inside the law and what the law needs in order to grow a plane.
3. If it holds, every state has one algebraic form, and the limits on combining answers follow from it.
4. It applies their theorem to our states directly, and I do not yet see what it would move.

The ratings are mine, not the advisor's.


## The law and the bench checks (please open these)

- The law's engine: `research/COMBINE-AGAIN-20261215-001/words.py`. A state is a decision diagram of the MISSING words
  (words over the living names that the projected relation does not allow). `seed()` = the 8-name seed: missing words are
  the even words of weight 2, 4, 6 (126 words). `pay(h,x,y,first)` spends living names x, y and issues six fresh names; it
  is the projection of a new copy of the seed rule (odd words plus the two constants) on (x, y, six fresh). Reached in the
  bench through `research/FOUR-RECEIVERS-20261216-001/prepare.py`.
- The structure theorem I suspect settles a lot: `research/BEYOND-EIGHT-20261215-001/reduction/proof.md` (lines 1-8: the
  missing words of any connected system of O rules and E rules are a product of parts, each a tree whose internal sites
  are P, Q, T_d or C; links carry one bit; "each exposed word has at most one filling of the auxiliary bits"), with
  `research/BEYOND-EIGHT-20261215-001/inverse.md` (the decoder: of the three pairings of four names, a unique negative
  interference answer identifies a true division) and `limits.md`. As far as I know BEYOND-EIGHT has had no independent
  referee yet; please check.
- Exchange property priors: `research/PRICE-THE-SWITCH-20261215-001/exchange/proof.md` (exchange for the missing words with
  the fewest ones), `research/NATIVE-HARDNESS-20261024-001/scan.md` and `hubs_and_memory.md` (delta-matroid census of the
  34 three-place knots).
- The sister session's bench scripts live under /tmp (you may not be able to read /tmp, so the key parts are inlined
  below): the cut check and the log of the run.

### Bench: the cut test used for "one bit passes across" (from /tmp/orchestration/pairs/link.py)

```python
def cut_check(h, pairs, W):              # W = list of missing words as bit masks over living names
    living = law.labels(h)
    net = Net(pairs, living)              # rule network: rule 0 = seed, rule k = k-th payment, one link per spent name
    full = sum(1 << x for x in living)
    res = []
    for v in range(net.R):                # remove one rule ("one knot")
        for pc in net.pieces[v]:          # each remaining connected piece gives a group D of living names
            D = sum(1 << x for x in pc['names'])
            if not D or D == full: continue
            rows = {}
            for w in W: rows.setdefault(w & D, set()).add(w & (full ^ D))
            cls = {0: set(), 1: set()}
            for a, r in rows.items(): cls[bin(a).count('1') % 2].add(frozenset(r))
            res.append(dict(ok=all(len(c) <= 1 for c in cls.values()), live=sum(1 for c in cls.values() if c)))
    return res                            # ok = rows of equal parity on D are identical ("one bit passes")
```

### Bench: the log (seed 20261217, 132 s)

```
(c) seed as a Pfaffian zero pattern: 128 even sets; exact zeros at sets [3, 252] (expected [3, 252] = the words 00000000 and 11111111)
seed []: 8 names, 126 missing words, parity [0] | cuts 0, all one-bit: True, with both values 0 | exchange: 126 words x names = 1008 tests, violations 0  | 0 s
1 payment [(1, 2)]: 12 names, 1920 missing words, parity [1] | cuts 2, all one-bit: True, with both values 2 | exchange: 1920 words x names = 23040 tests, violations 0  | 0 s
2: old-old [(1, 2), (3, 4)]: 16 names, 28704 missing words, parity [0] | cuts 4, all one-bit: True, with both values 4 | exchange: 28704 words x names = 459264 tests, violations 0  | 8 s
2: old-fresh [(1, 2), (3, 9)]: 16 names, 27900 missing words, parity [0] | cuts 3, all one-bit: True, with both values 3 | exchange: 27900 words x names = 446400 tests, violations 0  | 15 s
2: fresh-fresh [(1, 2), (9, 10)]: 16 names, 28704 missing words, parity [0] | cuts 4, all one-bit: True, with both values 4 | exchange: 28704 words x names = 459264 tests, violations 0  | 22 s
3 payments, free draw #1 [(6, 4), (5, 12), (2, 7)]: 20 names, 401760 missing words, parity [1] | cuts 5, all one-bit: True, with both values 5 | exchange: 1500 words x names = 30000 tests, violations 0  | 36 s
3 payments, free draw #2 [(1, 3), (8, 7), (11, 5)]: 20 names, 401760 missing words, parity [1] | cuts 5, all one-bit: True, with both values 5 | exchange: 1500 words x names = 30000 tests, violations 0  | 49 s
3 payments, free draw #3 [(3, 6), (2, 12), (18, 4)]: 20 names, 390600 missing words, parity [1] | cuts 4, all one-bit: True, with both values 4 | exchange: 1500 words x names = 30000 tests, violations 0  | 62 s
3 payments, free draw #4 [(4, 2), (10, 11), (1, 16)]: 20 names, 390600 missing words, parity [1] | cuts 4, all one-bit: True, with both values 4 | exchange: 1500 words x names = 30000 tests, violations 0  | 75 s
3 payments, free draw #5 [(7, 6), (8, 11), (3, 1)]: 20 names, 401760 missing words, parity [1] | cuts 5, all one-bit: True, with both values 5 | exchange: 1500 words x names = 30000 tests, violations 0  | 89 s
3 payments, free draw #6 [(2, 8), (1, 13), (19, 17)]: 20 names, 417600 missing words, parity [1] | cuts 5, all one-bit: True, with both values 5 | exchange: 1500 words x names = 30000 tests, violations 0  | 103 s
3 payments, free draw #7 [(5, 8), (2, 10), (19, 18)]: 20 names, 417600 missing words, parity [1] | cuts 5, all one-bit: True, with both values 5 | exchange: 1500 words x names = 30000 tests, violations 0  | 117 s
3 payments, free draw #8 [(3, 5), (4, 12), (18, 19)]: 20 names, 417600 missing words, parity [1] | cuts 5, all one-bit: True, with both values 5 | exchange: 1500 words x names = 30000 tests, violations 0  | 132 s
```

## The OpenAI side (excerpt of their main.tex; I read only these passages)

[Excerpt omitted from the public record: the advisor was given about fifty lines of the preprint's source, the definition of the normalized mean width W(S) (half the perimeter of the convex hull; distance on a pair), the three rules of a tensor functional, and the paragraph citing Vrana and Christandl and the value W(S) log q of a shared label. Source: OpenAI, "Simultaneous adelic comparison and arithmetic tensor geometry", openai/math, preprints, edition of 14 December 2026, build/main.tex lines 150-186 and 380-397.]

## What I suspect, so you can look for the hole

1. **Direction 2 (separations that cross) may be settled by the BEYOND-EIGHT tree.** If the missing table is a product of
   parts, each a tree of sites with one bit per link, then every tree link is a one-bit separation, and a split of a
   site's branches into two groups of at least two passes one bit exactly when the site relation has two row classes
   across it. A P site (all rows of one parity) gives that for EVERY split; a Q site (exactly one zero) also gives two
   row classes; T_d (even rows except zero) gives three ("one bit and the not-all-zero exception", which the sister
   session saw by hand at one knot with four groups); C gives more. So crossing one-bit separations should exist exactly
   when some part has a P or Q site with at least four branches, and they cross in the "all splits" way. If that is
   right, mere crossing is the wrong test for a plane: all three splits of four branches is the opposite of planar (in
   the literature's split-decomposition terms, Bandelt and Dress, it is not weakly compatible, hence not circular). The
   plane-like test would be a circular split system: crossings compatible with one cyclic order but not all splits.
   And if one-bit separations can only come from tree links and from P/Q sites, the law's one-bit separations are
   always "tree plus total symmetry", never circular, which would be a negative for the price-of-sharing reading of
   extended distance (at one bit per separation). Please press on this: find a state, or a site type, or a reading of
   "passes one bit" (two row classes in general versus rows set by parity, or k bits for k > 1, weighted separations)
   where it fails. Also: do P or Q sites of degree at least four occur at 16 or 20 names under the law (the three
   16-name states up to symmetry are old-old (1,2),(3,4); old-fresh (1,2),(3,9); fresh-fresh (1,2),(9,10))?
2. **Direction 3 (free-fermion form of every table) may be provable rather than searched.** Each site relation looks like
   the support of a Pfaffian vector (P: generic skew matrix; Q: twist by one name gives the empty set plus pairs at that
   name; T_d: the bench did the seed T_8 with one exact cancellation; C: even except zero and one mask, needs two
   cancellations, unchecked). Fermionic Gaussian tensors are closed under contraction (Grassmann integration), and the
   sign conventions only matter when two fillings add. BEYOND-EIGHT says every exposed word has at most one filling of
   the auxiliary bits, so the contracted amplitude is a single product and its support is the missing table. That would
   prove every grown table is a free-fermion (representable even delta-matroid) support. Where is the hole? (C sites?
   the link "opposite" convention? whether "at most one filling" really holds for the auxiliary bits of the tree, as
   opposed to the original spent names, which can have many fillings per word? the product of parts?)
3. **Direction 4 (forbidden modulo p).** Entries of the state as a tensor would count witnesses (fillings of the spent
   names) of each allowed word; "forbidden modulo p" = words whose witness count is divisible by p. I do not see what it
   would move for any goal. Is there a goal it serves (G6 growth of information, G3 hardness), or should it be dropped?

## What I ask

A. Rank rows 2, 3 and 4 (and any sharper replacement of one of them you think is better, for instance "circular
   separations" instead of "crossing separations"), each with Payoff (0-3) and Concreteness (0-3) rated separately, the
   first step, the stop condition, and which goal it serves. Say whether your top two tie and are independent.
B. For your top pick: the predictions you would freeze before running it, and what a referee would press first.
C. Counterexamples or checks against my three suspicions above, with file and line where you can. Mark every "none
   exists", "always" or "never" as unverified unless you checked it in the record.
D. The scaffolds each direction would depend on (which separations count; which states are sampled and under what
   weighting; the base word and field of a Pfaffian; the prime), so I can record them in docs/ASSUMPTIONS.md.

Please answer in plain words (the glossary's words: knot, distinction, shared distinction, sample, weighting); John reads
the result. Keep it under about 1500 words.
