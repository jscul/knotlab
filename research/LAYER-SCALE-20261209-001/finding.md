# At scale the three-condition form is native under law A and none of it is two kinds in a row; it does not need a kind's pin or a kind on the stage, though kind-seeded pins find it more often

**The three-condition form (two pins force a four-name parity, every part free) holds at scale under law A, and none of it is two kinds in a row.**
- **Where.** Under the pins read, it occurs on 19 of the 146 law-A histories that hold the five-name kind at 150 names: 84 sets in 28 events (an event is a pin pair with a parity's four tie classes). The events are 23 distinct parities: some are one fact moved to another pin through a kind (the referee's grouping).
- **A floor.** 19 is a floor set by the pins read: the matched control found the form on four more of these histories.
- **Shape.** Every set has six names. 83 have pins sharing a name, with one pinned name in the parity. One has disjoint pins with one name of each pin in the parity, and it is a copy of a shared-pin parity moved through a kind.
- **The walk law** shows it on 1 of 41 holding histories (one event, five sets).

An implied knot is a set the stage constrains as a whole with every part free. Computed, refereed (confirmed with fixes; the referee reproduced every set, event and test on all 19 histories with a set and on the controls). [Instrument](instrument.md) · [Analysis](analysis.json) · [Census](layer_census.py) · [Controls](controls.py) · [Post-run checks](post_checks.json) · [Referee](referee-R1/report.md)

