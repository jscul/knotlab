# Referee report R1: MEET-STREAMS-20261210-001

(Independent referee: a Claude Opus subagent. Its write of this file was refused by the harness; the thread saved its
returned report here verbatim. Its scripts (`r_*.py`) and outputs (`out/`) are in this folder; it imported none of the
authors' modules, ran every job under `prlimit --as=8589934592` on one core, wrote nothing outside this folder,
committed nothing and stopped no processes.)

**Verdict: confirmed with fixes.** Every claim held under my own code. I also settled the question the finding leaves open: the bare endless medium is faithful, by a computer-assisted proof (point 5).

**Required fixes:**
1. **Faithfulness.** Replace "the bare endless medium's faithfulness … is open" with the result in point 5 after the authors check it, or at least point to it.
2. **Theorem hypotheses.** State what the exactness theorem assumes: a sign σ; odd places 1 and 2 alternating across every link; inner names private to their meeting; seeds on stream or middle blocks. Say that balance is sufficient but not necessary.
3. **Compactness sentence.** The construction applies to every window directly; compactness only gives "endless = union of windows". The window runs test the theorem on windows, not the endless upper bound.
4. **Prior work.** Cite NEST-COUNT-20261112-001 conclusion 4: seeded not-all-equal patterns repeated two ways already carry counters (Wang 1961). Say what this study adds. Optionally contrast with GENERATORS-20261120-001's timing restriction.
5. **Words.** "tori", "chain junction", the motion words in the ratio paragraph, "far consequences", "D's direction".
6. **A9.** Mark it as decided before the freeze.
7. **M1 wording.** "Implies only that arm" should say: its block triples plus the joining triples inside the arm.

---

I confirm the two inclusions, the meeting between chains (M1), the exactness theorem and its conclusion for the doubling seeds, every window count, the controls and the direction controls. My code imports none of the authors' modules. I also settle the open question: **the bare endless medium is faithful.** The proof is computer-assisted: two lemmas by hand and one finite certificate (point 5). The fixes concern wording and scope; no result is overturned.

- Every run used `.venv/bin/python` under `prlimit --as=8589934592` on one core. The longest took 379 s.
- `sha256sum -c frozen.sha256`, run from the repository root: all 13 frozen files are unchanged.

## 1. The link and the meeting

I enumerated all 64 assignments of the six names (`r_lemmas.py`, `out/lemmas.txt`).

- **Link X → Y.** No state has Y one-colour v unless X is one-colour not-v. So Mono(Y) ⊆ Mono(X), with the colour flipped.
- **Meeting.** No state has z one-colour v unless x is one-colour not-v or y is one-colour v. So Mono(z) ⊆ Mono(x) ∪ Mono(y), with x in the opposite colour and y in the same.
- **Neither input alone suffices.** Some states have z one-colour with only y one-colour (2 states); others with only x (2 states).
- **The four triples {x, y, k₁, k₂} form a Pasch configuration**: any two share exactly one name.

The hand argument in proof.md is correct.

## 2. M1, the meeting between arms

My own builder, brute force over every state (`r_m1.py`, `out/m1_3_3_{keep,rotate}.json`). The arms are A0, A1, x / B0, B1, y / z, C1, C2: 24 names, 20 knots.

| Seed | States | Implied | Lost words | What is implied |
|---|---:|---:|---:|---|
| none (medium) | 29,476 | 0 | 0 | faithful |
| A0 | 19,674 | 8 | 0 | arm A's 3 block triples, plus 6 joining triples inside arm A |
| B0 | 19,674 | 8 | 0 | arm B only |
| A0 and B0 | 13,122 | 28 | 0 | arms A, B and all of C |

- Both link forms give identical results, which match the authors'. **Confirmed.**
- Small wording fix: "implies only that arm" should read "implies arm A's block triples and the joining triples between them, nothing of B or C".

## 3. The exactness theorem

### The local completion table (`r_local.py`, `r_local.out`)

- **Links.** All 32 cases follow the rule.
- **Meetings, 128 cases.** Exactly the authors' 12 fail. Per colour: (N0, M, M), (N0, M, N0), (N0, N0, any OUT), (M, N0, M). Every one has an N0 input; no case without one fails.
- **Why N0 fails: the inputs share the name p.**
  - IN1 = N(0): if p took the opposite of x's sign colour, two of the link's knots would force q = r = x's sign colour, which its first knot forbids. So p is forced to x's sign colour.
  - IN2 = N(0) as well: p then forces q′ = r′ through two knots of IN2 → y, and the third knot forbids exactly that. No completion exists for any OUT.
  - IN2 = M with OUT = M or N0: the OUT link forces p′, and the two inner knots then force q = r. That makes x one-colour, which the first knot of IN1 → x forbids.
