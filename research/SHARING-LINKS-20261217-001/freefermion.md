# Every missing table is the pattern of one free-fermion amplitude

**Result (proved for the law; upheld by the independent referee).** For every state of the law, with living names \(N\) and a nonempty
missing table \(H\), there are a skew matrix \(A\) over the rationals indexed by \(N\) and a missing word \(w_0\) such that,
for every word \(w\),

\[
 w\in H \iff \operatorname{Pf}\bigl(A[\,w\oplus w_0\,]\bigr)\neq 0 ,
\]

where \(w\oplus w_0\) is the set of names on which \(w\) and \(w_0\) differ, \(A[S]\) is the principal submatrix on \(S\),
the empty Pfaffian is one and a Pfaffian of odd size is zero. The principal Pfaffians of one skew matrix are the
amplitudes of a free-fermion state (the literature's fermionic Gaussian state; also Valiant's matchgate signatures), so
the table of missing words is the pattern of nonzero amplitudes of one such state, read from one missing word. The same
holds, with the same proof, for every connected system of BEYOND-EIGHT's family (O rules and E rules of any even arity at
least four): the one local step checked here by computation for at most eight places has a general proof sketched by the
referee (step 3), and the referee's brute force on 3,000 random systems of the family (arities 4 to 12, 2,106 with an E
rule) found the local tables and the Pfaffian pattern exact in all of them.

**Corollary.** Every missing table of the law is an even delta-matroid: two missing words that differ at a name \(i\)
differ at a second name \(j\) such that the word with both letters changed is missing. The nonsingular principal
submatrices of a skew matrix form a delta-matroid (the literature: A. Bouchet, *Representability of Δ-matroids*, 1988),
and \(\det A[S]=\operatorname{Pf}(A[S])^2\); changing every word by the fixed \(w_0\) preserves the property. So the
exchange property holds for all missing words of every state, not only for those with the fewest ones
([PRICE-THE-SWITCH, exchange](../PRICE-THE-SWITCH-20261215-001/exchange/proof.md)), and a check of exchange on any
history, the 80-payment history included, can find no violation.

## Proof

