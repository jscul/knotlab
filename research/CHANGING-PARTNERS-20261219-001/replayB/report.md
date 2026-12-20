# Matched triple records on the same reached roster

Every subset of the founding switches paid through the common third payments for one, two, three and four records. These are 30 exact named histories from one eight per history. Each launch makes the required triples and sixes by crossing two ordinary mixed sixes three times and repeating on two of their issues. Before the third payments, exchanging X and Y within exactly the switched records makes the entire missing table agree with the all-cross history. After the third payments each switch replaces a separate ten by a separate even six, adds four names to the continuing part, and multiplies the missing-word count by 290/279. [Registered comparison](../usage.md)

The replay counts actual binary words. For each part, it checks the required mixed groups and the conditional restriction on a switched four and six against the literal table. It then enumerates the small local word counts and combines them at the part's fixed total parity. Exact agreement of the count and the inclusion checks certifies the entire product of the parts. After the third payments, a permutation of whole records within the switched and unchanged roles identifies all settings of the same switch count. The named outcomes distinguish all settings through the individual X-to-five trials.

| Switches among four records | Separate parts | Continuing names | Offered pairs | Chance first name is in a ten |
| --- | --- | ---: | ---: | ---: |
| 0 | Four tens | 80 | 3,340 | 1/3 |
| 1 | Three tens and one six | 84 | 3,636 | 1/4 |
| 2 | Two tens and two sixes | 88 | 3,948 | 1/6 |
| 3 | One ten and three sixes | 92 | 4,276 | 1/12 |
| 4 | Four sixes | 96 | 4,620 | 0 |

In the four-record comparison, the same first payer and either founding partner cost 1/3,540 for the first record. Its second ordered payment cost 1/80 on the crossing history and 1/5,360 when switched. Its third cost 1/500 and 1/7,500 respectively. The receipts include both payer orders. Every price uses uniform eligible first name and then uniform legal partner across all parts.

## Uses and controls

- Of 124 named X-to-X trials across the settings, 31 paid. A pair paid exactly when both records used the original crossing. Paying those legal pairs left 54 checked offers on unaffected records with their previous verdicts. The protected fives still paid with one another on every setting. Choosing the active issue in each record also restored a payment, using D on a switched record.
- Three named outside payments were interleaved in every history. The second and third each spent a name produced by a previous outside payment. The outside payer names and fresh slots are the same on all subsets, and all three payments succeeded. Moving all three outside services ahead of the recorded operations preserved the whole ready table under the corresponding fresh-name map in the all-cross and all-switched one- and four-record controls.
- Exchanging the two triple first payers, or reversing the first payer of the second payment and adjusting the rival, preserved the entire ready table in the one-record controls. Starting with the six payer first instead, the matched partner swap still gave a legal crossing-first history and the same ready table. Its first issue stayed active.

The four-record single-subset pilot took 0.25 seconds at 73,508 KiB. It projected about four seconds for the sixteen subsets. The full four-record process, including two outside-order controls, took 2.17 seconds at 200,940 KiB under a 1 GiB cap. The checks verify the matched switches and first-touch uses on prescribed legal histories. The review addresses frequency under unrestricted growth. [Exact receipts and counts](results.json.gz) · [Independent review](../reviewB/report.md)

```sh
check=research/CHANGING-PARTNERS-20261219-001/replayB
ulimit -v 1048576
python3 -B "$check/run.py" 4 --mask 15
for k in 1 2 3 4
do
    python3 -B "$check/run.py" "$k"
done
```
