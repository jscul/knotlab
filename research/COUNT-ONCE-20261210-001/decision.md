# Count each coherent structure once: which shape wins?

**Counted once, structures whose knots all share one name win only at very small sizes. From 12 to 30 names the largest family has no shared name, and its lead grows with the names.**
- **Exact to 8 names.** One shared name makes up 100% of the coherent structures at 5 names, 62% at 6, 34% at 7 and 17% at 8. At 7 and 8 names, two shared names is the most common shape (72% at 8).
- **Sampled from 12 to 30 names**, checked exactly where possible. The largest family has no small set of names that every knot holds. Its busiest name's share of the knots falls from 41% at 12 names to 18% at 30. It outnumbers one-shared-name structures by about 2⁸ at 12 names and by 2³² to 2⁴⁵ at 30, gaining roughly 1.5 to 2 bits for each added name. Two shared names fall behind too: at 18 names they number at most 2⁻²⁵ of the family.
- **What it means for your picture.** The one weighting the structure supplies by itself does not favour any single centre. It favours structures whose knots spread evenly over the names. This holds only as far as 30 names, and what the family is exactly is not yet described.

Exact and computed; refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · which shape wins when each faithful stage counts once | **Status:** Successful · exact to 8 names, computed to 30, refereed (confirmed with fixes) | One-name stages lead only at 4 to 6 names; the family with no common name leads from 12 to 30 |
| Local direction · the structure's own weighting | Continue | The winning family is measured but not described |
| Broader exploration · how much freedom a coherent structure can carry | Searching | Both families count like 2^(C(n,2)) to leading order; the contest is at order n |
| Long-term goal · G17 Typical and rare meeting patterns | Capability gained | A weighting with no law in it, and its typical shape up to 30 names |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | What the family with no common name is | 3/3 — Barrier | 2/3 — Testable | Store each level's last stage in a 24-name ladder; read exact τ, knots per name and per pair, whether a three-part split holds, and the number of states → a description whose own count is within 5 bits of the family at 18 and 24 names, or the five reads reported as the shape | Selected · awaiting go-ahead |
| 2 | The count with an error bar | 2/3 — Substantial | 3/3 — Ready | The first levels with 100 times the samples (exact 17.07 and 17.85 bits at 27 and 30 names); a reverse ladder and a 10× chain at 18 → the lead at 24, 30 and 36 known to ±3 bits, or forward and reverse differ by more than 5 bits at 18 | Alternative · deferred |
| 3 | Does every coherent structure carry at most one set of pairs' worth of freedom? | 3/3 — Barrier | 1/3 — Stated | Prove log2(faithful stages) ≤ C(n,2)(1 + o(1)), starting with stages whose knot lists are all sparse → a proof, or a describable family beating C(n,2) + 2n | Alternative · deferred |
| 4 | The line's named objects when each stage counts once | 2/3 — Substantial | 3/3 — Ready | Shares of the five-name kind, the parity class, the 6-name whole and pair-joined stages in the 7- and 8-name census and at 18 names → each share with an interval, beside law A's 25 of 32 | Alternative · deferred |
| 5 | Leftovers, as one | 1/3 — Incremental | 3/3 — Ready | The advisor's P8; exact τ above 3; the first rung by formula → every frozen prediction scored | Alternative · deferred |

These directions and ratings are the stand-in advisor's (Opus 5.5 at maximum effort; Fable 5.2 and 5.1 returned their usage limit all day). Payoff is the raw value of a positive answer. My checks:
- **#1.** The shapes stored so far cannot tell "no busy name at all" from "a few busy names", because the reader caps τ at 4. The cheap reads it proposes settle that.
- **#2.** Its premise holds: the referee's exact first rung shows the records' error at up to 2.1 bits, and the better-sampled runs sit above the records' medians. It confirms more than it adds.
- **#3.** The census sits on its line: log2 of all faithful stages minus C(n,2) is −2.54, −2.39, −2.14, −1.91 and −1.60 at 4 to 8 names. A positive answer would say shapes compete only at order n. A proof is hard.
- **#4** ties this weighting back to the five-name kind: law A holds it on 25 of 32 stages at 150 names, and here it can be read with no law at all.
- **Where I differ.** I would rate #4's payoff nearly level with #1. It is the direct test of "does the structure itself make the line's objects common?", and it is ready now.

**GO / STOP.** STOP for this question. GO on #1, a few minutes of reads on stored stages.

**Intuitions, not evidence.**
- **Why one shared name wins at first.** A one-name stage is exactly a set of pairs on the other names: any such set gives a coherent structure. So these stages count like the literature's graphs on n − 1 names, and nothing else is that free at 5 names.
- **Why they lose later.** Coherent structures form what the literature calls a hereditary property: keep the knots among any set of names and the result is still coherent. For hereditary properties of graphs, the count is fixed by the richest template, with almost every member close to it (Alekseev; Bollobás and Thomason; Alon, Balogh, Bollobás and Morris; proved for graphs only, cited from memory). Here the family with no common name counts like sets of pairs on all n names, one name more than one-name stages. So the contest is at order n: about n bits.

