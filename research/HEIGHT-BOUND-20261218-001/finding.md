# HEIGHT-BOUND-20261218-001: a height bound keeps every knot within a logarithm of the seed as size grows, under every draw tried but the uniform pair draw, which escapes its bounded form

**Result.**
- **Lemma H (proved).** Charge each birth to an earlier knot that held one of its two names; that knot and the newborn
  stay one holder step apart for good. Let C_n be n + 1 times the largest chance that one knot is charged for the next
  birth. Under any menu, draw and cap, a normalized potential over the charge tree is an exact martingale. So almost
  surely the charge tree's depth is at most e·C·ln n + O(1) whenever C_n ≤ C from some birth on. Each birth where the
  bound fails costs at most a constant.
- Every knot is then within that many holder steps of the seed. More than any power of r knots lie within r holder
  steps of every knot, so, as size grows without bound and almost surely, no fixed number of directions is possible in
  holder steps (nothing is settled at a fixed size, and bond distance is not compared). This is BOND-WIDTH-20261211-001's
  height argument, put in normalized form and checked for these menus.
- **Proved at every state** (C < 2 at every cap of three or more):
  - the flip menu alone, where every available name has a partner (N_p = L);
  - the blind draw;
  - the law's menu under the odd rule (N_p ≥ L − 2);
  - draws weighted by joint-state counts (within 33/32).
- **Proved wherever a condition holds, and the condition measured:**
  - **The law's menu under W_0** needs a full knot (N_p = L). On its own 16 samples (THIRD-KNOT's, extended exactly to
    25,600 births), every state from birth 16 on has two full knots, and C ≤ 1.08.
  - **Missing-word count weights** need an allowed share a < 1/2. Lemma 5.7 gives a ≤ 2^−7,367 on the blind tapes at
    25,600.
- **Measured only:**
  - **The arms:** three-name flips (FT and TF), the witness draw, cap four, and the menus without minimality.
  - **The counts:** N_p/n stays at 5.0 to 5.9. Its exponent from 400 births on is within 0.002 of 1 on the main arms
    (to 25,600) and within 0.006 on the scaffolds (to 6,400). C stays at 1.07 to 1.42.
  - **No proof from the menu alone is possible.** A legal history under FT and TF, the advisor's and checked here, has
    only 18 names with a partner after any number of births.
- **The uniform pair draw escapes the bound.** Under the frozen charge (a uniformly random end of the drawn pair), C_n
  grows like n^0.38 on both FTpair and TFpair to 25,600 births: one knot's share of allowed pairs grows like n^−0.62.
  - **The mechanism:** the heavy knot is recent (age 0.98n), at about half the charge tree's depth. Its names lie in a
    merged class whose names have the most partners: about 1,700 (FTpair) and 2,200 (TFpair) each at 25,600, median
    over samples, against a mean of 24.
  - **Two charge rules chosen after the data** (the end of smaller degree, the least-touched holder) still rise, like
    n^0.10. Eden growth on Z^5 rises like that at these sizes.
  - **Directly measured,** its knots stay as close to the seed as on the other arms: largest holder steps 12.9 and 10.6
    at 25,600, with increments per doubling flat.
- **Stop verdict, as the ticket states it:** the uniform pair draw is the arm that escapes. It is a lead for the bound,
  not for G1 (see "After the referee": its growth shows no concentration). Every other arm is closed as size grows:
  proved, or resting on a measured linear N_p (nearly linear on the witness draws, exponent 0.994).

