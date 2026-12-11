# Growth can wait until the write that chooses its input

**Yes.** The first helper does not have to remember a choice. There is even a rule starting with one unmarked knot, adding a single knot per birth, that needs no saved decisions or birth order. Every fair order keeps making products that are essential for later returns. [Rule](instrument.md) · [First return](roles.md) · [Independent review](referee/report.md)

## What changed

The [earlier rule](../FRESH-RETURNS-20261211-001/first_step.md) reserved its sixth knot for one of five inputs. All five choices gave the same six knots. The new rule waits. With the old five names identified, let any of them use that helper. The seventh knot names the input. Giving each advance a fresh helper works if each ready *target* eventually gets its turn. But it can fail under fairness to *pairs*. One stream can take every new helper, making the other pairs disappear just as fast as they appear. [Comparison](private.md)

Keep a single helper available to all advances. Now even the choice of which name is the helper can wait. Start with one knot, pick any pair and grow six knots on it. At each birth, try all roles for the six remaining names and both orders of the common pair. Offer any actual pair permitted by at least one interpretation of the knots now present. A new birth rules out all interpretations that would have forbidden it. No ruled-out interpretation can return. One interpretation therefore works for the whole history. [Proof from the unordered knots](parse/proof.md)

At six knots there are 1,440 assignments. The next knot leaves 480. It need not decide which of its two inputs is the helper. The first claim to start a returning stream resolves the last ambiguity. Until then two seeds can exchange their entire chains. The earliest this can happen is **31 knots**. One order took 127, and no common finite deadline exists. Fairness asks only that a pair which stays available is eventually used. A persistent offer remains the same actual pair through other advances. [Fair-order proof](fair/proof.md) · [Examples](finite/replay.md)

**Under conditional uniform draws over distinct eligible pairs, the same result holds with probability one.** At n knots each assignment permits at most n+2 pairs, so even the union grows at most linearly. The chance of missing one continuously offered pair forever is zero. This gives every level in one history. It does not estimate the waiting time. [Weighting and proof](random.md)

## What the logic itself tells us

**The full set of allowed states suffices.** For a distinction x, look at every allowed state. Can x change alone exactly when two particular other letters differ? In this family that identifies a name used only once and the two names it occurs with. Forget x and repeat. This recovers every written knot and hence the complete list of next offers from the allowed states on all current names. A 23-name case gave the same eight choices from its 53,922 states as from its 21 knots. [Proof and limits](recovery.md) · [Combined check](state_offers.json)

The promise matters. Adding an already implied knot leaves the same allowed states. Forgetting the helper and a private distinction can make two legal advances indistinguishable. The result concerns intact prefixes of this rule with all distinctions retained. The rule still supplies the test for making an advance or a meeting. The states do not select that law among other possible laws.

**Why this counts as feedback.** After assembly omit one private knot at a selected meeting. Keep all other knots and names. The next return and every later one cease to be forced, even compared with all rival producers. Restoring the pulse buys that pulse. Restoring the missing product brings all later returns back. Changing to one shared helper requires a different finite-change witness. Removing the helper's own knot releases all advances together, leaving only the five starting signals made. [Allowed states and omissions](logic/proof.md)

## What the checks establish

The coordinator proposed waiting to choose, reusing the helper, testing all role assignments, and testing recovery from complete states. Separate investigators supplied the introduction proof, fair transfer, allowance and source checks, and bounded replay. A separate same-task reviewer challenged the proofs and reimplemented the unordered reader and state test. V2 checks support the mathematical arguments. There is no external replication or novelty claim. The [prior comparison](prior_work.md) distinguishes this result from learning a law.

The [combined replay](crosscheck.py) compared the two readers on the four 32-knot histories and at each step through a separate 202-knot history that still had two interpretations. It checked all eight private omissions at the first four required products and both repairs on a 318-knot pattern. Returns were measured through the pulse at 16. The pilot took 0.17 seconds and the full check took 1.42 seconds with a measured peak below 24 MiB, under a 768 MiB cap. [Results](crosscheck.json)

```sh
prlimit --as=805306368 -- .venv/bin/python -B research/DEFERRED-INPUT-20261211-001/crosscheck.py
```

**Intuition.** The pattern rules out possibilities as it grows. The rule keeps every interpretation compatible with the evidence so far. The [comparison with learning](prior_work.md) suggests asking which distinctions preserve the alternatives that still matter. The evidence establishes the exact intersection of compatible choices and the need for the common helper in this particular realization. It does not establish that any rule for feedback needs a permanently shared distinction.

