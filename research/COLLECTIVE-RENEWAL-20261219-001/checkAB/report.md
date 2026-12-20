# Four-family equality and local guard checks

The two 102-terminal batches have the same missing-word count with a common mixed reserve of odd size, and different counts of terminal sign lists. Both products of $15+16k$ equal 1,246,797,153. The weighted sums at the registered root are approximately 4.7442851 for (1, 3, 49, 49) and 4.8194734 for (2, 2, 32, 66). Bounding the reciprocal difference on $1/4<\lambda/12<1/3$ certifies that the second is larger. The finite weight comparison by itself makes no assertion about realized amplitudes. [Registration](../preregistration.md)

| Family sizes | Zero odd terminals | One | Two | Three | Four |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1, 3, 49, 49 | 1 | 102 | 2,796 | 9,898 | 7,203 |
| 2, 2, 32, 66 | 1 | 102 | 2,508 | 8,840 | 8,448 |

With two mixed triple reserves, either prescribed factor has $18\cdot2^4\cdot30^{98}\cdot1{,}246{,}797{,}153$ missing words at each total. Taking the terminal factors alone and fixing their total gives different counts. The large-batch calculation uses the product identities. The literal replay uses the smaller reached family sizes (3, 2, 1, 1). [Closed return and split comparison](../../OPEN-PRODUCTS-20261219-001/reviewC/report.md)

## Actual payments on the small batch

The seven terminal sixes, six reserve triples and one ordinary reserve six share a part of size 66. There are 276 eligible names including the previously separated reader factors and opposed pairs. The literal word tables give the following changes on separate copies of this cut. Each reported release is a separate complete part.

| Specified payment | Continuing size | New separated parts |
| --- | ---: | --- |
| Cross two terminals in the size-three family | 48 | An even six and a 16-name part |
| Cross terminals from families of sizes three and two | 52 | Three even sixes |
| Cross a terminal with the ordinary six | 58 | Two even sixes |
| Cross a terminal with an ordinary triple | 56 | Two even sixes and an opposed pair |
| Cross a terminal with a newly freed singleton | 56 | Two even sixes |
| Cross a terminal with a newly made guard remainder | 62 | Two even sixes |

A double in one terminal kept the part together and its sign projection retained the original family condition after restoration. The first four named pairs each cost 1/8,970 on the common cut. The two untracked-partner trials had one extra preparation payment each. First-name probability 35/46 went to parts outside the 66-name part on the common cut. The replay also checked every cross-group interchange up to the exact within-group name symmetries.

## Guards and recovery

For a guard with two, three or four remainder names, the unconstrained local word factors are 184, 432 and 928. Their even/odd counts are (124, 60), (216, 216) and (496, 432). The named replays checked doubles of ordinary groups of sizes three through six. Hitting a guard's six makes its remainder ordinary, with a remainder of size two separating as an opposed pair. Repeated hits on a four-name remainder shortened it to a singleton and released its old six even. A double on a two-name guarded remainder instead left two sixes in one continuing family with at most one odd sign. Two explicitly prepared free names also paid for an ordinary six in the continuing part.

Recovery from local size and missing-word count returned the supplied counts on all 6,480 balanced profiles in the small arithmetic panel. In a reached part it recovered three ordinary triples, one ordinary five, two ordinary sixes, one guard of each remainder size and one free name. A prepared control gives 93,312 words at each total on both 18 and 20 names, so the count alone loses information. Another prepared control fixes both part sizes and the whole count while changing both local counts. The arithmetic also checks that an isolated even-size mixed group can be unbalanced between the two signs.

The one-return pilot took 0.20 seconds at 54,228 KiB. It projected a short run for three returns and the additional guard checks. The full process took 0.55 seconds at 119,000 KiB under a 1 GiB address-space cap. These are finite paid examples and exact local counts. The growth-amplitude and limiting-frequency questions are separate. [Named receipts and counts](results.json.gz)

```sh
check=research/COLLECTIVE-RENEWAL-20261219-001/checkAB
ulimit -v 1048576
python3 -B "$check/check.py" --pilot
python3 -B "$check/check.py"
```
