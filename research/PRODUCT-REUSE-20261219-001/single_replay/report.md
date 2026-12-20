# Two matched choices reach one actual one-payer product

The replay starts from the isolated mixed even six of the [earlier one-payer check](../direct_checks/report.md). After issuing U and T, it makes a four-slot matched choice on U and reads that choice's actual product odd, then does the same on T. Both preparations and both readings pay in all four histories. The next named pair is always R–X, names 42 and 48, and always issues the same six, names 171–176. This birth spends one name of the original even six and one of X.

| U matching | T matching | Even and odd missing words on R–X product | Price of R–X birth | Price of its reader's final pair |
| --- | --- | --- | ---: | ---: |
| Across | Across | 30 and 0 | 1/290 | 0 |
| Across | Within | 30 and 32 | 1/1,450 | 1/2,574 |
| Within | Across | 30 and 32 | 1/1,450 | 1/2,442 |
| Within | Within | 30 and 32 | 1/2,610 | 1/3,894 |

Every price is conditional on the corresponding reached state, with all competitors. The across-across route leaves R and X as mixed triples of odd combined total just before their meeting. There are 18 projected missing words and all have the same supporting exterior table. Its product is a separate mixed even six. Either within choice also admits even joint words on the two triples, and the same R–X birth then carries both parities.

On the full open first-birth issue all four readers pay. Slicing those actual histories at one supporting exterior of each entrance sign verifies the condition “h or within on U or within on T”. At the fixed even exterior only the across-across reader refuses. At the fixed odd exterior all four pay. The fixed sections check word support and feasibility. The prices use the full, unconditioned legal menus.

## Companions and one more use

All 12 common intact companion sixes pass their own odd reader in all four even-input histories. On separate copies of the cut, another birth on the remaining R pair is always fixed even. A birth on the remaining X pair gives a reader that pays exactly when T used within. Its verdict is independent of the U choice. The tested companion replacements therefore each have a different response from the R–X product.

On a separate copy just after the paid R–X birth, make the previous matched Copy or Clear conjunction on its actual six. The common conjunction product is paid in all eight histories. Its own reader pays exactly when at least one earlier choice was within and the new choice was Copy. This is one further paid use of the product under the supplied schedule. The two choices can each change the same later verdict, and that verdict carries a single Boolean answer.

## Exact checks

```sh
check=research/PRODUCT-REUSE-20261219-001/single_replay
ulimit -v 1048576
for mode in pilot even open companions reuse
do
    python3 -B "$check/run.py" "$mode"
done
```

The [pilot](pilot.json) included the Copy reuse and took 0.13 seconds and 35,828 KiB peak RSS, projecting several seconds for the branch and companion checks. The longest completed process took 2.14 seconds and 146,096 KiB. The [even](even.json), [open and fixed-exterior](open.json), [companion](companions.json), and [reuse](reuse.json) records preserve the actual named traces, every eligible first-name count, both payer degrees, and the exact rational weights. The result covers the supplied finite histories and the specified companion alternatives.
