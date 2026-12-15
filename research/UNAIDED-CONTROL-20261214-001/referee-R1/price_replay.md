# Exact tape prices and planted keeper control

**Confirmed with a qualification.** Both prices and single-birth omission counts reproduce. The reported keeper counts are four and five. With the losing birth retained, the two controls give three and five keepers and still pass the required minimum of two.

The replay used the original tape data, the prior referee's incidence reader and the prior referee's literal Boolean decision diagram. It checked all 42 prefix menus by both methods, including the menus before the first birth and after the last. The literal replay made 63,456 pair queries and checked all 4,096 words of the first-birth relation. The control used separately derived closure membership and checked every omission with both readers. [Replay](price_replay.py) · [Exact values and omissions](price_replay.json)

| Planted tape | Births | First names, from seed | Uniform pairs, from seed | First names, after first birth | Uniform pairs, after first birth |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two contributions inside one six, probe (13, 3) | 17 | −43.312531 | −42.635081 | −41.865373 | −41.187923 |
| Three contributions, probe (68, 135) | 23 | −60.389213 | −60.278087 | −58.942055 | −58.830929 |

The table gives base-10 logarithms of exact rational probabilities. Under first names, each of the two orders of a permitted pair contributes one first-name probability times one conditional partner probability. Under uniform pairs, one pair receives the reciprocal of the whole menu count. The replay multiplies the corresponding probabilities along the exact named tape. Other permitted orders or name correspondences can realize the same refusal.

## Recurrence and the late bound

The literal first birth `(1, 2)` leaves names 3–8 and 9–14. A word is missing exactly when both sixes are mixed and their total parity is odd. This is the same relation used by the exact restart theorem. If the tape has (B) births including the seed's first birth, a separate sibling trial under uniform first names pays for six preparation births and (B-1) continuation births. The theorem gives per-trial success probability at least

\[
\prod_{i=0}^{B+4} \binom{6+4i}{2}^{-1}.
\]

The log bounds are −63.081806 and −85.443454. Each fixed tape recurs almost surely in infinitely many separate local trials with a name correspondence and unrelated births allowed between its local payments. This theorem gives a per-trial lower bound and leaves the rate per global birth open. [Exact restart theorem](../../MOVE-CHOICES-20261212-001/free/occurrences.md#an-exact-restart-under-uniform-first-names) · [Tape probability argument](../../PRODUCTIVE-CHOICES-20261214-001/binding/price.md)

| Probe | Losing birth | Earlier single omissions that restore the meeting | Other omission with no later user |
| --- | ---: | --- | --- |
| (13, 3) | 17 | 5, 7, 12, 13, 16 | None |
| (68, 135) | 23 | 5, 7, 9, 15, 16, 19, 20 | Birth 22 issues probe name 135 |

All retained births are legal in these omission replays. There are five and seven individually necessary births. The one additional omission with an unused six leaves the probe undefined, giving seven restorations in eight omissions with no later user and seven in seven defined comparisons. The uniform-pairs theorem bounds individually necessary earlier births on the eventual tail almost surely. A fixed finite history has positive probability under that weighting and may precede the tail where the theorem applies. Omitting an entire closure and the later births using its names is a different intervention. [Late bound](../../FREE-CAUSE-20261212-001/turnover/price.md)

## Control and what it verifies

| Probe | Minimal candidates | Keepers | Keepers retaining the losing birth |
| --- | ---: | ---: | ---: |
| (13, 3) | 4 | 4 | 3 |
| (68, 135) | 6 | 5 | 5 |

Both probes meet the ordinary loss filter. No candidate omission in either planted tape drops an extra later user. In the two-contribution tape, withholding the growth inside the six issued at birth 9 includes birth 17, the losing birth. The other three keepers restore the meeting with birth 17 retained. In the three-contribution tape, the candidate from the six issued at birth 10 removes birth 23 and earlier birth 22, which issues probe name 135. Its omission therefore contributes no keeper. The planted controls pass even when the loss-causing birth must remain, and their zero extra users leave the effect of large user removals in free histories open.

The pilot checked four menus per tape in one second and put a complete replay under twelve seconds. The complete replay took about four seconds on one CPU under the eight-GiB cap. This check covers the two recorded tapes and their omissions. The free histories and matched omission controls are outside this check.
