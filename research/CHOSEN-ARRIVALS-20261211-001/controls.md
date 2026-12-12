# Checking the two implementations against one another

I fed the [twelve schedules](referee/prefixes.json) of the literal state-set checker into the separate [reader of unordered knots](replay/reader.py). The reader received just the knots then present, the choice of start and the version of the law. No target or earlier product identity was passed to it. [Comparison](compare.py) · [Counts](compare.json)

* All 6,850 writes after the initial knot were offered and took a fresh name. The initial roles were unique at all 36 revised claims.
* In 18 cases a second carrier was tested before the claim and remained unused. It was refused in all 36 tests at the pending and finished stages. There is no requirement that an individual carrier win.
* The reverse meeting was refused in all 36 controls. Restoring it offered the missing arrival exactly in the 18 cases where the old arrival had not been made.

The twelve histories are chosen checks, with common prefixes. Their counts cannot estimate chances. They also give a short strict consequence of [uniform draws](probability.md). In the variable version both keeping and losing the old measurement have positive probability. A prefix through the chosen V at 4 suffices, and in each start a prefix of each kind is legal. The finite product of the conditional probabilities of its individual writes is positive, and the return continues almost surely. Thus the chance that the old measurement persists lies strictly between zero and one. Measuring the chosen V instead succeeds almost surely.

From the project root, run the following with assertions on. A pilot through the first early choice took 0.16 s. The full comparison took 26 s, under 18 MiB peak resident memory.

```sh
D=research/CHOSEN-ARRIVALS-20261211-001
prlimit --as=536870912 .venv/bin/python -B "$D/compare.py" --pilot
prlimit --as=536870912 .venv/bin/python -B "$D/compare.py" | cmp - "$D/compare.json"
```
