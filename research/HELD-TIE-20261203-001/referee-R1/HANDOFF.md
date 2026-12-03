# Referee work allocation

All work concerns the single closed held-pair study. The coordinator owns the order replay, cadence argument, integration and report.

| Responsibility | Thread | Evidence | Status |
| --- | --- | --- | --- |
| Reconstruct the stages and read both heights | 01a23a4e-7539-7ba2-98c7-f306a3e95015 | layers.py, layers.json | Complete. Both heights and controls agreed with the saved readings. |
| Test the one-way readings and mixed parts | 01a23a4e-a9d1-7e00-85a8-455d8726035d | parts_check.py, parts_counts.json | Complete. Twelve mixed parts unrestricted, with finite-height extension assignments. |
| Recount the samples and check their stops | 01a23a4e-cc2a-7301-9bae-8fda7c1cea55 | growth_check.py, growth_counts.json | Complete. All 640 endpoints matched. The paired stops act at batch boundaries. |

The report records the difference between the stage at size 48 and the accepted batch at 49. The numerical summary cross-checks the two independent constructions. [Report](report.md) · [Counts](counts.json)
