# How to read and check this record

**Question.** Can the effect of one lost meeting be renewed without anyone picking the births? [Design and limits](instrument.md) · [Earlier delayed visit](../DELAYED-VISITS-20261213-001/decision.md). On December 13 the task started at 21:51:21 PST. The twelve-name question reached its boundary at 21:59:10. Replenishment began immediately. The final checks and report have a reserve from 23:31 before the 23:51:21 cutoff.

A payment spends two eligible names and supplies six new ones, called its receipt. One service of a family is a birth anywhere in its parts. A **loss** is one payment after which a previously possible meeting of two survivors is refused. For a direct link, omit just the earlier payment and restore its inputs. The other rows must still be legal on the identical inputs with identical output names in the same order. The same two survivors must be able to meet before and after the later payment on this replay. A missing name ends that comparison. From one opening loss, count a later loss once if any earlier reached loss qualifies on any of its refused pairs. A link may skip another reached payment.

Draw one eligible name uniformly, then a legal partner uniformly. A part of size $s$ in $N$ eligible names acts with probability $s/N$. Each of its pairs has probability $2/[N(s-1)]$. Separate whole parts continue independently in local order. Interleaving matters for older comparisons. The [uniform legal-pair theorem](../FREE-CAUSE-20261212-001/turnover/pairs.md) is a separate extinction control.

**Premises.** [Eight-place relation and named updates](../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Complete menus](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) · [Exact present](../TWO-COUNTS-20261212-001/reduced/proof.md) · [Literal omissions](../RENEW-CAUSES-20261213-001/information/update.md) · [Expiry](../PAY-RETURNS-20261213-001/review/isolation.md) · [Bounded visits](../RENEW-CAUSES-20261213-001/renewal/bounded.md) · [Delayed visits](../DELAYED-VISITS-20261213-001/accounting/visits.md).

**Lost information.** At the [matched 96-name presents](../DELAYED-VISITS-20261213-001/verification/check.md) the same twenty meetings disappear at birth 24. Withhold 15 and twenty return in one history versus none in the other. A complete table with the paid pair can specify a **fresh** source. For older causes we always use their true histories. The [representative tables](qreview/finite.md) transfer only accounting bounds on possible local services.

## Independent checks

* [Twelve-name price](review/twelve.md), [independent weaker bound](tail/proof.md), [real divisions](review/thin.md), [single-history control](controlled/check.md), [many destinations](entry/proof.md) and [review](review/entry.md). The case defeating the price is explicitly a relaxation.
* [Named omissions](replay/check.md) and [exterior test](pool/sections.md) distinguish a missing input from a legal replay in which the earlier influence has ended. The [fork](replay/fork.md) and [bypass](replay/bypass.md) compare complete tables and check actual inputs with a separate constraint solver.
* [Joint prices](qreview/pooled.md) · [large parts](qreview/large.md) · [changes of cause](qreview/all.md) · [finite criterion](qreview/finite.md) · [independent derivation](active/branching.md) · [strict saving](qreview/discount.md) · [individual histories](qreview/rate.md) · [adaptive acceptance](qreview/adaptive.md) · [offers](qreview/offers.md) · [probability](pool/chance.md).
* Advisor challenges included joint use of two comparisons, continuing after spending the older receipts, and whether the calculation on an individual copy still works when other choices depend on its future. An observer can count only a family whose future has not yet been inspected. The existence of any surviving line includes retrospective choice.
* The arguments have internal independent review. Computational checks cover finite claims. Reproducing identical files is distinct from independent analysis. There was no outside review, machine proof of the general results, sample of infinite histories or frequency estimate of survival.

## Focused reruns

From the research checkout with its usual constraint dependencies, reproduce the primitive and physical replays and check the arithmetic. No new foundational knot is inferred from a causal link.

~~~sh
set -eo pipefail
d=research/CARRY-CAUSES-20261213-001
seed=research/EIGHT-MAKERS-20261211-001/seed
timeout 12s prlimit --as=402653184 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$seed/primitive.py" | cmp - "$seed/primitive.json"
for f in controlled/check replay/check replay/fork replay/bypass
do
  name=results
  if [ "$f" = replay/fork ] || [ "$f" = replay/bypass ]; then name=$(basename "$f"); fi
  timeout 180s prlimit --as=536870912 -- env PYTHONPATH=tools \
    .venv/bin/python -B "$d/$f.py" | cmp - "$d/$(dirname "$f")/$name.json"
done
timeout 180s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$d/replay/check.py" --recharge | cmp - "$d/replay/recharge.json"
for f in idle accept
do
  timeout 30s prlimit --as=134217728 -- python3 -B "$d/accumulation/$f.py" \
    | cmp - "$d/accumulation/$f.json"
done
for f in entry/check review/check_thin active/check bill/check pool/check \
  turnover/prices turnover/first qreview/check_idle replay/stock \
  turnover/accept accumulation/offers
do
  timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
    .venv/bin/python -B "$d/$f.py"
done
~~~
