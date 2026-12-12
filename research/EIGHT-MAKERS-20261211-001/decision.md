# When one family keeps making others

**One starting knot and one unchanged rule suffice for continuing production at every finite level. The order matters.** Choose a name with a partner uniformly, then choose one of its partners uniformly. Almost surely one family keeps making new families, each of which keeps making more, on the same history. Give each legal pair equal weight instead and almost surely only one part of any finite division keeps acting forever, counting its descendants with it. Both draws allow exactly the same moves.

**What a family is.** The starting knot allows odd words and the two constants on eight names. At every birth two names used once meet six new ones. Permit that meeting precisely when two missing words on the available names differ at just those two letters. The resulting binding still needs every written knot. Sometimes its missing words separate into parts. Before a split the names can choose partners across the prospective parts. After it they can never do so, and a choice in one part leaves the other opportunities intact. The separate parts organize real future choices. **Every proper part of the allowed reading is still free.** This is a hierarchy of productive choices within one binding. It does not exhibit separately bound products feeding back into one another. [Design](instrument.md) · [Exact calculation](proof/identities.md)

**A finite example.** A released pair can be used to make a six-name part. Its missing words have two or four ones. Seven more writes can make two such parts. Both did it again on the same roster, giving four grandchildren in 28 knots. All 20,638 checked offers or refusals and 65 omissions agreed. Without a draw rule there is also a legal order that never splits. [Physical replay](literal/check.md) · [Local controls](local/check.md)

**Where the outcomes part.** Give a first name with $d$ partners weight $f(d)$, positive, finite and nondecreasing, then choose a partner uniformly. The sum of $1/(d f(d))$ over positive integers decides the outcome. When it diverges, a waiting eligible name gets its turn, and successful families keep releasing pairs. When it converges, one part can keep drawing faster than every other one. Uniform names have $f(d)=1$. Uniform pairs have $f(d)=d$. Even with weights $(\log(1+d))^a$, for $a\ge0$, coexistence holds through $a=1$ but fails above one. [Names](names/proof.md) · [Pairs](clock/proof.md) · [Separately frozen extension](extension.md) · [Threshold](threshold.md) · [Independent review](audit/review.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| B414, can one family keep making other makers? | **Status:** Successful · proved and independently reviewed | Under uniform first names almost surely these repeated choices occur at every finite depth |
| Is this true for every random order giving all pairs a chance? | No | Uniform pairs almost surely let only one part of any finite division act infinitely often |
| Broader question of bindings producing bindings | Open | One wider binding is essential throughout. Its separated parts cannot meet again |
| G5, G17 and G18 | Capability gained | The same permitted histories can support opposite conclusions under different weightings |

**Intuition.** The difference is whether having many partners also buys more turns. The comparison of waiting times resembles reinforced urns in the literature. Here the competitors themselves arise and separate during growth. [Comparison and limits](prior_work.md)

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does this make an impossibility hard to prove? | 3/3 — Barrier | 3/3 — Ready | Fix a missing word on the remaining names → prove or break a width distinction between six and eight, including what random launches supply | Selected |
| 2 | Can two independently bound products keep making others? | 3/3 — Barrier | 1/3 — Conjectural | Locate an operation beyond the no-reunion proof → two separate allowed bindings or the same obstruction | Alternative · deferred |
| 3 | How many finite descendants appear under uniform pairs? | 2/3 — Substantial | 2/3 — Testable | Follow the one surviving part → a growth estimate or a blocking history | Alternative · deferred |

**GO on #1.** Older work on proof complexity forces a different test than simply counting names. The same number of available names can conceal very different arrangements of the shared ones. Direction 2 would require changing what survives a meeting. Direction 3 does not by itself restore coexistence.

**Corrections:** None. The threshold is a separately registered extension of the two original cases.

**Goals:** G5, G17 and G18 advanced. B414 closed. The comparison of proof costs moves to G3.

**Assumptions:** A525.

**Scaffolds:** The eight-name primitive, two names spent per birth, the observation of all available names and the weighting are supplied. Neither a schedule nor a division into parts is supplied to the growth rule. No probability on solutions is assumed.

**Basket:** Selected the proof-cost comparison after checking the wider research agenda. The prior six-name offer calculation is the smaller control.
