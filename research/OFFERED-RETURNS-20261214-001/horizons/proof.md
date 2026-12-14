# Unrestricted later losses at a fixed number of family births

Under the uniform eligible first name and then uniform legal partner, none of the [112 types](../roster/check.md) has mean above one through **98 services of the whole postpayment family**. Restart each type as the only source. For **75** types the bound holds through 512, the calculation limit. The first failed ceiling at 99 belongs to the twenty-four-name payment of a triple against a six, roster index 17. This allows arbitrary changes of cause, including losses absent from the roster. The [earlier targeted calculation](../../CARRY-CAUSES-20261213-001/accumulation/idle.md) still has the better horizon of 387 for the exact type of 35.

## Whose descendants can still inherit a comparison?

Write $a$ for the acting size, $v=a+4$ and $S_j=v+4j$. The first two services leave no unused reached self-copies at their cuts for any of the 112 sources, checked in the exact ledger. At the second cut replay every still-defined omission of a reached loss, including the starting source. In each present part $D$, project that omitted table on the names of $D$ present in both histories. If contained in the actual projection, it cannot explain a later loss arising in this family.

A missing name in $D$ belongs to the whole untouched six $W$ issued at the tested payment. A future reference invalidates that omission. Without such a reference, all future lifts of two words on the same surviving meeting have one common total on the old names of $D$ other than $W$. Reversing a birth toggles the total independently of orientation, and a two-letter flip preserves it. The intact $W$ occurs through mixing and parity only. Use one fixed mixed word of the required parity for every lift. With no missing name use inclusion directly. The actual factor on $D$ is independent of the exterior. Outside work can only restrict the omitted projection. This proves the exclusion on the actual inputs.

Retain a part if any omission still passes this possibility test. Actual parts never reunite. A new issuer in a retained family cannot influence an already separate family by withholding its own payment. Thus all future reached payments lie inside this union. Keep all descendants and write $A_j$ for their total size. The next draw adds four there with probability $A_j/S_j$, so $E[A_j/S_j]=E[A_2/S_2]=\alpha$ for $j\ge2$. This is the expectation of a share known before drawing. The chance of a first success sometime in the future cannot replace it. [Calculation](live.py) · [Shares](live.json)

## Count the places occupied even by failed attempts

The [orbit test](menu.py) fixes the complete relation. On a service of a part with this prepayment table, let $u$ be the fraction matching the paid pair too. Every such service, successful or not, reserves each daughter of size $s$ known to lack the required table. Test even a daughter with $s=a$. Reserve until the daughter acts once. If $s+4<a$, continue reserving that whole family at size $s+4$ and repeat. It cannot have a ready part while so reserved. Reservations are disjoint since only an unreserved part can be ready. A copy can also occupy such reservations. Its unused status is lost on the first service in any of its daughters. Every copy is in a retained family since no earlier unused copy survived to rank two.

At fixed terminal rank $n$, begin with coefficient $z=1$ per unused copy and $w_s=0$ per reservation. In the backward step from $j+1$ to $j$ put
$$
 h=\max\{0,uz+E_{\rm ready}\sum_{\rm new\ reservations} w_s\}.
$$
On the unreserved retained population the conditional expected addition per service is at most $h$. Add $\alpha h$ to the unconditional bound and replace
$$
 z'=(1-v/S_j)z,\qquad w'_s=(1-s/S_j)w_s+(s/S_j)(w_{\rm next}-h).
$$
Here $w_{\rm next}=w_{s+4}$ if $s+4<a$, zero otherwise. Subtracting $h$ on reservations avoids double use. These expectations add even if the same draw spends both a reservation and a copy. At rank two there are no matching unused copies and accounting for reservations has yet to start. Thus $\alpha\sum h$ suffices.

The [calculator](reserve.py) rounds upwards in units of $10^{-12}$. An upward rounding of $h$ charges extra only on the unreserved retained population, whose size is nonnegative. At the first zero $h$, continue exactly in the proof. Every $s\le v$ and $w_s\le0$, so $w'_s\le(1-v/S_j)w_s$. Hence $h$ stays zero. Compare with exact fractions at ranks 8 and 21. Each horizon is checked separately up to the first failed ceiling or the cap. The worst bound through rank 98 is below 0.994. At 99 the bound for the indicated triple against a six is above 1.003. The largest exact mean at the fully enumerated ranks is $16/5577$ for the [six and twelve release](../roster/check.md). [Pair orbits](menu.json) · [All horizons](bounds.json) · [Independent review](../positive/horizon_review.md) · [All ranks with a restriction on the issuing losses](../checks/proof.md)

From the repository root after the roster. Pilots on the first few entries took under two seconds each. Full calculations took about 7, 126 and 13 seconds respectively, under 240 MiB.

~~~sh
d=research/OFFERED-RETURNS-20261214-001/horizons
for check in menu live reserve
do
  out=$check
  if [ "$check" = reserve ]; then out=bounds; fi
  timeout 280s prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B "$d/$check.py" | cmp - "$d/$out.json"
done
~~~
