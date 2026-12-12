# What some reading permits

In the two comparisons below, a meeting uses distinct available names whose letters oppose in a missing word of *some* complete reading. A name with no offered opponent may start a one-input write. The [missing-word calculation](readings.md) applies to both arities.

## Four names at every physical knot

The single knot starts with four available names that all carry the same sign in either missing word. Its first birth must have one input. There are now three available names at each of two owners. Their signs oppose in the complete reading and every name has an opponent. A meeting spends one at each owner and adds two fresh names, leaving six available. From any reading that supports that meeting, one obtains two possible next complete readings by keeping either spent input and hiding the other. In both readings the four remaining old available names keep their signs. The two fresh names have one common sign which is opposite between the two readings. Hence every one of the four old names can meet either fresh name in at least one reading. Every available name again has an opponent. This proves by induction that every maximal order has exactly one one-input birth and then only meetings. At $j$ meetings beyond that one-input birth every complete reading has width $6+j$. Each meeting inherits from at least one earlier binding, and every single omission frees the resulting reading.

### Five knots obstruct one continuing choice

| Knot | Physical names | Selected owners |
| --- | --- | --- |
| $A$ | 0, 1, 2, 3 | Seed |
| $B$ | 0, 4, 5, 6 | One input from $A$ |
| $C$ | 1, 4, 7, 8 | $A,B$ |
| $D$ | 2, 7, 9, 10 | $A,C$ |
| $E$ | 5, 8, 11, 12 | $B,C$ |

The three meetings are individually legal. With $A$ assigned sign 0, take $AB=01$ before $C$, $ABC=011$ before $D$, and $ABCD=0010$ before $E$. The joins between opposite signs connect the respective rosters without a closed chain. Each assignment therefore gives an actual complete reading by the classification. In the last assignment it is $A,B$ which agree. Recomputing the full family from the knots permits this.

A continuing inheritance from the seed would give each of $A,B,C$ one sign on its available names, up to one simultaneous exchange of 0 and 1. Each actual use preserves the signs of all other measured names. The two fresh names of $C$ must in particular start with the same sign. The selected meetings require $A$ opposite $B$, $A$ opposite $C$, and $B$ opposite $C$. To spell out the persistence here, the unused names at $A$ and $B$ survive the birth of $C$, and the unused names at $B$ and $C$ survive the birth of $D$. The three requirements cannot hold on one chain. Seeing all future births would not repair this finite obstruction. Every continuation of this physical prefix still has unboundedly wide complete readings found anew.

Four-name physical offers can also distinguish two different owners. After $E$, the available names 3 and 6 belong to $A,B$ respectively. Those owners agree in every complete reading. To see it, suppose $A,B$ differ. Among $A,B,C$, exactly two shared names then connect opposite signs. Exactly one of the pairs $A,C$ and $B,C$ has opposite signs. Its later member $D$ or $E$ contributes one crossing to the count. The later member on the equal pair contributes zero or two. The total is three or five, whereas a complete reading on five knots needs four. Thus 3 with 6 is refused although they have distinct owners.

## Three names at every physical knot

Here a meeting adds one fresh name and a one-input birth adds two. A meeting reduces the number available by one. A one-input birth increases it by one. We show more precisely which actions occur. In this arity two available names may meet exactly when their owners differ, on every reached roster. Names of one owner always have the same forbidden sign. The converse needs the following induction.

**The start.** Let $A$ be the initial knot. A write on one input makes a new knot $B$ and leaves two available names at $A$, two at $B$. The two owners oppose. Any next meeting takes one at each and makes $C$. The three available names now have respective owners $A,B,C$. The signs at $A,B$ oppose and the sign at $C$ can be either. Every pair of distinct owners is thus offered. After any such meeting, just two available names remain, one at the unused owner and one at a new owner $D$. Start with a reading that supported the chosen pair and use the two choices of sign at $D$. These remaining names may meet, producing $E$ with the only available name. This accounts for all choices through five knots.

**From one available name back to one.** A one-input write now produces two available names at a new knot $P$. They have the same sign. Another one-input write spends either of them and gives two new names at $Q$. The one remaining name at $P$ opposes both at $Q$. A meeting then leaves one name at $Q$ and one at a new owner $R$. The sign at $R$ can be either, so they must meet, producing a knot $S$ with one available name again. In each case every candidate allowed by the distinct-owner test was accounted for. The owner pattern repeats for as long as the history continues. Every maximal order is infinite and has infinitely many meetings and one-input births. After $e$ one-input births beyond the seed, every complete reading has width $3+e$. All the increases occur at the one-input births. A meeting contributes an essential physical knot to a reading of the same width.

**A chain along each fixed physical history.** The sign at the first $C$ can be chosen with knowledge of the next physical pair. If that pair includes $C$, set it opposite the selected other owner. If the pair is $A,B$, either sign at $C$ works. At $D$ choose the sign opposite the one remaining owner. Each subsequent $P,Q,R,S$ group uses the same argument. The one-input writes transfer whatever sign is present, the chosen use of $P,Q$ works, and at $R$ choose the sign opposite the remaining name at $Q$. The sole output at the end admits either inherited choice. Induction constructs a sequence of complete readings for that entire order, with all earlier-work replacement and omission properties.

**A choice valid for every continuation is impossible.** Immediately after the birth of $C$, its only available name may be used with the name at $A$ or at $B$. Those two owners have opposite signs in every reading inherited from the first one-input birth. Fixing either choice for $C$ prevents one of the two next uses. A single reading held at that point cannot deal with both continuations. The four-name universal law allows either choice at every one of its meetings without this dependence on a later offer.
