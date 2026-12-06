# Why birth 86 needed birth 58

**In the fourth fresh history, removing birth 58 restored the missing word on ten complete original inputs per sign. Every restoring assignment could keep the later holder 45 and change 44 alone to reach an intact assignment.** The designated starting and introducing deletions kept the original Q words through 86, yet neither restored the later target. Their failures occurred at different births. [Complete signed chronology and causal checks](birth86.json)

The actual birth was (3,12,45), paid on (3,12). It excluded `0110` and `1001` on (3,4,44,45). Below, the first sign fixes 3=0, 4=1, 44=1 and 45=0. Complementing every value gives the other sign.

| History on the relevant signed states | First decisive birth | What happened |
|---|---:|---|
| Physical target | 73 | The mixed word `010` on the future (3,12,45) disappeared. Only `000` remained until 86. |
| Birth 58 omitted | 86 | All ten surviving source inputs gave `010` and retained the target. |
| Starting knot D omitted | 59 | The source original had 6=10=0. The birth introducing 45, (6,10,45), immediately required 45=1. |
| Introducing birth J omitted | 86 | Both source originals allowed the target through 85. They had 3=12=0, so 86 required 45=1 on both. |

Before 73, seven physical originals on the target could give 12=1. Every one had 6=25=44=1. Birth 73 wrote precisely that triple and excluded all seven mixed possibilities. The deletion of 58 admitted twelve additional originals with 12=1 and **6=44=1, 25=0**. Birth 73 admitted that mixed triple. Birth 81 reduced their support from twelve originals to ten. At 86 the two omissions of D and J still allowed one and two original inputs respectively on the older word `0110` of Q. The relevant value of 45 was already absent in D and disappeared at the target birth in J. [Stage-by-stage inputs and operand words](birth86.json)

## The two distinct changes

On every immediate restoration, (6,15,44) reads 111, 20=0 and 25=0. The only other written knots on 44 through 86 are its introduction (6,20,44) and birth 73 on (6,25,44). Both have unequal earlier operands. Flipping 44 alone therefore satisfies them and restores the intact birth 58; the value of 45 and every other name is retained. For example, on original `0xfbd3`, the restored assignment `0x1615393c000fbd3` becomes intact `0x1614393c000fbd3`.

The intact sibling test starts from a different set of **31** originals supporting the target immediately before 86. They all have 6=3=12=0 and 10=25=1. Birth 86 requires 45=1. Birth 83, (10,30,45), then requires 30=0. With all grown values released before 86, 14 originals permit only 30=0, eight permit both values, and nine require 30=1. Thus exactly 22 keep the sibling, while the other nine lose the entire original input. Every survivor has a pair of complete states differing only at **45**. With 30=0, both earlier knots using 45 have opposed partners and permit the change. For example, on original `0x293cf30`, the pre-birth state `0x1005c34aa93cf30` and post-birth state `0x1007c34aa93cf30` are such a pair. [All literal pairs, including both signs](birth86.json)

## How many old knots did the exclusion need?

Seventeen of the 120 physical knots are individually indispensable even with every other knot present. They comprise starting indices 7, 11 and 21, and upper births 3, 10, 11, 13, 14, 15, 27, 48, 53, 56, 58, 59, 73 and 86. Two deterministic removal orders produced inclusion-minimal sufficient sets of 29 and 34 knots. Each allows the same 14 target words, and removing any member of either permits the forbidden sign. The 29-knot set omits both D and J, so even deleting those two together preserves the exclusion. The smallest sufficient set has between 17 and 29 knots. Birth 83 determines which complete original inputs survive even though the endpoint exclusion has a sufficient explanation that omits it. [Two sufficient sets and individual removal witnesses](birth86.json)

These are retrospective explanations of one legally reached birth. All eleven comparisons paid at this endpoint, and the registered reading failed the intact-sibling and ancestral restoration requirements.

```sh
.venv/bin/python -B research/FREE-READING-FROM-58-20261205-001/mechanism/birth86.py --write
```
