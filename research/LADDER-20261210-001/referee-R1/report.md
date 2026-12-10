# Referee report R1: LADDER-20261210-001

(Independent referee: a Claude Opus subagent. Its write of this file was refused by the harness; the thread saved its
returned report here verbatim. Its scripts (`rmed.py`, `r_*.py`) and outputs (`out/`) are in this folder. It imported
none of the authors' modules, ran every job under `prlimit --as=8589934592` on one core (the longest 68 s), wrote nothing
outside this folder, committed nothing and stopped no processes. `sha256sum -c frozen.sha256` showed all six frozen
files unchanged.)

**Verdict: confirmed with fixes.** No result is overturned. The fixes concern words, overclaims in the reading, and precise statements of the definitions and of L2.

**Required fixes (short list)**
1. Words that collide with the glossary: "start", "course", "source", and "rung" (lesson 12.3 uses it for something else). Also replace "heights", "lowest", "beside", "returns", "zigzags", "reflections", "escape … forever", "bullets", "later firing" and "later child".
2. Narrow L1's gloss "counts of starts cannot tell the rungs apart" to "a count of starts cannot certify rung 3". The control, which only reaches rung 2, has more starts than rung 3 in every window.
3. Withdraw "a tower in the lesson's sense" and "nearest thing yet to a product fed back as its own start", or justify them.
4. An E stream is a source only through the counter's V streams, and it is not a gun. So rung 3 is a source of sources, not a source of guns. Fix "a gun whose bullets are sources" and the instrument's "source … : a gun".
5. Keep "breeder-like" out, or qualify it: L1 caps starts at linear, so a breeder's quadratic count is impossible in this class.
6. Qualify the title's general "the third needs a part that never repeats". Alternatively adopt my L4 (made set not semilinear) after checking it. "Needs a counter" is shown only here.
7. State the definitions precisely: seeds on stream blocks; rests on every firing that makes the start; indices made at every m have no start; the closure equals what the seeds imply only with the sign.
8. "Sources among E 4, 8, 16, 32" is a window proxy; reword it.
9. Design B (the first attempt that filled) is not in the record.

---

**Verdict: confirmed with fixes.** Every result checks out under my own code:
- rung 1, rung 2 and rung 3 are exact;
- the Z claim and its rival argument hold;
- every E stream is a source, and P is a source of sources;
- the control has exactly four sources;
- SAT equals the closure at W = 30.

L1 and L3 hold, and I prove them below. L2 holds once its terms are stated precisely. The fixes concern words, L1's gloss, the reading against lesson 12.3, and the description of the E streams. I add a general lemma, L4, which turns "the third rung needs a part that never repeats" into a statement about every medium of the class. It is narrower than the title's wording.

**Required fixes**
1. **Words that collide with the glossary.**
   - "Start" already means the few knots a growth begins from.
   - "Course" already means the course of a part.
   - The growth records call a generator a "source" (glossary, "Generator; packet; release").
   - "Rung" is lesson 12.3's word for repetition, tower and recursion. The finding uses it for stream, source and source of sources, then maps one ladder onto the other.
   - Choose new words with the advisor (common-verbiage) and add glossary lines for them.
   - Replace "heights", "lowest", "beside", "returns", "zigzags", "reflections", "escape … forever" and "bullets".
   - Replace the order words "a later firing" and "every later child's rival" with "the firing with larger i on the same indices".
2. **L1's gloss.** "Counting starts … can never tell the rungs apart" overreaches, since L1 is an upper bound. Write "a count of starts cannot certify the third rung". The control reaches only a source, yet has more starts than rung 3 in every window read (2,222 against 1,557 at W = 1024). The doubling counter, also a source, has 22.
3. **Lesson 12.3.** Withdraw "a tower in the lesson's sense, made exact" and "the nearest thing yet to 'a product fed back as its own start'", or justify them.
   - The lesson's tower is one step that carries any layer to the next. Here each level is a new hand-built construction, and level 4 is an unrun sketch.
   - The only products fed back are the second-level loops (E → L → E and R → V → R). The top relation P → E → Z feeds nothing back, because Z is read by no meeting.
