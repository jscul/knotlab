# Is a set's hidden information a statistic of its fixing patterns?

## Final report as sent

**This line stops at its pilot. A set's words split exactly into fixing patterns, but no simple statistic of them tracks the set's bits across histories.**

- **The split is exact but does not compress.** On A_7000008 there are 27,048 distinct patterns for 3,520 words at 1,200 names. The union bound over them misses by 4.9 to 6.4 bits. That miss is exactly the bits of the pattern the set's word leaves open (an identity).
- **No candidate held.**
  - **Maximal sets:** the union bound over them misses by 0.32 to 1.44 bits over 13 prefixes.
  - **Bits plus free names:** the stand-in advisor's candidate, the set's bits plus the mean free names per pattern, held within ±0.14 bit on the pilot history. The referee checked five more histories, and it failed there: its level runs from 4.6 to 6.9, and within three histories it drifts by 0.7 to 1.05 bits.
- **The coordinator's instruction was followed.** The odds looked worse than 0.3, so the line stopped and took stock instead of extending. Nothing was frozen. The re-readings and the stages counted once were not run (not run, not a negative).

Counts are on one law-A history in the law's order, with the referee's five more; each distinct pattern is counted once. Computed and exact; refereed, confirmed with fixes. [Finding](finding.md) · [Pilot note](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · a statistic of fixing patterns as the set's growth law | **Status:** Stopped at its pilot (obstruction learned) · computed, refereed (confirmed with fixes) | Exact split; union bounds miss by 0.3 to 6.4 bits; the one tracking candidate fails across histories |
| Local direction · fixing patterns | Stop | The patterns describe the set's words only through the words of the names sharing a knot with it |
| Broader exploration · a growth law for a set's hidden information that is the stage's | Continue, under other measures | The set's facts are 5 to 8 names wide; the set nearly fixes 12 to 17 old names; where it levels off is open |
| G6 · growth of emergent information | Obstruction learned (no pattern statistic gives the law) | The identity says a held split tracks the set's bits only when the set's word fixes what is held |

**Next step:** Research directions. The coordinator picks. I recommend #2, the level against the faithful bound; the stand-in advisor ranked #1 first. They differ because the referee has already run #1's main test.

Ratings use the owner's grading: Payoff is the raw value of a positive answer, Concreteness the chance of reaching an answer.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Close-out tests of the fixing-pattern study: deleting names in one knot repeatedly (the literature's leaf removal), whitening one state per word, R's mean flip count d̄(R), and the greedy held-set curve, on A_7000008 at 1,200 names (G6) | 3/3 | 3/3 | Time one read (15 to 53 s), then on A_7000008: leaf removal and rerun the patterns; whiten one state per word; d̄(R) against the patterns' mean free names; the greedy curve (log₂\|R_B\| − i(B) against H₂ − E₂(B)) up to 2¹⁰ words → close if no held set puts both under 0.15 bit and whitening's fixed points free at most 3 names. Low odds (about 0.15), and the referee's six-history check already failed the candidate | Alternative · deferred |
| 2 | Where a set's hidden information levels off, against the faithful bound (G6) | 3/3 | 2/3 | Check that every three names of S show all eight words on the stored reads. Continue A_7000008's 1,200-name stage under law A with a fresh seed to 1,300 names, timed; if a doubling fits in an hour, take 4 histories to 2,400 names and read S's bits, mean free names and i(F4) → stop if the doubling adds under 0.3 bit on 3 of 4 (report the level against the bound of about 10.9 to 12.2 bits), or if it exceeds an hour (cut) | Alternative · deferred |
| 3 | The first hundred names' words as the set's pieces (G6, G18) | 3/3 | 2/3 | On A_7000008 at 300, 600 and 1,200 names, enumerate the words of names 0 to 99, capped at 10⁶ (time the 1,200-name read first), and count how many of them S tells apart → stop if the cap is hit at 1,200 | Alternative · deferred |
| 4 | The whole stage's own bits, n − log₂\|states\|, per knot (G6) | 2/3 | 2/3 | Count the states of one law-A 150-name stage exactly if a counter can be installed, timed → stop if no count finishes in an hour | Alternative · deferred |
| 5 | Nearness from the old names two sets nearly fix (G1) | 3/3 | 1/3 | Only on a stored stage where steps apart take many values → stop if the shared fixed names do not fall with steps apart. Low odds | Alternative · deferred |

These directions are from a stand-in advisor, Opus 5.5 at maximum effort. Fable 5.2 was tried first and returned its usage limit. My checks:
- **#1's main test is done.** The referee ran the advisor's candidate on six histories, and it failed (level 4.6 to 6.9, drift up to 1.05 bits). What remains are the exact steps: leaf removal, whitening and d̄(R). They could reopen the line only if whitening's fixed points free 4 or more names. So I put #2 ahead of it.
- **#2's bound is by hand.** With no knot inside S, every three names of S show all eight words and R is closed under the flip, so S's bits are at most 16 − log₂ 14 = 12.19. The bound relies on a literature count (pair covering arrays), from memory and unchecked. Its first step checks the three-name claim on the stored reads.
- **#3 and #4** each read an open G6 quantity. #4 needs a model counter, and none is installed.
- **Where I differ.** Only #1 and #2 swap places.

**An intuition, not evidence** (the stand-in advisor's; the literature's terms, from memory). Each pattern is round one of the literature's whitening of a state, with the outside held instead of freed. Whitening repeatedly frees any name no knot forces. Its fixed point is taken in the literature as the frozen part of a cluster of states (Parisi; Achlioptas and Ricci-Tersenghi 2006; Maneva, Mossel and Wainwright 2007; for not-all-equal formulas Sly, Sun and Zhang 2016). On this reading the pilot read the clusters at their finest level of holding.
- **The busy old names never free.** A name with d knots is the odd name of one of them in all but about (2/3)^d of states.
- **Cheapest test:** whiten one state per word at 1,200 names and count the fixed points and their free names. The advisor expects at most 3 free names and at least 1,000 fixed points, so S is forced through its knots at every level.

**Corrections:** none. The pilot note's wording was fixed before publication on the referee's points: "overlap" became the union bound's miss, and "neighbours" became the names sharing a knot with S. "No simple statistic" was narrowed, and the weighting of the fixed-name means is now named.

**Goals:** G6 obstruction learned (no fixing-pattern statistic gives the growth law; the identity bounds what any held split can do).
**Assumptions:** One new scaffold entry, A500 (the pattern's form, each distinct pattern counted once, the 0.3-bit test).

**Scaffolds:**
- **The pattern's form,** over every name sharing a knot with S.
- **Each distinct pattern counted once.**
- **One history and one order, with the referee's five more.** The candidate failed under the other histories, so the stop is about the patterns, not about the pilot history.
- **The 0.3-bit test.**

**Advisor:** The stand-in advisor (Opus 5.5) took stock at the stop. It gave the identity that explains the union bound's miss, the candidate the referee then failed, the whitening reading and the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