- **The colours matter.** With y's colour taken wrong, 26 of the non-N0 cases break the rule.
- **Inner blocks** (inputs M, N1 or N2; any OUT): x can be one-colour exactly when IN1 is M; y exactly when IN2 is M; z exactly when IN1 or IN2 is M. No exception, so the closure's treatment of inner blocks in C2 is also exact.

### Holes pressed; none found

- **A knot not covered.** Every knot is a link knot, one of a meeting's two inner knots, or a seed knot. Stream and middle names belong to one block each. Inner names occur only in their own meeting's 11 knots, so meetings complete independently once statuses are fixed.
- **Alternation clashes.** Each stream (H with mH, V, D, R) is a path. Meetings constrain statuses only, never odd places. On windows the paths are segments.
- **Inputs forced to odd place 0.** The construction chooses odd places; only membership in E is forced.
- **Middle blocks.** These are ordinary members of E or F. At W = 18 the forbidden middle blocks are mH(0..16, 0), 17 by SAT.
- **The sign σ.**
  - It is consistent on the endless medium. My certificate code asserts it on every link and meeting of every region it builds.
  - The construction needs it: both the M colour and the meeting table depend on it.
  - Without σ, exactness fails in general. With H linked directly, SAT and the closure differ on 15 of 200 random seed sets at W = 8. At W = 18 there are 91 extra blocks (66 V, 25 R).
  - Balance is sufficient, not necessary. D along (1, 2) with H through a middle block is unbalanced, yet SAT equals the closure for the three seeds at W = 30.
- **Duality and least fixed point.** Both correct.
- **Compactness.** The argument is correct, but the finding's sentence ("By compactness every window is a medium of the same kind, so…") mixes two facts:
  - the construction applies verbatim to every window, with no compactness needed;
  - compactness gives only that the endless medium forbids the union of its windows' forbidden sets.
  - So the window runs test instances of the theorem on windows. They cannot test the endless upper bound, because windows bound the endless medium only from below.

### A test at the endless level, not through windows

I built a certificate reader: SAT on a box of sites with the sign statuses, the closure rules inside the box, and one boundary rule (no R block whose predecessor lies above the box is in E). Every solution provably extends to an endless state (point 5).

- **Seeded test** (`r_endless_seeds.py`, `out/endless_seeds_12.json`). On a 12 × 12 core I read all 1,584 blocks per seed set: streams, middles and inner blocks. The seed sets were the doubling seeds with i₀ = 1 and i₀ = 3, plus 60 random sets of 1 to 6 stream or middle blocks. **In all 62 sets, the blocks one-colour in no certificate are exactly the closure.**
- **Negative control** (`out/cert_negative.txt`). With the doubling seeds on a 3 × 3 core, the reader leaves 171 triples uncertified, including exactly the 36 closure blocks. So it is not vacuous.

**Conclusion on point 3.** The theorem is sound on ℤ² and on every window. For H(0,0), D(0,0) and V(i₀,0), F is the doubling pattern. I checked this by hand:
- G1 fires only at (a, a) with a = i₀·2^k;
- G2 fires only at (2a, 0);
- the R streams continue below j = 0, where no H is forbidden, so nothing else fires.

**Required fix: scope.** The classification row claims the theorem for "a balanced medium of links and meetings". List the four hypotheses the proof uses:
1. a sign σ exists;
2. odd places in {1, 2} can differ across every link (true here, since every stream is a path);
3. a meeting's inner names occur only in its own two knots and three links, and a block's names only in its own links;
4. seeds are knots on stream or middle block triples.

Add that balance is sufficient, not necessary. Optional remark: with seeds on inner blocks, the closure still equals SAT on 500 random sets (outside the proof).

## 4. Doubling pattern, closure against SAT, controls (`r_medium.py`, `r_m2.py`, `r_c2.py`, `r_dirs.py`)

**Windows.** The full seed set, every block read, compared against the closure and against F written by hand.

| W | i₀ | Margin | H | D | V | R | Middles | Inner | SAT = closure = hand |
|---:|---|---:|---:|---:|---|---|---:|---:|---|
| 18 | 1 | 0 | 18 | 18 | 90 (1, 2, 4, 8, 16) | 21 | 17 | 156 | yes |
| 18 | 2 | 0 | 18 | 18 | 72 | 19 | 17 | 134 | yes |
| 18 | 3 | 0 | 18 | 18 | 54 | 17 | 17 | 112 | yes |
| 18 | 5 | 0 | 18 | 18 | 36 | 14 | 17 | 89 | yes |
| 20 | 1 | 0 | 20 | 20 | 100 | 23 | 19 | 172 | yes |
| 18 | 1, 2, 3, 5 | 4 | 18 | 18 | 90, 72, 54, 36 | 34, 28, 25, 18 | 17 | not recorded | yes |
| 34 | 1 | 4 | 34 | 34 | 204 (1 to 32) | 55 | 33 | 338 | yes (379 s) |