4. **What an E stream is.**
   - An E stream is a source only through its crossings with the counter's V streams. Without them it starts one stream, its L.
   - E streams are not guns: their children sit at i = 2ⁿ, which is not periodic.
   - Fix "a gun whose bullets are sources" and the instrument's "a source (…: a gun)". The result is a source of sources, not a source of guns. By L2, a source of infinitely many guns (one child kind, one direction) needs unbounded periods, and none is built here.
5. **"Breeder-like"** (instrument, "in standard terms"). A breeder's output grows quadratically. L1 caps the starts in every window of this class at a linear count. Only the qualitative half of the analogy holds (it makes makers), so qualify the word or keep it out of the decision and the guide.
6. **The title.** "The third needs a part that never repeats" is shown only in this construction. The body says so, but the title and "What this answers" do not. Either qualify them, or adopt L4 (point 6) after checking it: in every medium of the class, a made set with infinitely many sources is not a finite union of arithmetic progressions. That a separate counter is needed is not shown in general.
7. **Precision in the definitions** (point 1):
   - seeds lie on stream blocks;
   - a start "rests on the inputs of every firing that makes it";
   - a kind's indices made at every m give a stream with no start;
   - "rests on" is read from the closure, which equals what the seeds imply only under the exactness theorem's hypotheses (the sign).
8. **The window proxy.** "Sources among E 4, 8, 16, 32" counts E streams with at least four Z children inside the window. In the endless medium every E stream is a source.
9. **Design B.** The first attempt that filled is not in the record: `pilot/` is empty and `ladder.py` lacks it. Add its code, or mark the sentence as not reproducible from the record.

---

## 1. Definitions: start, rests on, level

**Well defined with no history? Yes, with four precisions.**
- Start, firing and rests on are read from the made set F together with the medium's data (kinds, d_T, meetings, seeds). Nothing depends on an order of making.
- A non-seeded start is made by a firing. This holds for the least closed set: a member that is neither a seed nor reached by its kind's link must be reached by a meeting.
- My closures confirm it at every W up to 2048: `unexplained_nonseeded_starts = []` and `starts_with_several_firings = 0` (`r_zclaim.py`).

The precisions:
- **(a) Several meetings with one output kind.** If several meetings share an output kind, "rests on" should name the inputs of every firing that makes the start, or of a chosen one. Here R, V, L, E and Z are each the output of exactly one meeting, so nothing changes.
- **(b) Seeds on middle blocks.** MEET-STREAMS' hypothesis 4 allows them. A seed on mT(s − d_T) makes T(s) a start by the definition, yet T(s) is neither seeded nor made by a firing. Restrict seeds to stream blocks, or take the predecessor along the link chain.
- **(c) A kind made at every m.** L1 allows a kind to be made at every m of its indices {s + m·d_T}. Such a stream has no start, so "each identified by its own start" fails. Example: two seeded kinds advancing (1, 0) on one j feed (A, B → T), with T advancing (−1, 0). Identify streams by their indices instead.
- **(d) Closure against SAT.** The definitions read the closure, which equals what the seeds imply only when the exactness theorem applies.
  - My negative control (`r_negctl.py`, W = 18) removes every middle block, so no sign exists. SAT then forbids 240 more stream blocks than the closure in rung 2, 414 more in rung 3 and 299 more in the control.
  - MEET-STREAMS' unsigned medium had V streams starting at j = 2 with no meeting under them.
  - The three media here are signed (points 2 to 4).

**Levels nest.** Level k + 1 implies level k, by induction. "Infinitely many" refers to the endless made set; windows only check it, as the nonclaims say.

