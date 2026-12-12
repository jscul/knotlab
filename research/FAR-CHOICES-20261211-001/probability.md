# Uniform physical draws encounter the distant decision again and again

**Claim.** For each finite radius, almost surely there are infinitely many actual meetings with a refused alternative at the same stage, the same pair separation and the same views out to that radius. Omitting one earlier distant knot would admit the alternative without spoiling the actual offer. This holds simultaneously for all integer radii. The [law](instrument.md) gives each offered physical choice equal conditional weight, counting each unordered pair and each one-input birth once. Without the weighting even a fair order can avoid meetings.

This argument uses the [structural classification](proof/proof.md). Put aside all shared names belonging to a closed chain. The remaining separating names join the physical knots into parts, possibly singletons. Inside each part a pair of available names is offered exactly when their making knots have opposite signs in the alternating assignment along the separating names. There is no meeting between parts. A one-input write adds a separating name. A meeting consumes the odd, positive number of separating names between the two makers. Those names remain in their knots, but cease to separate the record. No other parts change, and the new knot of the meeting begins a part of its own with two available names.

## A chosen part really gets a turn

Let $U$ count one-input births, $M$ count meetings, and $d_i$ count separating names used by the ith meeting. Initially there are none. The present number is

$$
U-\sum_{i=1}^M d_i\geq 0,\qquad d_i\geq 1.
$$

Thus $M\leq U$ on **every** finite history. There is always a next birth. There are exactly $4+2U$ available names, so the $j$th one-input birth occurs no later than birth $2j-1$ after the seed.

Drawing the kind of birth in proportion to its menu size and then drawing uniformly inside that kind is the stated weighting. At the $j$th one-input draw a specified name still available has probability $1/(4+2(j-1))$ of being used there. A preceding meeting using that name only helps. The chance of staying unused through later one-input draws is bounded above by the product of one minus these probabilities. The harmonic sum diverges, so this product tends to zero. This follows by conditioning successively on the actual earlier draws, including the choices of kind. It does not condition on future survival.

We can start after any finite prefix. By a countable union over introduced names, almost surely every name is eventually used. In particular any chosen part with an available name gets another turn. This also holds if we follow a finite collection of parts. If only the rest grows, the chosen menu is unchanged. At the first subsequent draw in that collection, the conditional distribution among its fixed actions is uniform: at each possible earlier history avoiding the collection all those actions have the same probability, and eventually one is taken. The external waiting times may be very unequal. They need no independence.

## Finding a new start

In a chosen part with $a$ available names, write $b,c$ for their counts at its two signs. Until its first meeting it stays one part and has $a+bc$ offers, $bc$ of them meetings. If both signs occur then $bc\geq a-1$, and its next local draw is a meeting with probability at least $1/3$. If all $a\geq 2$ names have the same sign, a one-input draw leaves an old name and supplies three of the opposite sign. Starting with just one available name, a single draw first gives three. Hence, from any nonempty supply, the chosen part experiences a meeting almost surely, by repeated trials with at least a third chance in at most two local draws after that possible first draw.

This applies at the seed and after each meeting. In particular there is always another start with exactly two available names on the newly written knot. All of this concerns the actual random process.

## An isolated finite test with chances independent of the older pattern

Choose a radius $R$. Start at one of these new singleton parts. Track this part and all parts obtained when its own meetings split it. Outside draws cannot enter or change its menu. To protect the views from the older pattern, grow a stem of $s=R+4$ one-input births, taking each new input from the newest knot. At its end a new knot has three available names. Grow the two equal arms of the [matched test](proof/proof.md) from two of them, leaving the third as the common input. For instance take each arm of length $2s+1$ measured in separating names.

At the middle of one arm make the short meeting across one separating name. Both endpoints of that link have spare names. Now choose the actual meeting between the reserved common input and the far end of the untouched arm. The other arm supplies the refusal. The extra closed chain lies beyond both observed views on its arm. A path along the old names has not been shortened. Before that short meeting the arms were exchangeable. The new knot extends every assignment of the old names, so the two observed lists still have identical allowed words under the exchange. The stem keeps any intervening external growth beyond the observed radius. As one more use, specify a one-input birth at one of the two names just created by the actual long meeting.

All these steps are possible **inside the tracked collection**. At local step $j$ starting with $j=1$, there are at most $2j$ available names in it. Its menu has size at most $2j+\binom{2j}{2}$. If the entire test has $h=s+2(2s+1)+3$ local steps, its conditional success probability is therefore at least

$$
p_R=\prod_{j=1}^h \frac{1}{2j+\binom{2j}{2}}>0.
$$

We specified particular actual names among interchangeable ones to obtain a lower bound. The law uses no preference for them. This is a chance per attempt, with no estimate of the time to completion or rate of such events per birth.

Stop an attempt at its first wrong local draw, or after the extra use. Its collection still has available names. Choose a part with one such name and wait for a meeting there by the previous argument. Begin the next attempt on the singleton it creates. This choice follows actual descendants inside the tracked collection. It can be made using only the observed finite past. In particular one can follow the additional use after a success. No meeting outside the collection is needed to supply another attempt.

All attempts finish almost surely. After any fixed number of them the probability of failing the next $m$ is at most $(1-p_R)^m$, by successive conditioning. Thus successes cannot cease. Intersect the probability-one statements for the countably many radii. The witnesses are actual choices, although the omission used to diagnose each refusal is an intervention on the current record. The proof gives no weighting-independent selection and does not imply that a particular carried reading, by itself, decides the meeting.