Evidence class: proof (Lemma H; Propositions C and N where marked proved), computation (192 replayed or regrown tapes
from THREE-FLIP-20261218-001, 16 law samples extended from THIRD-KNOT-20261218-001, Eden controls, Lemma 5.7 on 16 blind
tapes, the advisor's history), one advisor consultation. Refereed: no Block, five narrowings folded in below.

## The setting

- **The variant law** (THIRD-KNOT-20261218-001) at a cap κ ≥ 2.
  - The seed is knot 0 on names 1..8. Birth k takes two distinct available names x, y and places knot k on x, y and
    six fresh names.
  - A name is available while it has fewer than κ holders and spent once it has κ. Holders are never removed.
  - κ = 3 is the variant studied, κ = 2 is the law, and κ ≥ 4 is a parameter (cap four was grown).
  - Nothing below uses the knots' rule except where a menu does.
- **The knot graph** G_n after n births joins two knots that hold a common name. That name then has two or more
  holders, and spent names count. One move in it is a **holder step** (glossary). THREE-FLIP's engine builds exactly
  this graph and only ever adds links (`research/THREE-FLIP-20261218-001/bench/engine3.py`, lines 149–154).
- **History and draw.** F_n is everything up to birth n. A *draw* is any conditional law of the next ordered pair given
  F_n, on the pairs the menu in force allows.
- **The charge rule** (a scaffold of the proof). Birth n+1 is charged to one knot π_{n+1} that held x or y before the
  birth. The choice may depend on F_n, on the drawn pair and on independent randomness.
  - The rule used throughout is the **first holder (origin) of the first name x**.
  - For the pair and blind draws, x is a uniformly random end of the drawn pair. This is the frozen reading: it is what
    the stored tapes record.
- **The charge tree.**
  - h(0) = 0 and h(n+1) = h(π_{n+1}) + 1; h*_n = max_{v ≤ n} h(v).
  - p_n(v) = P(π_{n+1} = v | F_n), and the **charge constant** is C_n = (n+1) max_v p_n(v).
  - **N_p** is the number of available names with a partner under the menu in force, **L** the number of available
    names, and A(v) the available names whose origin is v.

## Lemma H (the height bound) and its proof

**Fact 1 (the charge link persists).** For every m > n, knots n+1 and π_{n+1} are adjacent in G_m.

*Proof.* Let z be the name of the pair that π_{n+1} held. Knot n+1 holds z from its birth on, π_{n+1} held z before,
and holders are never removed. So both hold z in every later state. ∎

So every knot v is within h(v) holder steps of the seed in G_n, by following the charges. G_n is connected, and any
two of its knots are within 2h*_n holder steps. Later graphs, and their union, can only shorten these distances.

**Lemma H.** Fix θ > 1. Let S_n = Σ_{v ≤ n} θ^{h(v)} and R_n = (n+1) Σ_v p_n(v) θ^{h(v)} / S_n, so R_n ≤ C_n ≤ n + 1.
Then Z_n = S_n / Π_{j<n} (1 + θR_j/(j+1)) is a nonnegative martingale with Z_0 = 1. So Z* = sup_n Z_n is finite almost
surely, and P(Z* ≥ λ) ≤ 1/λ (the literature's Ville inequality). On that event, for every n,

  h*_n ≤ log_θ Z* + Σ_{j<n} log_θ(1 + θR_j/(j+1)) ≤ log_θ Z* + (θ/ln θ) · Σ_{j<n} R_j/(j+1).

*Proof.*
1. Birth n+1 adds θ^{h(π_{n+1})+1} to S, so E[S_{n+1} | F_n] = S_n + θ Σ_v p_n(v) θ^{h(v)} = S_n(1 + θR_n/(n+1)).
2. The normalizer Π_{j ≤ n}(1 + θR_j/(j+1)) is a function of F_n, so E[Z_{n+1} | F_n] = Z_n.
3. S_n is bounded by a deterministic number, since h(v) ≤ v, so Z_n is integrable.
4. A nonnegative martingale converges almost surely to a finite limit, so its supremum is finite.
5. Finally θ^{h*_n} ≤ S_n, and ln(1 + u) ≤ u. ∎

**Corollary H1 (bounded charge).** Suppose C_j ≤ C for every j from some m on; m may depend on the history.
- Then almost surely h*_n ≤ e·C·ln n + O_ω(1) (take θ = e, which minimizes θ/ln θ).
- A birth where the bound fails adds at most log_θ(1 + θ), which is ln(1 + e) ≈ 1.31 at θ = e. So K_n such births add
  at most 1.31 K_n, and K_n = O(log n) keeps h*_n = O(log n).
- The constant e·C is an upper bound. It is sharp only at C = 1, the literature's uniform random recursive tree, whose
  height is e ln n. With parents drawn uniformly among the newest (n+1)/C knots, the height is about 2C ln n for large
  C (the advisor, by hand).

**Corollary H2 (slowly growing charge).** If Σ_{j<n} C_j/(j+1) = n^{o(1)}, then h*_n = n^{o(1)} almost surely. For
example, C_j growing like (log j)^a gives h*_n = O((log n)^{a+1}). The weaker hypothesis on R_j suffices too.

**Corollary H3 (no fixed number of directions).** Suppose h*_n = n^{o(1)}. Then for every knot u, every D and every A,
more than A·r^D knots lie within r holder steps of u in the union of the knot graphs, for all large r.
- Under Corollary H1 the count is exponential, with a random multiplicative constant: at least
  e^{−K_ω/(eC)}·exp(r/(eC)) from the seed, and the same from u with r reduced by h(u).
- Under Corollary H2 alone it is faster than every power of r but can be slower than exponential, for instance
  exp(c·r^{1/(a+1)}).

*Proof.* For n ≥ u, all n+1 knots of the prefix lie within h(u) + h*_n holder steps of u in G_n, hence in the union.
Suppose at most A·r^D knots lay within r for arbitrarily large r. Then taking n + 1 > A·r^D would force
h(u) + h*_n > r, that is h*_n ≥ (n/A)^{1/D} − h(u) along a sequence of n, against h*_n = n^{o(1)}. ∎

**The lower side.** Each knot holds eight names and each name has at most κ holders. So a knot has at most 8(κ − 1)
neighbours, and h*_n ≥ (largest holder steps from the seed) ≥ log(n+1)/log(8κ). With bounded charge, the largest
number of holder steps from the seed is therefore of the order of log n.

**What a fixed number of directions would need.** It would need the charge to concentrate:
Σ_{j<n} R_j/(j+1) ≥ n^{1/D − o(1)} along the history. Under the named draw C_n ≤ 8(n+1)/N_p. So N_p ≥ c·n^{1−δ} for
all large n gives h*_n = O(n^δ/δ), which excludes every D < 1/δ.

### BOND-WIDTH's argument, checked in this setting

BOND-WIDTH-20261211-001 (`research/BOND-WIDTH-20261211-001/balls/proof.md`, "Paying for the height of a prefix" and
"Eight places") proved this kind of height bound at cap two, at six and eight places under the odd rule, for uniform
first names and uniform pairs. Its three ingredients, read here:

1. **The charge link persists in the knot graph.** There, a birth is charged to one maker of its inputs, and the
   history keeps both input incidences.
   - Here the knot graph counts every name with two or more holders, spent names included, so a link once made is
     never lost (Fact 1).
   - Read on available names only, the graph would lose links as names are spent, and the argument would fail.
     THREE-FLIP's engine and the glossary's holder step both count every shared name.
2. **Births on two names of one knot.** The charge tree gives each birth one charged knot.
   - So a birth on two names of one knot is charged once. This includes an F birth on two own names, a doubled link.
     p_n(v) counts the birth once, whether one or both of its names belong to v.
   - A knot holds exactly eight names. So at most eight available names have it as origin (six for a born knot),
     and the same holds for any rule that designates one holder per name.
3. **Exceptional births.**
   - **BOND-WIDTH's device.** It divides S by 3^{K_n} for a designated kind of exceptional birth. For an eventual random
     constant, it starts at a deterministic m and freezes the process before the first state that violates the bound.
   - **Here, none of this is needed.** The martingale is exact for any R_n known after n births. A birth where the bound
     fails costs at most log_θ(1 + θ). The hypothesis may be checked along the realized history.
   - **The exceptional births, arm by arm:**
     - under the named and witness draws, none once N_p ≥ c(n+1); before that, finitely many early births, where C_j
       can reach j + 1;
     - under the law's menu with W_0, the births from states with no full knot;
     - under count weights, the births from states with a ≥ 1/2;
     - under the pair draws, see below.

**What this adds to BOND-WIDTH:**
- the cap-three variant and its menus: the flip menu, three-name flips, the law's menu with a third holder, and the
  menus without minimality;
- the named, witness, pair and count-weighted draws, with the charge constant arm by arm;
- the history that shows no menu-only bound on N_p exists under FT and TF;
- the escape of the uniform pair draw.

The normalized form itself is the literature's standard device for the heights of random trees (Devroye's
branching-process method), not new. It lets a hypothesis hold only from a random birth on, fail at a few births, or
grow slowly.

## The charge constant, draw by draw (Proposition C)

**Counts at cap κ.** Over all names, the holders minus one sum to 2n, and a spent name contributes κ − 1. So the spent
names number at most 2n/(κ−1), and L_n = 8 + 6n − (spent names) ≥ 8 + 6n − 2n/(κ−1). That is L_n ≥ 5n + 8 at
κ = 3 and L_n = 4n + 8 at κ = 2.

With π the origin of the first name, or of a uniformly random end:
- **(a) Named draw, and the witness draw** (its first stage is the same). `engine3.py` 381–405 draws a uniform
  available name and retries until it has a partner. So p_n(v) = |A(v) ∩ partnered| / N_p ≤ 8/N_p, and
  C_n ≤ 8(n+1)/N_p. The partner stage does not enter.
- **(b) Blind draw.** The first name is uniform over all available names, so C_n ≤ 8(n+1)/L_n < 8/5 at κ = 3.
  **Proved.**
- **(c) Pair draw** (uniform over the M allowed unordered pairs). p_n(v) = Σ_{x ∈ A(v)} deg(x)/(2M), where deg is a
  name's number of partners.
  - A name with many partners carries many pairs, so no count of names bounds this.
  - Two rules chosen after the data:
    - the end of smaller degree, ties split: p_n(v) = Σ_{x ∈ A(v)} c(x)/M, with c(x) = #{y ~ x : deg y > deg x} +
      ½#{y ~ x : deg y = deg x};
    - the least-touched holder among the holders of both names, a knot's touch being the summed degree of the
      available names it holds.
- **(d) Pairs weighted within a factor ρ, over all pairs of available names** (π the origin of a uniformly random end).
  Each pair has chance at most ρ/C(L, 2), and Σ_pairs |pair ∩ A(v)| = |A(v)|(L − 1). So p_n(v) ≤ ρ|A(v)|/L ≤ 8ρ/L,
  and C_n < 8ρ/5 at κ = 3.
  - **Joint-state counts** (the paper's Proposition 3.5, the law's rule at any cap): every pair within ρ = 33/32 at
    every state. **Proved**: C_n < 1.65.
  - **Missing-word counts** (Proposition 5.6): at a state with allowed share a < 1/2, every pair may meet and
    ρ = (1 − a)/(1 − 2a). **Proved at every such state.** Lemma 5.7 bounds a from above.
    - The share returns above 1/2 whenever c = 1, that is when no name is held twice and the spent names' holder
      sets are independent (Lemma 5.1).
    - So births from such states are the exceptional ones. No count-weighted growth was run.

## Names with a partner (Proposition N)

- **(i) The flip menu alone** (F, under the odd rule, on its own histories from the seed, any cap κ ≥ 3): N_p = L, so
  C_n < 8/5 at cap three. **Proved.**
  - *Proof.* By Theorem 6.3's invariants I1 and I2 (the paper; FLIP-MENU's F2), the classes of equal syndrome are the
    own names of one knot and the taken pairs. Each taken pair is a class of exactly two available names.
  - A legal pair is two own names of one knot or a taken pair, so every knot's number of own names stays even (eight,
    then six, four, two, none). No knot ever has exactly one own name, and every available name has a partner. ∎
  - Measured: N_p = L at all 48 checkpoints compared on the 16 F tapes. The martingale check below rebuilds N_p from
    this count at every birth, and it agrees with the replayed classes 48 of 48 times.