**Fair reading of the coordinator's ladder? Literally yes.** MEET-STREAMS decision, row 3: "stream, then a source of streams, then a source of sources". Two qualifications:
- **"Rests on" is symmetric in the two inputs.** A Z start at (2ⁿ, 1 + 3k) rests on E_k and on V_n alike. E_k is a source because infinitely many V streams cross it uncovered. P makes the E streams; it does not make them sources. In the endless medium P is the only level-3 stream, and nothing is level 4:
  - E_k's children are L and Z streams, which are level 1;
  - each V stream has 2ⁿ + 1 children;
  - H, D, G and Q are level 2.
- **"Source of guns" is not built.** A stricter reading would require periodic emitters; L2 says what that would take.

## 2. Rung 2

The medium: seeds H(0,0), G(0,5) and V(2,0); meetings (V, G → R) and (R, H → V); H and G advance (1, 0) through middle blocks, V advances (0, 1), R advances (1, −1). Checked in `r_window.py` and `r_sat.py`:
- **Starts.** V streams start exactly at i = 2 + 5m, j = 0, on the window and in the endless reading, at W = 30, 128 and 512. R streams start at (2 + 5m, 5).
- **Sign.** Consistent by my 2-colouring (links flip; in a meeting x flips from z and y keeps it). By hand: γ_V = 0, γ_G = γ_R = 1, γ_H = 0.
- **SAT = closure at W = 30** on every block: stream 273 = 273, middle 58 = 58, inner 284 = 284.
- **Levels.** H and G are level 2. Each R and V stream has one child.

## 3. Rung 3

**The made set.** For the endless reading I took the closure on a region i ∈ [−8, 2W + 8), j ∈ [−8, W + 8), which holds every rival and every derivation of a block in the window. On the whole region it equals the hand description, with 0 missing and 0 extra blocks for all nine kinds, at W = 64, 128, 256, 512, 1024 and 2048. At W = 2048 that is 2,809,870 E blocks and 2,298,725 Z blocks. The hand description:
- H on j = 0, and D on i = j;
- V at i = 2ⁿ, with R starting from (2ⁿ, 2ⁿ);
- P at i = 2 and Q at i = 5, both for j ≥ 1;
- E on j = 1 + 3k from i = 2, with L starting from (5, 1 + 3k);
- Z on each set of indices i + j = c, made up to the largest firing i on it.

**The Z claim (Z starts at (2ⁿ, 1 + 3k) exactly when n ≥ 1 and k < 2ⁿ).**
- No failure on the 3,410 pairs (n, k) in the window at W = 1024, or on the 7,513 at W = 2048.
- No Z start anywhere else in the window.
- My region contains every rival, so every pair in the window is decided. The authors' check read only pairs whose rival lay inside their window.

**The rival argument, pressed by hand: correct.**
- Firings of (V, E → Z) are exactly the indices (2ⁿ, 1 + 3k) with n ≥ 1 and k ≥ 0:
  - V is made only at i = 2ⁿ, for every j ≥ 0;
  - E is made only on j = 1 + 3k, for i ≥ 2;
  - Z has only this meeting and no seed.
- Z advances (−1, 1), so each set i + j = c holds Z from its largest firing i downward. A firing is a start exactly when no firing with larger i shares its c.
- A rival (2^{n′}, 1 + 3k′) with n′ > n and k′ ≥ 0 needs 2^{n′} − 2ⁿ = 3(k − k′).
  - That forces n′ ≡ n (mod 2), so n′ ≥ n + 2.
  - Then 2^{n′} − 2ⁿ ≥ 3·2ⁿ, so a rival needs k ≥ 2ⁿ.
  - Conversely, when k ≥ 2ⁿ the firing (n + 2, k − 2ⁿ) exists.
- No hole: n′ = n + 1 fails mod 3, and larger n′ only widen the gap.

**Children and levels** (endless reading, children inside the window, W = 2048):
- E_k has its L child plus Z children at every 2ⁿ > k: 10 Z children for k = 0 and 4 for k = 100, matching #{n ≥ 1 : k < 2ⁿ < W} exactly.
- V_n has 2ⁿ Z children plus its R child; V_9 has 513.
- P has one E child for every k ≥ 1: 682.
- So every E stream is level 2, and P is level 3.

