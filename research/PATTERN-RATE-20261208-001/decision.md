# Do patterns recur at a positive share of names under the walk law?

## Final report as sent

**Yes, in the lower limit: under the walk law, almost surely once the fifth name is born, every attachable pattern roots completed protected copies at a share of names whose lower limit is at least α_H > 0.** Each race is thinned to an exact chance, so a thinned attempt succeeds with chance exactly α_H after any past, and a martingale over draws bounds the variance of the count by 3K·α_H·n. No limit is shown, copies overlap, and the proved lower bound α_H is tiny for patterns with old writes (the paid joins' chance per attempt is below 10^(−85.7) at depth two). On stored histories the first races fall inside their bounds. The scaffold test: the result holds for every old-third rule meeting R1 and R2, so it is about that class, not the registered walk. Proof; refereed, confirmed with fixes. [Finding](finding.md) · [Proof](proof.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · a frequency per name | **Status:** Successful (proof) · refereed, confirmed with fixes | Positive lower share for every attachable pattern; first races within bounds |
| Local direction · rates under the walk law | Narrowed | A share of the stage, a limit or a waiting time would need P = O(n) (a hand sketch for b < 1/3, open beyond) |
| Broader exploration · the walk-law line | Hand over | The theorem prefers no pattern; what it owns is a proved contrast for old writes inside protected copies, for every rule meeting R1 and R2 against law A |
| G17 · frequency; G18 | Capability gained | The goals doc's missing frequency per name, for every attachable pattern |

An *attempt* at a name is the protected observation of the self-layering proof launched at that name; *attachable* as there. [Glossary](../../publication/knotlab/INTUITIONS.md#glossary)

**What was established.** Proved: exact thinning of each race (each race ends almost surely on E); the martingale variance bound with K ≤ 2^N − 1 by birth pairs; the lower share by Chebyshev along squares. Computed: race shares on 48 stored histories (`census.json`), within the bounds at both chances.

**Not shown.** A limit for the real count; a share of copies present at one stage, per knot, or a waiting time (P = O(n)); a positive share for fresh patterns under law A. Law A's zero for old-write patterns is proved (refereed), and the referee computed m_T/m_end ≥ q on 81,632 stored race stages.

**Next step:** Research directions — selected: none yet, awaiting the coordinator's pick. The advisor recommends handing over: stop this proof line after its mends and pass the walk law to the reader-free line as an arm.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Where two-pair facts form, by birth order, under the walk law and law A | 3/3 · a law-separating statement on a kind of fact, with no reader | 3/3 · stored histories | Count four names with no knot among them whose pairs are each knotted with one other name, by the youngest name's birth; then `perwrite.py` on the walk histories, law A at 3/10 as the density arm → the walk holds such sets wholly after name 100 and law A does not (0.65 / 0.8), or both alike (then the walk line ends) | Alternative · awaiting pick (overlaps AGE-LAYER's direction 5) |
| 2 | Which rules for the old third give every pattern a positive share | 2/3 · removes the scaffold from the theorem | 3/3 at the ends, 2/3 in the middle | Restate the theorem for any rule naming a name with chance at most C·deg/P and a route inside D with at least c/P; write law A's zero; place the third uniform within two steps by 16 histories → a class theorem through a referee, or no clear side | Largely done here (proof section 4, the coordinator's scaffold test); its middle case (r = 2) open |
| 3 | What keeps the large protected sets | 2/3 | 3/3 | PROTECTED-SETS' direction 2 | Alternative · awaiting pick |
| 4 | A full parity class on four names inside an attachable pattern | 2/3 | 2/3 | Search patterns grown from an entrance pair, from the two eight-name stages that hold the class and fail the gate → found, or exhaustion at ten, then twelve names | Alternative · awaiting pick |
| 5 | How long a protected set lasts | 2/3 · G18's lasting things | 3/3 | Store members, read every 50 names, survival by size under both laws | Alternative · awaiting pick |
| 6 | The stock-take's (4) lower by upper at one chance, (5) births above held towers | 2/3 each | 2/3, 1/3 | As in the stock-take | Alternative · awaiting pick |
| 7 | Steps apart under the walk law | 1/3 | 3/3 | WAYS-ACROSS's count at exactly k steps on stored histories | Alternative · awaiting pick |
| 8 | Leftovers | 1/3 | 3/3 | P = O(n) for b ≥ 1/3; a two-sided limit by upper-bound coins; the census's window and `size_1` control; the exact inequality on stored stages | Alternative · awaiting pick |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, reading the records); my check of each follows. **#1** carries the walk law to the kinds-of-fact line, which the coordinator has given to the other thread: pass it there rather than run it here; its named least pattern (three fresh births on y and one old write closing (y,z,f)) is attachable by the theorem's conditions (checked by hand only). **#2** is the cleanest way to remove the scaffold A477 from both theorems. **#3** is cheap and stays inside the line. Where I differ: none; I agree the proof line should stop here.

**Intuition, not evidence.** The share comes from the walk's resting law: a name is reached in proportion to its own partners, so a race's chance depends only on the pattern, and every place in the history offers the same chance; under law A a named old third costs 1/n, so the same count for an old write sums to a logarithm.

**Corrections:** One Narrowing, logged: I told the owner every attachable pattern is completed at a positive share of names and that every first-race share stays level over time; the theorem gives a positive lower limit of the share, for thinned attempts and overlapping copies, and the shares fall by about 0.04 by the end of each history. [Corrections log](../../docs/CORRECTIONS.md)
**Goals:** G17 and G18 get this checkpoint (capability gained: a proof).
**Assumptions:** A477 used; no new entry.
**Scaffolds:** The walk law (A477) was swapped for a class (the coordinator's scaffold test, proof section 4): the positive lower share holds for every rule meeting R1 and R2, so it is about that class, not the registered walk; it is lost under law A's uniform third for patterns with an old write (refereed), and a third uniform within two or more steps is not covered by the proof. The census swapped the chance (1/2 and 9/10) and the rule (law A, and a third uniform within one or two steps, with race shares of the walk's order). The walk stays a scaffold: any rule in the class serves.
**Advisor:** Fable 5.2 twice: before writing (it found the covariance step was not a proof as planned and gave the martingale bound, found the census could not read S_n directly, and showed lemma 3 is not needed for a count by names) and at the close (extra-high: four proof mends, ten overclaims in the finding, the directions above). [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
**Referee:** R1 (a background Claude Opus subagent, extra-high effort) confirmed with fixes: no step of the proof fails, the law-A remark is a correct proof, section 4 is correct (its counterexample reproduced on a reachable family), the census recounts exactly, the `size_1` control agrees on 96 of 96 stages, and m_T/m_end ≥ q holds on 81,632 race stages; the launch decline at 9/10 is real (the gate), not an end-of-history effect. Fixes folded in. [Report](referee-R1/report.md)
