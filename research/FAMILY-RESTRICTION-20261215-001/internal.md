# A payment inside the family can depend on which six carries the restriction

[Fixed test](design.md) · [Derivation at one setting](inside.md) · [Receipt](internal.json) · [Independent replay](replay/README.md) · [Referee](review/internal.md)

**Result.** The individual restriction matters on the matched trial. Make a further input T inside the descendants of P by three payments. In each match all older survivors agree, as do all of T's partners apart from W and S, by name. Which of those two sixes T can meet depends on which one carries the restriction. Its location changes when we change the transfer. Here it is possible to hold the family's total parity fixed in the trial itself. The [earlier external trial](../COMBINE-AGAIN-20261215-001/transfer.md) necessarily changed that parity.

C spends a companion of the target pair and O spares it. At each third choice the transposition of the chosen partner with 79 preserves the whole earlier relation exactly on C. The three payments leave the answer on each of the two transfer issues unchanged. The copied answer means that both earlier choices were O. The other transfer issue always answers yes. T answers yes exactly on third O. These statements use ordinary upstream completion. Even support occurs throughout. Odd support and the separate four-payment tests agree, with all first three steps possible and all final candidates alive.

| First two | Third | S,T and W,T on ordinary transfer | S,T and W,T on changed transfer | T partners excluding W and S | T partners in all |
|---|---|---|---|---:|---:|
| CC, CO or OC | C | no, no | no, no | 5 | 5 |
| CC, CO or OC | O | no, yes | yes, no | 21 | 27 |
| OO | C | no, no | no, no | 5 | 5 |
| OO | O | yes, yes | yes, yes | 45 | 57 |

The outside column includes T's five own companions. The unaltered candidates are 93 in S, 87 in W and 111 in T. Each trial uses a distinct copy of the same untouched state at 80. The alternative fourth payment on the earlier Q test releases the old constraint. Both S,T and W,T then work on third O and neither on C. With this substitution T has 79 partners in the positive case, 67 apart from S and W.

**Concrete separation.** At CCO use the same missing word under both transfers. Its ones are 6, 7, 12, 21, 27, 33, 52, 53, 58, 63, 69, 77, 84, 87, 88, 93, 94, 100, 105 and 112. Reverse just 93 and 111. The changed word remains missing only under the substitute. Instead reverse just 87 and 111 from that same base. Now only the ordinary transfer keeps it missing. The reason is that at this fixed exterior the ordinary restriction requires S even and the substitute requires W even. The competing restriction on the family total does not separate these changes. At odd entrance the two transfer tables agree throughout. This one witness does not certify a refusal by itself. The proof excludes **all** settings on each refusing arm.

**What is identified.** Earlier companion counts, the size of the whole family, its parity, T's degree, all of T's other possible partners, and the number of offers in the whole state are insufficient to predict the marked answer. There is still an easy reader's explanation. In the separating case a name of the restricted six has five partners and the other has 27. Exclude all three final sixes and the corresponding counts are zero and 16. They each have zero partners outside the entire transferred family. Growth enforces the present relation. We do not show that it first reads a yes or a no. Swapping W with S is a full isomorphism. It changes the marked role. Pooling them as interchangeable sources gives the same trial odds between the transfers at this cut. Their different payments getting here can be distinguished by birth origins.

## Full competition

| Case on third O | Named permitted pair | Any of the 36 for one permitted pair of births | Full origin record from 36 ending in that payment |
|---|---:|---:|---:|
| Negative first combination, ordinary W,T | 1/1080 | 1/30 | 1/12971802246654451200 |
| Negative first combination, moved S,T | 1/1080 | 1/30 | 1/441041276386251340800 |
| OO ordinary, either | 1/2280 | 3/190 | 3/3634846584616356272683520 |
| OO moved, either | 1/2280 | 3/190 | 3/7269693169232712545367040 |
| Earlier release, either | 1/3160 | 9/790 | 1/44181064123099307666662400 |

Unlisted refusals have price zero. The named prefix from one knot through both receivers at 36 costs 1/2180315650867200 in every case. Multiply that by the last column for the corresponding price from the seed. After 36 the origins of the subsequent issues are distinguished in order. Each factor sums both orientations under the uniform eligible first name and uniform partner draw. This includes every competitor of both names and every outside first name. All 80 names are eligible at trial. Any other interleaving is charged at first departure. There are no stops on the checked paths. See [the pricing convention](../COMBINE-AGAIN-20261215-001/method.md) and the named, origin and separate-copy products in the receipt.

The [primary calculation](internal.py) replays full missing-word tables. On one third-choice comparison in all three modes the pilot took 0.11 seconds and 38,292 KiB. Eight projected to 0.88 seconds and about 300 MiB. The run took 0.80 seconds and 166,048 KiB under 1 GiB. The [comparison](check_a.py) reconciles 768 priced positions across 24 histories, including the 72 solo tests. In particular assigning equal permission on S,T at CCO would fail the common-word and price checks. Candidate slots in the first file and permitted slots in the second differ on refusals.

~~~sh
r=research/FAMILY-RESTRICTION-20261215-001
prlimit --as=1073741824 -- python3 -B "$r/internal.py" | cmp - "$r/internal.json"
python3 -B "$r/check_a.py"
~~~
