# Independent premise audit of the finite fresh NAE gate

## Projection calculation

Fix a finite set of old names, an old roster of distinct-name NAE knots, distinct old endpoints `a,b`, and a fresh name `h`. Every old state extends to `NAE(a,b,h)` by choosing `h` opposite to `a` whenever the pair is equal. The extension preserves all old projections. For any old pair `u,v` and any prescribed `h=t`, the three-place word extends precisely when some old completion of the prescribed `u,v` values has `a≠t` or `b≠t`.

On the new written triple the four old endpoint values supply every mixed word. If `u,v` contains exactly one endpoint, a bit opposite `t` on that endpoint suffices. If it equals `t`, demand the opposite bit on the other endpoint. That is a mixed word on an old triple, so old faithfulness supplies it. For disjoint `u,v`, forcing `a=t` is equivalent to the old projection on `(u,v,a)` excluding the assignment with `a=1−t`. By old faithfulness this requires the triple to be written and `u=v=1−t`. Apply the same argument to `b`. These cases also identify every newly missing required word. Each common supporting pair supplies the two complementary mixed words on its triple with `h`.

The permanent obstruction uses only three retained knots on five distinct names. With `u=v=s`, the two supports force `a=b=1−s`, and the new knot forces `h=s`. The opposite `h` value gives a mixed word and is required whether its triple is written or unwritten. Any later completion would restrict to a completion of those three knots, so further writes and additional distinctions cannot restore that word.

If `(a,b)` is already held and `u,v` is a blocking pair, every written supporter `(a,b,d)` has `d` in `{u,v}`. Otherwise the old mixed word `u=v=s, d=1−s` is required on three distinct old names. The two supports force `a=b=1−s`, so that required word would violate the old payer's knot. In particular three distinct written supporters of the nominated paying pair rule out a blocker on a faithful old roster.

## Adversarial controls

- **An already held paying pair can still fail.** The old knots `(a,u,v)`, `(b,u,v)`, and `(a,b,u)` all share `u` and are faithful. The last knot holds `(a,b)`. Writing `(a,b,h)` with `h` fresh loses `001/110` on `(u,v,h)`. Here the paying knot's third distinction belongs to the supporting pair.
- **An existing holder creates a separate obstruction.** Use the old knots `(u,a,h)`, `(u,b,v)`, and `(u,a,b)` on five distinct names. They are faithful, the pair `(a,b)` is held, and its endpoints have no common supporting pair. After writing `(a,b,h)`, the pins `a=h=0` force `u=b=1` and then `v=0`. The mixed word `(a,h,v)=001` had the old completion `u=1,b=0` and has disappeared.
- **The supporting pair must be disjoint from the holder for the permanent obstruction.** With old knots `(a,h,u)`, `(b,h,u)`, `(a,b,u)`, the common pair `(h,u)` contains the existing holder. Appending `(a,b,h)` makes the four possible triples on four names written. The complete new states have exactly two ones, so each written triple has all six mixed words. For the genuine fresh criterion, disjointness from `a,b` already follows from requiring both supports to have three distinct names.
- **Repeated endpoints change the rule.** If `NAE(a,a,h)` is admitted, it requires `h≠a`. On an empty old roster with three declared names, this removes mixed words on unwritten triples without any supporting pair. The finite gate criterion concerns distinct endpoints.

The old rosters used above share a single name. If that name is pinned, filling all other unpinned names with its opposite satisfies every partially specified knot. If it is unpinned, forcing opposite values from two knots would require four fixed other names, two for each homogeneous pair. A three-place pin therefore always extends unless it is an equal word on a written knot. This proves the prior faithfulness in each control directly.

## Weakest premises checked here

Two old names suffice for the purely logical statement. The distinct-name old roster is then empty and all four endpoint assignments are available. A held payer requires at least one old knot and therefore at least three old names. An already declared name absent from all old constraints can be treated as fresh after removing it from the old domain in the projection calculation.

Full post-append faithfulness implies full old faithfulness because each old projection survives unchanged. For example, `(s,t,u)`, `(s,t,v)`, `(u,v,w)` admit all six mixed words on each written knot, yet forbid `001` on `(s,t,w)`. The mixed words on the first two knots extend by choosing the unused third and then `w`; every mixed word on the last extends by choosing `s≠t`. The held pair `(s,u)` has no common supporting pair, but its fresh append keeps the old hole. For the question restricted to triples that include the fresh name, full availability on the old pair `(a,b)` and exact old three-place projections on triples incident to `a` or `b` suffice for the same calculation. The permanent mixed-word contradiction needs only the displayed knots and distinct names.

## Verdict and replay

The [proof](../proof.md) establishes the equivalence and the permanent obstruction under the stated premises. Its fixed-pin argument uses the possibility of changing either endpoint separately, which is sufficient to extend with the chosen holder bit. I checked pair openness at two old names, all three overlap cases, and the role of distinctness in the permanent claim.

Separately authored direct assignment enumeration checked the complete three-place word sets in the boundary controls. Switching the old triple `(a,u,b)` between written and unwritten changed the possible `b` values under `a=u=0` from `{1}` to `{0,1}`. Both enlarged versions kept all eight words on `(a,u,h)`. In the fresh refusal, adding the previously unwritten `(u,v,h)` and a further name preserved the missing `001/110`. Withdrawing any one of the three supporting knots restored those words in the control. The finite check covers these designated rosters and the repeated-endpoint mutation. [Checker](check.py) · [Receipt](receipt.json)