## Decision

| Scope | Verdict | Why |
| --- | --- | --- |
| Delay the choice of input | **Status:** Successful · proved | One unchanged rule starts with a single knot |
| A new helper for every advance | Retire under pair fairness | A stream can take every new helper |
| Dependence without a stored history | Capability gained | Full allowed states recover the written knots |
| G5 Dynamics and G17 Typical and rare meeting patterns | Capability gained | Every fair order succeeds, including almost surely under uniform pair draws |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Recover the next offers from possibilities alone | 3/3 — Barrier | 3/3 — Ready | Test changing one name at a time → proof or conflicting prefixes | Selected · started |
| 2 | Let the products renew the helper | 2/3 — Substantial | 2/3 — Testable | Use the first product in place of the helper → two necessary returns or a failed repair | Alternative · deferred |

**STOP on #1.** The single-change test settled the most direct challenge, whether the law still needs the distinction between written and implied knots supplied from outside. The proof covers every intact prefix. The finite checks went through 23 names. The second direction asks if a product can take over the one service whose loss releases all advances. A product is already forced when the common names agree. Using it elsewhere could change the deletion and restoration tests. That would be a new rule.

**Corrections:** None. The previous impossibility concerns a different set of histories.

**Goals:** G5 and G17 advanced. B402 is answered for this rule.

**Assumptions:** A510 challenged with a different rule. Record the new rule and weighting as scaffolds.

**Scaffolds:** Six initial knots on a pair, reusable helper, whole-pattern reading, supplied roles and count rules, fair order or uniform weighting.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 deferred. Neither requires recovery of the next actual offers.

## Final report as sent

2026-12-11 13:18 PST

**Yes. Growth can wait to choose the input until it writes the knot that uses it.** We proved a stronger result. Starting from one unmarked knot, one fixed rule sustains an endless sequence of productive returns without storing the roles, earlier choices or birth order. It works in every fair order, and [with probability one](https://github.com/jscul/knotlab/blob/main/research/DEFERRED-INPUT-20261211-001/random.md) when each currently offered pair is equally likely.

The key was to keep the sixth knot’s helper available to every input. At six knots, 1,440 assignments of roles fit. The seventh knot leaves 480. The first birth that starts a return settles the last ambiguity. **That can first happen at knot 31.** One replay took 127, and a fair order can delay it arbitrarily. [Why 31](https://github.com/jscul/knotlab/blob/main/research/DEFERRED-INPUT-20261211-001/roles.md)

**The possible combinations alone tell us what can happen next.** Given the full allowed states on every distinction of an intact finite stage, we can recover every written knot and every legal next pair. The rule still supplies which kinds of streams may meet and how to compare their counts. [Proof and limits](https://github.com/jscul/knotlab/blob/main/research/DEFERRED-INPUT-20261211-001/recovery.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Delayed choice | **Status:** Successful · proved | No hidden reservation is needed |
| Fresh helper each time | Retire under pair fairness | One stream can take every new helper |
| Productive feedback | Preserved | Restoring one pulse buys one return. Restoring the product brings back all later returns |
| G5 Dynamics and G17 Typical and rare meeting patterns | Capability gained | One history reaches every finite level |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Recover the next offers from possibilities alone | 3/3 — Barrier | 3/3 — Ready | Test changing one name at a time → proof or conflicting prefixes | Selected · started |
| 2 | Let the products renew the helper | 2/3 — Substantial | 2/3 — Testable | Use the first product in place of the helper → two necessary returns or a failed repair | Alternative · deferred |

**STOP on #1.** The proof covers every intact finite stage. I’d pursue **#2** next. Removing the shared helper’s knot releases every advance at once. Can what growth makes take over that job? [Omission tests](https://github.com/jscul/knotlab/blob/main/research/DEFERRED-INPUT-20261211-001/logic/proof.md)

**Corrections:** None. The earlier obstruction still holds for choices made in advance.

**Goals:** G5 and G17 advanced. B402 is answered for this rule.

**Assumptions:** Updated A510 and added A511.

**Scaffolds:** Six initial knots on a shared pair, one reusable helper, the meeting arithmetic, access to the whole pattern and the stated order conditions.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 were deferred. Neither requires recovery of the next offers.
