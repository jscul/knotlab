# Twenty-two further kinds tested at a fixed count of family births

**Statement.** Under the [specified drawing and omission test](../instrument.md), none of the **22** additional reached kinds has mean above one at any fixed positive family birth count through **107**, even allowing all later losses as causes. We used one fresh instance of that kind as sole source. For each copy require a single matching of the whole prepayment relation and the paid pair. Count it once, only when every part it made is still unused. The later unrestricted means have no known common bound below one at all ranks. There is a separate [all-rank bound with restrictions on the transmitting losses](../estimate/proof.md).

## Exactly which starts were tested

The [fifth-service census](../reached/check.md) gave five new kinds at twenty. Revisiting those five for up to three further services gave six more. Three prepared releases added one each at 20, 22 and 24. The [seven independently constructed marked examples](../repeat/ranks.md) overlap these fourteen in five cases by an exact full-table check. Their two additions are a 24 with a six advanced before the loss (126 here), and a different twenty-name payment between two sixes ($\Omega$). [Overlap check](../repeat/review.txt)

Finally take the **same physical prefixes** of the three larger releases 124, 125 and 126. Test every possible last pair in the same part. Preserve all live single omissions, including those of earlier reached intermediaries. Reduce only by transpositions preserving the actual and every relevant omitted word list, with absent letters separated. On an actual split require a specific old pair present before the split, refused after it, and present on both sides with the same earlier payment withheld. Test every other payment in order on its original inputs and fresh outputs. Count the last pair once even if several earlier payments work. Group results into kinds by the full pair-marked matching, including the earlier catalogue. The six new kinds numbered 127–132 have separate literal replays. [All last pairs](remaining.py) · [Named routes, separate causes and prices](remaining.json) · [Independent controls](../reached/audit.md)

| Original preparation | Choices | Lose a meeting | Reached from 35 | Reached marks and multiplicities |
|---|---:|---:|---:|---|
| Advance one six before paying in 22 | 231 | 156 | 156 | 124 × 36, 127 × 48, 128 × 72 |
| Four sixes in 24 | 276 | 216 | 216 | 125 × 216 |
| Advance the neutral six before paying in 24 | 276 | 140 | 92 | 126 × 12, 129 × 8, 130 × 12, 131 × 24, 132 × 36 |

The first table's 156 choices each need birth 35 directly on this prefix. On the third preparation the reached marks use the intervening loss at 39. For one prescribed prefix after 35, the costs of entry before the last payment are respectively $1/3263799825$, $1/446871686795404035587296875$ and $1/240151351064625$. A further **specific** pair costs $1/399$, $1/713$ and $1/529$ respectively, since it receives $2/[S(s-1)]$ for family size $S$ and acting size $s$. These are sufficient events. Other histories reaching the same kind need not have those costs. Counting a fraction of the active part alone would omit the competition elsewhere.

## What a fresh starting loss produced

All 22 have exact zero means at the first two positive counts. At three only 113, the twenty leaving two twelves, has a nonzero mean, **$1/11704$**. It can leave **two simultaneous unused copies by count 13**. The expected count there is at most $0.034409$, including every other way to get them. The first copy on one branch needs a different intervening loss. A change in the order can remove that link while the same physical matching copies still occur. [Named order control, lower event and full costs](../repeat/proof.md) · [Whole-family upper estimates](horizons.json)

The [other two-copy example](../repeat/guarded.md) leaves a pair, a six and a sixteen. It has two **direct** unused copies at 33 on a paid history. Its mean there is below 0.193472. The [continuous example](../reached/check.md#one-tape-through-20-22-and-24) goes through 20, 22 and 24 while preserving a genuine link after the earlier comparison expires. The [26-service return](../renewal/controls.md) gives a route back to the type at 35. None of these finite events gives a probability of unlimited renewal.

| Acting width | Marks in ledger order | Mean below one through these counts, respectively |
|---:|---|---|
| 20 | 112–116 | 318, 575, 107, 518, 211 |
| 20 | 117–122 | 364, 235, 1,024, 1,024, 819, 680 |
| 20 | 123 and $\Omega$ | 206, 208 |
| 22 | 124, 127, 128 | 286, 219, 143 |
| 24 | 125, 126 | 135, 817 |
| 24 | 129–132 | 1,024, 918, 470, 311 |

Each count in the table was checked from one up to the indicated limit. Three entries reached the cap of 1,024. The first inconclusive ceiling is for 114, the payment on two sixes that leaves an opposite pair and twenty-two. Even on a matching table 72 of 190 choices have this mark. At 107 the upper bound is below 0.993. At 108 it is about 1.000894. This is a failure of a bound that allows later **physical** matches without requiring all their links to succeed. It supplies no lower estimate above one. The separate previous 99-birth question was left untouched.

## Why every later intermediary is allowed

Use the earlier [whole-family reservation proof](../../OFFERED-RETURNS-20261214-001/horizons/proof.md). The exact two-service check retains all reached issuers, including an earlier one still able to work after a later one. Remove only families where every remaining omitted projection is contained in its actual projection on the shared names. An unspent omitted six can be filled once at the required parity in all matched lifts. A removed family cannot become reached from a different separated part. The expected share of the retained families and their descendants stays constant because each service adds four names to the selected family. For subsequent draws one can bound every physical payment of the sought mark, allowing a change of cause through any kind. Keep the full population and charge the work to regain the necessary size or table after a nonmatching draw too. At observation, retire a counted copy on the first draw in any of its daughters.

[Calculation for the first fourteen](upper.py) · [Six further starts](remaining.py) · [Independent fourteen-start calculation](../repeat/horizon_review.md) · [Second implementation on the six alternatives](recheck.py) · [Results](recheck.txt). Rational arithmetic is used for the short means and input shares. The upper calculations use upward rounding in units of $10^{-12}$ and the independent check for these twenty uses units of $10^{-15}$. For 125 the first-arrival bound improves 54 to 135. The separate guarded twenty and the advanced 24 are in the [seven-start calculation](../repeat/ranks.md), which includes the proof of the improved 125 bound. The [all-rank result on an additional family](../repeat/transfer.md) has its own allowed switches. No union of two independently contracting classes is inferred without a common price.

## Reproduction

Run the named studies first. The first two generic horizons including reloading took five seconds, the fourteen together 12.3 seconds. The alternate-mark pilot at the first cut took 10.7 seconds and the three cuts 18.3 seconds. The independent one-case pilot took 1.4 seconds and its full check nine seconds. Runs used a 1.11 GiB address-space cap, with peak resident use below 850 MiB.

~~~sh
set -eo pipefail
d=research/AFTER-TWENTY-20261214-001
run_rank_check() {
    timeout 250s prlimit --as=1191182336 -- env PYTHONPATH=tools .venv/bin/python -B "$@"
}
run_rank_check "$d/ranks/upper.py" "$d/reached/reachable.json" --last 1024 | cmp - "$d/ranks/horizons.json"
run_rank_check "$d/ranks/remaining.py" | cmp - "$d/ranks/remaining.json"
run_rank_check "$d/ranks/recheck.py" | cmp - "$d/ranks/recheck.txt"
~~~