**1. Local tables** ([BEYOND-EIGHT, "Which exterior words are missing"](../BEYOND-EIGHT-20261215-001/reduction/proof.md#which-exterior-words-are-missing)).
Take the multigraph with one vertex per rule and one link per spent name, and its blocks under deletion of one vertex.
The incidences of blocks and rules form a tree. Give each incidence \(vB\) a bit \(y_{vB}\). Then \(H\) is exactly the set
of words \(w\) for which some setting of the \(y\)'s satisfies every local table:

- at an O rule \(v\): the even rows on (the living names at \(v\), the bits \(y_{vB}\)) except the all-zero row and the
  row with one at each living name and \(m_{vB}\bmod 2\) at each incidence (\(m_{vB}\) the number of spent names \(v\)
  shares inside \(B\));
- at an E rule: the odd rows; at a block \(B\): the rows of parity \(|B|-1\).

Each living name is a place of exactly one table and each bit \(y_{vB}\) a place of exactly two (its rule and its block).

**2. One reference word.** Fix \(w_0\in H\) and a setting \(y^0\) of the bits that satisfies every table with it. For each
table \(\tau\) let \(r_\tau\) be the row it receives from \((w_0,y^0)\), and replace \(\tau\) by
\(\tau'=\{r\oplus r_\tau : r\in\tau\}\). Every table lies inside one parity of rows, so every \(\tau'\) consists of sets
of **even** size and contains the empty set. At an O rule \(\tau'\) is every even set except \(r_\tau\) and
\(r_\tau\oplus m\) (one set when the mask \(m\) is zero; neither is empty, since \(r_\tau\in\tau\)). At an E rule or a
block \(\tau'\) is every even set. A pair \((w,y)\) satisfies the original tables exactly when
\((w\oplus w_0,\,y\oplus y^0)\) satisfies the changed ones, because both copies of each \(y_{vB}\) change together.

**3. One matrix per table.** *Every even set:* the skew matrix with every entry above the diagonal equal to one. Each of
its principal submatrices has the same form, and expanding along the first row gives
\(\operatorname{Pf}=\sum_{j=2}^{2k}(-1)^{j}\operatorname{Pf}(\cdot)=1\) by induction. *Every even set except one or two
given nonempty sets on at most eight places:* the table is fixed up to renaming by the sizes of the two sets, of their
overlap and of the whole place set. All 94 cases with at most eight places have a rational skew matrix with exactly that
support, built with one zero entry or one solved entry per excluded set and checked against every even subset
([`bench/node_lemma.py`](bench/node_lemma.py), [log](bench/node_lemma.log)). A rule of the law has at most eight places,
since each block it meets uses at least one of its eight slots. *Any number of places (the referee's sketch,
[report](referee-R1/report.md), fix 5):* change the frame by a pivot so that one excluded set becomes a pair {i, j}; the
matrices with that entry zero and the other excluded Pfaffian zero form an irreducible rational family; for every other
even set the matrix of one perfect matching avoiding {i, j} lies in the family with Pfaffian ±1, so a rational point of
the family avoids all the finitely many other zeros; pivot back. The referee built all 264 cases up to twelve places this
way, by a construction different from this study's.

**4. Gluing along one incidence.** Let \(M\) be skew on the places of two groups \(G_1\ni u\) and \(G_2\ni v\) with no
entry between the groups, and suppose every nonzero principal Pfaffian of \(M\) on \(G_1\) or on \(G_2\) has even size.
Put \(M'=M+E_{uv}-E_{vu}\) and let \(A'\) be the Schur complement of \(M'\) on the pair \(J=\{u,v\}\); \(M'_{JJ}\) has
Pfaffian one. (The hypothesis on even sizes holds for every skew matrix, since a Pfaffian of odd size is zero; what the
step really uses is that \(u\) and \(v\) lie in groups not yet joined. On a cycle the last gluing would put them in one
group, both terms would have the same parity, and they could cancel. This is exactly where the tree of BEYOND-EIGHT is
used.) For \(S\) inside the other places, with \(S_i=S\cap G_i\), the Pfaffian form of the Schur complement and
the expansion of a Pfaffian in the single entry \((u,v)\) give, up to signs,

\[
 \operatorname{Pf}A'[S]=\pm\operatorname{Pf}M'[S\cup J]
 =\pm\operatorname{Pf}M[S_1\cup u]\operatorname{Pf}M[S_2\cup v]\;\pm\;\operatorname{Pf}M[S_1]\operatorname{Pf}M[S_2].
\]

The first term needs \(|S_1|\) odd and the second needs it even, so **at most one term is ever nonzero** and nothing can
cancel. Hence the support of \(A'\) is exactly the set of \(S\) for which both groups' supports admit the same bit at
the joined pair: the two tables composed by equality of the two copies, with the copies forgotten. It again holds even
sets only.

**5. The whole tree.** Glue the incidences one at a time. Each joins two groups not yet joined, because the incidences
form a tree, so \(M_{uv}=0\) at each step and step 4 applies. After the last step the remaining places are the living
names, and the support of the final matrix is the set of \(w\oplus w_0\) with \(w\) satisfying the changed system with
some bits, which by steps 1 and 2 is \(\{w\oplus w_0: w\in H\}\). Clearing denominators keeps the pattern. ∎

Nothing in the proof uses which pairs were paid or in what order; it uses only that each spent name joins two rules and
that the rules allow odd words and the two constants. The single-filling property of BEYOND-EIGHT is not needed, since
the parity of each side already fixes the joined bit.

## Computed checks

The construction is [`bench/fflib.py`](bench/fflib.py) (`glued_matrix`); the comparison is with the exact table of the
law's own engine ([`words.py`](../COMBINE-AGAIN-20261215-001/words.py)).

| States | Words compared | Result |
| --- | --- | --- |
| 12 names (one payment) and the three 16-name states | every word | equal, and the local tables equal too ([`bench/ff16.jsonl`](bench/ff16.jsonl)) |
| all 18 states of three payments, one per choice of issuing rules, and the bench's eight free draws (20 names) | every word, 2^20 each | equal in all 26 ([`bench/ff20.jsonl`](bench/ff20.jsonl)) |
| the 80-payment history of FOUR-RECEIVERS (328 living names, 81 rules, 19 blocks, the largest of 18 rules), over GF(2147483629) and GF(2147483587) | 200 sampled missing words, 200 uniform words, 200 two-name changes, 65,400 changes of one fixed name with each other name (3,911 still missing) | all correct under both primes ([`bench/ff_modp.py`](bench/ff_modp.py), [`bench/ff80.log`](bench/ff80.log)) |

Controls: the same zero entries with fresh values give a support of 505,276 against 411,120 words, and reading from a
word that is not missing fails; both fail as they should. Pfaffians computed by the table recursion agree with direct
expansion on sampled sets. The sampled words of the long history follow a random descent of the law's decision diagram
(each branch with probability one half); this weighting plays no part in the theorem.

## Referee

Upheld with fixes, no Block ([report](referee-R1/report.md)). With code of its own, the referee matched every word in all
26 states at 20 names and in all 35 kinds of state of four payments (24 names); got 7,308 words of the 80-payment history
right under two primes, 522 of them by a route with no Schur complement; found no exchange violation by a check that never
uses the tree, at 12, 16 and 20 names and in 2,110 random systems; and gave the general node lemma. Its fixes 5, 6 and 8
are folded in above. The only input it did not referee line by line is BEYOND-EIGHT's first section, which it tested by
computation through 24 names and on the 3,000 random systems.

## Prior work

The October matchgate line (`TWIST-COUNT-20261030-001`, `SEYMOUR-COUNT-20261030-001`, `KNOT-COUPLING-20261031-001`,
`NEXT-DIRECTION-SCAN-20261031-001`) used the same algebraic class ("branch tensors are even ... pages are matchgates") for
counting on not-all-equal knots: a different object, the same gluing mechanism. The referee knows of no statement in the
literature that these missing tables are Pfaffian patterns; the ingredients (Bouchet, matchgates and their parity
condition, fermionic Gaussian states) are standard.

## What it adds, and what it does not

- The law cannot copy a letter onto three names ({000, 111} is not a delta-matroid), and now the reason is one algebraic
  form. The advisor's stronger form (a sketch, not checked): in a table with exchange, no bit is a function of each of
  three disjoint groups of names with both values occurring, since a path of exchanges changes names in at most two groups
  per step. A parity among three groups, which all three hold and no two hold, is allowed. The form itself: the table is the nonzero pattern of a free-fermion amplitude, in which every exchange of two occupied places
  costs a sign. This is the November intuition, the sign as the cost of reordering, made exact for every state.
- Gluing Pfaffian tensors is standard (fermionic Gaussian states are closed under contraction). What this adds is that
  the law's tables, which are made by a "for all" (each payment intersects two cofactors) and not by a contraction, fall
  in this class exactly, because BEYOND-EIGHT turns them into even-only local tables on a tree.
- The matrix is supplied by the construction; it is not read by anything in the law, and no price in the law uses it.
- Counting: a free-fermion form makes weighted counts of these tables easy in the literature's sense (Pfaffians), but
  the tables were already decided by the tree in time linear in its size; nothing here bears on SAT, factoring or
  cryptography.