**Not two kinds in a row, and mostly not the compositions tested.**
- **No two-kind cover.** No set is covered by two kinds of the stage through a middle anywhere among its names. The referee confirmed this with its own exhaustive cover search, which uses no kind list.
- **No sum of single-pin facts.** No event's parity is a sum of the two single-pin facts.
- **Test A** (the two pins forcing a kind's pin) explains none of the 28 events.
- **Test B** (a tie both pins force, composed with a one-pin fact) explains one. Its cap of 400 pairs is not material: run on every pair of the four events where it was cut, it explains none.
- **Test B widened** by the referee, combining the facts of every pair both pins tie, explains three more. So 24 of the 28 events are free of compositions through pairs the two pins tie.
- **Not tested** (the advisor's list): chains through wider facts, a kind's parity added to a one-pin parity, and other compositions. "Without composition" means without the compositions named here.

**It does not need a kind, but kind-seeded pins find it more often.** The census seeded its pins from the kinds. The matched control pins shared pairs that are no kind's pin and lie inside no kind, 40 per history among names below 40. The form occurs there too, and on one law-A history that holds no kind at any read (7,000,104). Compared like for like on shared pins (the referee's comparison):

| Shared pin pairs read | Histories | Pin pairs | Events | Per pin pair |
|---|---:|---:|---:|---:|
| Law A, seeded from kinds, all 146 holding | 146 | 3,458 | 27 | 0.78% |
| … the same 40 histories as the control | 40 | 878 | 2 | 0.23% |
| … names all below 40 | 146 | 1,716 | 12 | 0.70% |
| Law A, not on a kind, holding | 40 | 1,593 | 5 | 0.31% |
| Law A, not on a kind, holding no kind | 30 | 1,196 | 1 | 0.08% |
| Walk law, seeded / not on a kind | 41 / 50 | 1,096 all pins / 2,000 | 1 / 0 | 0.09% / 0 |

- **Same histories:** on the control's 40 histories the rates agree (0.23% against 0.31%).
- **Across the sample:** kind-seeded shared pins find the form about 2.5 times as often (Fisher's exact test, p = 0.06 for events and p = 0.04 for pin pairs with an event).
- **Without a kind:** lower again (p = 0.006).

So the form is a native three-condition fact of law A's stages. It is formed without two kinds, and it needs neither a kind's pin nor a kind on the stage, though it gathers where kinds are. It is not a rule that composes kinds into the next layer.

**A family the census excluded.** The instrument excluded disjoint pins whose parity holds a pin's own pair ("a ~ b and x ~ y force w ~ z", three conditions of width 2). The referee found that family at this scale: four six-name sets on 3 of the 22 histories it read. Each passes test B trivially.

## The census

| | Law A | Walk law |
|---|---:|---:|
| Histories holding the kind at 150 names | 146 | 41 |
| … with a set of the form | 19 | 1 |
| Events / sets / distinct parities | 28 / 84 / 23 | 1 / 5 / 1 |
| Six-name sets, pins sharing a name, one pinned name in the parity | 83 | 5 |
| Six-name sets, disjoint pins, one name of each pin in the parity | 1 | 0 |
| Seven or more names | 0 | 0 |
| Sets covered by two kinds of the stage | 0 | 0 |
| Events whose parity is a sum of the single-pin facts | 0 | 0 |
| Events explained by test A / test B / neither | 0 / 1 / 27 | 0 / 0 / 1 |
| … by the widened test B (the referee) | 3 more (24 of 28 free) | 0 |

- **Test B's scope.** On 3 of the 27 events more than 400 tied pairs were available; run on every pair afterwards, none passes.
- **More kinds, more often.** Histories with more pinned pairs hold the form more often: 1 of 47 histories with one pinned pair, 4 of 43 with two, 7 of 28 with three, and 7 of 28 with four or more. More pinned pairs also means more pins read, so part of this is the floor (the advisor's reading: a flat rate per pin pair predicts a similar rise).
- **Where the sets sit.** Every set lies within names 0 to 146, and every set holds a name of 44 or more.
- **Known answers.** Law-A seed 0 at read 200 gives exactly the two-pin referee's two sets, and seed 2 exactly its third. None of the three has a middle among its stage's kinds.
- **Controls.**
  - Positive: two least stages laid in a row give their seven-name set, found with a middle and explained by test A, so both detectors see a built composition.
  - Explicit: with the check set's own pins, law-A seed 9 at read 300 gives the record's disjoint-pin set, in two readings of one event.

## Part 2: the first names

On the 16 stored histories, sets of the kind lying wholly inside a window of 100 names (windows every 50 names):
- **Window 0** holds most sets, and keeps gaining them: from read 400 to 600 it gains sets on 13 of the 16 histories (135 on law-A seed 6). It also loses some: walk-law seed 1 loses both its sets and gains two new ones, and law-A seed 10 loses two.
- **Window 50** (names 50 to 149) holds sets wholly on names 50 and up, all under law A:
  - at read 400: one on seed 0 and five on seed 9;
  - at read 600: seven on seed 0, five on seed 9 and six on seed 16, most of them reaching names past 100.

  The 18 sets at read 600 are about four pinned pairs ((51, 62) and (71, 149) on seed 0, (115, 141) on seed 9, (96, 102) on seed 16; the advisor's count).
- **Wholly past 100:** exactly one set, {150, 158, 187, 207, 217} on law-A seed 2 (eq_same). Read directly, it allows all 32 words up to read 318, 30 words from read 343, and holds the kind from read 443 on.
- **The walk law:** no history holds a set outside window 0.

So the kind is held mostly on the first names, though not only there: by read 600 it forms wholly on names past 50 on 4 of the 16 stored histories, all law A, within 100-name windows, and once past 150. This is within the 100-name windows read; a set spanning more than 100 names is not read, and no cause of these sets was read.

## The advisor's predictions, frozen before the run

| Prediction | Credence | Outcome |
|---|---:|---|
| Law A: a set of the form on 12 to 60 of 146 histories | 0.75 | holds (19) |
| Law A: on 8 or more | 0.93 | holds |
| Walk law: on at most 5 of 41 / on at least one | 0.85 / 0.65 | holds (1) / holds |
| Law A's share above the walk law's | 0.8 | holds (13% against 2.4%) |
| Law A's sets between 50 and 600 | 0.7 | holds (84) |
| Events at most half the sets | 0.75 | holds (28 of 84) |
| Six names, shared pins, one pinned name in the parity: at least 70% of law A's sets | 0.78 | holds (83 of 84) |
| A seven-name set / an eight-name set / a disjoint-pin six-name set | 0.4 / 0.1 / 0.45 | none / none / one, by the letter (it is a shared-pin parity read through a kind) |
| Sets with a two-kind cover at most 10% / none at all | 0.8 / 0.45 | holds / occurred |
| Known answers: seed 0 as timed / seed 2's set / another with it | 0.98 / 0.93 / 0.5 | holds / holds / did not occur |
| Test A explains half or more of law A's events | 0.6 | fails (none) |
| A tenth or more of events pass neither A nor B | 0.5 | occurred (27 of 28; 3 cut at test B's cap, none explained when uncapped) |
| No set on a law-A history with one pinned pair | 0.45 | did not occur (one history has a set) |
| A set wholly inside a window starting at 100 or later / at 50 or later | 0.12 / 0.35 | occurred (one, at 150) / occurred |
| Window 0 at read 600 holds a set absent at 400 on 8 or more of the 16 | 0.6 | holds (13) |
| A census job over an hour or dead at the cap | 0.3 | did not occur |

## Scaffolds

- **The seeded pins** (a kind's pin and a pin from its own names). The matched control shows they are not needed.
- **The growers, the 150-name read and the rate sample's weighting.**
- **Test B's cap** of 400 pairs, reached on 3 census events and 1 control event; uncapped afterwards, it explains none of them.
- **Test A as coded** does not check that the pins force a kind's pair to the kind's own sign (harmless here: no native event passes it; a reuse should add the check).
- **The 100-name windows** of Part 2.

## Not shown

- Compositions other than two kinds, test A and test B: for example a knot with a kind, or a kind with a two-pair four-name set (the advisor's examples), or chains longer than two.
- The closed causes of the events.
- The form under pins away from the first 40 names, at other reads, or on histories not in the rate sample's holding set beyond the 60 matched ones.
- Why the walk law forms it so rarely (1 of 41 holding histories in the rate sample).
- The excluded width-2 family's count beyond the referee's 22 histories.

**Cost.** About 22 minutes of core time for the census, and 15 minutes of wall time for everything on 12 processes.
