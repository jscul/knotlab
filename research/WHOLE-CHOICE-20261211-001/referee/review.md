# Review of the whole-binding choice

The first advance of X gives a second exact whole binding while H still offers only X. This works even when X has already been used in a pending Q claim. The ordered-pair comparison retains X at every measured stage where it is offered, and returns no match before X finishes. A separate blind test gives an exact binding ending at the refused H₃ when the initial A requirement is replaced by a starting input of H₁. [Frozen comparison](../instrument.md) · [Literal results](results.json)

## Independent replay

I reconstructed the saved choices with the closed writer. The unordered reader scored the actual offers and checked the legality of each new claim and finish on its preceding prefix. A separate reconstruction peeled all introductions from the unordered physical knots and recovered each completed output and its actual making inputs. This agreed with the writer's ledger, including completed outputs used in later claims. The literal solver encoded both clauses of every written not-all-equal knot. It checked the exact missing pair on successful readings at both signs and tested the full candidate lists. The replay shares the inherited writer and scoring reader with the study. [Checker](check.py) · [Writer](../../PRODUCT-HELPER-20261211-001/referee/replay.py) · [Scoring reader](../../PRODUCT-HELPER-20261211-001/finite/reader.py)

I checked 90 snapshots at counts 4, 8 and 16 in both starts. The saved choices had 56, 128 and 238 completed candidates respectively. The ordered comparison accounted for 2,289,200 pair questions over those snapshots and 138 positive readings, counting repeated occurrences across prefixes. The code reuses an old pair's answers down a branch of fresh writes, where every old assignment extends. There were 12 empty answers before the current X finished and 78 correct sole choices. In each positive case the proposed H pair was also claimed on a copy of the stage. The parser confirmed the pending H target there, while the scored snapshot was left at the original vacancy. A separate control renamed distinctions, reversed and reordered triples, and reversed the order of the two old lists. [Full results](results.json)

The old readings' two complementary missing words identify an output for each list once a is known. Both lists contain only one of the two repeated starting names. Sorting the two lists by size identifies the later output. Of the other old signals, H₁ has two original making inputs and each measured interior R has an input used directly to make its other input. Removing those leaves the earlier selected products. Exactly one starting third occurs among their inputs. The recovery case used this recovered set and output for the comparison and checked agreement with the supplied roles. This procedure uses the supplied list memberships and actual introductions. [Recovery proof](../recovery.md)

## Which readings match

Here (V,Y,X) are the current guide V, arriving input and new meeting product. (W_1,W_2) are successive advances of X. An arrow records an exact binding with the fixed earlier requirements, its displayed extra input, and its output. [Ordered comparison](../relations.md)

| Measured stage | Whole bindings using a making input | All arrows over completed outputs | Kept by the ordered comparison |
| --- | --- | --- | --- |
| Before the X finish | None | None | None |
| X finished, through the separate Y advance and Q claim and finish | (V\to X) | (V\to X) | X |
| First X advance finished, including with Q pending | (V\to X, X\to W_1) | (V\to X, V\to W_1, X\to W_1) | X |
| Second X advance finished | Previous making-input matches and (X\to W_2) | Previous arrows and (V\to W_2, X\to W_2) | X |

The Y advance fails for both its making inputs. The previous selected products and initial A already force both inputs. In the five-knot start at 4, each candidate list for that advance excludes `011100` as well as the intended `011110`. Using the older of Y's two advancing inputs actually excludes 12 words. Using Y excludes six. This differs from the first advance of X, whose extra premise X can still be false with all the earlier requirements true and whose other input Y uses those requirements. After either X advance, the filter rejecting a direct making input of the other, the filter rejecting a matching strict ancestor and the filter rejecting a matching actual input all recover X in the prescribed snapshots. The direct condition by itself accepts 15, 23 or 36 candidates in the completed Q stages at 4, 8 and 16. These include Q, whose two making inputs share the literal V and neither directly uses the other. Q has no required wider binding. [Literal results](results.json)

The successful widths at 4, 8 and 16 are six, seven and eight. Their exact missing pair disagrees in every position, so every proper projection is free. Canonical checks gave K1–K3 and respective minimum widths six, seven and eight. The distinctions inherit the finite changes available at a common solution of the full histories. [Source witnesses](../../PRODUCT-HELPER-20261211-001/logic/proof.md#finite-changes-at-one-solution)

## Blind H₃ control

At 4 in the five-knot start the first H advance has raw input names 3 and 4. In the six-knot start they are 3 and 8. With either name supplied in place of initial A and the other used as the extra premise, H₃ excludes just `011110` and `100001` on the six names. Both orders give 62 allowed words and all proper projections are free. Specifically, the two premises start H₁, then the two measured X products advance H first to H₂ and then to H₃. With the earlier V chain or its starter helper withheld, these premises force neither of the measured X products. The unordered reader refuses H₃ with H₄ in both starts. This variation deliberately admits a starting name as the extra premise and changes the initial requirement. The ordered comparison keeps the recovered initial A and uses only completed outputs as extra premises. [Blind results](results.json)

## All-prefix proof and limits

The least-assignment argument applies to actual completed producers, and a pending claim imposes no new restriction on their primary letters. In the single-producer history, entailment with every premise indispensable is sufficient for the exact two-word exclusion. All indispensable premises have to precede the conclusion. Thus setting the conclusion true cannot derive a false earlier premise, and setting any premise false cannot force the conclusion with the others. This also checks the exactness of the separate test that explicitly asks about each false premise with the conclusion true. [Proof](../proof/proof.md) · [Exact word argument](../relations.md#exact-check-of-the-words)

For the proposed all-prefix classification, the newest supplied product at T/2 is separable from arrivals at earlier counts, and it is already supplied at its own guide. With the H target vacant, T is the only later pulse that may be present. One extra V reaches no other V from the earlier requirements. Its only new productive A/B branch needing all those requirements is the branch at the current guide. One extra A/B can use the whole arrival as helper only at the first advance of its new product at that guide. A later advance on that new branch still lacks a second predecessor when supplied alone. One extra P cannot make R without G, and its required A/B input at the current guide is the new kind, different from Y. The earlier P and H cases use at most a proper subset of the premises. The nonseed completed-output restriction and the explicit starter cases for maker inputs are necessary when making this distinction. I found no exception in the stated domain. The replay covers prescribed finite interleavings. The general classification depends on the earlier selected supply, compatible roles and vacancy as proved. It supplies neither the earlier lists nor a test to locate a vacant H target. [All-prefix argument](../proof/proof.md#adding-one-observed-name)

The pilot took 0.22 seconds under a 512 MiB address-space cap. The full replay took 9.54 seconds under the same cap and peaked at 46,444 KiB. The canonical checks each took 0.04 seconds.

```sh
prlimit --as=536870912 .venv/bin/python -B research/WHOLE-CHOICE-20261211-001/referee/check.py --pilot
prlimit --as=536870912 .venv/bin/python -B research/WHOLE-CHOICE-20261211-001/referee/check.py
```