- **Partial seeds.** None gives 0. Each single seed gives only its own stream; H+D and H+V give their two. D+V gives D 18, V 18, R 2; with margin 4, R is 6, 7, 8, 10 for i₀ = 1, 2, 3, 5.
- **Closure against SAT on random seed sets, every block read.** No mismatch on 1,860 balanced sets:
  - bounce medium, seeds among stream and middle blocks: 300 sets at W = 8, 200 at W = 10, 60 at W = 12;
  - bounce medium, seeds among all blocks including inner ones: 300 at W = 8, 200 at W = 10;
  - H-direct with middles on D and R: 200 sets for each seed pool;
  - D along (1, 2) and D along (2, 1): 200 sets each.
  - The unbalanced medium gives 15 mismatches in 200 sets. In every one, SAT forbids more than the closure.
- **H linked directly, W = 18.** Nothing of F is missing. There are 91 extras (66 V, 25 R), including V streams at i = 6, 10, 12, 14. This matches the authors.
- **H direct with middles on D and R.** Balanced, exact, same F.
- **Direction controls at W = 30.**
  - D along (1, 2) (H direct, V through a middle block): V at 1, 3, 9, 27; R starts at (1,2), (3,6), (9,18).
  - D along (2, 1) from i₀ = 8: V at 8, 12, 18, 27, then nothing.
  - SAT equals the closure in both.

**Confirmed.**

## 5. The bare medium's faithfulness: settled, faithful