- **(ii) F or T** (FT; any cap κ ≥ 3): N_p = L − Z_n − U_n, with Z_n the closed names (class 0) and U_n the open names
  without a partner. Also N_p ≥ 3n + 7 − Z_n.
  - *Proof of the bound.* Two own names of one knot have equal holder vectors, hence one class. When it is nonzero,
    they meet under F. There are at least 4n + 8 own names (eight at the seed, six made and at most two taken per
    birth), and at most n + 1 knots have exactly one. ∎
  - So C_n is bounded if the closed names stay below (3 − c)n.
  - **No such bound holds for every history** (the advisor's construction; checked here,
    [`bench/advisor_history.py`](bench/advisor_history.py), [`bench/out/advisor_history.txt`](bench/out/advisor_history.txt)):
    1. an F birth on seed names 1 and 2;
    2. R births of three-name flips that move one name held twice around three classes;
    3. a three-name flip spending name 2 and the moving name, which closes one class and merges the other two;
    4. an F birth and two three-name flips that close the merged class.
  - Every birth is legal under FT, and under TF, whose two F births fall where T is empty. At R = 3, 20, 200 and
    2,000 (up to 2,005 births) the end state has 5n − 10 closed names and N_p = 18, all 153 allowed pairs on three
    knots.
  - Under the named draw this history has positive chance, so N_p under FT and TF is a property of the draw's
    weighting, not of the menu. **Measured, not provable from the menu.**
- **(iii) The law's menu (L1) under the odd rule** (any cap, any history): N_p ≥ L − 2, so C_n < 8/5 at κ = 3.
  **Proved.**
  - *Proof.* By Proposition 5.4, with two or more checks every pair may meet. With one check, x and y may meet exactly
    when the check holds them equally often. So the names fall into two parts within which every pair may meet, and at
    most one name in each part lacks a partner. ∎
  - L2 allows every pair L1 allows (Proposition 4.1), so the bound holds under L2 too.
- **(iv) The law's menu (L1) under W_0** (cap κ ≥ 3, histories): at a state with a full knot and L ≥ 10, N_p = L.
  - *Proof.* Use the first clause of Lemma 5.2, which needs no history: a full knot holding both names or neither lets
    them meet. Its eight names meet one another, and the other L − 8 ≥ 2 names meet one another. ∎
  - With two full knots, or two independent checks on rich knots, the menu is complete and the named draw is the blind
    draw (Corollary 5.5). **Proved at every state with a full knot.**
  - Births from states with none are the exceptional ones. Their number is measured on the law's own samples (below),
    not proved.
  - The advisor's drift sketch: while a full knot exists, the newborn is full with chance at least 0.44 − O(1/n), and
    a full knot stops being full with chance O(1/n) per birth. It does not cover the return from a state with no full
    knot.
- **(v) T alone** (TF), **the witness draw**, **cap four**, and **the menus without minimality** (FTn, TnF): no bound;
  measured. (ii)'s history covers TF.

## Arm by arm: what is proved and what is measured

