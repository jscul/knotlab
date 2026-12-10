# A ladder: a stream, a stream that keeps starting streams, and one that keeps starting those

**Three exact levels, read with no order. A gun keeps starting streams at a fixed step (level 2). A gun whose fired streams each cross the doubling counter keeps starting streams that each keep starting streams (level 3). And in every medium of this class, a made set holding a level-3 stream cannot repeat.**

- **Level 2.** A stream between two streams advancing the same count starts a new stream every five steps: the literature's gun. Exact (SAT equals the closure).
- **Level 3.** The gun fires E streams every three steps; each E stream meets the counter's streams at i = 2ⁿ and starts a Z stream at every 2ⁿ beyond a threshold, so every E stream keeps starting streams, and the gun's stream P is level 3. Exact claim (Z begins at (2ⁿ, 1 + 3k) exactly when n ≥ 1 and k < 2ⁿ), proved by hand and checked to size 2048.
- **The counter matters here.** With a second gun in its place only four E streams keep starting streams (four residue classes covering everything), and P is only level 2.
- **And in general** (the referee's lemma): if the made set repeats (a finite union of arithmetic sets), only finitely many streams are level 2, so nothing is level 3.
- **Not new in kind.** Each level is a new supplied meeting; nothing carries one level to the next and nothing at level 3 is fed back. Three built layers, not lesson 12.3's tower or recursion.

Proved and computed; refereed (confirmed with fixes). [Finding](finding.md) · [Proofs](proof.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · three exact levels, or a bound | **Status:** Successful · proved and computed, refereed (confirmed with fixes) | Levels 2 and 3 exact; level 3 needs a made set that does not repeat (L4) |
| Local direction · levels in supplied media of streams and meetings | Continue | Levels stack by adding meetings; whether one medium stacks without end is open |
| Broader exploration · new in kind, not only in what is made | Searching | Every level here is built; guns of unbounded period not found |
| Long-term goals · G5 Dynamics, G17 Typical and rare meeting patterns | Capability gained | A configuration that makes makers; its arithmetic precondition |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Levels without end in one fixed medium (kinds fed back), or a bound by the number of kinds | 2/3 — Substantial | 2/3 — Testable | The level-4 sketch by closure as a control; then a medium with two counters fed back (A advancing (1,1), B advancing (2,1), meetings (A, V → B) and (B, H′ → A) with a mirrored counter) read by levels to size 2048 → a family on which infinitely many of its own members rest (a nonempty kernel, proved by rival arithmetic), or a proof that a cycle of kinds fills its indices (level at most kinds + 1) | Selected · awaiting go-ahead |
| 2 | A source of guns: guns of unbounded period | 2/3 — Substantial | 2/3 — Testable | Write the obstruction (carriers never stop, so they reach every later gun of their direction and lower its period to a gcd; with L2 only finitely many survive), then test its two exits by closure (guns of two alternating directions; outer streams placed by the counter) → a seed making infinitely many guns of distinct periods, or a refereed proof that none does | Alternative · deferred |
| 3 | What plays the counter's role in a growth law | 2/3 — Substantial | 2/3 — Testable | On stored law-A histories, where the one-old-write pattern of `PATTERN-RATE-20261208-001` completes (about ln n times per name, the refereed bound) and whether completions rest on one name's held pairs → a grown stream with sparse children, or none | Alternative · deferred |
| 4 | Links and meetings with nothing supplied | 1/3 — Incremental | 3/3 — Ready | Count links, chains of links and meetings with two linked inputs on the count's draws and stored histories, against matched random sets → chains of three or more holding their share with size, or none past two | Alternative · deferred |
| 5 | Leftovers, as one | 0/3 — None | 3/3 — Ready | The packing lemma and L4 to a referee; MEET-STREAMS' skipped inputs-exchanged control → every item closed | Alternative · deferred |

These directions and ratings are the stand-in advisor's (Opus 5.5 at maximum effort; Fable 5.2 and 5.1 returned their usage limit all day). My checks:
- **#1** aims straight at the owner's second question: a nonempty kernel (a family every member of which has infinitely many members resting on it) would be lesson 12.3's tower inside one medium, with the same two meetings carrying each level to the next and each product fed back. The advisor's link: the levels are iterates of one operator, like the Cantor–Bendixson derivative, so they continue past every finite level to a greatest fixed point; any family S with S inside its own derivative certifies it. Its construction and its distinct-children argument are by hand; its odds (about 0.25 for a kernel, 0.35 for a bound) too.
- **#2** aims at the owner's first question (new patterns): each new gun would be new in its period. The advisor puts a positive at about 0.1; its obstruction sketch matches what the thread's first attempt did (it filled).
- **#3, #4** ask whether anything here arises with nothing supplied. #3's rate rests on the refereed race bound of `PATTERN-RATE-20261208-001`, which I have not rechecked for this use.
- **Why the advisor dropped "media that compute"** (MEET-STREAMS #1): by L3, a medium where every meeting has a seeded input keeps made streams at level 2 or below, so computation alone does not stack; I checked that L3's proof (the referee's) says this.
- **Where I differ.** Nowhere on the ranking.

**GO / STOP.** STOP for this question: three exact levels and a general bound (L4), refereed. GO is recommended on #1, which is the first test of stacking without end inside one medium.

**Intuition, not evidence.** The control's four sources are an exact covering system (four residue classes modulo 4 covering every index once; the literature's covering systems, Erdős, Mirsky and Newman): no fifth gun of the same period fits, which is why a level-3 stream needs children that thin out, like the counter's.

**Corrections:** two, logged in docs/CORRECTIONS.md: my progress note to the owner that "the third rung needs a part that never repeats", shown only for this construction and true in general in the narrower form of the referee's L4 (Narrowing); and the frozen instrument's words (start, source, rung, breeder-like, heights, a source ": a gun"; Not a block).

**Goals:** G5 and G17 moved (a configuration that makes makers, and what it takes); checkpoint row added.

**Assumptions:** A508, a scaffold: the ladder's media (the gun, the counter, the product meeting) built by hand.

**Scaffolds:**
- **The media** are supplied samples (possible under the structure). Level 3 depends on them: with a gun in place of the counter it fails.
- **The reading of levels** (first block, rests on) is a reading; it is exact only under the sign.
- Not expected to be replaced by the model as they stand; whether anything native makes such media is #3 and #4.

**Basket:** took MEET-STREAMS-20261210-001#3 (the coordinator's go-ahead).

**Advisor:** the stand-in advisor proposed the level-3 construction and its predictions (all met before the freeze), and wrote the directions at the close. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)

## Final report as sent

**Three exact levels, as asked. A gun keeps starting streams (level 2). A gun whose fired streams each cross the doubling pattern keeps starting streams that each keep starting streams (level 3). The referee added a general rule: in any medium of this kind, a made set holding level 3 can't be a repeating one.** Refereed (confirmed with fixes); published.

- **Level 2.** A stream caught between two parallel streams starts a new stream every five steps. That's the literature's gun, exact.
- **Level 3.** A gun fires a stream every three steps. Each fired stream crosses the doubling pattern's streams and starts a new stream at each crossing past a threshold, without end, so the gun is a maker of makers. The proof is a small piece of arithmetic (powers of 2 modulo 3), checked out to size 2048.
- **What it takes.** Swap the doubling pattern for a second gun and only four fired streams ever keep making: four repeating classes fill every slot, and no fifth fits. In general, a made set that repeats can't hold level 3.
- **What it isn't.** Each level is a new hand-built meeting. Nothing carries one level to the next, and nothing at level 3 feeds back. So these are three built layers, not your recursion.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · three exact levels, or a bound | **Status:** Successful · refereed | Levels 2 and 3 exact; level 3 needs a non-repeating made set |
| Local direction · levels in built media | Continue | Levels stack by adding meetings; stacking without end in one medium is open |
| Broader · new in kind | Searching | Every level is built; no source of guns found |
| Goals · G5, G17 | Capability gained | A maker of makers, and what it takes |

**Next step:** Research directions, selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Levels without end in one fixed medium, or a bound | 2/3 | 2/3 | Two counters feeding each other, read by levels → a family that keeps making its own kind (your tower inside one medium), or a proof that levels stop near the number of kinds | Selected · awaiting go-ahead |
| 2 | Guns of growing period (a source of guns) | 2/3 | 2/3 | Write the obstruction, then test its two exits → infinitely many distinct guns, or a refereed proof none exist | Alternative |
| 3 | What plays the doubling pattern's role in a growth law | 2/3 | 2/3 | Where a known rare pattern completes in stored histories → a grown maker, or none | Alternative |
| 4 | Links and meetings with nothing built | 1/3 | 3/3 | Count them in stored histories and the count's draws → long chains, or none | Alternative |
| 5 | Leftovers | 0/3 | 3/3 | Two lemmas to a referee; one skipped control | Alternative |

The advisor wrote these (Opus 5.5 standing in for Fable), and I agree with the ranking. #1 is the first real test of your stacking question inside a single medium. The advisor puts the odds of that kind of stacking at about one in four. If it works, the same two meetings would carry every level to the next, with each product fed back.

**Corrections:** two. My note to you that "the third rung needs a part that never repeats" was shown for one construction; only the referee's narrower general form holds (Narrowing). The frozen plan also used words the glossary gives other meanings (Not a block).
**Goals:** G5 and G17 moved.
**Assumptions:** A508 (the ladder's built media, a scaffold).
**Scaffolds:** the media are built samples, and level 3 depends on the doubling pattern being there.
