# What one spent bit can write

## Standard statement

A birth takes one bit as input. Each input gives equal weight to its three allowed pairs of fresh values under the not-all-equal rule. Which differences between two preparations, identical on every named word, can reach a later ordinary record? We characterize the complete set of responses on the specified input, including what is attainable when the birth has no remaining copy of the input. The later reader can be randomized and can be rooted at a specified child before any values are seen.

## Nearest known result

The earlier paid-switch proof showed that an output impossible on either input carries no interference between those inputs, and that the contributions on all common outputs sum to zero. Its switch had four common outputs. The spent-pasts proof characterized norm preservation for proposed transfers and analyzed a map that retains an orthogonal input tag. Here the two common outputs of this not-all-equal birth give an exact attainable disk, a sharp contrast for the specified sibling preparation and receiver, and a distinction between symmetry of an answer and symmetry of the birth map. These claims concern this finite fixture. [Paid-switch proof](../../SHARED-DONOR-AND-SIGN-RESPONSE-20261121-001B/SHARED-DONOR-AND-SIGN-RESPONSE-20261121-001B-P001_later_rejoin/proof.md) · [Spent-pasts proof](../../SPENT-PASTS-AND-TWO-SHARED-NAMES-20261121-001A/SPENT-PASTS-AND-TWO-SHARED-NAMES-20261121-001A-P001_spent_pasts/proof.md).

## The source and the time of the calibration

Fix the founder at 001 before the source setting. The two siblings that receive zero each have the words $E=11$, $U=01$ and $V=10$. Order both alphabets as $E,U,V$. The positive coherent preparation has named amplitudes

$$
 A=\frac1{\sqrt{12}}\begin{pmatrix}2&1&1\\1&1&1\\1&1&1\end{pmatrix}.
$$

The third sibling factors out under this weighting. The two real settings multiply the two mixed rows by $+1$ or $-1$. More generally write this input phase as $e^{i\phi}$. Every one of the nine named probabilities is unchanged, as is the other sibling's entire reduced state. At $\phi=0$ the first sibling has reduced density

$$
 AA^*=\frac1{12}\begin{pmatrix}6&4&4\\4&3&3\\4&3&3\end{pmatrix}.
$$

Keep just the first fresh bit $i$ of this sibling. For its value 0 the only word is $U$. Among words with $i=1$, only $E$ has the same other bit as $U$, so the partial trace retains the $U,E$ term. The other fresh bit gives the same matrix by exchange. Thus

$$
 \rho_\phi=\begin{pmatrix}1/4&e^{i\phi}/3\\ e^{-i\phi}/3&3/4\end{pmatrix}.
$$

The two full real preparations are orthogonal, since the equal row and the two mixed rows have total weight $1/2$ each. On the retained bit the two crossed preparations are $\rho_+=\rho_0$ and $\rho_-=\rho_\pi$. Erasing all phase differences between named words gives their common diagonal on this bit. Their trace distance is $2/3$, attained by a supplied measurement in the plus/minus basis, with yes probabilities $5/6$ and $1/6$. These are bounds for a directly prepared one-bit read. A superposition of $U$ and $V$ alone, with either sign, would instead give identical one-bit densities because the other bit distinguishes the alternatives. [Original nine-word preparation and controls](../../../experiments/BIRTH-SIGN-WEIGHT-20261127-001C/BIRTH-SIGN-WEIGHT-20261127-001C-E001_local_questions/result.md).

The first births following that preparation use two paid inputs each. The variable one-input birth on distinction 12 that writes distinctions 13 and 14 occurs at round four. The rooted readers receiving 13 or 14 occur at round five. Applying $\rho_\pm$ to the later one-input birth means **locally depositing this calibrated state at 12, independently of the reader apparatus**. Its delivery through the intervening ordinary rounds is a different question, settled for retained ordinary histories below. The numbers used as addresses refer to that replay. [Study design](../../../research/SIBLING-SIGN-RECORD-20261129-001/preregistration.md).

## The attainable record

Let $y=00,01,10,11$ in that order. The singleton probabilities, meaning the full probabilities for each separately prepared input bit, are the columns of

