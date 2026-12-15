# Who caused the watched separation?

[Literal calculation](probes.py) · [Individual payments](probes.json)

The two histories from the [64-name comparison](../../TOUCH-THE-CHANGE-20261214-001/counts/check.md) still have a common intact group 27 through 32. Use 27 from it as the fixed older substitute. Independently compare the older six participating in the original condition, 75 through 80 in the first history and 51 through 56 in the second. The [same matching](../../TOUCH-THE-CHANGE-20261214-001/counts/check.md) sends the first six to the second as a set. The two watched meetings are 6 with the matched single name, and 28 with 37.

* Pay 35 with 41, then the new 93 with 87. The first birth costs 1/1952 and the second 1/2210 in either history. The matched single name meets 6 until the second draw. It loses that meeting only in the second history. Paying 27 with 87 instead keeps every old meeting on both replays. Yet a member of the older participating six can also cause the loss. In the second history the whole new six and that older six can exchange places in the missing relation. In the first history it is the six containing 27 that can exchange with the new one.
* Pay 35 with 36, then 93 with 82. The first history keeps the matched single with 6 and the second loses it. Now 37 loses 28 in **both** histories. Replacing 93 by 27 keeps all old meetings. Replacing 93 with a member of the older participating six keeps 37 with 28 but loses the other watch. Different conditions are being spent at the same draw.
* Change the first payment back to 35 with 41 and retain 93 with 82. The meeting of 37 with 28 now survives in both histories. The earlier condition still splits the other watch in the second history. This is a legal rival for the first payment at unchanged cost.

The six issued by the second actual payment exchanges with the older six containing 27 in every one of these cases. Whole exchange here follows by equality of the full reduced Boolean functions on all remaining names for every pair of weights 0 through 6 on the two proposed groups. The names within each six are all unspent and occur in just their own issuing knot, so one word of each weight suffices. This exchanges groups while preserving their internal roles. It need not exchange a single member alone.

The calculation projects the primitive allowed relation at every birth. From the repository root run

~~~sh
prlimit --as=536870912 -- timeout 40s python3 -B research/PASS-THE-ODDS-20261214-001/literal/probes.py
~~~

The two-history pilot with --pilot took 0.22 seconds. All six tests took 0.58 seconds at under 62 MiB against an estimate of 0.66 seconds.
