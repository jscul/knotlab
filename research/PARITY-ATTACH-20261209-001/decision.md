# Can the 12-name parity stage attach to a growing history, and how often do the laws grow a fixed parity?

## Final report as sent

**Yes, it attaches. Every gate-passing stage found that gives four names a full parity class is attachable on exactly the pairs its knots hold. So under the walk law, on a history that does not stall, four-name full parity classes form almost surely and stay for good.** A four-name implied knot (constrained as a whole, every part free) missing four pairs is a full parity class.
- **Planted inside growing histories,** it passes the gate under both laws (152 of 152 plants), and the whole stage then fixes exactly that one parity.
- **No sampled history grew one by itself:** 400,000 per law to 150 births. That bounds the rate below about 1.3 × 10⁻⁵ per growing history.
- **A post-close check of the advisor's by-hand claim.** Two copies laid along a shared held pair give a faithful 22-name stage whose six names hold exactly the 32 even words, every part free: a six-name full parity class. It too can be grown one write at a time.

Computed, refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · attachability, plants and sample | **Status:** Successful · computed, refereed (confirmed with fixes) | Attachable on every held pair; 152 of 152 plants pass; none grown by sampling |
| Local direction · a parity fact under the law | Continue | The walk law makes it recur; the class is permanent once formed |
| Broader exploration · something new going up | Capability gained | A parity fact recurs natively under the walk law, and parities compose to six names |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed + refereed theorem) | Full parity classes form almost surely under the walk law; the rate is too small to sample |

**What was run.**
- **Exact attachability** on every entrance pair of 16 stages (6 up to relabelling, one on 13 names).
- **Plants** on 16 stored exteriors after a launch, through the archived gate, with the whole stage's forced space read after.
- **A sample** of 400,000 histories per law to 150 births, with each final stage's forced space.
- **The referee** reproduced every attachability verdict, 12 plants and 8,000 sampled histories with its own code, derived the class's permanence, and found the 16 stages to be 6.

[Attachability](attach.py) · [Plant](plant.py) · [Sample](sample.py) · [Stages](stages.py)

**The frozen predictions.**
- **Held:** the 20-knot form; the planted control with exactly one parity (152 of 152); the stage's only fixed parity.
- **Did not occur:** a fixed parity in a sampled growing history (credence 0.15).
- **Undecided:** the exact chance below 10⁻¹⁵ (only lower bounds were computed).

**Next step:** Research directions. The coordinator picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The follow-on, re-aimed: how far is the native stock from a parity | 3/3 | 3/3 | The least closed stage of 30 of the 219 five-name sets; the attachability search on each; the 20-knot form's prefixes under every pin as the known answer → no closed stage on 16 names or fewer, or a cell over an hour | Alternative · the coordinator's follow-on |
| 2 | A knot on three pair-choices: three copies laid on a knot's pairs, giving parities that compose | 3/3 | 2/3 | Three checks of seconds: two copies in a row; two sharing (0, 8) (done: a six-name full class); one knot's three pairs (24 words). Then search a grown base → no base on 10 names or fewer; report the 24-word form | Alternative · deferred |
| 3 | Implications among pair-choices on stored stages: the longest run, how near a return | 2/3 | 2/3 | Built from the four-name census's pin rows at name 200 → a sample of 300 pins if the rows lack unequal pins | Alternative · deferred |
| 4 | The least old writes of a full-class stage, 12 to 14 names (law A's exponent) | 2/3 | 3/3 | The parity-stage encoding with a bound on knots → 14 names | Alternative · deferred |
| 5 | The copy laid on 1,000 old held pairs; a native two-pair set passed up whole | 2/3 | 3/3 | The plant with its entrance on stored pairs → one pass | Alternative · deferred |
| 6 | The exact race product and the dates of the four falls | 1/3 | 3/3 | A note to this finding, not a study | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files and the two refereed proofs). My checks:
- **Its wording fixes agree with the referee's** and are folded in: the count of stages, the cause of failing pairs, the stall's six words, the condition of not stalling, and the chance line.
- **"Two copies sharing (0, 8) make a six-name full class" holds.**
  - The union of two copies of the 21-knot stage along (0, 8) is a faithful stage of 42 knots on 22 names.
  - On {1, 2, 3, 1′, 2′, 3′} it misses exactly the 32 odd words, with every five-name part free.
  - The second copy, laid on the held pair (0, 8) in its attachable order, passes the gate at every write.
  - This is a post-close check, not part of the frozen run. It is #2's first step done.
- **"The class is permanent" holds,** by the referee's argument and check.
- **Its race product (about 10⁻³²) and law-A bound (about 10⁻⁹ after name 300)** are by hand, unverified.
- **Where I differ.** I would run #2 first now that its first step holds. A parity that composes into a larger parity is a fact going up: new at each layer, held by the whole. #1 is the coordinator's follow-on and can run beside it.

**Corrections:** None to published records. The draft's "16 stages", "the pairs that fail", "far below 10⁻⁵" and the stall's "even words" were corrected before publication on the referee's report.
**Goals:** G18 and G17 checkpoint.
**Assumptions:** None new.

**Scaffolds** (varied as the coordinator asked).
- **About the stage and pair only:** attachability, exact.
- **The theorem's admission step:** passed under every exterior, cut and entrance pair.
- **The size cap:** varied, adding one genuinely new 13-name stage.
- **The symmetry clauses:** varied, but adding no stage new up to relabelling, so not varied in effect.
- **What is about the model:** the recurrence under the walk law (the refereed theorem with the computed attachability) and the class's permanence. The sample's length and seeds bound only the rate.

**Advisor:** Fable 5.2 proposed this study and its predictions in its reading of the 12-name stage. At the close it pressed the corollary and the wording, gave the composition of copies and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
