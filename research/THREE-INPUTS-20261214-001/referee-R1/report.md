**Confirmed with fixes.** For every finite $k\geq 3$, the specified order gives one named probe permission exactly when at least one of the $k$ contributions grew in way A. At all-B, changing any single contribution restores that same permission. The all-size result follows from a parity argument. The exact replay independently confirms every recorded size. In the auxiliary four-seed comparison, 48 of the 240 orders pass every join before a later payment fails. [Proof](parity_proof.md) · [Replay](exact_replay.json) · [Four-seed comparison](scaffolds.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — one named permission | Successful | Every contribution can change the answer |
| Local direction — matched histories | Continue | The same subsequent payers isolate the earlier choices |
| Broader exploration — continuing joint control | Unresolved | These comparisons end after a finite number of births |
| G5 Dynamics | Capability gained | One refusal can require arbitrarily many earlier choices |

## What was replayed

The primitive allows the two constant eight-letter words and all words of odd weight. A word on the unpaid names is missing when no assignment to the paid names satisfies the physical knots. For each proposed pair the literal check asks for one missing word that stays missing after flipping exactly that pair. It conjoins a fresh primitive at each birth and existentially forgets its two payers. Each positive query also has both words checked for lack of a filling against the accumulated original clauses. The one-birth control enumerates all 16,384 physical assignments, all 4,096 unpaid words and all 66 pairs. [Literal implementation](literal_three.py)

At $k=3$, all 14 common births passed in each of the eight histories. The probe (68,135) passed in AAA, AAB, ABA, ABB, BAA, BAB and BBA. It failed in BBB. At $k=4$, all 19 common births passed in each of the 16 histories and only BBBB refused (92,189). The prelude and both inside births per contribution were checked as well.

I completed the literal replay for **both A/B and A/C at every size from three through six**, covering 240 matched histories. One birth before the specified probe position, its two names already existed and could meet in all 240. At the specified position, the four all-B histories refused it. Every A/C history continued to permit it. Complete A/B panels above six use the incidence method below. [A/B witnesses](literal_B.json) · [A/C witnesses](literal_C.json)

| Independent exact replay | Histories | Legal probe | Refused probe |
| --- | ---: | ---: | --- |
| A/B, every size 3 through 12 | 8,184 | 8,174 | Only all-B at each size |
| A/C, every size 3 through 6 | 120 | 120 | None |

The second referee method rebuilds the incidences of the physical knots and reads their exact legal pairs. Across these 8,304 histories it checked 445,376 common payments and the 8,304 named probes. It matches the unpaid roster after growing the contributions, and all subsequent payers and both probe names are physically identical across histories. The saved input files, individual truth tables and totals are recorded together. The study's second engine wraps the earlier KEPT-CHANGES implementation. Neither referee method uses it. [Exact implementation](exact_replay.py) · [Results by history](exact_replay.json)

## Why the answer holds for every finite size

Work with **missing** words throughout. The total parity starts even and changes at each birth. On a mixed fresh six, the primitive accepts precisely the two payer assignments of parity opposite to the fresh six. Both old words must therefore be missing. A constant fresh six always admits a filling because the old missing words all have the same parity. In particular, a missing word after a specified payment certifies legality before that payment. Starting with a missing word immediately before the probe proves the legality of every earlier payment by working back to the seed. [Primitive identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

Immediately before the probe, the construction has made $9k-4$ births after the seed, of which $5k-1$ are common births after the contributions are grown. The required total missing parity is therefore $k\bmod 2$. The proof derives the following conditions directly from the eight-place primitive. Apart from the total parity requirement, the choices of words in these disjoint groups can be made independently. The resulting counts of complete missing words also agree with the independent incidence calculation at both small sizes and on every tested A/B history at size thirteen. [Derivation of the groups](parity_proof.md)

| Unpaid names at the probe | Possible parity in the local missing-word condition |
| --- | --- |
| Each of the $k-2$ retained pairs in the seed and expanded sixes | Odd |
| Each contribution after both outward names have been paid | A admits even and odd. B admits only odd. C admits even and odd. |
| Each of the $k-1$ joins given all four inside births | Odd |
| The first join's closure, with three inside births | Even and odd are possible. The proposed two-flip is possible only at even parity. |

At all-B there are $(k-2)+k+(k-1)=3k-3$ odd groups outside the probe's closure. Their combined parity differs from $k\bmod 2$ by one, so the closure must be odd. The odd restriction leaves the two probe names in different parts. If even one contribution is A, its parity can fit either choice in the closure. In particular the closure can realize its even two-flip witness. The same calculation gives permission everywhere for A/C. The reported narrowing concerns the contribution **after both outward names are spent**. The obstruction is the loss of the particular parity at which this probe has a witness. [Local words and proof of separation](parity_proof.md)

As a check on that explanation, I read the possible closure parities in the complete missing relation, with and without requiring the two-flip. For every A/B and A/C history at sizes three and four I recovered the parity restrictions above. One size beyond the recorded maximum, I checked the complete order on 16 specified histories at $k=13$, covering all-B, each of its 13 single-A changes, all-A and all-C. Only all-B refused the probe. This was a targeted check, with the all-size conclusion supplied by the proof. [Three and four contributions](probe_parities.json) · [Thirteen contributions](probe_parities_13.json) · [Parity calculation](probe_parities.py)

**The earlier common-sequence lemma applies its two-input bound only with an untouched ordinary mixed spare of at least three names.** Such a spare could supply either outside parity. At all-B the outside has one parity. In particular, seed names 7 and 8 survive as an opposite pair, so they supply a fixed odd parity. The other retained pairs have the same property. An unspent group can have many names and still have only one usable total parity, and a six in a separate part cannot supply the needed parity. For example, at three contributions, paying (7,8) immediately after the joins leaves its six 81–86 as a separate even part in all eight histories. The probe tests two names in the *same* closure. The lemma's separate assertion for a test between different factors continues to hold. [Earlier lemma](../../PRODUCTIVE-CHOICES-20261214-001/binding/common.md)

## What is controlled

“Needs $k$ contributions” means that none of the $k$ choices can be dropped from a rule that answers correctly on all $2^k$ matched histories. Fix the other $k-1$ choices to B and changing the remaining one changes the answer. This is the only setting of the other choices at which it does. One A certifies permission. Refusal requires all $k$ B choices. The answer carries one bit.

The histories form a full comparison of the two inside choices at each contribution. They share the prelude, number and position of births, naming of each fresh six and all payments after the interventions. The swap $u_4\leftrightarrow v_1$ aligns the unpaid names for B. Every later pair avoids the swapped names. The intended physical difference persists in the record of which earlier knot supplied the payer for the second inside birth. Holding the other choices and all later payments fixed gives a comparison at the same physical probe, regardless of how many other pairs are legal.

**Competing births are controlled as payments taken. The available menus can differ.** At size three the eight histories have the same 946 legal pairs before the common payments. Their menus first differ after the second join. Immediately before the probe there are eight distinct matched menus, with sizes ranging from 742 to 1,894. Exactly 742 pairs can be paid in every history. The probe thus measures permission under a prescribed order. The law's selection of those payments would be a further question. [Menus by stage](rivals.json)

I also held the whole AAA past fixed and paid one of two legal rivals. Paying the probe (68,135) removes the previously legal pair (27,131). Paying (68,130) preserves it. The comparison also holds for (27,147), which uses a name freshly issued by either payment. The rival (68,130) is legal in all eight histories. This exhibits one consequence of taking the conditionally permitted birth. Repeated composition of such $k$-input permissions remains open. [Rival checks](controls.py) · [Results](rivals.json)

## Which choices matter

- **Prelude and seed names.** Leaving 7 and 8 unpaid and expanding the oldest unexpanded six gives the proven family. The literal names are interchangeable under a consistent renaming. At $k=3$ I checked all eight pairings across contributions and all three choices of the probe join. All 24 work with 7 and 8 left unpaid, all 24 work if (7,8) is paid immediately after the joins, and all 24 also work if it is paid before the inside choices. The study’s saved matching tapes use the after-the-joins timing. [Saved matching tapes](../results/matchings_law3_k3_none.json)
- **Four seed payments at $k=4$.** With all four contributions issued directly by the seed, the 60 pairings and four choices of probe join all fail somewhere. Counting the *first* refusal over the 16 histories per order, 192 choices fail at birth 15, the third join. Another 24 first fail at birth 24 and 24 at birth 28, both later fourth payments inside an issued six. For example, joins (13,19), (14,20), (25,31), (26,32), with the first reserved for the probe, all succeed in every history. In AABB the order then reaches birth 28 and refuses (104,159). The summary file reports only “illegal” for the 240. [Study summary](../results/matchings_law3_k4_none.json) · [First refusals](scaffolds.json) · [Literal check of birth 28](literal_mixed_joins.json)
- **Join order, narrowing and probe position.** The proof permits any single cycle through all contributions, any choice of its join to receive the probe, and any expansion order of the specified prelude. A missing word before the probe certifies legality at every preceding payment in each such order. The three-contribution comparison above varies the pairing and the choice of probe join. For the recorded cyclic order, omitting just the fourth inside payment of the second join and testing the corresponding probe leaves the probe legal in all eight histories. The non-probe joins' narrowing therefore makes a measurable difference. Other orders and other named pairs require their own checks. [Scaffold comparisons](scaffolds.json)
- **Choice of variation.** C pays the first two names of the first child on the second inside birth and uses two name swaps for the comparison. Its inside history differs physically from A, but its local condition still permits both parities. The proof explains why that difference is invisible to this particular probe. The replay confirms the control on all 120 saved A/C histories. Statements about other probes, or about arbitrary variations being interchangeable, need separate evidence. [Replay](exact_replay.json) · [Proof](parity_proof.md)

## What the search establishes

The saved two-contribution search records zero joint cases among 184 completed trials out of 200, with 13 time caps and three size caps. The three-contribution search records zero joint cases among 165 completed trials out of 200, with 26 time caps and nine size caps. Two completed trials there saw dependence on one contribution. The procedure first tries random outward pairings, then uses the stated 0.7 preference for payments from one issue, with fallback to a common legal pair. The survey is made once after the initial pairing phase and after each subsequent payment. It tests proposals outside the contribution names. These aggregate files establish the reported counts under that procedure. They contain no per-trial tapes to audit the individual negative results. I checked those aggregate files and the survey code. The individual random trajectories, the frequency under free growth, and a rate for the narrowing event remain unverified. [Two-contribution search](../results/search_law3_k2_1_200_30.json) · [Three-contribution search](../results/search_law3_k3_2_200_40.json) · [Search procedure](../code/search.py)

I reviewed the [context](../context.md), [instrument](../instrument.md), [results](../results.md), saved tapes and search summaries. A study decision file was absent at the review cutoff.

**Next step:** Continue — selected #1 for the study authors. STOP for this referee assignment after the proof and replays.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Incorporate the all-size proof and correct the four-seed comparison | 3/3 | 3/3 | Compare the study's statements to the proof and the first-refusal counts → statements agree | Selected · proof and checks delivered |
| 2 | Measure joint permission under free growth | 2/3 | 2/3 | Declare a weighting and a sampling rule for matched histories → obtain a denominator with recorded censoring | Alternative · deferred |

The proof and the first-refusal counts are ready for the study summary. Estimating a free-growth rate still needs a rule for identifying and comparing contributions in freely grown histories.

**Corrections:** Narrowing of the four-seed failure claim and the scope of the search survey. The all-but-one result stands.  
**Goals:** G5 Dynamics gains an all-size example of dependence on earlier choices. G18 Comparing growth laws retains the eight-name law as a witness.  
**Assumptions:** The eight-name primitive and the stated meaning of permission are the hypotheses. All-size dependence in this construction follows by proof.  
**Scaffolds:** Chosen prelude, retained seed names, A/B or A/C growth, cyclic joins, narrowing payments, probe position, and the search weighting and caps. The control results above identify the choices actually varied.