**What the authors claim, reproduced** (`r_faith.py`):
- **Windows.** 3 × 3: 234 names, 474,276 unwritten crossing triples. 5 × 5: 660 names, 10,647,174. None implied in either.
- **Indices taken modulo W** (the literature's torus). For W = 4, 6, 8: 240, 540, 960 implied triples, 15 per index.
  - All are joining triples of the five links H → mH, mH → H, V → V, D → D, R → R: two names of X and the name in the third place of Y.
  - On a cycle of links, X is one-colour exactly when Y is. The joining triple needs X one-colour with Y not, so it is excluded.

**Proof that the endless medium implies no unwritten triple:**

(a) **Non-crossing triples.** These are one-colour in split states: one part free, the other two uniform and opposite. Every knot crosses the split (asserted in the code).

(b) **Extension lemma** (by hand). Let Λ be a box of sites. Call a Λ-certificate an assignment to Λ's names that:
- satisfies every knot inside Λ;
- gives every stream or middle block the status M (all names at σ) or N (exactly one name at not-σ);
- has its M-set E closed under "Y ∈ E ⇒ X ∈ E" for links inside Λ and "OUT ∈ E ⇒ IN1 or IN2 ∈ E";
- puts in E no R block whose predecessor lies above Λ and not to its left.

Every Λ-certificate extends to an endless state:
- Outside Λ, put in E the backward hulls of the outside predecessors of Λ's E blocks, choosing H for V and D for R. These hulls stay left of or below Λ and never re-enter it.
- Every other outside block gets N, with odd places 1 and 2 alternating, different from its neighbour in Λ.
- The link table gives every link. Every outside meeting has inputs M, N1 or N2 and obeys the closure rule, so it completes.
- Checked in `r_extend.py` (`out/extend.json`): 30 certificates, some with blocks forced into E (up to 240 E blocks inside Λ, 1,352 outside), extended to a 34 × 44 box. All 54,524 knots held, all outside meetings completed, no hull re-entered Λ.

(c) **Bounded triples** (computed; `r_faith.py endless 5 1 8`, `out/faith_endless_5_1_8.json`). Every translation class of unwritten crossing triples whose sites have diameter ≤ 4: a 5 × 5 core, about 2.7 million canonical triples, 225 names per part, on a region of 7 × 14 sites. 200 random certificates left 20 triples; targeted SAT certified all 20. **None is uncertified.**

(d) **Far triples** (local certificates computed in `r_far.py`, `out/far_local.json`; combination by hand).
- *Singles.* With E empty, all 27 names of a site take both values, for both sign parities.
- *Pairs.* All 23,814 pairs in different parts, at sites ≤ 2 apart in L∞, are equal in some E-empty certificate on their two sites. None fails.
- *Combination lemma.* Suppose the sites are pairwise ≥ 3 apart, or two are ≤ 2 apart and the third is ≥ 3 from both. Then the local certificates combine into an endless state:
  - all blocks outside the fixed sites get N;
  - every gap between fixed blocks along a stream has at least 2 free positions, with one exception;
  - the exception is the midpoint t of a pair 2 apart on a shared V, D or R stream. Its odd place is forced, possibly to 0, but its meeting partner at t is free;
  - a gap with both ends in {1, 2} and the wrong parity takes one 0 at a free position;
  - conflicts (both inputs of one meeting at 0) pair options one to one, and every gap keeps at least 2 options, so Hall's theorem gives a valid choice;
  - meetings with no M input and not both inputs at N0 complete by the table.
- Triples not so separated have diameter ≤ 4, which is case (c).

**Conclusion.** The bare endless medium is a faithful stage. Two parts are by hand: the extension lemma (also checked on 30 samples) and the combination lemma (not machine-checked).

**Does the made-set claim depend on it?** No; the authors are right. On a split every crossing set is consistent (L7), so the closure of medium plus seeds is faithful with the same states.

## 6. Reading and words

**"A finite seed implies a set that never repeats"** is fair as qualified.
- The medium is invariant under every translation; σ is bookkeeping.
- The block part of the made set has V streams exactly at i₀·2^k, so it is not eventually periodic in i.
- It is new only in positions: every implied knot is a translate of finitely many local patterns. The seeds give H, D and the first V; meetings start R and the later V. The finding says this.

**Sample and structure.** The medium and seeds are samples. By point 5 the medium is itself possible under the structure, not only through its closure. The inclusions are structure (local). The exactness theorem holds for every medium meeting the four hypotheses of point 3, which is structure in GENERATORS-FIXED's convention for its lemma L6 (a chain carries only copies).

**Literature** (from memory, not looked up):
- signal machines (Durand-Lose); geometric sequences from bouncing signals in cellular automata (Fischer 1965; Mazoyer and Terrier 1999), where the ratio (1+v)/(1−v) is standard;
- freezing cellular automata (Goles, Ollinger, Theyssier 2015);
- monotone circuits and Horn propagation: the theorem says not-all-equal implication on these media equals unit propagation over wires and AND gates, though such implication is coNP-hard in general;
- two-dimensional subshifts of finite type: forced aperiodicity (Berger, Robinson) is much stronger, since this medium has periodic states.

**Required fix: prior work.**
- Cite NEST-COUNT-20261112-001 conclusion 4. It already recorded that seeded translation-invariant not-all-equal patterns on two counts carry counters (Wang 1961), in the life reading through a supplied encoding.
- Say what this study adds: the made-set reading over a faithful medium, an exact closure theorem, and a small explicit instance.
- Suggested contrast: GENERATORS-20261120-001 showed that in ordered growth, disjoint continuing packets meet only on the first step after release. Here, with no order, streams meet at every distance.

**Required fix: words.**
- "tori", "Tori T4, T6": torus is a forbidden word for the program's objects. Use "indices taken modulo W", naming it once as the literature's.
- "in a chain junction": the standing rule makes "junction" mean knot. Write "in three chains joined by one meeting".
- "stands still", "moves at a third", "return": motion words. Rephrase by counts, for example "per unit of t = 2i + j, H's i rises 0, D's 1/3, V's and R's +1 and −1". Use "speed" once, marked as the literature's.
- "far consequences": write "consequences at larger i".
- "D's direction": write "which counts D advances".
- No weighting words appear.

## 7. Predictions

All scored from runs/ and reproduced with my own code.

| # | Prediction | Result |
|---|---|---|
| A1 | W = 18 counts, exact | Holds |
| A2 | W = 20 counts, exact | Holds |
| A3 | i₀ = 2, 3, 5 counts, exact | Holds |
| A4 | Partial seeds | Holds |
| A5 | Unbalanced: nothing missing, not exact | Holds (extras V 66, R 25) |
| A6 | M1, both link forms | Holds |
| A7 | 12 failing cases, all with an N0 input | Holds |
| A8 | No closure/SAT mismatch | Holds (authors 300 sets; referee 1,860) |
| A9 | Tori T4, T6 faithful | **Fails** (240, 540; T8 960) |
| T1 | W = 34 with margin, exact | Holds |
| T2 | C2 at W = 8 and 10, with control | Holds |
| T3 | Direction controls | Holds |
| T4 | Margins, i₀ = 2, 3, 5 | Holds |

**Required:** mark A9 as decided before the freeze. T4 was seen to fail in a pilot, and the cycle mechanism holds at every even W, so the 0.8 credence carries no calibration information. This is not a correction of a published claim.

## What I could not check

- The combination lemma was argued by hand, not machine-checked. The extension lemma was argued by hand and checked on 30 samples only.
- My certificates use one family of states (sign statuses). That suffices for faithfulness, but I did not characterize all endless states.
- The literature references are from memory.
- I did not check the hivemind claims the finding does not use, such as the advisor's count of 66 two-meeting media.
- decision.md had not appeared when I finished.
- The endless-level exactness check was read on a 12 × 12 core only; the general statement rests on the proof, which I find sound.
