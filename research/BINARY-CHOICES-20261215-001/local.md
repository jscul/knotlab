# One free choice inside the transferred group

[Design](design.md) · [Derivation](transfer.md) · [All internal pairs](local.json) · [Independent review](review/internal.md)

After three doubles on one fresh six and the cross (7,13), there are 22 internal names. A has five, B has five, C and D six each. There are 231 possible unordered pairs before checking permission. The common continuation would need 9,15 and 10,11 alive. Its last test uses only the new seventh issue and descendants. This calculation concerns possibilities and excludes outside choices. The full draw comparison is separate.

| On even entrance | On odd entrance | Number |
| --- | --- | ---: |
| Success | Success | 61 |
| Spent required name | Spent required name | 54 |
| Final living pair refused | Final living pair refused | 20 |
| Absent | Success | 60 |
| Absent | Spent required name | 24 |
| Absent | Final living pair refused | 12 |

The contrast (14,19) against (8,14) works. Only positive input offers the former, which permits the whole use. Both offer the latter, which leads to a real issue but fails its final test. **All 135 shared choices agree on their later outcome.** In this internal comparison the only change comes from which pairs are offered. There are successes on even entrance too. Of the 96 new choices, 30 use B,C and 24 of those can finish. A further 36 use C,D and all can finish. Thus neither the presence nor the frequency of later success can simply be identified with the positive entrance.

[Direct projection](local.py) starts at the two pure missing classes and keeps every old constraint at each payment. Both preparations pass the canonical checks on allowed words. The condition for a missing successor is that every incoming allowed filling be missing in the old relation at the same remaining letters. A refused choice is recorded before asking if it would have spent another required name. The direct pilot on 12 pairs took 0.13 s and 22,356 KiB. Scaling by 231/12 suggested three seconds and under 512 MiB. The full calculation took 0.70 s and 139,368 KiB.

~~~sh
r=research/BINARY-CHOICES-20261215-001
prlimit --as=536870912 -- python3 -B "$r/local.py" | cmp - "$r/local.json"
~~~