$$
 T=\tfrac13\begin{pmatrix}0&1\\1&1\\1&1\\1&0\end{pmatrix}.
$$

Only the fresh pair is available to the downstream ordinary reader. Its kernel $k_y\in[0,1]$ is the conditional probability of its specified answer on $y$. This requires the same apparatus in both source arms and no additional access to the input, an unread coherent register, the source choice, or a spectator correlated with the source. A later classical process of any length with this interface gives such a kernel. Fixing a named child before the values is a choice of address.

**Theorem.** Across all quantum channels with singleton table $T$ and ordinary measurement of the fresh pair, one complex parameter $z$, with $|z|\le 1/3$, describes every possible phase-dependent record. Every point of the disk occurs. For every such $k$,

$$
\begin{aligned}
 b_k&=\tfrac14 k_{00}+\tfrac13(k_{01}+k_{10})+\tfrac1{12}k_{11},\\
 P_\phi(k)&=b_k+\tfrac23\operatorname{Re}(e^{i\phi}z)(k_{01}-k_{10}),\\
 P_+(k)-P_-(k)&=\tfrac43\operatorname{Re}(z)(k_{01}-k_{10}).
\end{aligned}
$$

The named-dephased control gives $b_k$. The sharp attainable absolute difference for the two real inputs is $4|k_{01}-k_{10}|/9$. A scalar isometry into the four fresh words gives $|z|=1/3$ and permits every argument of $z$.

**Proof.** Pull each measured name $y$ back through the channel to a positive two-by-two effect $F_y$ on the input. The four effects sum to $I$. Their prescribed diagonals are $T_{y0},T_{y1}$. Positivity gives

$$
 |(F_y)_{10}|^2\le T_{y0}T_{y1}.
$$

The coefficients vanish at $00$ and $11$. At $01$ put $(F_{01})_{10}=z$. Completeness gives $(F_{10})_{10}=-z$ and positivity gives $|z|\le1/3$. Conversely for any such $z$ the four matrices with these entries and their conjugates are positive and sum to $I$. Measuring these effects and outputting the corresponding classical word gives a completely positive trace-preserving channel. Different postmeasurement states can realize this same **word measurement**. Taking $\operatorname{tr}(F_y\rho_\phi)$ and averaging with $k$ gives the formulas.

For a scalar isometry with entries $V_{yi}$, let $c_y=V_{y0}\overline{V_{y1}}$. It gives $(F_y)_{10}=c_y$. Both common rows have product magnitude $1/3$, and column orthogonality gives opposite products. Every boundary phase is attained by

$$
 V_\theta=\frac1{\sqrt3}
 \begin{pmatrix}0&1\\e^{i\theta}&1\\e^{i\theta}&-1\\e^{i\theta}&0\end{pmatrix},
 \qquad z=e^{i\theta}/3 .
$$

An all-positive assignment has column inner product $2/3$ and fails to preserve norms. Each scalar lift reduces to the displayed form up to phases on the four output rows. Set the nonzero entries of column 1 positive at $00,01$ and negative at $10$, and fix the exclusive $11$ entry by its row phase. Orthogonality then fixes the two remaining common-row phases to be equal, leaving $\theta$. For input rephasing $D=\operatorname{diag}(e^{i\beta_0},e^{i\beta_1})$, replacing $V$ by $VD$ multiplies $z$ by $e^{i(\beta_0-\beta_1)}$. Transporting the source to $D^*\rho D$ gives its off-diagonal entry the inverse phase, so the observed product is unchanged. With the prepared $\rho_\pm$ held fixed, their different responses are measurable conditional on the read. A row phase alone never changes a word probability. This proves attainability and sharpness. $\square$

## A copy, partial retention and a surviving spectator

If input $i$ leaves an additional normalized unread state $|t_i\rangle$ before the scalar lift, independent of its later output conditional on $i$, put $\gamma=\langle t_1|t_0\rangle$. The cross coefficient becomes $z=\gamma e^{i\theta}/3$. This follows by tracing the tag in $|0,t_0\rangle\langle1,t_1|$. Coincident tags leave the visibility at one, up to reference phase. Orthogonal tags give zero. Every disk point can equally be attained by this physical dilation of the *supplied* isometry. For tags that depend jointly on input and output, the effective coefficients are the inner products of the two environment amplitudes at each common $y$. Completeness still makes their sum vanish. Ignoring or irreversibly resetting one copy cannot restore the coherence it removed. A coherent return of **all** distinguishing copies before the routes interfere is a different operation.

