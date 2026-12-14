# Keeping the same twenty through the next service

Each of the four selected [twenty-name schedules](../../OFFERED-RETURNS-20261214-001/checks/obstruction.json) is physical. For both protected schedules, the very same postpayment table can have 44 genuine direct losses among the 91 safe pairs for one past issuer, or zero for a different issuer, with all three parts and the protected receipt matched. In one physical protected R preparation there are 24 first pairs leading to a 22 in which all 52 physically losing second choices give a direct loss for the same omitted issuer. [Physical constructions, both matched controls and the named watches](entry.md)

## Two-step upper rows

The following counts apply to **every** realized history giving the indicated original row, including all ages. For F and R the table uses the additional intact six justifying the reduced opening price. A first choice is a physical input pair leading to this large daughter. A safe second choice avoids the older protected six when there is one. In the last column the protected recipient must be in the eight, as required by the obstruction. The size pair is 8 and 18 from a 22 or 8 and 20 from a 24. The ranges span the individual first arrivals and descriptions, so their separate extrema need not occur together.

| Original schedule | Next size | First choices | Safe second choices | Whole next part remains together | Selected split at next service |
|---|---:|---:|---:|---:|---:|
| U 8336 | 24 | 10 | 276 | 24 | 16 |
| V 1441 | 22 | 24 | 120 | 32 | 0 |
| V 1441 | 24 | 7 | 153 | 21 | 0 |
| F 8511 | 24 | 22 | 276 | 36–52 | 8–12 |
| R 1512 | 22 | 36 | 120 | 68 | 0–24 |
| R 1512 | 24 | 19 | 153 | 33–49 | 0–36 |

In the U row the entire distribution at every such 24 is 24 choices of $28$, 16 of $8+20$, 12 of $12+16$, 32 of $2+6+20$, and 192 of $2+2+24$. At the V arrivals the absence of the prescribed split requires keeping the identity of the eight. A second service can divide as $8+18$ or $8+20$ with the older receipt in the *larger* part.

The [complete result](second.json) records 65 distinct second-service rows and their 27 distinct weighted lists of first choices. Each second row has the size, its intact marks, and the possible sorted lists of physical daughters with the multiplicity of each list. The mark bits are 1 for the older protected six, 2 for the first fresh six, 4 for a separate known older intact companion, and 8 for the newest six. A spent mark is absent from the postpayment list. Thus one can also read the bill for a comparison protecting the first fresh six, or the loss flag obtained from the numbers of common surviving names in each daughter. The first probabilities still use the full 190 pairs at a whole twenty, with the unsafe choices ending a protected comparison. Later selections of a particular part also have to pay its physical share of the family.

## Why the two services are compatible

The [earlier generator](../../TWO-COUNTS-20261212-001/reduced/proof.md#why-the-descriptions-cover-every-age) exhausts a superset of physical presentations at width twenty. I filtered precisely on the four complete stored first rows. For a given presentation and protected site the [filter](match.cpp) keeps the outstanding multiplicity for each required outcome and rejects on the first excess. Transpositions at each site justify its orbit count. A protected choice is one specific terminal site having six names. This found 18 U descriptions, 46 V placements, 176 F descriptions and 198 R placements. Among the last two lists, respectively 16 and 6 have the extra intact site. The remaining descriptions share the numerical first row and are retained separately in the complete output; the restricted state certifies the relevant extra six. [All compatible descriptions and placements](matches.jsonl)

For a first payment $a,b$ issuing $J$, keep its named survivors in the large part. In all the listed first arrivals $J$ is there. Let a later pair $x,y$ be tested for payment, and let $z,w$ be a possible subsequent meeting. When a fresh letter of this *second* payment is tested, let one of its inputs represent that letter, as in the preceding four-word calculation. Thus both flips are now on the names just after the first payment. Replace every occurrence of a $J$ letter by $a$ in these flip vectors and cancel repeated entries modulo two; call this linear substitution $\pi$. There is a joint witness precisely when one original missing word has its whole coset under
$$
    \big\langle e_a+e_b,\ \pi(e_x+e_y),\ \pi(e_z+e_w)\big\rangle
$$
in the original missing relation. Indeed a one-letter change in $J$ flips the required parity of $a,b$, and the alternative lift differs by $e_a+e_b$. Conversely choose the base word on $J$ of the required parity so it and its at most three translates are all mixed. At most eight words are excluded among 32 of that parity. A two-place flip internal to $J$ also has this same mixed-word guarantee even though its image under $\pi$ is zero. Where the first payment detached an additional pair, the physical factors are independent, so checking the whole post-first relation gives the same local permissions as projecting to the large daughter. Subsequent work exclusively in another physical part preserves these actual permissions. It can still restrict an omitted history.

At every site of the original tree the three changes on its local ports are fixed. Remove their translates of its two forbidden local rows, at most sixteen distinct rows including translations of both holes. An ordinary parity site retains its target. Each child sends the possible values of its base attachment after all the required changes. Independent child fillings extend each accepted local assignment, with the usual opposite sign on a direct restrictive-site link. The root has support exactly when the required coset exists. This is the [three-direction implementation](next.cpp) of the earlier [simultaneous-orientations test](../../OLD-MEETS-NEW-20261212-001/review/bound.md). The resulting permissions give the complete physical daughter partition for that particular first choice. No post-first relation is replaced by a different presentation of the same size.

## Reproduction

The [registered pilot](design.md) tested the first 10,000 descriptions in 0.17 seconds. The full targeted scan took 4.36 seconds, 84,160 KiB. Four presentation records took 0.03 seconds in the second check, all 438 took 0.47 seconds. Independently, literal decision diagrams verified the V and R physical controls, all subsequent partitions on their 31 and 55 large first choices, and both live single-omission ledgers. The one-orbit checks took 0.35 and 0.63 seconds. The complete literal test, including the direct status of both successive payments, took 4.41 seconds, 61,940 KiB.

~~~sh
set -eu
d=research/AFTER-TWENTY-20261214-001/compatible
work=$(mktemp -d)
trap 'rm -f "$work/match" "$work/next"; rmdir "$work"' EXIT
g++ -O3 -std=c++20 -Wno-return-type "$d/match.cpp" -o "$work/match"
g++ -O3 -std=c++20 -Wno-return-type "$d/next.cpp" -o "$work/next"
timeout 110s prlimit --as=536870912 -- python3 -IB "$d/match.py" "$work/match" | cmp - "$d/matches.jsonl"
timeout 45s prlimit --as=536870912 -- python3 -IB "$d/next.py" "$work/next" "$d/matches.jsonl" | cmp - "$d/second.json"
timeout 14s prlimit --as=402653184 -- env PYTHONPATH=tools .venv/bin/python -B "$d/literal.py" U F
timeout 36s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B "$d/literal.py" V R laterV laterR | cmp - "$d/physical.txt"
timeout 18s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B "$d/module.py"
~~~
