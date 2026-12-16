# Independent two-payment replay

The pilot replays the entire eight-payment opening and prices one first-pair type in the largest part. It took 0.07 seconds including startup at 23 MiB and independently projected 19 distinct second-payer types. The opening has 14 first-pair types. Multiplying the pilot by 14 gives about one second. Allowing for variation among second menus and the three fixed-parent controls, the planned total is under five seconds with an address-space cap of 1 GiB. The full calculation is capped at 45 seconds.

## Joint result

Let \(X\) mean that swapping the letters on the first payers would change the original missing relation. Let \(Y\) mean that the issue from the second payment admits only even parity in missing words.

| \(X\) | \(Y\) | Unconditional probability |
| --- | --- | ---: |
| No | No | \(137/345\) |
| No | Yes | \(0\) |
| Yes | No | \(5935/9867\) |
| Yes | Yes | \(1/715\) |

The probabilities sum to one and stopped mass is zero. The implication \(Y\Rightarrow X\) holds at this opening and has positive \(Y\) mass. Most first payers whose transposition changes the relation do not give an even-only second issue.

The actual eight-payment tape gives parts of sizes 24, 10 and 6 and 336 legal named first pairs. The replay accounts for 143,568 legal named two-payment histories. The 72 even-only ones all start with a cross between the surviving A four and B six in the ten-name part. The next pair lies inside the resulting A triple. There are 24 such first choices and three such second choices. Each first pair costs \(1/180\), and each such second pair costs \(1/286\). The other 143,496 histories all support both parities, with no odd-only result. These counts describe exact coverage. The probabilities use the prescribed draw and do not weight two-payment histories equally. [Joint, branch and support evidence](check.json)

## Named control and later permission

| First payment | Same second payment | Transposition changes original relation | Support on second issue |
| --- | --- | --- | --- |
| \((41,51)\) | \((43,44)\) | Yes | Even only |
| \((52,53)\) | \((43,44)\) | No | Even and odd |
| \((41,42)\) | \((43,44)\) | No | Even and odd |

The matching fixes common survivors and both new issues, and pairs the other old names in the indicated order. The two untouched parts are identical on both sides. At every mapped complete local exterior shared by two openings, the admissible parity is identical. The first two rows share 1,796 such exteriors, all even-supporting. Additional supporting exteriors supply the odd response in the second row.

At each literal exterior the generated six's missing words are all mixed words of its one admissible parity. An internal payment leaves that exterior fixed, so its conditional projection uses the corresponding parity slice. The separate literal replay of the four common internal payments on each slice gives all 36 \(F,G\) offers before the fourth payment. Afterwards there are 0 in the even slice and 36 in the odd slice. Each of the four prescribed payments is legal at both entrances. Thus the control's three rows have 0, 36 and 36 later \(F,G\) offers respectively.

## Method and reproduction

The grouped calculation uses only symmetry among surviving names issued together. It starts from the original seed and tries all four assignments of each paid pair in the literal projection. Whenever its menu splits, it verifies equality with the Cartesian product of the projected missing tables. Each factor has fixed parity. A pair crossing factors cannot be offered, and a payment in one factor leaves every other factor unchanged.

For each second payer type the calculation tests both a common exterior for \(01,10\) and a common exterior for \(00,11\). These conditions are then compared against the actual support of even and odd fresh parity in the literal projection. The run separately constructs 182 distinct second projections. It weights each offered group type by its named multiplicity and each named pair by both orders of the eligible-name and legal-partner draw. All competitors, including pairs in untouched factors and pairs using the preceding issue, appear in every normalization. The first menu and every successor menu sum to one.

The complete calculation took 0.45 seconds at 49 MiB. The result is limited to this frozen opening and two unrestricted payments. The prepared internal continuation verifies the permission contrast without assigning those later choices a free-draw probability. [Replay code](check.py) · [Exact receipt](check.json)

~~~sh
timeout 30s prlimit --as=536870912 python3 -B research/FREE-PERMISSION-20261215-001/census/check.py --pilot
timeout 45s prlimit --as=1073741824 python3 -B research/FREE-PERMISSION-20261215-001/census/check.py
~~~