A correlated spectator can invalidate use of a single reduced density followed by an independently calibrated $k$. The reduction above is exact for an operation on $i$ alone and unused spectators. If the actual birth or reader also uses a co-parent, source record or hidden common memory, compute its action on the joint state, or condition on a genuinely classical accessible record with matched preparation laws. Neither the reduced $\rho_\pm$ nor a calibration from a different co-parent distribution justifies multiplying these data.

In ordinary growth, fix a complete round-one word $w$ including the three siblings. Its probability $p(w)$ is identical in both source arms. All ordinary choices and births follow the same conditional transition law independently of the sign setting. Induction gives the **same joint law of every complete ordinary history** in every subsequent round. In particular the total variation distance for any actual ordinary record, including failed writes, is exactly zero. The conclusion also holds for fresh-only coherent reads after a controlled extension that keeps every old named word in an orthogonal, inaccessible tag. Tracing that tag removes each $w\ne w'$ term, leaving $\sum_w p(w)\sigma_w$ in both arms. Reading the tag as an ordinary word gives the same joint probabilities. A later coherent operation combining distinct tags would change this premise. The absence of an observed old mark is insufficient to infer its physical return.

## What symmetry constrains

Let $S$ exchange the two fresh places, interchanging the named outputs 01 and 10 and fixing 00 and 11.

1. **An exchange-invariant ordinary record** has $k_{01}=k_{10}$. Its contrast is zero for every calibrated channel. Covariance of the birth is unnecessary for this conclusion.
2. **A strictly exchange-equivariant scalar birth with the input unchanged** would obey $SV=e^{i\alpha}V$. Either exclusive occupied row forces $e^{i\alpha}=1$. The two mixed rows would then coincide, making both common products equal and nonzero. This contradicts orthogonality. Even allowing different input-ray phases with the raw, unsigned output swap leaves the same obstruction. The occupied exclusive rows force the same input phase on both columns, up to the common multiplier.
3. **Covariance of the word effects** is weaker. If a name exchange acts on the input rays by $D=\operatorname{diag}(d_0,d_1)$, impose $F_{Sy}=D F_y D^*$. For a nonzero $z$ this requires $d_1\overline{d_0}=-1$. It suffices for covariance of the effects since the common off-diagonal changes sign and the equal diagonals are transported. With a trivial input action every *individual* word effect is blind. For the real lift $V_0$, a **signed** output swap sending $|00\rangle$ to $-|00\rangle$, exchanging the mixed words, and fixing $|11\rangle$ satisfies $\widetilde S V_0=V_0\operatorname{diag}(1,-1)$. This realizes the ray covariance by supplying phases on the name transport. The raw exchange of fresh distinctions does not supply those phases. At the level of word probabilities these two descriptions of the output swap coincide on singleton inputs.

Applying a permitted word permutation performs an update. Performing a projective measurement of its eigenvalue requires an additional instrument. A later coherent measurement, such as the projector onto $V_\theta(|0\rangle+|1\rangle)/\sqrt2$ for a known scalar lift, attains the input contrast $2/3$. The bound $4/9$ is sharp for the downstream **ordinary word** interface. Signed covariance or the existence of a permitted permutation does not implement this stronger measurement.

## Calibrations, unknown phase and incomplete records

