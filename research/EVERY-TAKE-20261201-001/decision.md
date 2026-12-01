# Every eligible take branches: what stands

`EVERY-TAKE-20261201-001`. Frozen in commit 0cd5af0be0. Results are in `out/run/`, counts in `out/summary.json`.
Referee pending.

**Answer: no.** With no convention choosing the take, no history read reaches a fourth compatible crossing triple
through a sign, and none binds one layer up. This holds under both weightings and under every one-take departure read
from the newest choice. Removing the convention changes what is reached on the way:
- The sign (two strict bound triples sharing exactly one block, the rest apart) is no longer the newest choice's alone.
  It appears on 8 (W1) and 14 (ROUTES) of the 966 funded census starts.
- Two disjoint blocks that each carry the sign, a further condition every binding needs (the advisor's), appear in 153
  one-take departures and in one ROUTES history.
- Even then, at most three compatible crossing triples go through a sign, everywhere.

| Arm | Histories read | (a) A triple with a birth needed | (b) A sign pair | (c′) Two disjoint sign-bearing blocks | (c) Four compatible through a sign | (d) A binding set | Most compatible through a sign |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W1, 1,000 census starts, 5 each | 5,000 | 1,610 (32.2%); 599 of 966 funded starts | 8 (0.16%); 8 starts | 0 | 0 | 0 | 3 |
| ROUTES, the same | 5,000 | 1,522 (30.4%); 593 starts | 16 (0.32%); 14 starts | 1 | 0 | 0 | 3 |
| DEV, one-take departures from the newest choice | 1,722 of 4,198 | 1,572 (91.3%) | 1,284 (74.6%) | 153 (8.9%), on all 7 starts reached | 0 | 0 | 3 |

W1 and ROUTES shares are of histories as drawn under each weighting; start counts are of the 966 funded starts with at
least one of five histories showing the event. DEV counts each departure once.

- **Under the weightings, signs appear by other routes.** The newest-choice pattern itself has weight 2^−84 to 2^−231
  under W1 (`out/check_newest.jsonl.gz`), so none of these sign histories is that pattern. They first show the sign at
  round 6 (5 histories), 8 (3), 10 (2) or 12 (14). The 21 starts include census entries 1248, 1600 and 1745, which are
  also sign starts of the newest choice.
- **One-take departures keep the sign and vary it.** At round 12, 924 of the departures read keep the newest count of
  360 pairs. Others give 0 to 564. Departures create extra sign-bearing blocks (three to six), two of them disjoint in
  153 histories. A fourth compatible triple never comes.
- **Reweighting W1 to count each history once is uninformative.** Its effective sample size is 1, so no share is given
  under that third weighting.

**What was not read or run.**
- DEV was cut at 75 minutes after 1,722 of 4,198 departures, a prefix of the registered order. Six starts were done in
  full (census entries 1248, 1261, 1598, 1600, 1669, 1674) and 114 of 276 departures of 1745 were read. Eight starts
  were not run: 1751, 1754, 1804, 1866, 1868, 1991, 3244 and 1565.
- 52 departures exceeded the 300-second limit per history and were not read.
- Rounds past 12; histories departing at two or more takes; exhaustive enumeration; other weightings.
- (d) is the crossing reading on otherwise free readings. The 154 stages with two disjoint sign-bearing blocks are
  stored (`row['stage']`) for an actual-state test, which was not run.

**Process deviation (recorded).** The first launch of W1 and ROUTES wrote both arms to the same files: the unit command
lost `${m}` to the service manager's own expansion. Those files were deleted unread, and the two arms were rerun from a
script file (`run_w.sh`). Same code, settings and seeds.

## Predictions (frozen; the advisor's, DEV mine)

| Prediction | Held? |
| --- | --- |
| (a) histories: W1 6–20%, ROUTES 3–14% | failed: 32.2% and 30.4% |
| (a) funded starts with one of five: W1 15–45%, ROUTES 10–35% | failed: 62.0% and 61.4% |
| (b) histories: W1 at most 0.3%, ROUTES at most 0.2% | W1 held (0.16%); ROUTES failed (0.32%) |
| (b) starts: W1 at most 2%, ROUTES at most 1.5% | held: 0.83% and 1.45% |
| (b) DEV: 40–85% at round 12 | held: 74.6% |
| (c) four compatible through a sign: none | held in every arm |
| (c′) two disjoint sign-bearing blocks: none | failed: 153 DEV histories and 1 ROUTES history |
| (d) a binding set: none | held in every arm |

## Scaffolds tested

- **The choice of take** is removed, not replaced. The result is about branching under the law's other settings.
- **The weighting** (A337): W1 and ROUTES agree on every event within a factor of two, and on (c) and (d) exactly.
- **Nearness to the one known pattern** (DEV): it multiplies the sign and the disjoint sign-bearing blocks, and still
  gives no fourth triple.
- Still supplied by the law: one take per birth whenever a candidate exists, takes read at the start of the round,
  cancellation with offshoots, release and the fresh count (A336). Rounds to 12 and the crossing reading on free
  readings (A334) bound the claim.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The tower's first layer, grown with no convention choosing the take | **made** on about 61% of funded census starts within five histories, under both weightings |
| The first step toward a second layer (the sign) | **made** without the convention, on 0.8% (W1) and 1.5% (ROUTES) of funded starts |
| Two disjoint sign-bearing blocks | **made** near the newest choice (153 one-take departures) and once under ROUTES |
| A fourth compatible crossing triple, or a binding one layer up | **not made** on any history read |

## Intuition (not evidence)

The binding pattern one layer up is the parity check on two readings per block. Its four triples meet pairwise in
single blocks, a closed square of meetings. Growth by births adds laws at a frontier. Every history read produces
meetings along a line (the sign) and, near the paired-birth pattern, two such lines apart. None closes a square. A
square needs a later law to return to blocks already read, and a growth rule that only adds fresh distinctions at its
frontier may not return. This is the same shape as the earlier finding that repetition along a chain is not a tower
(A333). Cheapest test: a rule that lets a birth take two old shared distinctions from different sign-bearing blocks.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: branching takes | **Status:** STOP (no fourth triple, no binding) | 11,722 histories read under two weightings and one-take departures |
| Local direction: the tower made by growth under the meeting rule | **Closed (the coordinator's stop rule)** | The second layer is not reached with or without a convention |
| Long-term goal: G18 | Obstruction learned | Growth reaches the sign and two disjoint sign-bearing blocks, never the closing fourth triple |

**Next step:** Full pivot of this line, per the coordinator's instruction: a short close report, no new direction. The
remaining departures (eight starts) and the actual-state test of the 154 stored stages are the only unfinished checks.

**Corrections:** none new.
**Goals:** G18 checkpoint row added.
**Assumptions:**
- A337 (the two weightings) added before the run.
- A336's history records that its choice is removed here.
**Scaffolds:**
- The law's other settings (A336).
- The two weightings (A337).
- The census sample and five histories a start.
- One-take departures, cut to six of the 15 starts in full.
- Rounds to 12 and the 300-second limit.
- The crossing reading on free readings (A334).

**Advisor:** consulted before the freeze. Its changes were adopted. It was right that the weightings do not rebuild the
pattern. It was wrong that signs and two disjoint sign-bearing blocks would be absent, and its first-layer ranges were
low.