**Corrections:** One, Not a block, logged in docs/CORRECTIONS.md: the frozen instrument's labels. Its "τ = 3" at 8 names is τ ≥ 3 (35 stages have τ = 4). Its 8-name validation compared with all stages, not single-write ones (26.39). Its "never leaves" at 16 and 20 names is about run length.

**Goals:** G17 moved: the weighting the structure supplies by itself, and its typical shape to 30 names.
**Assumptions:** two new entries. One reading: counting each faithful stage once is the structure's own weighting. One scaffold: the ladder (level chains from the level below, the exact base, three seeds, single-write stages).

**Scaffolds:**
- **The ladder and its level chains.** Tested by the referee's second estimator at 12 names, which crosses families and agrees within half a bit. The direct two-name count agrees too. The result is about the stages, not about the ladder.
- **Labelled counting.** It does not matter here.
- **The cap on τ in the reader.** Its replacement is #1's first step.

**Basket:** LEVEL-LOCAL-20261210-001#2 (where a fixed set levels off; 3/3, 2/3) and EMERGENT-RATE-20261210-001#2 (what a fixed set's five-name facts are; 2/3, 3/3) are not taken. This study took ORDER-FREE-20261210-001#1.

**Advisor:** The stand-in advisor (Opus 5.5) checked the design before the freeze. Its population point was adopted (the ladder counts single-write stages; the census flags them). Its conjecture that one-name stages win at large sizes failed to 30 names, and it withdrew the argument behind it. At the close it found the first rung's upward error and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)

## Final report as sent

Sent to the owner in the study's thread on 2026-12-10 at about 11:00 UTC, with a link to the finding.

**Counting every coherent structure once, structures whose knots all share one name win only at very small sizes. From 12 to 30 names the largest family has no shared name, and its lead grows with the names.**

- **Exact to 8 names.** One shared name makes up 100% of the coherent structures at 5 names, 62% at 6, 34% at 7 and 17% at 8. At 7 and 8 names, two shared names is the most common shape (72% at 8).
- **12 to 30 names**, sampled and checked exactly where possible. The largest family has no small set of names that every knot holds. Its busiest name's share of the knots falls from 41% to 18%.
  - It outnumbers one-shared-name structures by about 2⁸ at 12 names, and by 2³² to 2⁴⁵ at 30.
  - It gains roughly 1.5 to 2 bits for each added name.
  - Two shared names fall behind too: at 18 names they are at most 2⁻²⁵ of the family.
- **For your picture.** The one weighting the structure supplies by itself favours no centre. It favours structures whose knots spread evenly over the names. This holds as far as 30 names; what exactly that family is, I haven't described yet.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · which shape wins when each coherent structure counts once | **Status:** Successful · exact to 8 names, computed to 30, refereed (confirmed with fixes) | One shared name leads only at 4 to 6 names; the family with no shared name leads from 12 to 30 |
| Local direction · the structure's own weighting | Continue | The winning family is measured but not yet described |
| Broader exploration · how much freedom a coherent structure can carry | Searching | Both families grow at the same leading rate; the contest is about one extra bit per name |
| Long-term goal · G17 typical and rare patterns | Capability gained | A weighting with no law in it, and its typical shape up to 30 names |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | What the family with no shared name is | 3/3 — Barrier | 2/3 — Testable | Read the stored structures at 24 names: shared names, knots per name and pair, states → a description whose own count matches within 5 bits | Selected · awaiting go-ahead |
| 2 | The count with tight error bars | 2/3 — Substantial | 3/3 — Ready | More samples at the low levels and a reverse run → the lead known to ±3 bits at 24–36 names | Alternative · deferred |
| 3 | Can any coherent structure carry more freedom than one free set of pairs? | 3/3 — Barrier | 1/3 — Stated | A proof that the count is at most 2^(C(n,2)(1+o(1))) → proof, or a family that beats it | Alternative · deferred |
| 4 | Are the line's objects (the five-name kind and others) common when nothing chooses? | 2/3 — Substantial | 3/3 — Ready | Their shares in the exact census and at 18 names → each share with an interval, beside the law's 25 of 32 | Alternative · deferred |
| 5 | Leftovers, as one | 1/3 — Incremental | 3/3 — Ready | Score the rest of the frozen predictions | Alternative · deferred |

The advisor (Opus 5.5, standing in for Fable) wrote these. Earlier it had predicted that one-shared-name structures would win again at larger sizes. They didn't, up to 30 names, and it withdrew the argument behind that prediction. I'd rate #4 nearly level with #1: it asks directly whether the structure itself, with no law, makes the line's objects common.

**Corrections:** one, Not a block: three labels in this study's frozen plan.
**Goals:** G17 moved.
**Assumptions:** A501 ("counting each structure once is the structure's own weighting"), A502 (the ladder method, a scaffold).
**Scaffolds:** the ladder method was checked against a second, independent method at 12 names and against a direct count of the two-shared-name family. Both agree, so the result is about the structures, not the method.
