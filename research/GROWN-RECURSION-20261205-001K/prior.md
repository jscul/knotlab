# Prior comparison

## Standard statement

Let an arbitrary Boolean relation on old variables be extended by two ternary not-all-equal constraints sharing an old variable and a fresh variable. Under a fixed value of one retained variable, characterize exactly the old assignments that extend with the fresh variable at that value. If the old four-variable projection lacks a particular complementary pair, characterize the resulting four-variable projection and determine whether the same two-constraint extension can immediately remove a word on the same equal retained values.

## Nearest known calculation

The literature's variable elimination removes a Boolean variable and represents the satisfying assignments on the remaining variables. Eén and Biere describe the resolution operation in section 2 and recovering a full assignment in section 4.5. That is the established background for forgetting a variable. The present proof checks the fixed-value extension directly, so no external result enters its lineage. [Eén and Biere, SAT 2005](https://www.cs.toronto.edu/~fbacchus/csc2512/Readings/EenBiere-SAT05.pdf)

The closest local calculation tried two written constraints with one shared fresh distinction. Each equal old pair forced the fresh value to oppose it. Two old pairs forced incompatible values exactly when their equal values differed. This characterizes the projection when the fresh distinction is forgotten. It also explains why the intended relation can be right while a mixed word on another triple disappears and the whole-stage check refuses the write. [Two-write calculation](../GROWN-RECURSION-20261205-001E/calibration/logic.md) · [Reported scope and refusal certificates](../GROWN-RECURSION-20261205-001E/independent/decision.md)

## What this proof converts

The six enumerated histories have one old name common to both written triples, in addition to the fresh distinction. The target keeps the fresh distinction with a fixed value. The correspondence is on complete old assignments in every separate omission. The companion obstruction asks what happens if the closing constraint is repeated with the new distinction in the old name's role and with one of the same retained names. These named conditions explain the successful histories and delimit the next use of the same form. The contribution is the application to the closed growth histories and the precise limit it exposes. [Six-history census](../../artifacts/GROWN-RECURSION-20261205-001I/GROWN-RECURSION-20261205-001I-E001_next_grown/census.json.gz)
