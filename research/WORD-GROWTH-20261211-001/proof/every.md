# What every reading permits

This proof concerns the four-name law. A name can be spent only while it occurs once. Two such names may meet when their letters oppose in every missing word of every complete reading. A name may start a one-input write when it has no such opponent. We use the [classification from allowed words](readings.md).

## Exactly which patterns grow

Call a shared name separating if its removal breaks the connection between the two knots containing it. A completed group here consists of three knots, each sharing one name with each of the other two. Distinct completed groups can meet at a knot. A pending pair consists of two knots joined by a separating name. These descriptions refer only to current occurrences.

The following three statements hold together at every reachable stage.

1. The completed groups and the separating names connect the roster without a closed chain of groups. One can construct the entire arrangement by attaching one new group at a single existing knot, or a pending pair at a single existing knot. Different pending pairs have disjoint member knots.
2. After putting aside the shared names inside completed groups, each part is either a single physical knot with zero or two available names (four at the initial knot before its first write), or a pending pair. Its older member then has one or three available names and its other member has three.
3. A physical meeting is offered exactly between available names on opposite members of one pending pair. Thus one may check whether the two owners are distinct, share a name, and have no third knot that shares a name with each.

To prove this, start with the single knot. On any arrangement of the stated kind, every separating name must be hidden in a complete reading to keep all the knots joined. In a completed group, precisely two of its three shared names must be hidden. Hiding all three gives a closed chain, and hiding fewer than two disconnects the group since there is no return to it outside the group. The two hidden names require opposite signs at their ends. The two ends of the remaining name then have equal signs. The choice of which of the three stays measured is arbitrary and independent in every group. Starting with a sign at one knot, the signs on an attached group or pair can be assigned consistently with the shared knot. This proves the existence and classification of all complete readings on these arrangements.

Between two distinct members of one completed group the relative sign can be changed by choosing a different name to hide there. Along a succession of groups, vary this choice in any one group separating the two owners and extend on either side. Thus the owners oppose in every reading exactly when the connection between them uses only separating names and uses an odd number of them. At a common owner their letters agree. Statement 2 leaves at most one separating name in such a connection between distinct owners. The local test in statement 3 follows because every other direct sharing lies in a completed group.

Now a one-input write must start on a singleton part with $k=2$ or $4$ available names. The old knot and the new knot form a pending pair with $k-1$ and three available names. No other part changes. A meeting in a pending pair introduces a third knot sharing one name with each of the pair. The three now form a completed group. Putting aside its three shared names gives singleton parts with $k-2,2,2$ available names. Where the pending pair had been attached, the old and new groups have only its older knot in common. This proves all three statements by induction, allowing arbitrary interleavings of actions in other parts.

There is always a move. Available names start at four, increase by two at each one-input write and are preserved in number at each meeting. Every available name has an opponent or can start a one-input write. An infinite sequence with only finitely many meetings would exhaust the finitely many singleton parts able to start writes after the last meeting. Those writes make pending pairs and cannot create further singleton parts. An infinite sequence with finitely many one-input writes would exhaust its pending pairs. Thus every maximal order has infinitely many births of both kinds. No fairness restriction is needed.

## Removing the deletion requirement

The same law results on all reachable patterns if one tests every K1–K3 reading containing all available names and drops the physical omission test. A refusal remains a refusal because the old complete readings remain among the readings tested. For an offered $x,y$, their owners form a pending pair. Take any missing word of any of the extra readings. By K2 and the [component calculation](readings.md#when-a-word-fails), a component causing that word must see every measured name. In particular it contains both owners, since $x,y$ have single occurrences. Their separating name is then hidden because no other connection through hidden names joins its two sides. The owners have opposite signs in this component, so the missing word again opposes $x,y$. This proves equality of the offer sets and hence of the reached histories by induction.

The local test is specific to the reachable class. Four four-name knots in a succession, each sharing a single name with the next and with no further sharing, give a counterexample on a general input. Take available names at the two ends. Their owners are three separating names apart. The complete reading forces opposition. The two end knots have no directly shared name. Each of the four knots has available names, so the same example works after dropping the omission requirement.

## Passing the result forward without seeing the future

Begin with the initial four-name reading. At a one-input write use the [one-input calculation](readings.md#passing-the-same-binding-forward). At a meeting the actual two names oppose in the missing words of the reading already held, because it is complete. Keep either participant and use the two-input calculation. Both choices give a complete reading for the next step, so any choice works with *every* possible later order. No initial choice of which names to retain, no use of future births, and no subsequent switch of earlier readings is needed. Every step forgets a spent name, adds every fresh name and retains all the other previously measured names. Width after $e$ one-input births and $j$ meetings beyond the seed is $4+2e+j$. The two forbidden words continue to depend on every physical knot written so far. The simpler local rule produces exactly the same physical history for any sequence of selected offers.

## A positive offer and a refusal under the same omission

Use the following actual four-knot prefix. The numbers denote distinctions.

| Physical knot | Names | Action |
| --- | --- | --- |
| $A$ | 0, 1, 2, 3 | Initial knot |
| $B$ | 0, 4, 5, 6 | One input from $A$ |
| $C$ | 2, 5, 7, 8 | Meeting between $A,B$ |
| $D$ | 3, 9, 10, 11 | One input from $A$ |

Normalize the missing sign at $A$ to 0. The complete readings give $A,B,C,D$ the sign lists 0101, 0011 and 0111. Consequently the meetings are precisely 1 with 9, 10 or 11. Names 4, 6, 7 and 8 may independently start one-input writes. In particular, with 1 given, 9 may meet and 4 may not. The owners $B,D$ both arose by one-input writes directly on $A$, so the birth generation and the presence of a shared name with $A$ agree in the two cases.

For example the sign list 0101 gives the measured names 1, 2, 4, 6, 7, 8, 9, 10, 11 in that order. The canonical knot check on the four physical requirements, hiding 0, 3 and 5, admits 510 of the 512 words. Its missing words are 001100111 and 110011000. Repeating the same check after each of the four single omissions admits all 512.

Omit $B$, keeping the other three knots, and recompute both availability and the readings. Both 1 and 9 still qualify to meet. The former refusal of 1 with 8 changes to an offer. The three remaining knots now have the unique normalized sign list $A,C,D=011$. The omitted knot shares names 0 and 5 with $A$ and $C$. It contains none of the tested names 1, 8 and 9, and all their owner knots remain in place. Names 4 and 6, now unused, contribute no constraint or offer. With unused names retained in the ambient roster, K2 prevents such a name from entering any knot reading. Both before and after the intervention there are genuine alternative meetings.

More generally, a positive offer between surviving owners cannot disappear by an omission of a different knot that leaves this reached roster connected. The separating name between its two owners survives and still separates them. Deleting a knot breaks each incident completed group into a single sharing of its two other members. The surviving groups and separating names still admit independent consistent sign assignments and hence a complete reading. Other separating names can now occur in succession on this intervened roster. If an omission disconnects the roster, the family of complete readings can be empty. Individual physical necessity for the *wide reading* and necessity for the *production offer* are different outcomes of the two specified interventions.
