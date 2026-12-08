# Late writes on a fixed prefix

**Finite on every history, for a trivial reason.** The first W names carry C(W,3) triples and the generator never writes
a held triple twice (`growth.py`, `Held.draw` returns `None` for one), so at most C(W,3) − K_W knots are ever written
wholly on the prefix after it, K_W being the knots it already has. The advisor pointed this out; the draft of this note
proved the same finiteness with Lévy's conditional Borel–Cantelli lemma, which is not needed for it.

**What the conditional bound adds is a rate.** Before raw draw t the stage has n_t names and P_t held pairs. A late write
needs the drawn pair on the prefix (Q_t of the P_t held pairs, Q_t the held pairs with both names on the prefix; Q_t ≤
3K'_t with K'_t the knots holding at least two prefix names, since an upper knot with two prefix names also makes a prefix
pair; the referee found 20 to 291 such pairs per tape and W) and an old third on the prefix (chance 9/10 · W/n_t). Every name beyond the n_0 names of the start was born fresh on a held pair
(x, y), and its knot made (x, z) and (y, z) held for the first time, so P_t ≥ 2(n_t − n_0). Hence

  P(late write at draw t | the history so far) ≤ 9 Q_t W / (20 n_t (n_t − n_0)) ≤ 27 K'_t W / (20 n_t (n_t − n_0)),

about W·Q/n² per draw. With the width growing linearly in draws, the expected late writes after the width reaches m are of
order W·Q/m. The bound is proved; the linear width is computed, not proved: fresh offers were accepted about 97% of the
time on the stored law-B tapes and 86% to 99% (pooled 93%) on the law-A tapes, and no stage-by-stage bound holds (the advisor's family: one name held with every pair of k
others passes the gate and lets only 2/(k+1) of its held pairs take a fresh name).

**What it means here.** At a fixed prefix the growing reading of the lower differs from the frozen one by finitely many
knots, but not within the windows read: on the pilot histories the prefix of 400 names took 113 and 130 late writes in
the 430 and 465 births after it, about a tenth of its lower, and the stored law-B tape on 47 originals still wrote on its
first 400 names 1,872 knots later. So both readings are run.

**Known mathematics.** The bound is the first Borel–Cantelli lemma in its conditional form (Lévy's extension; Durrett,
*Probability: Theory and Examples*, section 4.3), used here for a count rather than for finiteness.
