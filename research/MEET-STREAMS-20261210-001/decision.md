# Two streams meeting in a medium repeated two ways

**Two streams can meet and start a third that neither starts alone. In a medium repeated two ways, three seed knots imply a set that never repeats: new streams start at steps that double (i₀, 2i₀, 4i₀, …), exactly, on the endless medium. What is new is only where each stream starts; the kinds are finitely many.**

- **The meeting.** Two input blocks sharing one name, an output and two medium knots form half of the 6-name whole K(2,2,2): if both inputs are forbidden one-colour, the output is. Between three chains, one seed alone implies only its own arm, both seeds together the third arm (exact, every state).
- **A medium repeated two ways.** Blocks indexed by two counts i, j; four streams (H advancing i, V advancing j, D advancing both, R advancing i and lowering j) and two meetings (V with D starts R; R with H starts V). Seeds on H and D at (0,0) and on V at (i₀, 0) imply V streams at i₀·2^k and nothing else among block triples.
- **Exact, by a theorem.** In such a medium (with a consistent sign, private meeting names, and streams that can alternate odd places 1 and 2), implying equals the forward closure of the seeds along links and through meetings: proved with a finite local check, and refereed. Computed checks agree on windows to 34 × 34 and on 2,160 random seed sets.
- **Controls.** Without a consistent sign the closure undercounts (stray consequences fill the doubling's gaps). Which counts D advances sets the ratio: 3, or 3/2 and stopping.
- **The medium is coherent everywhere** (the referee's computer-assisted proof, two lemmas by hand).
- **For the owner's questions.** A finite seed can now produce a set that never repeats, which a chain cannot. But nothing new in kind appears: the pattern is itself again at twice the scale, repetition at a growing scale rather than recursion.

Proved and computed; refereed (confirmed with fixes). [Finding](finding.md) · [Proofs](proof.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · a third stream, and a seed whose output never repeats | **Status:** Successful · proved and computed, refereed (confirmed with fixes) | The meeting starts a third stream; three seeds imply steps that double, exactly, on the endless medium |
| Local direction · media of links and meetings | Continue | Implying equals a simple closure there, so larger media can be read without SAT |
| Broader exploration · new kinds, not only new positions | Searching | Every made set so far is copies of finitely many kinds |
| Long-term goals · G5 Dynamics, G17 Typical and rare meeting patterns | Capability gained | Non-repeating output from a finite seed with no order; how common such media are is unmeasured |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Media that compute: Conway's fractions (FRACTRAN) as links and meetings, and "dies or never repeats" undecidable | 2/3 — Substantial | 3/3 — Ready | One more seed on the 3/2 medium (predicted V streams 2, 3, 4, 6, 9, 13, 19, 28 from i₀ = 2), then the program [5/6, 3/2] by closure checked against SAT → a refereed reduction from FRACTRAN halting for one fixed medium, or the side condition that fails | Selected · awaiting go-ahead |
| 2 | How often such media live, under a named weighting | 2/3 — Substantial | 3/3 — Ready | Random media: four stream kinds with steps uniform in [−2,2]², two meetings, three seeds; fate by stream starts within W = 64 to 256 (none, finite, growing slowly, repeating, filling) → a stable table, SAT agreeing with closure on a subsample | Alternative · deferred |
| 3 | A ladder of what configurations make: stream, then a source of streams, then a source of sources | 2/3 — Substantial | 2/3 — Testable | A second H-kind seeded at (0, h) with meetings V + H′ → R, R + H → V: predicted a source of V streams every h; then a third rung → three rungs exact from at most four seeds, or a bound showing the third rung fills every window | Alternative · deferred |
| 4 | Do growth laws or the count make links? | 1/3 — Incremental | 2/3 — Testable | Count links, chains of links and Pasch halves with linked inputs on stored law-A and walk-law histories and on the count's draws → link chains of length three or more at a share that holds with size, or none past two | Alternative · deferred |
| 5 | Leftovers, as one | 0/3 — None | 3/3 — Ready | The inputs-exchanged control; the unbalanced medium at W = 34; machine-checking the referee's combination lemma → every item closed | Alternative · deferred |

These directions and ratings are the stand-in advisor's (Opus 5.5 at maximum effort; Fable 5.2 and 5.1 returned their usage limit). It rated Payoff against the owner's questions with the odds counted and gave none 3/3. My checks against the code and records:
- **#1.** Its observation checks in the record: with D advancing (2, 1), D holds only the indices (2k, k), so G1 fires only where V's i is even, and the run 8, 12, 18, 27, then nothing, is the one-fraction program "multiply by 3/2 while 2 divides" (`runs/directions.json`, closure and SAT agree). Its odds (about 0.8 for a written reduction) are by hand. It would show that one fixed medium's made set can carry any computation, which is the strongest form of "keeps producing", but it adds no new kind, and reductions of this type are known for tilings, so not 3/3.
- **#2.** It is the only row that asks how common this is. Its weighting must report media with no consistent sign apart, since there the closure is only a lower bound (the unbalanced control).
- **#3.** The closest to the owner's "something new going up": a configuration that makes sources, which make streams. The advisor's pigeonhole remark (with finitely many kinds, a new kind can appear on only finitely many rungs) is by hand; it means "new on every rung" can only be new in what a configuration makes. Odds about one in two for three rungs, about one in twenty for no end.
- **#4.** Asks whether any of this arises with nothing supplied; the advisor's odds (about 0.03) rest on the refereed race bound of `PATTERN-RATE-20261208-001`, which I have not rechecked for links.
- **Where I differ.** I would rate #3 level with #1 for the owner, since it aims at his rung three; I keep the advisor's order because #1 is ready now and #3 needs a design.

**GO / STOP.** STOP for this question: a third stream and non-repeating output are shown, with the theorem refereed. GO is recommended on #1, with #3 as the candidate if the owner's priority is "new in kind".

**Intuition, not evidence** (the advisor's). Every link raises t = 2i + j; per unit of t, H's i rises by 0, D's by 1/3, V's and R's j by +1 and −1, so the step ratio is (1 + 1/3)/(1 − 1/3) = 2: the literature's signal machines with signals that never stop (freezing cellular automata). Where two streams share indices acts as a divisibility test, which is why the 3/2 medium is a FRACTRAN program.

**Corrections:** one, Not a block, logged in docs/CORRECTIONS.md: the frozen instrument and one of my progress notes used spatial words for the program's objects (grid, columns, rows, diagonal, walls, bounce, tori). Before the freeze the colour lemma's sign for y was corrected, and the advisor's torus bound was seen to fail.

**Goals:** G5 and G17 moved (non-repeating output from a finite seed with no order; the meeting as a native AND); checkpoint row added. No goal reworded.

**Assumptions:** one new scaffold entry: media of links and meetings built by hand (the bounce medium and the three-chain meeting), with H's middle block as the sign's fix.

**Scaffolds:**
- **The medium** is a supplied sample, now proved a faithful stage, so possible under the structure. The pattern depends on it: which counts D advances sets the ratio, the seeds decide whether a run stops.
- **The middle block** on H is a scaffold for the sign; moving it to D and R gives the same pattern, and removing the sign changes it.
- **The link form** (keeping places) against the rotating link: the meeting between chains gives the same verdict under both.
- Not expected to be replaced by the model: they are a sample, not a rule. Whether anything native makes links is direction #4.

**Basket:** took GENERATORS-FIXED-20261210-001#1 (the coordinator's go-ahead).

**Advisor:** the stand-in advisor checked the design before the freeze (its trace of the exactness proof, the closure-against-SAT test, the scope, the direction controls; its torus bound failed) and wrote the directions at the close. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)

## Final report as sent

**Yes to both of the coordinator's stop conditions. Two streams can meet and start a third. And in a medium that repeats both ways, three seed knots make a set that never repeats: new streams start at steps that double, 1, 2, 4, 8, 16, 32 and on. It's proved exact on the endless medium and refereed.**

- **The meeting.** Two input blocks that share one name, plus two knots, form half of the 6-name whole. If both inputs are kept from being one colour, so is the output. With three chains, one seed alone carries only its own chain, and both seeds together start the third.
- **The never-repeating set.** In a medium with four kinds of stream and two meetings, a stream that starts at step 1 meets a second, which starts a third. The third meets the first kind again at step 2, which starts a new stream there, and so on, each time twice as far.
- **Why it's exact.** In media like this, what the seeds imply is exactly what you get by passing "forbidden" along links and through meetings. That's a theorem with one small finite check. The referee also proved the medium coherent everywhere. Change which counts one stream advances and the doubling becomes tripling, or a run that stops.
- **What it isn't.** Nothing new in kind appears. Every stream is a copy of a few kinds, and only where each one starts is new. The pattern is itself again at twice the scale: repetition at a growing scale, not recursion. A chain could never do even this much, but a medium repeating both ways can.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · a third stream, and output that never repeats | **Status:** Successful · refereed (confirmed with fixes) | Both shown, exact on the endless medium |
| Local direction · media of links and meetings | Continue | They're read exactly by a simple closure, no search needed |
| Broader · new kinds, not just new positions | Searching | Everything so far is copies of a few kinds |
| Goals · G5, G17 | Capability gained | A finite seed with output that never repeats; how common is unmeasured |

**Next step:** Research directions, selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Media that compute (Conway's fraction programs as links and meetings) | 2/3 | 3/3 | One more seed on the 3/2 medium, then a two-fraction program → a refereed reduction: whether a seed's output dies or goes on forever is undecidable | Selected · awaiting go-ahead |
| 2 | How often such media live, under a named weighting | 2/3 | 3/3 | Random media and seeds, read by closure → a table of fates | Alternative |
| 3 | A ladder: streams, then sources of streams, then sources of sources | 2/3 | 2/3 | A second seeded stream of H's kind → three rungs exact, or a bound | Alternative |
| 4 | Do growth laws or the count make links? | 1/3 | 2/3 | Count links on stored histories and draws → long chains, or none | Alternative |
| 5 | Leftovers | 0/3 | 3/3 | One skipped control, one larger run | Alternative |

These are the advisor's (Opus 5.5 standing in for Fable) and nothing got 3/3. I agree with them, with one difference: if you care most about new kinds rather than raw power, #3 aims more directly at your third rung than #1 does.

**Corrections:** one, Not a block. The frozen plan, and one of my progress notes to you, used spatial words like "wall" and "bounce" for the program's objects.
**Goals:** G5 and G17 moved.
**Assumptions:** A507, a scaffold: media of links and meetings built by hand.
**Scaffolds:** the medium is a built sample, now proved coherent. The ratio depends on how it's built. Its middle block is needed for consistency, and moving it elsewhere changes nothing.