| Arm (draw, cap) | Charge constant | What is proved | What is measured (16 tapes) | Verdict |
| --- | --- | --- | --- | --- |
| F alone (named, 3) | C ≤ 8(n+1)/L < 8/5 | N_p = L at every state | C ≤ 1.084; N_p = L at every checkpoint | **Closed at every size, proved** |
| Blind draw (3) | C ≤ 8(n+1)/L < 8/5 | At every state | C ≤ 1.079 | **Closed, proved** |
| Law's menu, odd rule (named, any cap) | C ≤ 8(n+1)/(L−2) | N_p ≥ L − 2 at every state | — | **Closed, proved** |
| Law's menu, W_0 (named, 3) | C ≤ 8(n+1)/L where a full knot exists | N_p = L at those states | Own 16 samples to 25,600: two full knots at every state from birth 16 on; C ≤ 1.080 | **Closed, proved where certified; the certification measured** |
| Joint-state weights (law's rule, any cap) | C < 1.65 | At every state | (not grown) | **Closed, proved** |
| Missing-word weights | C < 8ρ/5 where a < 1/2 | At those states | a ≤ 2^−7,367 on blind tapes at 25,600 (not grown) | **Closed where a < 1/2; the condition measured on a stand-in** |
| FT (named, 3) | C ≤ 8(n+1)/N_p | N_p = L − Z − U; no menu-only bound | N_p/n 5.497 at 25,600; exponent 0.999 [0.998, 1.000]; C ≤ 1.099 | **Closed, resting on measured N_p** |
| TF (named, 3) | same | none | N_p/n 5.458; exponent 0.999 [0.998, 1.001]; C ≤ 1.114 | **Closed, resting on measured N_p** |
| FTw, TFw (witness, 3) | same | none | to 6,400: N_p/n 5.24, 5.07; C ≤ 1.165, 1.300; closed share rising (FTw 0.20n → 0.29n), exponent 0.994 [0.992, 0.997] | **Closed at these sizes; a slow trend** |
| FTcap4, TFcap4 (named, 4) | same | none | to 6,400: N_p/n 5.86, 5.00; C ≤ 1.197, 1.421 | **Closed, resting on measured N_p** |
| FTn, TnF (named, 3; separate menus) | same | none | to 6,400: N_p/n 5.63; C ≤ 1.072, 1.247 | **Closed, resting on measured N_p** |
| FTpair, TFpair (uniform pair, 3) | C = (n+1) max_v Σ_{A(v)} deg/(2M) | none | Frozen rule: C 53.8 and 68.5 at 25,600, exponent 0.38 [0.32, 0.45] and 0.38 [0.31, 0.46] | **Escapes the bound: a lead** |

The 16-tape intervals are the mean ± 2 standard errors of the per-tape least-squares slopes of log N_p (or log C)
against log n, from 400 births on.

## The measurements

Files: [`bench/out/summary.json`](bench/out/summary.json) and [`bench/out/report.md`](bench/out/report.md)
(`bench/summarize.py`), from [`bench/out/tape/`](bench/out/tape/) (`bench/hb_tape.py`).

**The engine and the checks.**
- **The tapes.** Every stored tape of THREE-FLIP-20261218-001 was replayed through its engine, imported read-only. The
  origin of every first name was checked against the tape.
- **The partner counts.** Names with a partner were found with a random linear 64-bit fingerprint of the class keys.
  Linearity means no true pair is missed, and every fingerprint hit was then verified on the exact keys: 0 false hits
  in all checkpoints. N_p equals THREE-FLIP's stored "with a partner" column at all 336 comparisons (at 400, 1,600 and 6,400 births, on
  the seven arms with stored columns).
- **The pair tapes** were regrown from 6,400 to 25,600 births with THREE-FLIP's own draws and seeds
  ([`bench/regrow.py`](bench/regrow.py)). All 32 reproduced the stored 6,400 births pair for pair.

### Names with a partner and the charge constant

| Arm | births | N_p/n at 400 | 1,600 | 6,400 | 25,600 | least N_p/(n+1) from 400 | largest C from 400 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FT | 25,600 | 5.525 | 5.502 | 5.495 | 5.497 | 5.461 | 1.099 |
| TF | 25,600 | 5.469 | 5.466 | 5.463 | 5.458 | 5.388 | 1.114 |
| F | 25,600 | 5.607 | 5.584 | 5.583 | 5.581 | 5.536 | 1.084 |
| blind | 25,600 | 5.604 | 5.587 | 5.585 | 5.584 | 5.561 | 1.079 |
| FTw | 6,400 | 5.327 | 5.268 | 5.243 | — | 5.149 | 1.165 |
| TFw | 6,400 | 5.133 | 5.058 | 5.069 | — | 4.614 | 1.300 |
| FTcap4 | 6,400 | 5.875 | 5.863 | 5.859 | — | 5.820 | 1.197 |
| TFcap4 | 6,400 | 5.031 | 5.007 | 5.002 | — | 4.677 | 1.421 |
| FTn | 6,400 | 5.638 | 5.622 | 5.627 | — | 5.596 | 1.072 |
| TnF | 6,400 | 5.638 | 5.629 | 5.627 | — | 5.593 | 1.247 |

The N_p/n columns are medians over 16 tapes; the last two columns are the extreme tape.
- **Closed names** stay at 0.11n to 0.12n on FT and TF from 1,600 to 25,600. So the reduction (ii) has a margin of
  2.9n, and N_p/L is 0.98.
- **The witness draws** close more: the closed share rises from 0.20n to 0.29n (FTw) and from 0.27n to 0.34n (TFw)
  between 200 and 6,400 births. Their N_p exponent is 0.994 [0.992, 0.997] and 0.996 [0.990, 1.003], and C rises from
  1.12 to 1.14.
  - Read as a power, that would exclude every D < 1/0.006 ≈ 170.
  - Read as a closed share growing like log n, the decline would take hundreds of doublings to matter.
  - Neither reading is settled at 6,400 births.
- **Cap four** closes almost nothing (0.006n to 0.008n).

### The uniform pair draw

| Arm | Rule | C at 400 | 1,600 | 6,400 | 25,600 | exponent from 400 |
| --- | --- | --- | --- | --- | --- | --- |
| FTpair | random end (frozen) | 9.2 | 22.1 | 33.7 | 53.8 | 0.383 [0.318, 0.449] |
| FTpair | smaller degree (post hoc) | 2.65 | 3.14 | 3.62 | 4.34 | 0.106 [0.093, 0.118] |
| FTpair | least-touched holder (post hoc) | 2.80 | 3.34 | 3.68 | 4.19 | 0.096 [0.083, 0.109] |
| TFpair | random end (frozen) | 12.0 | 24.1 | 48.4 | 68.5 | 0.381 [0.305, 0.458] |
| TFpair | smaller degree (post hoc) | 2.65 | 3.32 | 3.95 | 4.17 | 0.103 [0.091, 0.115] |
| TFpair | least-touched holder (post hoc) | 2.68 | 3.09 | 3.93 | 4.24 | 0.116 [0.107, 0.124] |

Values are medians over 16 tapes, and the exponents are 16-tape means ± 2 standard errors.
- **The menu is sparse.** M is about 69n allowed pairs (mean degree 24), and N_p is still 5.5n.
- **But it is uneven.** The largest number of partners of one name grows from 744 (1,600) to 1,702 (25,600), median
  over tapes.
- **The knot carrying the largest share.**
  - It is recent: age 0.92n at 1,600 and 0.98n at 25,600.
  - Its names lie in a merged class that keeps receiving the fresh names of new knots. This is Lemma T1's case 2: a
    birth spending a name held twice puts its six fresh names into that name's class.
  - It sits at about half the charge tree's depth (0.45 to 0.61 of h*, median over tapes).
- **The weighted constant R** (θ = 2, frozen rule) stays at 0.95 to 1.00 (exponent 0.007 [−0.006, 0.020] and 0.001
  [−0.011, 0.013]). As the advisor showed, a flat R checks the conclusion (the potential grows like a power of n) and
  does not support the hypothesis.