In the locally deposited real calibration with $V_0$ and no tag, the fresh word 01 has probabilities **5/9 and 1/9**. The mixed word 10 exchanges those answers. In the order $00,01,10,11$, the complete named laws are $(1/4,5/9,1/9,1/12)$ and $(1/4,1/9,5/9,1/12)$. The named-dephased law is $(1/4,1/3,1/3,1/12)$. The chance of equal fresh values is 1/3 on both preparations. A classical channel with exactly the same singleton output probabilities gives equal answers on the two inputs. The matched lift $V_{\pi/2}$ also gives zero on this real contrast despite keeping full coherence. A real sign pair identifies only $\operatorname{Re}z$ when $k_{01}\ne k_{10}$. If a separately calibrated imaginary pair is also supplied, subtracting the answers at $\phi=\pi/2$ and $3\pi/2$ identifies $-\operatorname{Im}z$ with the same factor. An unknown fixed reference can therefore hide the sign. An independently and uniformly randomized relative phase gives zero mean contrast even at maximal $|z|$. A vanishing real test alone cannot distinguish an orthogonal copy, an unmeasured quadrature and an insensitive reader.

At the later unary receiver, say yes when its own fresh word is 11. Its chance is $1/3$ on inherited zero and zero on inherited one. For the reader receiving the first fresh position, $k=(1/3,1/3,0,0)$. Its conjugate is $k=(1/3,0,1/3,0)$. Under the same locally deposited and reference-aligned calibration the two answers are **29/108 and 13/108** at the first root, a difference of $4/27$, reversed at the second. The pooled answer is **7/36** on either arm. A different event at the first receiver, its own first fresh bit being 1, has probabilities **65/108 and 49/108**. Its chances on inherited zero and one are $2/3$ and $1/3$. Equality of its own two fresh bits has probability $1/3$ for either inherited value. A disconnected response constant across $y$ also has zero contrast. Transporting the reader address and the lift together preserves the probabilities. Choosing a different address while the lift stays fixed changes which output it reads. The address or an earlier structural role providing its orientation must be declared. The ordinary receiver law and a source capable of sending $z\ne0$ to it are separate requirements.

For selection, let $a_y$ be the chance of admission and $j_y$ the chance of admission **and** yes, conditional on the same $y$. The theorem applies separately to $a,j,a-j$ and $1-a$. A conditional answer is $P_\phi(j)/P_\phi(a)$ only at positive admission mass. For example, admit only 01 and toss a fair coin on admission. The two aligned real arms have admission probabilities $5/9,1/9$ and joint yes probabilities $5/18,1/18$. Both conditional yes probabilities are $1/2$. A disconnected writer, rejected launches, a stored execution flag and a selector correlated with the input setting all have to be accounted for at their actual interface. With the complete ordinary histories matched, conditioning on the same ordinary event of positive mass preserves equality of the two arms. Retaining an input label that explicitly states the source setting would make a value copier look sign-sensitive.

Finally, the first actual post-source join has two paid bits $i,q$ and **one** fresh bit. At fixed classical partner $q$ the singleton $i=q$ forces output $1-q$, whereas $i\ne q$ allows both outputs. Only one output is common. Positivity sets the exclusive output’s cross coefficient to zero and completeness forces the common coefficient to zero as well. The conclusion survives pooling a classical partner tag when its law and the tag-conditioned ordinary input frequencies match across signs. Consuming both paid bits coherently is a separate interface. [Actual join calculation](actual_join.md).

**Evidence boundary.** This is a symbolic finite-instance classification and an obstruction for the specified word interface. Scalar lifts, the deposited source and phase references are supplied. Native growth determines which holdings and ordinary receivers occur. The positive conditional contrast does not establish transmission through the original ordinary growth. The remaining operational question is which interaction could actually remove the input tag, establish the phase relative to the source and deliver the state to a rooted receiver.

## Reproduction

The [exact check](verify.py) sums amplitudes for each fresh word over the other sibling, the unused bit and any retained tag. It independently pulls back the four word effects and checks agreement in sixteen combinations of source phase, lift phase and tag overlap. It also rebuilds the two ordinary receiver kernels from the not-all-equal rule, tests a rejected-launch control and verifies that a full old-word tag removes the contrast. The aligned one-case pilot took 0.014 seconds. The exact checks took 0.166 seconds and peaked at 53,148 KiB under a 512 MiB address-space cap, with times measured after imports.

Run from the repository root.

```sh
.venv/bin/python -B proofs/SIBLING-SIGN-RECORD-20261129-001B/SIBLING-SIGN-RECORD-20261129-001B-P001_spent_bit/verify.py
```