**Window counts** (the window's own closure):
- Z starts: 26, 28, 56, 116, 232 and 468 at W = 30, 32, 64, 128, 256 and 512, then 936 at W = 1024.
- E streams with at least four Z children: 4, 8, 16 and 32 at W = 64 to 512, then 64 at W = 1024.
- Both series are exactly as the advisor predicted.

**Sign.** Consistent: σ = j + γ, with γ = 0 on V, H, Q and L and γ = 1 on D, R, E, Z and P. I checked it on every meeting by hand and by 2-colouring.

**SAT = closure at W = 30**, on every block:

| Window | Stream | Middle | Inner |
|---|---:|---:|---:|
| [0, 30)² | 865 = 865 | 299 = 299 | 1,134 = 1,134 |
| [−4, 26)² (L, Z and R also run out of the window) | 814 = 814 | 232 = 232 | 973 = 973 |

## 4. The control (the counter replaced by a gun)

**The Z claim.** In the endless reading (W = 64, 256, 1024), a Z start lies at (2 + 4m, 1 + 3k) exactly when k < 4: no failure among 87,296 pairs at W = 1024, and no other Z start.

**Stronger than "finitely many".** In the endless medium, E_k with k ≥ 4 has no Z child at all, because the rival (m + 3, k − 4) always exists. Each E_k with k < 4 has a Z child at every V stream: 256 at W = 1024. The authors' "max 3" for E streams above k = 20 is a window effect: the last three V streams have their rivals outside the window.

**Levels.** Only E_0 to E_3 are sources. P has infinitely many E children but only four of them are level 2, so P is level 2, not 3. Each V stream has five children: four Z and its R.

**Window counts.** Exactly 4 E streams have at least four Z children, at every W from 30 to 1024.

**SAT = closure at W = 30** on every block: stream 1,273 = 1,273, middle 328 = 328, inner 1,289 = 1,289. The medium is signed.

**An exact link (an intuition that reduces to arithmetic).** The control meets L2 with equality.
- Label Z's sets of indices by c = i + j; then |det(d_Z, d_E)| = 1.
- E_k's Z children occupy c = 3 + 3k + 4m, which is residue 3, 2, 1 and 0 (mod 4) for k = 0, 1, 2, 3.
- So the four sources are four disjoint residue classes of modulus 4 that cover every c: 4 · 1/4 = 1. No fifth period-4 gun fits, which is why the control stops at four.
- The literature's matching form is disjoint residue classes, Σ 1/mᵢ ≤ 1 (Erdős's covering systems; exact covers in Mirsky–Newman). It is closer than the Kraft inequality.

## 5. The bounds