- The **touching share** (pairs with at least one end among the knot's names) grows like the frozen C.
- **No rule is provably bounded.** At the end of (ii)'s history every holder rule charges some knot at least a third.
  The least-touched rule bounds the best constant at a state from above, and an exact max-flow was not computed.

### Depth of the charge tree and holder steps from the seed (the direct check)

| Arm | h*, means at 100 → 25,600 (×2) | h* per doubling | Largest holder steps from the seed | Per doubling | h*/ln n at the end |
| --- | --- | --- | --- | --- | --- |
| FT | 8.3 → 23.0 | 1.6 to 2.3 | 6.3 → 16.4 | 1.1 to 1.4 | 2.17 [2.07, 2.76] |
| TF | 8.3 → 23.5 | 1.5 to 2.5 | 5.3 → 13.7 | 0.8 to 1.4 | 2.27 |
| F | 8.6 → 22.7 | 1.5 to 2.3 | 8.6 → 22.7 (equal) | 1.5 to 2.3 | 2.22 |
| blind | 8.1 → 22.2 | 1.4 to 2.1 | 4.2 → 8.0 | 0.1 to 0.8 | 2.17 |
| FTpair | 7.7 → 20.8 | 1.1 to 2.1 | 5.3 → 12.9 | 0.8 to 1.2 | 2.07 |
| TFpair | 7.3 → 20.6 | 1.3 to 2.0 | 4.5 → 10.6 | 0.6 to 0.9 | 2.02 |
| law's menu, W_0 (own samples) | 22.5 at 25,600 | — | 8 at 25,600 | — | 2.22 |

- **The scaffolds to 6,400** (h* and largest holder steps from the seed at 6,400): FTw 20.3 and 12.7; TFw 19.8 and
  11.2; FTcap4 17.9 and 14.0; TFcap4 20.2 and 12.7; FTn 19.6 and 9.1; TnF 18.6 and 9.0.
- **Against the bound.** e·C·ln n at C = 1.1 and n = 25,600 is 30.4. Every measured h* on the arms with bounded C lies
  below e·C·ln n. The realized bound Σ_{j<n} log_θ(1 + θR_j/(j+1)) exceeds h* on every tape of every arm (by at least
  1.7 at θ = 2, without log_θ Z*).
- **What the direct check can show.** As THREE-FLIP found for the increments, flat increments of depth per doubling
  cannot tell a logarithm from five or more directions at these sizes. Eden h* exponents at these sizes are 0.15 to 0.22
  for Z^4 to Z^8, and FT's h* from 400 births on also reads 0.16. The check confirms the conclusion's form; it is not evidence for the
  hypothesis.

### The law's own samples, the count bound, and the martingale check

- **The law's menu under W_0** ([`bench/law_extend.py`](bench/law_extend.py), [`bench/out/law/`](bench/out/law/)).
  - THIRD-KNOT's 16 samples of the law's menu are certified by its Lemma A (two full knots) or Lemma B, with the exact
    menu otherwise (`THIRD-KNOT-20261218-001/bench/out/growB/`). They were replayed and continued from 100 to 25,600
    births with the complete-menu draw.
  - The continuation is exact in law: at a certified state the named draw is a uniform name and a uniform other
    name.
  - States with fewer than two full knots: 0 to 6 per sample, all at births 2 to 15, inside THIRD-KNOT's certified
    range (35 in all; THIRD-KNOT's own count is 34 by Lemma B and one by the exact menu). None from birth 16 to
    25,600 on any sample.
  - Full knots at 25,600: 0.31n. C ≤ 1.080. h* is 20 to 25, and the largest holder steps from the seed are 8.
- **Lemma 5.7 on the blind tapes** ([`bench/lemma57.py`](bench/lemma57.py), [`bench/out/lemma57/`](bench/out/lemma57/)).
  - The least of the bound over R = {v : o_v ≥ t}, t = 2..6, gives log2 a ≤ −22.2, −107, −444, −1,815 and −7,367 at
    100, 400, 1,600, 6,400 and 25,600 births (the largest over 16 tapes).
  - Where blind growth goes, missing-word count weights are equal to within 2^−7,000.
  - The count-weighted growth itself was not run. Its weighting is within ρ of the blind draw's at each such state,
    but that does not carry an almost-sure statement over to it.
- **The martingale check** (the advisor's cheap test; [`bench/zcheck.py`](bench/zcheck.py)).
  - E[Z_n] = 1 exactly. On the blind and F tapes p_n is cheap at every birth, so Z_n was computed exactly.
  - Over 16 tapes the mean of Z_n at θ = 2 is 0.65 to 0.78 (blind) and 0.85 to 1.23 (F) from 100 to 25,600 births.
    The medians are 0.43 to 0.63, the largest values reach 4.5 (blind) and 9.1 (F), and there is no drift in n.
  - That is what a positive martingale with mean 1 and a long upper tail gives. A misread p_n would make Z_n drift
    like a power of n.

### A control: the charge constant where a front exists

THREE-FLIP's Eden rule on the literature's drawn grid Z^D grows a front ([`bench/eden_charge.py`](bench/eden_charge.py),
4 seeds each, to 25,600 sites). Each new site is charged to the site it was reached from.

| D | C at 400 | C at 6,400 | C at 25,600 | exponent of C | exponent of R | exponent of h* |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 8.06 | 29.6 | 56.6 | 0.474 | 0.472 | 0.459 |
| 3 | 2.70 | 5.97 | 8.83 | 0.287 | 0.244 | 0.301 |
| 4 | 1.78 | 2.77 | 3.66 | 0.175 | 0.155 | 0.217 |
| 5 | 1.42 | 1.88 | 2.25 | 0.110 | 0.087 | 0.175 |
| 6 | 1.27 | 1.50 | 1.69 | 0.069 | 0.049 | 0.170 |
| 8 | 1.13 | 1.21 | 1.27 | 0.026 | 0.018 | 0.147 |

- **The lemma's hypothesis fails where it must.** C grows toward n^{1/D}, more slowly at these sizes as D grows.
- **The hypothesis resolves further than the increments.** C still rises measurably on Z^8 (exponent 0.026), where
  the increments and h* no longer separate.
- **Against the arms.** The named and blind arms' C exponents (0.0001 to 0.0005, intervals touching 0) lie below
  Z^8's. The witness draws' (0.003 to 0.005) lie below it too. The pair draws' frozen 0.38 lies between Z^2 and Z^3,
  and their post-hoc 0.10 near Z^5.

## The advisor

Consulted once before calling the lemma proved (Opus 5.5 at max effort, standing in for Fable 5.2; question and answer
in `/tmp/advisor/20261218T133753Z-height-bound.*`; its hivemind entry was committed by the advisor tool).

**It found:**
- no counterexample to Steps 1–2, the persistence and the lemma (the martingale, the pathwise reading, the 1.31 cost
  per exceptional birth), nor to Proposition N (i) or (iii);
- that (ii) fails as a route: the history above.

**Adopted:**
1. The constant in the count of knots within r holder steps is multiplicative, and e·C is called sharp only at C = 1.
2. Corollary H2 gives growth faster than every power, not exponential growth.
3. A flat R checks the conclusion. It is reported as such, and it does not count for the hypothesis.
4. The cheap test E[Z_n] = 1 was run, as above.
5. The result is stated for step balls only (G1's bond balls are not compared at three holders), and the hyperbolic
   reading as below.
6. The (ii) history was built and checked with the engine, and the split N_p = L − Z − U is used. Its suggested
   route, expected closings bounded through the largest number of two-holder names in one class, was not pursued
   (direction 3).
7. The law's samples: THIRD-KNOT's own samples were extended in place of the blind proxy, which is the law's sample
   only up to its first uncertified state.
8. **The pair draws: the verdict uses the frozen rule.** The smaller-degree and least-touched rules came after the
   data and cannot undo it. They are reported as post hoc. One defect it found in `bench/hb_tape.py` was adopted: the
   fields `R2_mindeg` and `R2_leastload` weight those rules' charges by the first-name tree's depths, so they are not
   the lemma's R for their rules. They are not reported, and the raw outputs still hold them.
9. The heavy knot's age and depth were measured. The absorbing class's lifetime was not tracked (direction 1).
10. The per-tape slopes are given with 16-tape intervals.
11. The referee's points, in short:
    - the quantifier: what is proved and what is measured are split throughout;
    - the claim names the draw: the flip menu with a draw that always takes two names of the newest knot grows a
      doubled chain, of linear depth (BOND-WIDTH, "Growth from younger knots");
    - count weights: births from states with a ≥ 1/2 are exceptional;
    - novelty: the normalized form is cited as standard.

## The stop verdict, as stated in the ticket

The ticket: "The charge bound holds on every arm (proved, or its hypothesis measured linear on every arm): close the
table-reading family for G1 at every size. Or some arm's largest charge share grows faster than 1/n: that arm is a
lead."

**The second branch fires for the uniform pair draw.** Under the frozen charge, its largest charge share times n grows
like n^0.38 on both pair arms, with intervals well clear of 0. That arm is the lead, and the bound does not reach it.

**The first branch holds for every other arm:**
- proved for the flip menu, the blind draw, the law's menu under the odd rule and the joint-state weights;
- proved where certified for the law's menu under W_0 and the missing-word weights;
- measured linear for three-name flips (FT, TF), cap four and the menus without minimality.

The witness draws are bounded at these sizes but drift slowly: their C exponent is 0.0048 [0.0027, 0.0069] on FTw. By
the letter of the ticket that is "faster than 1/n". It is five times slower than Eden on Z^8's and would exclude every
D below about 145 if it continued as a power. I read it as bounded with a trend to watch, not as a lead.

Note: an interval of an exponent above zero alone shows no growth here: on F and blind, where the bound is proved, the
R exponents are 0.0009 [0.0003, 0.0014] and 0.0006 [0.0001, 0.0010] (the advisor at the close, from `summary.json`).

So the table-reading family for G1 is closed as size grows for every draw tried except the uniform pair draw. "Closed"
means proved for four arms, and resting on a measured linear count for the rest. The pair draw stays where THREE-FLIP
left it: no D ≤ 4 at these sizes.

## Scaffolds: about the model or about a scaffold

- **The charge rule** (a scaffold of the proof: the origin of the first name).
  - Lemma H holds for every rule that picks a holder of one of the two names. The conclusion it gives, holder steps
    from the seed, does not depend on the rule, since every rule's depth bounds the same distance. The rule matters
    only for whether the hypothesis can be checked.
  - Varied: for the pair draws, two further rules. Both still rise, so the pair draw's escape is not about the frozen
    rule alone.
  - **The conclusion is about the model, and the hypothesis is about the rule.**
- **The draw** (the named draw is A692).
  - Each draw has its own hypothesis. The conclusion "no fixed number of directions at any size" holds for every draw
    tried but the uniform pair draw: proved for the blind draw and the joint-state weights, measured for the named and
    witness draws.
  - So the conclusion is **about the model for the draws that pick a name first or weigh pairs nearly evenly, and fails
    to reach the draw that weighs names by their number of partners.**
- **The cap** (three, A690; four tested).
  - The counts L ≥ 8 + 6n − 2n/(κ−1) and the eight names per knot hold at every cap. So the proved arms are proved at
    every cap of three or more; the blind draw and the law's menu under the odd rule at cap two as well.
  - Cap four is measured. **About the model** within the variant family.
- **The menu** (the flip menu A689, three-name flips A696, the law's menu L1 A694, the menus without minimality): each
  arm's statement is about its menu. The lemma needs no menu.
- **The rule of the knots** (the odd rule A691 for F and T; W_0 for the law's menu) enters only through Theorem 6.3,
  Proposition 5.4 and Lemma 5.2.
- **Holder steps as G1's spacing.** G1's first benchmark is stated in step balls. G1 defines spacing by bond distance,
  read from the allowed states, and the bond comparison is proved only at two holders (BOND-WIDTH). An upper comparison
  at three holders, bond distance at most A·(holder steps) + B, would carry every conclusion here over to bond balls.
  It is not proved here.
- **Proposed register entries** (not added; this study writes only in its folder):
  - **Scaffold: "Charge each birth to the first holder of its first name (the charge rule)".** The challenge is a rule
    that keeps the charge bounded where this one does not; on the pair draws two such rules were tried and both
    still rise.
  - **Assumption: "Names with a partner stay linear in the births at every size on the named-draw arms of three-name
    flips".** It is held because of the measured flat counts and the 2.9n margin of the reduction to closed names. The
    closure of FT, TF, cap four and the menus without minimality at every size rests on it. Challenge: a measured fall
    at larger sizes; the (ii) history shows it is not a property of the menu.
  - **Assumption: "The law's own samples stay certified (two full knots) at every size".** The closure of the law's
    menu under W_0 at every size rests on it. Challenge: a state without a full knot after the first births.

## What it means for G1

G1 asks for space from a law. Its first benchmark asks for step balls compatible with fourth-power growth: about r^4
knots within r holder steps (the literature's dimension four).

Every menu read from the table that the program tried lets the next birth start at any of about 5.5 names per knot,
and no knot gets much more than its share of the chance. A proved argument turns that into a statement for all large sizes, almost surely:
- every knot stays within a logarithm of the seed;
- the knots within r holder steps grow exponentially;
- so no fixed number of directions is possible, four or forty.

THREE-FLIP could exclude only four or fewer directions at the sizes run. The bound excludes them all as size grows, in
holder steps:
- **proved** for the flip menu, the blind draw, the law's menu under the odd rule and the joint-state weights;
- **resting on a count measured flat to 25,600 births** for three-name flips and the other draws that pick a name
  first. No argument from the menu alone can prove that count, since a legal history can leave 18 names that can
  start the next birth.

**The one escape is the uniform draw over allowed pairs,** and it escapes only the bounded form of the hypothesis. It
favours names with many partners, so one knot's charge share times n rises under every charge rule (the referee's
max-flow). But the rise is slow (compatible with a logarithm, which Corollary H2 would still cover), and nothing measured
shows its births concentrating: R stays flat near 1, half the chance lies on 20 to 25% of the names, and its knots stay
as close to the seed as on the other arms. It is open for the method, not a lead for G1.

**The owner's hyperbolic reading** asks for at least exponential step balls together with one end. The bound supplies
the first part wherever the charge is bounded, and says nothing about ends, which stay undecided for three-name flips
(THREE-FLIP). The flip menu alone grows a tree of hanks (Corollary 6.4), which is not that topology.

All of this is in holder steps, not yet in bond distance.

## Intuition (not evidence)

- **A space needs its births to concentrate.** What a fixed number of directions needs is that R rise (the charge favour
  the deepest knots), not merely that C rise: the pair draw has a rising C while half its chance lies on 20 to 25% of
  the names. R rises where births gather on a vanishing share of names, as Eden growth on Z^D gathers them at its growth front (the literature's word) of about n^{(D−1)/D} sites.
  - There C grows toward n^{1/D}, and the depth like n^{1/D} (the control above).
  - The table-reading menus under the named-type draws spread the next birth over a fixed share of all names, at
    knots of all ages (THREE-FLIP: the older half supplies half the taken names). That is the plain reason they cannot
    grow a fixed number of directions as size grows.
  - The uniform pair draw escapes the bounded form, but its R stays flat, so it shows no concentration.
  - The only law on record whose births concentrate on o(n) names is the rough weave: its selvage holds about √n names,
    and it has its own obstruction (SELVAGE-WALK).
  - Cheapest test, for any new law: measure C_n before growing it far.
- **The literature's random recursive tree.**
  - With C = 1 the bound reads h* ≤ (e + o(1)) ln n, and e ln n is the exact height of random recursive trees
    (Devroye 1987, Pittel 1994). Z_n is that process's normalized profile sum (the literature's additive martingale of a
    branching random walk).
  - The named arms have C ≈ 1.09 and a measured h* of about 2.2 ln n, below e·C·ln n ≈ 2.97 ln n. Their charge decays
    with age, since old knots keep fewer own names (THREE-FLIP's (j/n)^0.4).
- **The pair draw and the literature's preferential attachment.**
  - Weighting a name by its number of partners is like the literature's plane-oriented recursive trees, which weight a
    node by its degree.
    There the largest share grows like a power of n while the height stays logarithmic (Pittel 1994: about 1.80 ln n),
    because the heavy nodes are old and shallow.
  - Here the heavy knot is recent, at half depth, and h*/ln n is 2.0 at 25,600. The difference is Lemma T1's case 2:
    the class keeps receiving new donors, and a class that lived for Θ(n) births with donors at rate n^−0.55 would grow
    a charge path like n^0.45 (the advisor, by hand).
  - Cheapest test: follow the heaviest class's lifetime and its newest donor's depth against h* (direction 1).

## Publication hold

Nothing here bears on SAT, factoring or cryptography. The lemma is a first-moment bound on a random recursive process.
The menus are linear algebra over the two-element field (syndrome classes, long known and polynomial). The measurements
count names and holder steps on stored samples. No method for any hard problem is proposed or found.

## Files

- **This record:** [finding.md](finding.md), [paper_section.tex](paper_section.tex) (a fragment for the paper's section
  7, not inserted) and [brief.md](brief.md).
- **Measures:**
  - [`bench/hbmeas.py`](bench/hbmeas.py): partners, degrees and T-activity by fingerprint, verified on the keys;
  - [`bench/hb_tape.py`](bench/hb_tape.py): replay and measure one tape;
  - [`bench/regrow.py`](bench/regrow.py): the pair tapes regrown to 25,600 with THREE-FLIP's draws;
  - [`bench/run_all.sh`](bench/run_all.sh): the run;
  - [`bench/summarize.py`](bench/summarize.py), giving [`bench/out/summary.json`](bench/out/summary.json) and
    [`bench/out/report.md`](bench/out/report.md).
- **Checks and controls:**
  - [`bench/advisor_history.py`](bench/advisor_history.py) (the (ii) history);
  - [`bench/law_extend.py`](bench/law_extend.py) (the law's samples);
  - [`bench/lemma57.py`](bench/lemma57.py) with [`bench/run_extra.sh`](bench/run_extra.sh);
  - [`bench/zcheck.py`](bench/zcheck.py) (the martingale);
  - [`bench/eden_charge.py`](bench/eden_charge.py) (the Eden control).
- **Outputs** (`bench/out/`): `tape/` (192 measured tapes), `regrow/` (32 regrown pair tapes, 5.3 MB), `law/`,
  `lemma57/`, `zcheck/`, `eden/`, `logs/`, `PLAN.txt` (recorded before the run) and `run_all.log`.
- **The run.** 224 jobs, each under an 8 GB cap, 12 at a time, from 13:35:41 to 14:19:04 UTC; all exited 0. Nothing
  was cut.
- **Not run:**
  - the named-draw arms beyond 25,600 (their draw scans every class per birth, so hours);
  - the pair arms beyond 25,600;
  - the witness, cap-four and minimality arms beyond 6,400;
  - a count-weighted growth;
  - an exact max-flow for the pair draws' best charge constant.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — a height bound for every table-reading menu | **Status:** Partially successful | Closed as size grows (almost surely, in holder steps) for every draw but the uniform pair draw, which escapes the method |
| Local direction — menus read from the table, for G1 | Practically exhausted | Draws that pick a name first are closed; the pair draw escapes the method but shows no concentration |
| Broader exploration — laws whose births concentrate | Known alternatives | The pair draw's absorbing classes; the rough weave's selvage; G19 |
| Long-term goal — G1 Space from a law | Obstruction learned | No fixed number of directions as size grows, almost surely, in holder steps, under these menus |

- **The pair draw.** What the attempt leaves open is whether its concentration lasts: whether a class lives for Θ(n)
  births while its newest donors reach the bottom of the charge tree.
- **The missing bridge to G1** is the bond-distance comparison at three holders, and for the hyperbolic reading, the
  ends.

The author's table below is superseded by the advisor's ranking at the close (in the decision record).

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The pair-draw lead: does the absorbing class last? | 2/3 — Substantial | 3/3 — Ready | Track the heaviest class's lifetime, its donors and its newest donor's depth against h* on the 32 pair tapes; compute the best charge constant exactly by max-flow at 6,400 → a bounded best constant (family closed for this draw too) or a class living Θ(n) births with h*/ln n rising | Selected · awaiting go-ahead |
| 2 | Put the bound into the paper (section 7) and have the changed text refereed | 1/3 — Incremental | 3/3 — Ready | Insert `paper_section.tex` → a referee's Block, or ready for John | Alternative · awaiting go-ahead |
| 3 | Prove N_p linear for three-name flips under the named draw | 1/3 — Incremental | 1/3 — Exploratory | The advisor's route: bound the expected closings through the largest number of names held twice in one class; measure that number first → a proof, or a draw-level obstruction | Alternative · deferred |
| 4 | Bond balls at three holders | 1/3 — Incremental | 2/3 — Testable | Prove bond distance ≤ A·(holder steps) + B, or find a history where it fails → G1's bond balls follow, or they do not | Alternative · deferred |

1. **The pair-draw lead.**
   - Payoff 2/3: it decides whether the one draw that concentrates births reaches a power-law depth, the mechanism a
     fixed number of directions needs (G1). Concreteness 3/3: the 32 regrown tapes, the heavy-knot measures and the
     least-touched rule exist.
   - Uncertainty: the best constant may be bounded while the frozen one is not.
   - Bound: under an hour of replay plus one max-flow per checkpoint at 6,400.
2. **The paper.** Payoff 1/3: it states the family's closure in the refereed paper. Concreteness 3/3: the fragment is
   written. Publication is John's decision.
3. **N_p for three-name flips.** Payoff 1/3: it would turn two main arms from measured to proved. Concreteness 1/3:
   the (ii) history shows the proof must use the draw's weighting, and no route is tested.
4. **Bond balls.** Payoff 1/3: G1 is stated in bond distance. Concreteness 2/3: one inequality, unknown at three
   holders.

These ratings and this order are the author's. The standing rule has the advisor rank the next directions at the close,
so the orchestrator should put this table to it.

**GO/STOP:**
- **STOP:** the table-reading family with draws that pick a name first (named, witness, blind, the law's menu) or weigh
  pairs nearly evenly (count weights), as a route to a fixed number of directions.
  - It is closed at every size: proved for four arms, and resting on measured linear counts for the rest.
  - Another round of these menus at feasible sizes would meet the same bound.
- **GO:** the uniform pair draw (direction 1), a single bounded study.
  - The latest result taught that one draw concentrates births. Its answer either closes the family entirely (a bounded
    best constant, or classes that die young) or names the first mechanism in the family that could give power-law
    depth.
  - It stops when the best charge constant is bounded on 13 of 16 tapes, or when a class lives Θ(n) births with its
    newest donor at the bottom of the charge tree.
- **What would reopen the STOP:** a named-type draw whose N_p falls at larger sizes; the witness draws' slow closing
  trend is the one to watch.

**Corrections:** none logged by me (I write only in this folder). Two candidates for the orchestrator:
- **(1) THREE-FLIP's decision record and the report to John.** They say a proved result gives "if the next birth can
  land on any of linearly many names, every knot stays within a logarithm of the start". A linear count is enough only
  when no knot's share exceeds C/n. Under the uniform pair draw the count stays linear (5.5n) while one knot's share
  grows like n^−0.62. Verdict: Narrowing; the bound covers draws that pick a name first, not every draw.
- **(2) The advisor's "at most 6/N_p"** (`THREE-FLIP-20261218-001/advisor_close_answer.md`, A.1). It holds for every
  born knot; the seed's is 8/N_p. Verdict: Not a block.

**Goals:** G1, a checkpoint to add (by the orchestrator): obstruction learned. A height bound excludes every fixed
number of directions at every size for the table-reading menus under draws that pick a name first, proved for four
arms and resting on measured counts for the rest; the uniform pair draw escapes it (largest share ~n^−0.62), the one
lead.

**Assumptions:** three proposed entries, none added: the charge rule (scaffold), linear N_p on three-name flips
(assumption), and the law's samples staying certified (assumption).

**Scaffolds:** the charge rule (varied on the pair draws: two further rules, both rising), the draw (all six kinds:
closed except the pair draw), the cap (three and four), the menu and the rule as in THREE-FLIP. "No fixed number of
directions at any size" is about the model for every draw but the uniform pair draw. The pair draw's escape is about
that draw, under every charge rule tried.

## After the referee

[Referee report](referee-R1/report.md): **no Block.** Lemma H, its corollaries and Propositions C and N (i) to (iv) are
correct as stated; the charge link persists under every arm (holders are never removed, and the knot graph counts spent
names); exhaustive and random searches found no state breaking any stated bound on N_p; the advisor's 18-name history was
rebuilt and found legal under FT and TF; the referee's own engine (importing nothing from `bench/`) replayed 46 tapes and
matched 174 of 174 checkpoint values exactly, and the law's samples, Lemma 5.7 and the Eden controls replicate. Where the
text above differs from these points, this section holds.

- **"At every size" means: as the size grows without bound, almost surely, in holder steps.** Lemma H's constants are
  random, so nothing is settled at a fixed finite size, and bond distance is not compared.
- **The pair draw escapes the method under every charge rule, but its growth shows no concentration.** The referee
  computed the exact best charge rule at each state (max-flow): its C*_n still rises on all 32 pair tapes (medians 1.58 to
  2.44 on FTpair and 1.42 to 2.29 on TFpair from 400 to 25,600 births; exponents 0.096 and 0.115). But Lemma H's weaker
  hypothesis R_n stays flat near 1 for θ from 1.5 to 8, the depth and the holder steps from the seed are no larger than on
  FT and TF, half the first-name chance lies on 20 to 25% of the names at every size, and the knots that force C* sit at
  middle depths. So the pair draw is open for the method, not a lead for G1, and "births concentrate" is not supported.
- **The witness draws' N_p is not measured linear:** its exponent on FTw is 0.994 [0.992, 0.997], and its C rises.
- **Missing-word weights were never grown;** their condition a < 1/2 is measured on blind tapes only, so they are not among
  the processes tried.
- **Wording:** "age 0.98n" is the birth index; Proposition 7.5(ii)'s "F_3 alone" is TF; "no larger than the other arms"
  fails against the blind draw's 8; "height" and "depth" name one quantity (depth is used).
