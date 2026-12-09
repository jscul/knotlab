# Does the layer above the kind hold at scale, without composition?

**Question.** The two-pin study found three native six-name sets of a three-condition form: two pins (sharing a name) force a four-name parity, every part free. None of them was two kinds of the five-name kind laid in a row, within a search of one or two added neighbouring names ([two pins](../TWO-PINS-20261209-001/decision.md)). Three sets on two histories is a thin base for "a layer above the kind exists without composition". Does it hold at scale? How many sets have the form, under which law, and how many survive a wider middle-name search? If it shrinks, say so.

## Part 1: the census at scale ([census](layer_census.py))

**The histories.** Every history of the rate-by-size sample that holds the kind at 150 names: 146 under law A and 41 under the walk law ([rate](../KIND-RATE-20261209-001/decision.md)). Each is regrown with its law's grower and cut at its stored 150-name read, which is checked by its name and knot counts.

**The pins.**
- **First pin:** each kind set's pinned pair with its sign.
- **Second pin:** each pair inside that kind's triple, and each pair (a, q) of the first pin's first name and a triple name, both signs. For first pin (a, b), the pins (a, q) and (b, q) are one constraint, so only (a, q) is kept.
- **Not read** (the advisor's list): sets where neither pin is a kind's pin, histories with no kind (the matched control reads some), second pins outside the kind's names (the kinds study's check sets), and the disjoint-pin family "a ~ b and x ~ y force w ~ z" whose parity holds a pin's own pair (three conditions of width 2; the two-pin referee found none on 418 disjoint pin pairs).

**The census** is the two-pin study referee's exact method, written again:
- the exact forced spaces under each pin and under both, with each name's signature;
- every forced four-name parity under both pins that neither pin forces alone;
- its set S (the pins' names and the parity's), kept at six names or more when it carries exactly three independent conditions. The four names of the parity come from four distinct classes of names tied under both pins (a tied pair of free names inside it would make a fourth condition; the disjoint-pin family above is the exception, and is not read);
- each kept S read word by word: it is of the form when it allows exactly the words other than "both pins hold and the parity takes the other value". Every name then lies in a condition, so every part is free.

**Events.** One pin pair with one parity of four tie classes is an event; it gives a set for each choice of names from its classes, so sets overcount events. Both are reported.

**What explains an event** (the advisor's controls):
- **Span:** whether the parity lies in the span of the two single-pin spaces (a sum of two one-pin facts).
- **Test A:** a kind on the stage whose pinned pair the two pins tie (neither alone), with its four names in the event's four classes. The event is then the two pins forcing a kind's pin.
- **Test B,** when A fails: a pair tied under both pins (neither alone) whose own pin forces the parity modulo the ties of both pins (the first 400 such pairs). The event is then a two-pin tie composed with a one-pin fact.
- An event passing neither is a candidate for "without composition".

**The middle search.** For each set found, two five-name sets of the kind on the stage whose names cover the set, with the names they add (the middle) lying in both. The kinds are the stage's complete list at this read (the rate study's reader). Two kinds can add at most two names to a six-name set and one to a seven-name set; the search is wider than the two-pin referee's only in where the middle may lie (any name of the stage). It cannot see a composition of a kind with a knot or with a four-name two-pair set; tests A and B speak to those.

**Controls** ([controls](controls.py)):
- **Positive:** two least stages laid in a row (the two-pin study's build); the census must find its seven-name set with a middle.
- **Explicit pins:** law-A seed 9 at read 300 with the check set's pins (21, 51) and (23, 44), which no kind gives.
- **Matched:** shared pin pairs not on a kind, (a, b) and (a, c) from names below 40, 40 per history, on 40 law-A and 20 walk-law histories holding the kind and on 30 per law holding none. Without it, "above the kind" is built in by seeding from kinds.

**Known answers** ([known](known_answers.py)), on stored stages with the native kinds' pins: law-A seed 0 at read 200 must give the referee's {2, 5, 9, 29, 38, 59} and {3, 12, 25, 31, 52, 58}; seed 2 at read 200 must give {12, 17, 37, 39, 114, 134}.

## Part 2: the first names, alongside ([first names](first_names.py))

On each of the 16 stored histories at reads 400 and 600, every set of the kind lying wholly in a window of 100 names is read exactly. Windows start every 50 names, so every set spanning at most 50 names is seen; a set spanning more than 100 names is never read (a window of all names from 100 up was out of budget). Is the kind held on names of 100 and up, or only on the first names?

## Seen before the freeze (timing checks)

- **Known answer, law-A seed 0 at read 200:** exactly the referee's two sets, and no other set of six names or more. Neither is covered by two of the stage's 27 kinds.
- **Rate-sample history 7,000,002 (law A, 9 kinds at 150 names):** six six-name sets of the form, one event (pins 60 = 108 and 0 ≠ 60), its parity not in the span of the single-pin spaces, explained by neither test A nor test B (60 of 218 pairs tried at the time; the frozen cap is 400). None is covered by two kinds. 11 seconds.
- **Positive control:** the built stage's seven-name set is found, with a middle.
- **First names on walk-law seed 1:** window 0 holds the two native sets at read 400 and two new ones at read 600; no later window holds any; 2 minutes.

## Frozen predictions (the advisor's)

Weighting: the rate sample (these growers at 9/10).

| Prediction | Credence |
|---|---:|
| Law A: a set of the form on 12 to 60 of 146 histories (centre 30) | 0.75 |
| Law A: on 8 or more | 0.93 |
| Walk law: on at most 5 of 41 / on at least one | 0.85 / 0.65 |
| Law A's share above the walk law's | 0.8 |
| Law A's sets between 50 and 600 | 0.7 |
| Events at most half the sets | 0.75 |
| Six names, shared pins, one pinned name in the parity: at least 70% of law A's sets | 0.78 |
| A seven-name set / an eight-name set / a disjoint-pin six-name set | 0.4 / 0.1 / 0.45 |
| Sets with a two-kind cover at most 10% / none at all | 0.8 / 0.45 |
| Known answers: law-A seed 0 as timed / seed 2's set found / another set with it | 0.98 / 0.93 / 0.5 |
| Test A explains half or more of law A's events | 0.6 |
| A tenth or more of events pass neither A nor B | 0.5 |
| No set on a law-A history with one pinned pair | 0.45 |
| A set wholly inside a window starting at 100 or later, on the 16 / at 50 or later | 0.12 / 0.35 |
| Window 0 at read 600 holds a set absent at 400 on 8 or more of the 16 | 0.6 |
| A census job over an hour or dead at the cap | 0.3 |

The advisor's predictions on the timing history (test A explains its event, 0.75) and on law-A seed 0's first event (0.55) were made before test A ran on 7,000,002; there it failed.

## Decision

Per law: histories with a set of the form, sets by shape, sets with and without a middle. A "none" (no middle, no later window) is unverified until refereed.

**Compute.** About 10 to 120 seconds a history for the census (more with test B), 2 minutes a history for the first names, and the controls (130 histories at 40 pin pairs): about an hour on 12 processes at most, each capped at 8 GB.
