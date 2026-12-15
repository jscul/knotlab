**Verdict. Both saved witnesses pass literal replay.** Probe `(13,3)` is refused only at BB. Probe `(13,19)` reads exactly `(A₁ or A₂) and (A₃ or A₄)`. A further common tape answers the three-fold conjunction question positively. Its probe `(3,75)` is legal only at AAA. Majority remains open.

| Scope | Verdict | Why |
| --- | --- | --- |
| Two saved probes | **Status:** Successful | All 20 histories agree with the predictions |
| Local direction — common tapes | Continue | Three separate A choices can all be required |
| Broader exploration — majority of three | Unresolved | No majority on the tested continuation |
| G5 Dynamics and G18 Comparing growth laws | Capability gained | One later permission distinguishes AAA from all seven alternatives |

### The two saved tapes

| Contributions and probe | Prelude, private, common births per history | Legal histories | Decisive settings per input |
| --- | --- | --- | --- |
| Two inside the six issued on `(1,2)`, probe `(13,3)` | 3, 4, 10 | AA, AB, BA | 1 of 2 |
| Two inside each of the sixes issued on `(1,2)` and `(3,4)`, probe `(13,19)` | 7, 8, 20 | Each pair contains an A, giving 9 of 16 | 3 of 8 |

Each replay began with the physical eight-place primitive, which permits an odd number of ones or either constant word. After adding each copy, the replay quantified away the two paid names. A proposed pair is legal when some assignment to the unpaid names and the assignment obtained by flipping exactly that pair are both missing, meaning that neither has a satisfying filling on the paid names. Every common birth passed in every history, 40 checks on the first tape and 320 on the second. Including the prelude and private births gives 628 successful payments. The unpaid names matched after every payment under the declared private swaps, and the common tape and probe used the same physical names throughout. The original physical clauses independently rejected both words for each of the 640 positive queries, including the 12 accepted final probes. The two supplied JSON files are byte-identical. [Literal replay](literal_replay.py) · [Per-payment witnesses, refusals and source digests](literal_replay.json)

**Why the two ORs combine by AND.** Consider the two contributions below one parent copy. Write \(h\) for the parity on the unpaid names of the 16 copies below it. A finished join contributes odd parity, a B contribution contributes odd parity, and an A contribution permits either parity. There are two finished joins and two contributions. Hence \(h=0\) is always attainable and \(h=1\) is attainable precisely when one of the contributions took A. If \(x,y\) are the two names left at the parent, the missing-word condition there is \(x\ne y\) or \(h=1\). Indeed, if \(x=y\), a constant filling at the parent can extend by odd fillings below precisely at \(h=0\). Flipping just \(x\) in this pair requires \(h=1\). The proof gives explicit exterior words showing sufficiency in both tapes. On the second tape the probe flips one name at each parent, so each parent needs its own odd parity. An input is decisive exactly when its partner took B and the other pair contains an A. [Full parity proof](parity.md) · [Parity supports in all 20 histories](incidence_check.json)

**The untouched six.** On the first tape only 13 belongs to the six issued on `(1,2)`. Name 3 belongs to the seed. Immediately before the last common birth `(62,93)` at BB, the probe names and the untouched six 99–104 all belong to one meeting part. That six realizes both parities before and after the birth. Afterward, 13 can meet only 14, while 3 can meet only the other names among 3–8. The six remaining at the seed has even parity at this cut. The refusal therefore needs only a local obstruction. There is also a direct control on the second tape. At BBAA, the untouched six 21–26 still realizes both parities in complete missing words while `(13,19)` is refused. [Incidence replay and spare checks](incidence_check.py) · [Results](incidence_check.json)

### Three-fold conjunction and majority

**Three-fold AND has a finite witness.** The additional tape repeats one arrangement three times. At each stage, the six of a new copy pays three pairs. The first two issue the paired contributions, one independently varied A/B and one held at B. The third issues a six from which the next stage begins. After the private choices, the tape makes six joins and completes each with the same four internal payments as on the saved tapes. Only payments 20, 22 and 24 vary. All 54 payments pass in each of the eight histories, including all 30 common payments after the choices. All 54 prefix rosters match. With 224 names unpaid, the probe on seed name 3 and final-six name 75 passes at AAA alone. The literal replay and the independent incidence calculation agree. [Construction and replay](three_and.py) · [Exact tape, eight outcomes and AAA witness](three_and.json)

The intervening copy at each stage has no unpaid names. Its three incidences have attachment counts 2, 2 and 4. In the order (previous, next, paired contributions), the admissible parity triples in a missing word are `110`, `101` and `011`. With the side parity fixed at zero by B, only `110` remains. With the side parity one, `101` and `011` permit the required simultaneous flip. The probe must pass all three copies. This refutes a universal bound of two OR clauses per probe. An AND of three independent choices needs a distinct singleton clause to refuse each of BAA, ABA and AAB while accepting AAA.

**Majority of three.** I checked every unordered pair of matched unpaid names at all 31 cuts of this same continuation, from just after the three choices through the final common birth. None of the 434,186 pair-at-cut tests was legal exactly when at least two choices were A. These are repeated observations along one tape. In the exhibited construction each stage requires an A in its own group. With disjoint groups on three choices, one group of three gives OR, two groups leave a singleton required, and three singletons give AND. Majority accepts each of the three pairs and requires no individual choice. Reusing one independently varied contribution in two conditions could change this argument. For example, the three overlapping requirements \((a\lor b),(b\lor c),(a\lor c)\) together read majority. Whether a common tape can realize those overlapping requirements, or realize majority by another mechanism, remains unverified. [All 31 cuts](three_and.json)

No frequency under free growth was measured. All three tapes are chosen constructions. The report and evidence remain in the requested referee directory, with no commit or publication.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Majority through overlapping pairs | 3/3 | 2/3 | Exhibit reuse of one independent choice in two local requirements → replay eight histories | Alternative · deferred |
| 2 | Conjunction of disjoint groups at larger sizes | 2/3 | 3/3 | Add one stage → check its 16 histories | Alternative · deferred |

**STOP** for this referee brief. The two original probes and the three-fold AND are settled on their tapes. The third tape explains serial conjunction. A tape allowing overlapping requirements would test a different mechanism for majority.

**Corrections:** Only one name of `(13,3)` belongs to the issued six. The proposed universal two-OR bound is refuted by the three-fold AND.  
**Goals:** G5 Dynamics and G18 Comparing growth laws gain a finite example.  
**Assumptions:** Majority on arbitrary common tapes remains open.  
**Scaffolds:** The named preludes, matched A/B choices, common payments and probes are prescribed. The three-fold AND uses one fixed B companion per independent choice.
