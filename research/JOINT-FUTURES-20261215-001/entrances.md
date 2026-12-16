# Direct check on one issue at either entrance

The [proof](transmission.md) uses an order on what can be required at a single intact issue. The [enumeration](entrances.py) checks the two starting assertions without applying any backward update. On q places write out the mixed words of each parity. List all disjoint families of nonsingleton groups, with remaining names as unmarked. For each word retain the entire exterior together with the vector of parities on the groups. Such a setting witnesses the required product exactly when its list contains all $2^{s-r}$ possible assignments on the groups, with s total marked places and r groups. Check every choice of even requirements on even-sized groups.

| Fresh names | Questions | Yes at even | Yes at odd | Only at odd | Changes to an odd requirement checked at even, odd |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 | 31 | 10 | 27 | 17 | 12, 19 |
| 6 | 579 | 336 | 548 | 212 | 435, 511 |
| 8 | 16,139 | 12,083 | 15,760 | 3,677 | 17,290, 18,467 |

Every yes at even is also yes at odd. For every successful question at each entrance, any **one** free even-sized group may additionally be required odd without losing success. This may use a different witness, but all the groups must still work together. Counts concern questions, without weighting by draws. These finite checks by themselves prove neither the order on arbitrary sequences nor a claim about typical behavior.

The first twenty families of groups at q=8 took 0.01 seconds and 11,208 KiB. The 4,140 families at eight, 203 at six and 15 at four suggested a few seconds, allowing for the extra group requirements. The [full receipt](entrances.json) took 0.44 seconds and 11,812 KiB within 256 MiB. From the root use

~~~sh
r=research/JOINT-FUTURES-20261215-001
prlimit --as=268435456 -- python3 -B "$r/entrances.py" | cmp - "$r/entrances.json"
~~~
