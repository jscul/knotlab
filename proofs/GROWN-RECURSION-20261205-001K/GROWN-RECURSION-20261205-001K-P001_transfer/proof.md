# Transfer at fixed inputs and the limit of repeating the same form

**Standard statement.** Extend a Boolean relation by two ternary not-all-equal constraints that share an old variable and a fresh variable. At a fixed value of one retained variable, fixing the fresh variable to that value gives an exact correspondence with old assignments where the shared old variable has the opposite value. For a specified pair of missing complementary words, this transfers the restriction to a four-variable projection and makes the same closing constraint redundant on the next equal-value assignments.

**Nearest known result.** Boolean variable elimination is established. The closest local calculation eliminates the fresh variable from two not-all-equal constraints with generally different old pairs. Here the two old pairs share one variable and the main comparison keeps the new variable fixed, preserving every old value. [Prior comparison](../../../research/GROWN-RECURSION-20261205-001K/prior.md)

## The two writes at a fixed value

Let `B ⊆ {0,1}^X` be any relation on a finite set `X` of old distinctions. Let `a,u,x` be distinct in `X`, and let `v` be outside `X`. A state of `B` is a complete assignment on `X`. Write `B₁` for the extension by `NAE(a,u,v)` and `B₂` for the extension by both that law and `NAE(x,u,v)`. Each law admits exactly the triples containing both values.

For `x=t`, the choices in `B₂` are precisely these, subject to the old state belonging to `B`.

| Old value `u` | New value `v` | Values of `a` admitting both writes |
| --- | --- | --- |
| `t` | `t` | none |
| `t` | `1−t` | either |
| `1−t` | `t` | either |
| `1−t` | `1−t` | `t` |

With `v=t`, the closing law demands `u=1−t`. The first law then holds for either value of `a`. Consequently

```text
{z in B₂ with z(x)=z(v)=t}
  = {s extended by v=t for every s in B with s(x)=t and s(u)=1−t}.
```

Extension by `v=t` and forgetting `v` are inverse on these sets. The correspondence keeps all old values, so it survives any further pins on old distinctions and preserves the exact set of original assignments. It applies separately with `B` replaced by the old relation in each omission, provided the same two new laws are retained there. In particular, a returned word needs an aligned earlier restriction in an omission exactly when its corresponding old assignments do. The same correspondence applies after reimposing any restriction on old names.

Without a pin on `v`, every old state extends across both writes by taking `v=1−u`. This choice makes both laws hold whatever `a` and `x` are. Thus forgetting `v` from `B₁` or `B₂` gives exactly `B`.

## The new four-distinction reading

Let `r=(r₁,r₂,r₃)` be three distinct old names, with `x` among them and `u` outside them. Suppose the projection of `B` on `(r,u)` contains every word except `0001` and `1110`. Write `r=t³` when all three retained values equal `t`. On those assignments the old value is necessarily `u=t`.

In `B₂`, the projection on `(r,v)` misses exactly `0000` and `1111`. When all three retained values equal `t`, the closing law excludes `v=t`, and `v=1−t` is attained by lifting a state with `u=t`. For any retained word with two different values, the old projection admits both values of `u`. Choose `u=1−v` for the desired new value. This gives a witness to both laws. Each proper three-name projection is complete because the two excluded words differ on all four names. The four-name reading therefore meets K1–K3.

Just before the closing write, the uniform word `(t³,t)` is present exactly when `B` has a state with `r=t³`, `u=t` and `a=1−t`. This must hold for both values of `t` to get a new 16-to-14 loss at the closing write. If `a=t` throughout one such part of `B`, the first write already excludes that word. For every state that did support the word in `B₁`, changing only `v` to `1−t` gives an intact state of `B₂`. The later loss therefore preserves a sibling for every supporting complete original assignment.

For a return in an omission with `r=t³` and `v=t`, the correspondence gives old `u=1−t`. Fix an original assignment on old names other than `u`. An intact mate with that original assignment and the same retained values, with both `u` and `v` reversed, exists exactly when the intact old relation `B` admits that assignment with `r=t³`. In such an intact old state, `u=t` is forced, and choosing `v=1−t` completes both laws. Before the second write, keeping `v=t` while reversing `u` instead requires an intact old state with `a=1−t` as well. The two mate tests quantify different conditions.

## Why the next identical closing form cannot make the same loss

On the equal retained values `r=t³`, the new reading forces `v=1−t`. Introduce any fresh `w` by an analogous first law. A closing law of the same form is now `NAE(x,v,w)`, with `x` one of the same retained three. Here `x=t` and `v=1−t`, so it holds for either value of `w`. The allowed assignments on these equal retained values are identical before and after the closing law. This redundancy also holds after other intervening restrictions that keep the same retained names and the existing relation, because adding constraints cannot undo the forced opposition.

Changing the retained names or the closing partner changes the test. For example, take `t=0`, `v=1`, and a different old partner `y=1`. If the first law is `NAE(b,v,w)` with `b=0`, the state `w=1` is allowed after the first write and refused by `NAE(y,v,w)`. This is a Boolean boundary example for the stated shape. Payment and lawfulness on a growth roster would need separate checks.

## Check against the closed histories

In the six legal two-write histories, `u=47`, `v=48`, `r=(45,44,46)`, `a` is 1 or 19, and `x` is 44, 45 or 46. In the archive order `(45,47,44,46)`, the old missing words are `0100` and `1011`. In `(45,48,44,46)`, the new missing words are `0000` and `1111`. The original sets in the six omissions match their source sets exactly. They have 26, 21, 85, 8, 1 and 1 assignments per sign. All 26 newest returns have the intact post-write mate reversing both 47 and 48. Keeping 48 fixed before the closing write gives 20 mates with `a=1` and six with `a=19`. The two introductions preserve 37 and 23 supporting original siblings per sign respectively. [Six-history receipts](../../../artifacts/GROWN-RECURSION-20261205-001I/GROWN-RECURSION-20261205-001I-E001_next_grown/census.json.gz) · [Old original sets](../../../research/GROWN-RECURSION-20261205-001H/calibration/fork.json.gz)

In the earlier two-write repair, two old pairs `(a,b)` and `(p,h)` each constrain a shared fresh value when the pair is equal. Forgetting the fresh value erases an old state exactly when the two pairs are equal internally and their values differ. In this proof the old pairs `(a,u)` and `(x,u)` share `u`. If both pairs are equal, their values agree. This specializes the earlier calculation to unchanged old states, while the pin `v=t` gives the stronger correspondence used here. [Earlier elimination calculation](../../../research/GROWN-RECURSION-20261205-001E/calibration/logic.md)

Chronological payment and the whole-stage mixed-word check are separate hypotheses for treating either write as lawful growth. An unchanged old projection alone gives no guarantee for mixed triples containing the fresh name. The census exhibits both issues. The pairs `(4,47)` and `(26,47)` lose their funding when birth 64 is omitted. Another proposed close satisfied the signed test but lost `001` on `(4,26,48)` in the real stage and was refused. The six legal histories meet these additional conditions by their own exact checks. [Paid and refused histories](../../../artifacts/GROWN-RECURSION-20261205-001I/GROWN-RECURSION-20261205-001I-E001_next_grown/census.json.gz)
