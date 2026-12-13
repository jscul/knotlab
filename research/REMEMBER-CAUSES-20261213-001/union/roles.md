# Reading the roles at a separated even entrance

Given the **whole named missing relation** of an entrance \(E_L\), its two-name set, its four-name sets and its two six-name sets are unique. For \(L\ge1\) the relation also determines which six is \(B\), which is the tip \(A\), and the total order of the fours. One may test the first physical payment against either six. A cross of a four with the tip preserves the complete menu and cannot be a loss. At \(L=0\) the sixes are interchangeable and there are no fours.

Use the [even section of the enlarged terminal](../../REBUILD-SPLITS-20261213-001/short/wide.md#one-terminal-before-the-cross). Denote its original pair by \(P\). Write \(p\) for parity and \(M\) for mixing. With arithmetic on bits,
$$
 b=p(B),\qquad a_i=(L-i)+p(A)+\sum_{k>i}p(R_k),\qquad
 p(P)=a_0+b,\qquad (a_0,b)\ne(1,1).
$$
Both sixes must be mixed. The guard at \(R_i\) allows mixed words, and allows a constant word exactly when \(a_i=0\). Both parities occur on mixed words of lengths four and six, including with any one specified letter fixed. Choosing \(P\) opposite makes the root guard automatic once the total is satisfied.

## The groups

Say two names are interchangeable if transposing them preserves the named relation. This is an equivalence relation: two transpositions with a common name generate the transposition of their other names. Every permutation within a displayed group preserves the table. The following choices distinguish **every** cross-group transposition.

* For a name in \(P\) and one in \(A\) or a four, take \(b=1\), \(P\) opposite, the tested \(P\) letter zero and the other tested letter one. Keep the fours mixed and set \(a_0=0\), fitting it by the tip parity if needed. Swapping the marks makes \(P\) constant while \(b=1\), forbidden. For a name of \(P\) and one of \(B\), start instead with \(P\) opposite, \(b=0,\ a_0=1\), and a one at the tested \(B\) place. Their swap again gives \(P\) constant and \(b=1\).
* For \(B\) and a name of \(A\) or a four, take \(P\) constant, \(b=a_0=0\), all groups mixed, and unlike bits at the tested places. After the swap \(b=1\), impossible at this \(P\).
* For \(A\) and any four, take a single one at the tested place of \(A\), zero at the tested place of the mixed four, all fours mixed and \(P\) opposite. Choose \(b\) for the total. The swap makes \(A\) constant.
* For \(R_i,R_j\) with \(i<j\), take a single one at the tested place of \(R_i\) and zero at the tested place in the mixed \(R_j\). Keep all the other fours mixed. Choose the tip parity for \(a_i=0\) and \(b\) for \(P\) opposite. The swap makes \(R_i\) constant while the change in \(p(R_j)\) makes \(a_i=1\). Its guard fails.

The interchangeability classes are therefore exactly the displayed groups. Their sizes identify \(P\), the unordered fours and the unordered sixes. This argument excludes redividing the names of several physical suppliers to obtain another named presentation of the same table.

## The labels and order

At \(P\) constant the root demands \(b=a_0=0\). With all the fours mixed, \(A\) can have either parity if \(L\ge1\): select the parity of one four for the required total. Thus \(B\) is the unique one of the two sixes whose parity must be even on this section.

For each named four \(R\), set it to \(0000\), hold \(P\) opposite and require all other groups mixed. On the parity bits of the remaining fours and the sixes, start with the affine hyperplane
$$
              p(A)+p(B)+\sum_{S\ne R}p(S)=L+1 .
$$
Every coordinate of this hyperplane has an available mixed realization within its own group. The only remaining condition is the guard of \(R\). When \(R=R_i\) its linear part uses exactly \(A\) and the fours **after** \(R_i\). It is a nonconstant linear functional on the hyperplane: the set contains \(A\) and omits \(B\). Its permitted zero or one section determines that functional there, since the scalar field has two elements. In the unrestricted parity coordinates the representing subset is unique up to adding the total, which takes its complement. Choose the representative containing \(A\) and omitting \(B\). This recovers the whole suffix after each \(R\), and thereby determines the order. At \(L=0\) the original equations are symmetric in the two sixes and their common tip cross is counted once.

## What happens if the tip meets a four

Take a first draw from \(E_L\) on \(R_i\) and \(A\); let its new six be \(D\). Require the residual triple of \(R_i\), the residual five of \(A\), all untouched fours and \(D,B\) to be individually mixed. Let \(X\) consist of all these groups except \(B\). The two backward orientations of the spent pair have fixed sum \(1+p(D)\). Thus in each lift all original groups are mixed and \(a_0\) has the same value \(u=L+1+p(X)\). The new missing table contains the full subrelation given by these mixing conditions and
$$
                   p(P)=u+b,\qquad (u,b)\ne(1,1).
$$
This subrelation already offers every pair. For a mark in \(P\) with one in \(X\), choose \(b=0\); for \(P\) with \(B\), choose \(u=0\). For \(X\) with \(B\), take \(P\) opposite, so \(u,b\) toggle together between \(01\) and \(10\). Two marks within \(X\) or within \(B\) keep their aggregate parity under the simultaneous flip. Two \(P\) marks can exchange opposite values. In each case opposed unmarked companions maintain mixing for a singly marked group, and opposite marked values work inside a doubly marked group. A spare group of \(X\) can fit its aggregate parity. There are at least three such groups even at \(L=1\). Hence neither the old pair nor any other surviving meeting is lost. The successful interior alternative can use only \(B\). The [cross with \(B\)](../../REBUILD-SPLITS-20261213-001/short/wide.md#crossing-the-newest-six-or-an-earlier-four) has the stated different outcome.

## The physical premise for charging a supplier

An interchangeability class is identified from the table. The supplier count also requires the four names of each admitted class \(R_i\) to be **four still available original outputs of one physical supplier**. This can be checked on the named history. Interchangeability by itself supplies no such history.

For a physical supplier, permuting its outputs that have never yet been spent preserves every physical constraint: these names have occurred only together at their common birth, symmetrically. Its available names therefore cannot occupy two different classes in this \(E_L\). Nor can another of its names lie outside the separated part. Independent nonempty missing factors each have fixed parity and are invariant under complement on their own list. Choose opposing values of the two proposed names in their respective factors, then swap them. Each factor's parity changes, contradicting transposition invariance. Thus a four meeting the physical premise contains every still available name of its supplier. Distinct fours in the same recognized entrance have distinct such suppliers. No preselected permutation, privileged ordering, or guess about the next payment is needed for the roles.