**L1 (at most one start per kind's indices {s + m·d_T}, hence linearly many starts in a window): holds as stated.**
- Each link T(s) → T(s + d_T), direct or through a middle block, puts T(s + d_T) in the closure whenever T(s) is in it. So the made m form an upward-closed subset of ℤ: none, all, or every m ≥ m₀. At most one m has an unmade predecessor.
- The same holds for the SAT-forbidden set even without a sign, because the link inclusion is local.
- **Counting.** Write d_T = g·(a, b) with (a, b) primitive. A W × W window, or any translate of it, meets at most g·((|a| + |b|)(W − 1) + 1) ≤ (|d_T,i| + |d_T,j|)·W sets of T-indices.
- **Checks.**
  - The count holds, by brute force, for ten directions including (2, 0), (2, 1) and (2, −2), at W = 5, 9 and 16 (`r_bounds.py`).
  - No set of indices ever held more than one start: in rung 3 up to W = 2048, and in 2,000 random media at two region sizes.
- **The gloss needs narrowing** (fix 2). Starts in [0, W)², endless reading (`out/counts.json`):

  | W | Rung 1 | Doubling | Rung-2 gun | Rung 3 | Control |
  |---:|---:|---:|---:|---:|---:|
  | 64 | 1 | 14 | 28 | 109 | 142 |
  | 256 | 1 | 18 | 104 | 401 | 558 |
  | 1024 | 1 | 22 | 412 | 1,557 | 2,222 |

  At W = 1024, L1's bound is 13,312 for rung 3 and 12,288 for the control. Rung 2 ranges from logarithmic counts (the doubling) to linear ones, and the control has more starts than rung 3. So a count cannot certify rung 3.

**L2 (densities of guns): holds, with its terms made precise.** Take guns that are streams of one direction w, each with children of one kind T that are eventually periodic along it, c_k children per p_k steps of w. Then Σ_k c_k/p_k ≤ |det(d_T, w)|.
- *Proof.*
  - Label T's indices by λ(x) = b·x_i − a·x_j; when d_T = g·(a, b), g sets of indices share each value of λ.
  - One step of w changes λ by det((a, b), w). So each gun's children fill an eventually periodic set of labels, of density c_k/(p_k·|det((a, b), w)|) out of g per value.
  - By L1, distinct guns' children lie in distinct sets of indices. Their labels all run off with the same sign, because the guns share w.
  - Disjoint subsets of ℤ that have natural densities have densities summing to at most 1. This holds for every finite subfamily, hence in the limit.
- So infinitely many guns with one w and one child kind need unbounded periods. By pigeonhole over finitely many kinds, this covers every infinite set of guns.
- The control attains the bound (point 4). Rung 3's E streams are not guns, so L2 does not apply to them.

**L3 (rung 3 needs a meeting with two made inputs): holds as stated.**
- *Reading.* "A seeded input" means an input on a stream that holds a seed block. Finitely many seed knots give finitely many such streams.
- *Proof.* Suppose every start-making firing has such an input. A non-seeded stream S then gets children only at firings whose other input lies on a seeded stream S′.
  - If S′ advances a direction not proportional to S's, the two share at most one index. That gives at most one child per meeting from each S′.
  - If S lies within the same arithmetic progression of indices as some S′, it can get infinitely many children. But only finitely many such S exist, at most g_T per kind per S′.
  - Seeded streams are finitely many.
  - So only finitely many streams are sources, only finitely many level-2 starts exist, and no stream is level 3.
- *Random census* (my generator, seed 20261210, 2,000 media). Each medium has 3 to 6 kinds with directions in [−2, 2]² or [−1, 1]², 2 to 6 meetings and 2 to 8 seeds; I closed it on regions of half-width 24 and 48.
  - 425 media meet L3's hypothesis.
  - In none does a non-seeded stream outside the seeded streams' progressions have more than (#seeded streams) × (#meetings) children.
  - At most 4 streams per medium exceed that cap. In the 10 media where the number rose from 24 to 48, it stays at 2 through half-width 192 (`out/bounds_follow.json`).
  - This is a weak search: only 77 media had a start-making firing with two made inputs.
- *The three media.* Rung 3 meets L3's requirement through (V, E → Z): V_n for n ≥ 1 and E_k for k ≥ 1 are not seeded. The rung-2 gun and the doubling have a seeded input in every firing.

## 6. Reading

**Beyond this construction?** Two arguments carry the claim further than the control does.

*Any two periodic families.* The control shows the claim for one substitution. More generally, take two periodic families of crossing streams feeding one product meeting, with any direction for the product. Their firings form a two-count arithmetic set, and every crossing stream except finitely many has all its firings covered. So only finitely many streams are sources.

*L4, a general form that follows from L1.* By hand and mine; the authors should check it.

> **L4.** In every medium of the class, suppose the made set (equivalently, the set of starts) is semilinear: a finite union of sets {a + Σ nᵢ pᵢ : nᵢ ≥ 0}, the literature's Presburger-definable sets. Then only finitely many streams are sources. So a made set with a level-3 stream is not semilinear.
>
> *Proof.*
> 1. A linear set with two independent periods has N² members in a window of size O(N), but L1 allows only O(N) starts there. So each infinite part of the starts lies in one arithmetic progression of indices, and the starts lie in finitely many progressions plus finitely many points.
> 2. A source's infinitely many children are starts at its own indices. If those indices lay in none of the progressions, the source could share at most one index with each, so it would have finitely many children. Each progression holds finitely many sets of indices per kind.
> 3. So there are finitely many sources, and a level-3 stream, which needs infinitely many level-2 starts, cannot exist.

What L4 shows, and what it does not:
- A source can have a repeating made set (the rung-2 gun). A source of sources cannot, in any medium of the class. What the seeds imply must stop repeating exactly at the step from level 2 to level 3.
- Non-repetition is not enough on its own: the doubling counter never repeats but has only two sources (H and D).
- L4 does **not** show that a separate part, such as a counter, is needed. "Needs a counter" stays a statement about this construction.

**New going up, or repetition?** Measured against lesson 12.3, it is neither the tower nor recursion (fix 3).
- No step carries one level to the next. Each level is a separate hand-built construction: a gun for level 2, then a counter plus a gun plus a product meeting for level 3. The reading of levels is uniform, but the media are not.
- Feedback occurs only in the second-level loops.
- What is new at level 3 is what a configuration makes. P makes streams that are sources, a fact held by the made set and by no smaller part of it. This realises the advisor's pigeonhole remark: with finitely many kinds, novelty can only be in what is made, not in kind.
- So "Not new in kind" and "what is new is the arithmetic" are fair.

**Words** (fix 1).
- **"Start" and "course"** are already glossary entries, with other meanings. Candidates: "first block" for start, and "link chain" or "a kind's indices" for course; choose with the advisor.
- **"Source"** is the growth records' name for a generator. Either declare this to be the made-set reading of the generator, with its own test, or choose another word.
- **"Level" and "rests on"** are new; add glossary lines.
- **"Rung"** collides with lesson 12.3's "Three rungs, kept apart"; use one word for one ladder.
- **Spatial and motion words:** "heights", "lowest", "beside", "returns", "zigzags", "reflections", "escape … forever" and "bullets" in the finding; "wall", "lane", "zigzags", "reflections", "lowest", "heights" and "breeder" in the instrument.
- **Order words:** "later firing", "later child", and "with nothing added after the seeds" (write "from the seeds alone").
- **No change needed:** no weighting words appear, and "gun" is marked as the literature's picture, which is fine once E streams stop being called guns.

## 7. Frozen predictions

| # | Prediction (credence) | Outcome |
|---|---|---|
| P1 | SAT = closure at W = 30 on every stream block, for rung 2, rung 3 and the control (0.95) | **Holds.** My own builder and SAT agree on every stream, middle and inner block in all three media. They also agree for rung 3 on the window [−4, 26)². |
| P2 | The referee's closure reproduces the Z claim to W = 1024 and the control's 4 (0.9) | **Holds.** The Z claim holds to W = 2048 in the endless reading (7,513 pairs, no failure), and the made set equals the hand description. The control gives 4 at every W from 30 to 1024; endless, exactly the E_k with k < 4, and no Z child at all for k ≥ 4. |
| P3 | L1 and L3 hold as stated (0.7) | **Holds.** Both are proved by hand above, and the census finds no violation. L1's gloss on counts needs narrowing (fix 2); the bound itself is exact as stated. |

## What I could not check

- **Design B** (the thread's first attempt that filled): `pilot/` is empty and its code is not in the record.
- **The advisor's level-4 sketch:** run neither by the study nor by me.
- **An endless-level certificate test** of the MEET-STREAMS referee's kind was not built for these media. I rely on the refereed exactness theorem. I checked its hypotheses by inspection: a sign; every stream a path; inner names private; seeds on stream blocks. Several meetings per block are independent, because a stream block's values are fixed by its status. I also rely on my window SAT checks.
- **L2, L3 and L4 are by hand** (L4 is mine). The census is a weak search: only 77 of its 2,000 media had firings with two made inputs.
- **Literature cited from memory:** covering systems (Erdős; Mirsky–Newman), Life breeders, Presburger-definable sets.
