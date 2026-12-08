# Does a native write take a four-name reading from 16 words to 12 at once?

## Final report as sent

**Yes, and often on one law at 9/10: one accepted write takes a full four-name set to exactly two missed pairs, every part free, for 771 sets at 324 writes in the two-name census. 389 of the sets are of B394's class (all-equal with one matching).** An implied knot is a set the stage constrains as a whole with every part free.
- **The rate.** About one old write in 27 makes such a change on one law at 9/10, one in 112 on open 94, one in 489 at 1/2 and one in 1,753 on closed 94. A single write often ties several names to one bit and makes many sets at once.
- **The mechanism.** B394's class forms when the stage already implies "a = b and c = d force t = a" and the write (a, b, t) forbids it. This is the form of the closing step in B394's worked example. The form of its lower step, a change at a knot holding none of the set's names, is not read by the census.
- **The sampled sets.** Of 121 sampled four-name facts with two pairs, 3 changed at one knot: two (1, 1), and one (2, 2) at a knot holding only one of its names. None is of B394's class.
- **Even and odd pairs never mix.** A four-name implied knot misses even pairs only or odd pairs only, for life (short proof in the finding).

Computed, refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · one-write 16-to-12 changes, no reader | **Status:** Successful · computed, refereed (confirmed with fixes) | 771 native sets at 324 writes, 389 of B394's class; the frozen census missed one set, found by two exact recounts |
| Local direction · four-name facts read from the states | Continue | One write can narrow a reading by two pairs; full parity classes are the next target |
| Broader exploration · B394, passing a reading up | Narrowed | The closing step's form is native and common; the lower step's form, and B394 end to end, are unread |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed) | A native write makes two-pair four-name facts at once, under every law tried |

**What was run.**
- **Part 1.** The 121 sampled sets' falls, by binary search over the stage's knots.
- **Part 2.** For every old write on 32 stored stages, every set holding two of its names that changes at it from 16 words to 12.
- **The referee** rechecked all 770 rows, built two exact censuses of its own, recomputed Part 1, and checked B394's example by truth table. Its exact census found one set the frozen script missed.
- **The recount.** A rerun with every skipped name checked by SAT found the same set.

[Fall test](births.py) · [Census](perwrite.py) · [Exact rerun](exactness/summary.json)

**The frozen predictions.**
- **Held:** at least one of the 121 at one knot (3); 1 to 3 of them; some (1, 1) at one knot; a quarter of the falls at knots holding two names (43%).
- **Failed:**
  - no (2, 2) at one knot (one, at a knot holding one name);
  - some (0, 2) at one knot among the 121 (Part 2 has 389);
  - a change within the first 100 old writes of an open 94 tape (first at 141).
- **Did not occur:** a set at one knot only because its youngest name was born there.

**Next step:** Research directions. The coordinator has already chosen the four-name sets followed forward and the exact search for a faithful parity class (the advisor's earlier directions 1 and 3); these are the directions beyond them.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Every four-name fact with two or more pairs at a stage: set each pair equal, then unequal, and list the exclusive-ors forced | 3/3 if a pair is tied both ways (a full class), else 2/3 | 3/3 | One law 9/10 seed 0 at name 300, pairs among the first hundred names → the stock by class, law and form of fall; sample pairs uniformly if over an hour a stage | Alternative · to fold into the forward study |
| 2 | B394 end to end on native sets | 2/3 | 3/3 | Among the 111 rows whose tied pair is in no knot, plant the three writes of B394's copy on 20 → one legal copy with the older reading as its only source, or the gate's reasons | Alternative · deferred |
| 3 | The make of a one-write change | 2/3 | 3/3 | On 30 rows, the fall knots of the five-name premise and its least set of knots → the share of premises formed at one write | Alternative · deferred |
| 4 | The rate by law | 2/3 | 3/3 | The fixed census on stored walk-law and 3/10 histories → the rate per write against old writes per name | Alternative · deferred |
| 5 | A parity class by joining native halves | 3/3 | 2/3 | The least faithful support of 20 native (1, 1) rows, each joined with a mirrored one → a faithful even class, or each near miss's lost word | Alternative · only if the exact search ends empty |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks:
- **Its bunching claim holds.** On seed 0, 148 sets at 47 writes, with 31 and 25 at two writes. Over all stages, 771 sets come from 324 writes. I added rates per write beside rates per set.
- **Its exactness flag holds.** The referee found the missed set independently, and my rerun with every constant name checked agrees: 771.
- **Its "larger steps dropped" holds for the frozen script.** The exact rerun keeps every narrowed set and finds no step ending at three or four pairs in this form.
- **Its B394 points hold.**
  - The lower step's form is unread, not absent: 31 of the 56 falls of the sampled (0, 2) sets are at knots holding none of the set's names.
  - 111 of the 389 (0, 2) rows have their tied pair in no knot (its prediction: at least one, 0.90).
- **Its even-and-odd fact holds,** with the short proof given in the finding. No sampled or census set mixes.
- **Where I differ.** None in order. #1 belongs in the forward study as its stock census, as the advisor says. #4 must not repeat the other thread's walk-law counts.

**Corrections:** Two, both logged in docs/CORRECTIONS.md. Neither blocks the theory under test (B394).
- The instrument said earlier rosters showed the change only with a supplied six-name premise; the record shows only that its example used one.
- The instrument called the census exact; it missed one set, so the totals are 771 and 389, not 770 and 388.

**Goals:** G18 and G17 checkpoint.
**Assumptions:**
- **A479 is new:** read one-write changes only on sets holding two names of the write.
- **B394** is narrowed: its closing step's form is native, its lower step's form unread.

**Scaffolds:**
- **The two-name form (A479).** The counts are lower bounds and are about the form. That a native write makes the change at all is about the model: every write is an accepted birth under its law.
- **The stored order of the 94 lower's knots** (Part 1's falls inside the lower). The three one-knot sets are on one-law histories, where the order is the birth order, so they do not depend on it.
- **The probe weighting behind the 121.**
- **What should replace them.** The stock census of direction 1, which reads every two-pair fact at a stage without a probe.

**Advisor:** Fable 5.2 reviewed the design before the freeze. It replaced the fall test's gaps with assertions and controls, dropped the two-payer test, proposed the per-write census and set the predictions. At the close it found the bunching and the exactness gap, separated B394's two steps, stated the even-and-odd fact and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
