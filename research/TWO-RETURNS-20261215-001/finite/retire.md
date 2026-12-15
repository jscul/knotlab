# Independent original-retirement prices

[Bottom-up checker](retire.py) · [Original calculation](../main/retire.py) · [Why an original double is necessary](../main/old.md) · [The exact fourteen-name menu](check.md)

The independent count reproduces the two lower bounds after 120 tracked services, keeping at most eight helper groups. A tracked service here means one that hits at least one name still retained in the calculation. Retirement means the original group reaches two names by singles. A double on the remaining opposite pair is outside the original-double event, which requires paying two original names while at least three remain.

| Starting tracked groups | Either mode, chosen adaptively | Always two kept endpoints | Always one kept endpoint |
| --- | ---: | ---: | ---: |
| One original five, helpers five and six | 0.67421159 | 0.67421349 | 0.99569104 |
| Both original fives, helper six | 0.56043742 | 0.56082354 | 0.99043616 |

Each entry is rounded down through the calculation at scale `10^8`. Only the adaptive column is used to bound the unconditional drawing. The pure modes help identify the cost of restricting the partner source. They need not themselves be realized at every service of an actual family.

## Why the two modes cover the drawing

The tracked ordinary groups still at size three or above lie in one complete actual part. Distinguish original groups from helpers even when their sizes agree. Suppose that part has size `s` and there are `m` retained names. Conditional on touching a retained name, a pair has two retained endpoints with probability `(m−1)/(2s−m−1)`. Given two, its retained pair is uniform among the `m(m−1)/2` pairs. Given one, its retained member is uniform among the `m` names. Outside work can change `s`, including while one waits for the next tracked service. Taking the smaller continuation value in the two pure modes is a lower bound at every actual cut, and therefore for every mixture encountered during that wait. The next touch arrives almost surely while retained names remain available. Their first-name chances alone give a divergent cumulative probability over further global births.

The reimplementation works bottom up across all 4,455 size-multiset states. It counts same-group doubles, same-size pairs in different groups, and pairs in different size or original-status classes separately. An original double ends the retirement event in failure. A helper double removes that helper from tracking. A single use shortens the tracked group, and a cross with at least one retained endpoint adds its fresh ordinary six. At size two a tracked group leaves the count; original groups meeting this condition have retired. Surplus helpers are forgotten by retaining the eight largest. This turns those names into possible untracked partners. Work using no retained name leaves the recorded state unchanged. The cap and finite horizon define a sufficient event for retirement before any qualifying original double. Each successful retired original can have no such double later.

## Applying the price to an assay in a fourteen

Once a full prepayment `J` part is prospectively identified, the next payment **in that part** is a uniform choice among all 91 unordered pairs of its fourteen names. Exactly 36 cross the two named sixes and give the `J` paid roles, as verified in the full tables. No other part can change this part while one waits. At every outside-interleaved draw the chance of paying this part factors from a uniform choice inside it, so the conditional cross probability on its first service is `36/91`. Choosing among prospectively available hosts by their current state, or waiting for a host to reach the exact fourteen, leaves this per-assay price valid. Selecting the host after seeing its paid pair would not be such an assay.

For a restricted route that requires an original double **before** a single eligible assay, the resulting upper price is `(1−0.67421159)·36/91` for the one-five gate or `(1−0.56043742)·36/91` for the two-five gate. If there can be multiple eligible assays, the same conditional price bounds expected successes by `36/91` times the expected number of eligible assays, counted once per actual service. A bound for the chance of any success then needs a bound on the number of assays. The retirement calculation supplies the prior gate. It does not limit the number of later hosts or qualifying tests created after that gate.

The cap-four, horizon-twelve pilot took 0.05 seconds and 12,644 KiB. The cap-eight, horizon-120 run with both pure controls took 1.33 seconds and 19,052 KiB. The independent comparison against the recursive source run used the same 1.5 GiB cap, and the source run took 2.61 seconds and 103,816 KiB. Reproduce with `python3 -B research/TWO-RETURNS-20261215-001/finite/retire.py 8 120 --alternative-modes`.
