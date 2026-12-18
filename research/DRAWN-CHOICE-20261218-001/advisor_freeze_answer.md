[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.65 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

# DRAWN-CHOICE before the freeze: counterexamples and checks

All 13 cases will very probably come out as you predict, because the lemmas force them. The weak points are in the comparison code, the definition of the stop, and two missing scaffold tests.

**What I read:** the hivemind, the preregistration, `bench/run.py`, `state.py`, `check_claims.py`, the summary keys of `claims.json`, `turnover.md` (20, 110–157, 200–220), `review/internal.md` (90–97) and B508's stop. "Checked" means I read it in the code or record. Everything else I derived by hand; it is unverified, and nothing was run.

## 1. The comparison

- **The cut comparison always says "differs" (checked in `run.py` 304–323).** cut-UP leaves Q and R intact; cut-UQ leaves P and R. No renaming at the cut (only exchanging U with P and Q with R, by hand) carries one pair of issues onto the other. So `compare()` reports a difference whatever the verdicts. The one observation both branches share is R's newest output, and it pays in both.
- **One reader's verdict is not invariant.** "Q's newest output pays after U–P and is refused after U–Q" fails under the Q↔R renaming. That renaming carries branch 2 onto the pair U–R, and there Q's reader pays (`turnover.md` 205: the outputs allow 0000 and 0010). Only the whole vector, or the count of 2 paying readers against 1, survives every renaming. Lead with the count.
- **A case that is neither outcome.**
  - UU and QQ: all four newest outputs read odd in both.
  - Their missing-word counts differ by F₀F₁(G₀F₁ − G₁F₀). F and G are the class sizes of an untouched issue's descendants and of the paid one's. This is nonzero unless the two ratios happen to agree.
  - So "differs" fails, and "coincide" fails on the count.
  - Register a third outcome: no paid verdict differs, but prices or the table do. The within-copy control will probably land there too.
- **`compare()` checks verdicts only (checked).** Prices, parts, counts and the exterior node are recorded but never compared. Code the "coincide" clause before the freeze.
- **The group of renamings is the right one** for B508's labelled observation, if the rule treats renamed pairs alike.
  - The 128 group-level renamings are exact. The table at S is every mixed word of the 5,376 vectors (`turnover.md` 20, exact count, checked).
  - Commutation (`internal.md` 94–97) takes care of payment order.
  - Two cheap checks:
    - Exchanging U's output with P's output alone leaves every companion pair fixed, so every companion case must give the same verdict for U and P.
    - Run the image pairs (490, 562) and (496, 514). They must give branch 2's vector with Q and R exchanged, and branch 1's vector.
  - The totals do not follow renamings: that exchange moves an output from one issue to the other, and Z is counted with the second payer.

## 2. The 304 exterior names

Leaving them unspent does not break B508.
- Every legal payment lies inside one part (`internal.md` 92), and the table is a product of the parts' tables.
- So every reader's legality depends on the descendant part alone. Prices see the exterior only through its size, the same in both branches.
- That proves no exterior name can carry the difference, which is exactly B508's worry.

The cheapest honest course: cite this proof, assert in code that the exterior node is equal in both branches, and make no extra run.

## 3. What a referee presses first

That the result is a corollary.
- `turnover.md` 205 already proves which output lists remain after exactly these two pairs. Lemma 3 (groups as blocks) and Lemma 4 then carry them through.
- Branch 2's memory is Q's output fixed even by the choice and copied as a fixed-even six.
- Every spending payment is of the one kind that never changes a class.

Two tests are missing, both with the same four observations:
- **The transfer.**
  - Use the within copy for the transfer. By hand, its one-issue table allows (κ, d) = (1, 1) at sign 0. That needs the copy's B even and exactly one of A″ (the four untouched names of A) and C odd.
  - Then neither registered companion pair fixes an output. Predicted: all sixteen output lists in both branches and no paid difference (0.75).
  - cut-UP/cut-UQ is not a fair test of the transfer. It moves the choice onto receiver names, so the two branches read different receivers.
- **The spending.** Make one drawn payment after the choice: an R companion with a name of R's output, such as (562, 579).
  - There are 96 such pairs, legal in both branches; only lists with σ_R = 1 survive.
  - Afterwards both branches have U's, P's and Q's outputs fixed even, and descendant parts 36, 26, 16, 6, 6, 6.
  - Their lists differ only by exchanging P and Q.
  - Predicted: the two states coincide up to renaming, and every reader is refused (0.75). So the memory depends on the spending never drawing such a pair.

## 4. The spending schedule

- **No class empties (by hand).** Blocks of four names (two doubles) and of six (three doubles) keep both classes, and Lemma 4 covers the copies.
- **The odd last name.** For a group of five, the three payments are (n₁, n₂) → Z₁, (n₃, n₄) → Z₂, (n₅, z₁) → Z₃. After them:
  - Z₂ is mixed even; Z₁ without z₁, and Z₃, are mixed.
  - The parities satisfy π(Z₁∖z₁) + π(Z₃) = b + 1.
  - Both classes are kept, but Z₂ splits off as a fixed-even six. That happens six times in each branch, so it appears in the parts but equally in both.
- **The within-copy control** holds, and more strongly than you state. The within table allows d = 1 at both signs, so the newest outputs allow all sixteen lists in both branches. No sequence of readers on them can differ either.

## 5. Predictions and odds

Prediction 2 must state its shift. Each payment inside an issue's descendants flips that issue's total, and the choice adds its own shift.
- **Branch 1:** payments per issue U 12, P 15 (Z's 3 included), Q 13, R 13. The totals read 0101, 0110, 1001, 1010 literally.
- **Branch 2:** U 12, P 13, Q 15, R 13. The totals read **0101, 0110, 1100, 1111**. That is your list shifted by 0101, not a failure.

Freeze those exact lists.

| Prediction | My odds |
|---|---|
| 1 (all legal, 92 names spent) | 0.95 |
| 2 (with the shift above) | 0.95 |
| 3, 4 | 0.95 |
| 5, 6 | 0.93 |
| 7 | 0.95 |
| Stop as coded | 0.93 |
| Five-payment test gives the same verdicts | 0.85 |
| UU and QQ give equal verdicts | 0.93 |

I added one entry to the hivemind under the consultations marker and edited nothing else.

[saved: /tmp/advisor/20261218T144126Z-drawn-choice.answer.md]
[hivemind entry committed]
