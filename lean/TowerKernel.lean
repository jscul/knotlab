/-
Strict towers grown from one knot, at every height (ticket LEAN-TOWER-20261203-001).

A law is a knot read under not-all-equal. The towers here have three groups of distinctions,
`A`, `B` and `C`, each named by a word of `h` letters from {0, 1, 2}, and laws
`NAE(A[p], B[p], C[q])`: the `A` and `B` distinctions of a law always carry the same word. A
pattern `S` says which letter pairs `(p_i, q_i)` are allowed; the tower of `S` at height `h` is
`S` substituted into itself `h` times (`subst_eq`). The built tower of TWO-STACK-20261130-001 is
`S = P6` (`(A_i, B_i, C_i)` and `(A_i, B_i, C_(i+1))`), and ONE-HELD-20261202-001's second
six-law class is `S = Q6`. Blocks are the distinctions agreeing in all but the last letter, read
by majority layer after layer; the top is three readings.

* `every_set_faithful`, `lawStage_faithful`: every set of laws of this shape passes the registered
  gate (KNOTS-ALONE's `read_law_sat`, transcribed for any stage in `GFaithful`), so the gate keeps
  every birth of every order; the gate is silent on this shape, and `four_meeting_once_refused` is a
  stage of another shape that it refuses;
* `whole_order`, `can_extend`: from every law of a connected pattern's tower, at every height,
  births each sharing a distinction with an earlier law reach the whole tower and never stall;
* `crossing_bound_locally`, `layers_bound`, `top_bound`, `layer_exact`, `top_exact`: if the pattern
  binds its top, each crossing is bound by its own lower copy alone, every crossing at every layer
  is bound, the readings take exactly the allowed states of the tower below, and the top takes
  exactly the six unequal words;
* `law_needed`: with exactly two `C` slots for each `A` slot, every law is needed at the top;
* `pair_growth_same_ab`, `same_ab_pairShares`: births on a held pair from one law reach exactly the
  laws sharing its `A` and `B` distinctions, a proper part of the tower from height one;
* `strict_tower`: all of these for every pattern that binds its top, has two `C` slots for each
  `A` slot and is connected; `two_choice_towers`: every pattern of this shape with two `C` slots
  for each `A` slot qualifies (27 patterns; in 3 of them one `C` slot is held by no law, and the
  readings then include distinctions no law holds); `built_tower` and `second_class` are P6 and Q6;
* controls: the diagonal pattern (one `C` slot for each `A` slot, the same slot) does not bind the
  top, and with all nine laws no law is needed at height one.

The statements are proved for every height by induction; the finite inputs (a pattern binds its
top, the counts at heights 1 to 3) are checked by `decide`.
-/
namespace TowerKernel

/-! ## The built tower -/

/-- The three groups of distinctions. -/
inductive G | A | B | C
  deriving DecidableEq, Repr

abbrev Word := List (Fin 3)

/-- A distinction: its group and its word. -/
abbrev Dist := G × Word

/-- A law `(p, q)` is the knot on `A[p]`, `B[p]`, `C[q]`, read under not-all-equal. -/
abbrev Law := Word × Word

/-- A pattern of the shape studied here: the laws `(A_i, B_i, C_j)` with `S i j`, one slot per group,
the `A` and `B` slots always together. -/
abbrev Pattern := Fin 3 → Fin 3 → Bool

/-- `q` is allowed by `p` under `S`: equal length, each letter pair allowed. -/
def compat (S : Pattern) : Word → Word → Bool
  | [], [] => true
  | a :: p, b :: q => S a b && compat S p q
  | _, _ => false

/-- The laws of the tower of `S` at height `h`: `S` substituted into itself `h` times. -/
def InTower (S : Pattern) (h : Nat) (t : Law) : Prop := t.1.length = h ∧ compat S t.1 t.2 = true

/-- The stock-take pattern P6: `C_i` or `C_(i+1)` with `A_i, B_i`. -/
def P6 : Pattern := fun a b => b == a || b == a + 1

/-- The second six-law class of ONE-HELD: `C` slot in {0, 1}, {0, 1}, {0, 2}. -/
def Q6 : Pattern := fun a b => b == 0 || (b == 1 && a != 2) || (a == 2 && b == 2)

variable {S : Pattern}

/-- A law holds a distinction. -/
def holds (t : Law) (d : Dist) : Prop := d = (.A, t.1) ∨ d = (.B, t.1) ∨ d = (.C, t.2)

def nae (a b c : Bool) : Bool := !(a == b && b == c)

/-- A state allowed by a set of laws `P`. -/
def Allowed (P : Law → Prop) (x : Dist → Bool) : Prop :=
  ∀ t, P t → nae (x (.A, t.1)) (x (.B, t.1)) (x (.C, t.2)) = true

/-! ## The registered gate

`read_law_sat` (KNOTS-ALONE-20261111-001A) calls a stage faithful when some state is allowed, every
knot's pairs are free, no distinction is frozen, no two distinctions are tied, and every triple whose
pairs are all free and which is no knot takes all eight words. A stage is read on the distinctions its
knots hold; a state of all distinctions restricts to them, and every state of them extends. -/

def Held (P : Law → Prop) (d : Dist) : Prop := ∃ t, P t ∧ holds t d

def PairFree (P : Law → Prop) (d e : Dist) : Prop :=
  ∀ u v : Bool, ∃ x, Allowed P x ∧ x d = u ∧ x e = v

def TripleFull (P : Law → Prop) (a b c : Dist) : Prop :=
  ∀ u v w : Bool, ∃ x, Allowed P x ∧ x a = u ∧ x b = v ∧ x c = w

def IsKnot (P : Law → Prop) (a b c : Dist) : Prop := ∃ t, P t ∧ holds t a ∧ holds t b ∧ holds t c

structure Faithful (P : Law → Prop) : Prop where
  allowed : ∃ x, Allowed P x
  native : ∀ t, P t → PairFree P (.A, t.1) (.B, t.1) ∧ PairFree P (.A, t.1) (.C, t.2) ∧
    PairFree P (.B, t.1) (.C, t.2)
  not_frozen : ∀ d, Held P d → ∀ u : Bool, ∃ x, Allowed P x ∧ x d = u
  no_tie : ∀ d e, Held P d → Held P e → d ≠ e → PairFree P d e
  no_extra_bond : ∀ a b c, Held P a → Held P b → Held P c → a ≠ b → b ≠ c → a ≠ c →
    PairFree P a b → PairFree P b c → PairFree P a c → ¬ IsKnot P a b c → TripleFull P a b c

/-! ## Every set of laws of this shape is faithful -/

/-- One group takes any values, a second group is constant `v`, the third constant `!v`. -/
def freeSt (g : G) (f : Word → Bool) (g' : G) (v : Bool) : Dist → Bool :=
  fun d => if d.1 = g then f d.2 else if d.1 = g' then v else !v

theorem freeSt_allowed (P : Law → Prop) (g g' : G) (hg : g ≠ g') (f : Word → Bool) (v : Bool) :
    Allowed P (freeSt g f g' v) := by
  intro t _
  cases g <;> cases g' <;> simp_all [freeSt, nae] <;> cases v <;> cases f t.1 <;> cases f t.2 <;> simp

theorem other_group (g : G) : ∃ g', g ≠ g' := by
  cases g
  · exact ⟨.B, by decide⟩
  · exact ⟨.A, by decide⟩
  · exact ⟨.A, by decide⟩

theorem single_free (P : Law → Prop) (d : Dist) (u : Bool) : ∃ x, Allowed P x ∧ x d = u := by
  obtain ⟨g', hg'⟩ := other_group d.1
  exact ⟨freeSt d.1 (fun _ => u) g' true, freeSt_allowed P _ _ hg' _ _, by simp [freeSt]⟩

theorem pair_free (P : Law → Prop) (d e : Dist) (hde : d ≠ e) : PairFree P d e := by
  intro u v
  by_cases hg : d.1 = e.1
  · obtain ⟨g', hg'⟩ := other_group d.1
    refine ⟨freeSt d.1 (fun w => if w = d.2 then u else v) g' true,
      freeSt_allowed P _ _ hg' _ _, by simp [freeSt], ?_⟩
    have hw : e.2 ≠ d.2 := by
      intro hw; apply hde; cases d; cases e; simp_all
    simp [freeSt, hg, hw]
  · exact ⟨freeSt d.1 (fun _ => u) e.1 v, freeSt_allowed P _ _ hg _ _, by simp [freeSt],
      by simp [freeSt, Ne.symm hg]⟩

/-- A triple across the three groups that no law of `P` holds takes all eight words. -/
theorem cross_full (P : Law → Prop) (p p' q : Word) (hk : ¬ (p = p' ∧ P (p, q))) :
    TripleFull P (.A, p) (.B, p') (.C, q) := by
  intro u v w
  by_cases hp : p = p'
  · subst hp
    have hq : ¬ P (p, q) := fun h => hk ⟨rfl, h⟩
    refine ⟨fun d => match d with
      | (.A, s) => if s = p then u else false
      | (.B, s) => if s = p then v else true
      | (.C, s) => if s = q then w else !u, ?_, by simp, by simp, by simp⟩
    intro t ht
    by_cases hs : t.1 = p
    · have htq : t.2 ≠ q := by
        intro h; apply hq; have : t = (p, q) := by cases t; simp_all
        exact this ▸ ht
      simp [hs, htq, nae]; cases u <;> cases v <;> simp
    · simp [hs, nae]
  · refine ⟨fun d => match d with
      | (.A, s) => if s = p then u else if s = p' then !v else false
      | (.B, s) => if s = p' then v else if s = p then !u else true
      | (.C, s) => if s = q then w else false, ?_, by simp, by simp, by simp⟩
    intro t _
    by_cases h1 : t.1 = p
    · have h2 : t.1 ≠ p' := by rw [h1]; exact hp
      simp [h1, nae, hp] <;> cases u <;> simp
    · by_cases h2 : t.1 = p'
      · simp [h2, nae, Ne.symm hp] <;> cases v <;> simp
      · simp [h1, h2, nae]

theorem tf_swap12 {P : Law → Prop} {a b c : Dist} (h : TripleFull P a b c) : TripleFull P b a c := by
  intro u v w; obtain ⟨x, hx, h1, h2, h3⟩ := h v u w; exact ⟨x, hx, h2, h1, h3⟩

theorem tf_swap23 {P : Law → Prop} {a b c : Dist} (h : TripleFull P a b c) : TripleFull P a c b := by
  intro u v w; obtain ⟨x, hx, h1, h2, h3⟩ := h u w v; exact ⟨x, hx, h1, h3, h2⟩

/-- Two distinctions of one group and any third: the free group supplies the values. -/
theorem shared_group_full (P : Law → Prop) (a b c : Dist) (hg : a.1 = b.1) (hab : a ≠ b) (hac : a ≠ c)
    (hbc : b ≠ c) : TripleFull P a b c := by
  intro u v w
  have hw : b.2 ≠ a.2 := by
    intro h; apply hab; cases a; cases b; simp_all
  by_cases hc : c.1 = a.1
  · obtain ⟨g', hg'⟩ := other_group a.1
    have hca : c.2 ≠ a.2 := by
      intro h; apply hac; cases a; cases c; simp_all
    have hcb : c.2 ≠ b.2 := by
      intro h; apply hbc; cases b; cases c; simp_all
    refine ⟨freeSt a.1 (fun s => if s = a.2 then u else if s = b.2 then v else w) g' true,
      freeSt_allowed P _ _ hg' _ _, by simp [freeSt], by simp [freeSt, ← hg, hw], by simp [freeSt, hc, hca, hcb]⟩
  · refine ⟨freeSt a.1 (fun s => if s = a.2 then u else v) c.1 w,
      freeSt_allowed P _ _ (Ne.symm hc) _ _, by simp [freeSt], by simp [freeSt, ← hg, hw], by simp [freeSt, hc]⟩

theorem knot_cross (P : Law → Prop) (p p' q : Word) (hk : ¬ IsKnot P (.A, p) (.B, p') (.C, q)) :
    ¬ (p = p' ∧ P (p, q)) := by
  rintro ⟨rfl, hP⟩
  exact hk ⟨(p, q), hP, by simp [holds], by simp [holds], by simp [holds]⟩

/-- Every triple of distinct distinctions that no law of `P` holds takes all eight words. -/
theorem triple_full (P : Law → Prop) (a b c : Dist) (hab : a ≠ b) (hbc : b ≠ c) (hac : a ≠ c)
    (hk : ¬ IsKnot P a b c) : TripleFull P a b c := by
  by_cases h1 : a.1 = b.1
  · exact shared_group_full P a b c h1 hab hac hbc
  by_cases h2 : b.1 = c.1
  · exact tf_swap12 (tf_swap23 (shared_group_full P b c a h2 hbc (Ne.symm hab) (Ne.symm hac)))
  by_cases h3 : a.1 = c.1
  · exact tf_swap23 (shared_group_full P a c b h3 hac hab (Ne.symm hbc))
  obtain ⟨ga, p⟩ := a
  obtain ⟨gb, p'⟩ := b
  obtain ⟨gc, q⟩ := c
  have hk' : ∀ t, P t → ¬ (holds t (ga, p) ∧ holds t (gb, p') ∧ holds t (gc, q)) :=
    fun t ht h => hk ⟨t, ht, h.1, h.2.1, h.2.2⟩
  cases ga <;> cases gb <;> cases gc <;> simp at h1 h2 h3
  · exact cross_full P p p' q (knot_cross P p p' q fun ⟨t, ht, x, y, z⟩ => hk' t ht ⟨x, y, z⟩)
  · exact tf_swap23 (cross_full P p q p' (knot_cross P p q p' fun ⟨t, ht, x, y, z⟩ => hk' t ht ⟨x, z, y⟩))
  · exact tf_swap12 (cross_full P p' p q (knot_cross P p' p q fun ⟨t, ht, x, y, z⟩ => hk' t ht ⟨y, x, z⟩))
  · exact tf_swap23 (tf_swap12 (cross_full P q p p' (knot_cross P q p p' fun ⟨t, ht, x, y, z⟩ => hk' t ht ⟨y, z, x⟩)))
  · exact tf_swap12 (tf_swap23 (cross_full P p' q p (knot_cross P p' q p fun ⟨t, ht, x, y, z⟩ => hk' t ht ⟨z, x, y⟩)))
  · exact tf_swap23 (tf_swap12 (tf_swap23 (cross_full P q p' p (knot_cross P q p' p fun ⟨t, ht, x, y, z⟩ => hk' t ht ⟨z, y, x⟩))))

/-- **Every set of laws `NAE(A[p], B[p], C[q])` passes the registered gate.** In particular every
part of the built tower at every height does, so the gate keeps every birth of every order of its laws. -/
theorem every_set_faithful (P : Law → Prop) : Faithful P where
  allowed := ⟨_, (single_free P (.A, []) true).choose_spec.1⟩
  native := fun t _ => ⟨pair_free P _ _ (by simp), pair_free P _ _ (by simp), pair_free P _ _ (by simp)⟩
  not_frozen := fun d _ u => single_free P d u
  no_tie := fun d e _ _ hde => pair_free P d e hde
  no_extra_bond := fun a b c _ _ _ hab hbc hac _ _ _ hk => triple_full P a b c hab hbc hac hk

/-! ## The gate on any stage

`Faithful` above is stated for laws of this shape. `GFaithful` is the same five conditions for any set
of knots, each a triple of distinctions, as `read_law_sat` takes them; `lawStage_faithful` carries
the result over, and `four_meeting_once_refused` shows a stage the gate refuses. -/

/-- A stage: a set of knots, each a triple of distinctions. -/
abbrev Stage := Dist × Dist × Dist → Prop

def GAllowed (T : Stage) (x : Dist → Bool) : Prop := ∀ a b c, T (a, b, c) → nae (x a) (x b) (x c) = true

def GHeld (T : Stage) (d : Dist) : Prop := ∃ a b c, T (a, b, c) ∧ (d = a ∨ d = b ∨ d = c)

def GPairFree (T : Stage) (d e : Dist) : Prop := ∀ u v : Bool, ∃ x, GAllowed T x ∧ x d = u ∧ x e = v

def GTripleFull (T : Stage) (a b c : Dist) : Prop :=
  ∀ u v w : Bool, ∃ x, GAllowed T x ∧ x a = u ∧ x b = v ∧ x c = w

/-- Some knot of the stage holds all three distinctions. -/
def GIsKnot (T : Stage) (a b c : Dist) : Prop :=
  ∃ a' b' c', T (a', b', c') ∧ (a = a' ∨ a = b' ∨ a = c') ∧ (b = a' ∨ b = b' ∨ b = c') ∧ (c = a' ∨ c = b' ∨ c = c')

structure GFaithful (T : Stage) : Prop where
  allowed : ∃ x, GAllowed T x
  native : ∀ a b c, T (a, b, c) → GPairFree T a b ∧ GPairFree T a c ∧ GPairFree T b c
  not_frozen : ∀ d, GHeld T d → ∀ u : Bool, ∃ x, GAllowed T x ∧ x d = u
  no_tie : ∀ d e, GHeld T d → GHeld T e → d ≠ e → GPairFree T d e
  no_extra_bond : ∀ a b c, GHeld T a → GHeld T b → GHeld T c → a ≠ b → b ≠ c → a ≠ c →
    GPairFree T a b → GPairFree T b c → GPairFree T a c → ¬ GIsKnot T a b c → GTripleFull T a b c

/-- The stage of a set of laws of this shape. -/
def lawStage (P : Law → Prop) : Stage := fun k => ∃ t, P t ∧ k = ((.A, t.1), (.B, t.1), (.C, t.2))

theorem lawStage_allowed (P : Law → Prop) (x : Dist → Bool) : GAllowed (lawStage P) x ↔ Allowed P x := by
  constructor
  · intro h t ht; exact h _ _ _ ⟨t, ht, rfl⟩
  · rintro h a b c ⟨t, ht, he⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl, rfl⟩ := he
    exact h t ht

theorem lawStage_held (P : Law → Prop) (d : Dist) : GHeld (lawStage P) d ↔ Held P d := by
  constructor
  · rintro ⟨a, b, c, ⟨t, ht, he⟩, hd⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl, rfl⟩ := he
    exact ⟨t, ht, hd⟩
  · rintro ⟨t, ht, hd⟩
    exact ⟨_, _, _, ⟨t, ht, rfl⟩, hd⟩

theorem lawStage_knot (P : Law → Prop) (a b c : Dist) : GIsKnot (lawStage P) a b c ↔ IsKnot P a b c := by
  constructor
  · rintro ⟨a', b', c', ⟨t, ht, he⟩, h1, h2, h3⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl, rfl⟩ := he
    exact ⟨t, ht, h1, h2, h3⟩
  · rintro ⟨t, ht, h1, h2, h3⟩
    exact ⟨_, _, _, ⟨t, ht, rfl⟩, h1, h2, h3⟩

/-- **The gate, read on any stage, keeps every set of laws of this shape.** -/
theorem lawStage_faithful (P : Law → Prop) : GFaithful (lawStage P) := by
  have hF := every_set_faithful P
  have hA : ∀ x, GAllowed (lawStage P) x ↔ Allowed P x := lawStage_allowed P
  have hP : ∀ d e, GPairFree (lawStage P) d e ↔ PairFree P d e := by
    intro d e; simp only [GPairFree, PairFree, hA]
  have hT : ∀ a b c, GTripleFull (lawStage P) a b c ↔ TripleFull P a b c := by
    intro a b c; simp only [GTripleFull, TripleFull, hA]
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · obtain ⟨x, hx⟩ := hF.allowed; exact ⟨x, (hA x).2 hx⟩
  · rintro a b c ⟨t, ht, he⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl, rfl⟩ := he
    obtain ⟨h1, h2, h3⟩ := hF.native t ht
    exact ⟨(hP _ _).2 h1, (hP _ _).2 h2, (hP _ _).2 h3⟩
  · intro d hd u
    obtain ⟨x, hx, hxd⟩ := hF.not_frozen d ((lawStage_held P d).1 hd) u
    exact ⟨x, (hA x).2 hx, hxd⟩
  · intro d e hd he hde
    exact (hP d e).2 (hF.no_tie d e ((lawStage_held P d).1 hd) ((lawStage_held P e).1 he) hde)
  · intro a b c ha hb hc hab hbc hac pab pbc pac hk
    exact (hT a b c).2 (hF.no_extra_bond a b c ((lawStage_held P a).1 ha) ((lawStage_held P b).1 hb)
      ((lawStage_held P c).1 hc) hab hbc hac ((hP a b).1 pab) ((hP b c).1 pbc) ((hP a c).1 pac)
      (fun h => hk ((lawStage_knot P a b c).2 h)))

/-- Four laws meeting once each, not of this shape: `(A0, B0, C0)`, `(A1, B0, C1)`, `(A1, B1, C0)`,
`(A0, B1, C1)` (the record's slots `(0,3,6)`, `(1,3,7)`, `(1,4,6)`, `(0,4,7)`). -/
def fourMeetingOnce : Stage := fun k =>
  k = ((.A, [0]), (.B, [0]), (.C, [0])) ∨ k = ((.A, [1]), (.B, [0]), (.C, [1])) ∨
  k = ((.A, [1]), (.B, [1]), (.C, [0])) ∨ k = ((.A, [0]), (.B, [1]), (.C, [1]))

/-- **A control: the gate refuses it.** Its pairs are free, yet it implies the triple
`(A1, B0, C0)`, which no knot holds: no allowed state makes that triple all `0`. -/
theorem four_meeting_once_refused : ¬ GFaithful fourMeetingOnce := by
  intro hF
  have held : ∀ d, d ∈ [((.A, [0]) : Dist), (.A, [1]), (.B, [0]), (.B, [1]), (.C, [0]), (.C, [1])] →
      GHeld fourMeetingOnce d := by
    intro d hd
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hd
    rcases hd with rfl | rfl | rfl | rfl | rfl | rfl
    · exact ⟨_, _, _, Or.inl rfl, Or.inl rfl⟩
    · exact ⟨_, _, _, Or.inr (Or.inl rfl), Or.inl rfl⟩
    · exact ⟨_, _, _, Or.inl rfl, Or.inr (Or.inl rfl)⟩
    · exact ⟨_, _, _, Or.inr (Or.inr (Or.inl rfl)), Or.inr (Or.inl rfl)⟩
    · exact ⟨_, _, _, Or.inl rfl, Or.inr (Or.inr rfl)⟩
    · exact ⟨_, _, _, Or.inr (Or.inl rfl), Or.inr (Or.inr rfl)⟩
  have hA1 := held (.A, [1]) (by simp)
  have hB0 := held (.B, [0]) (by simp)
  have hC0 := held (.C, [0]) (by simp)
  have d1 : ((.A, [1]) : Dist) ≠ (.B, [0]) := by simp
  have d2 : ((.B, [0]) : Dist) ≠ (.C, [0]) := by simp
  have d3 : ((.A, [1]) : Dist) ≠ (.C, [0]) := by simp
  have nk : ¬ GIsKnot fourMeetingOnce (.A, [1]) (.B, [0]) (.C, [0]) := by
    rintro ⟨a', b', c', hk, h1, h2, h3⟩
    simp only [fourMeetingOnce, Prod.mk.injEq] at hk
    rcases hk with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ <;> simp at h1 h2 h3
  obtain ⟨x, hx, h1, h2, h3⟩ := hF.no_extra_bond _ _ _ hA1 hB0 hC0 d1 d2 d3
    (hF.no_tie _ _ hA1 hB0 d1) (hF.no_tie _ _ hB0 hC0 d2) (hF.no_tie _ _ hA1 hC0 d3) nk false false false
  have e1 := hx _ _ _ (Or.inl rfl)
  have e2 := hx _ _ _ (Or.inr (Or.inl rfl))
  have e3 := hx _ _ _ (Or.inr (Or.inr (Or.inl rfl)))
  have e4 := hx _ _ _ (Or.inr (Or.inr (Or.inr rfl)))
  rw [h1, h2] at e2
  rw [h1, h3] at e3
  rw [h2, h3] at e1
  revert e1 e2 e3 e4
  cases x (.A, [0]) <;> cases x (.B, [1]) <;> cases x (.C, [1]) <;> decide

/-! ## Block majorities, layer by layer -/

def maj (a b c : Bool) : Bool := (a && b) || (b && c) || (a && c)

/-- One layer up: each block (the distinctions agreeing in all but the last letter) read by majority. -/
def up (r : Dist → Bool) : Dist → Bool :=
  fun d => maj (r (d.1, d.2 ++ [0])) (r (d.1, d.2 ++ [1])) (r (d.1, d.2 ++ [2]))

/-- The readings `k` layers up. At height `h` the top is `layer h x (g, [])`. -/
def layer : Nat → (Dist → Bool) → (Dist → Bool)
  | 0, r => r
  | k + 1, r => up (layer k r)

theorem compat_length : ∀ p q : Word, compat S p q = true → p.length = q.length
  | [], [], _ => rfl
  | _ :: p, _ :: q, h => by
    simp only [compat, Bool.and_eq_true] at h
    simp [compat_length p q h.2]
  | [], _ :: _, h => by simp [compat] at h
  | _ :: _, [], h => by simp [compat] at h

theorem compat_append : ∀ p q p' q' : Word, p.length = q.length →
    compat S (p ++ p') (q ++ q') = (compat S p q && compat S p' q')
  | [], [], _, _, _ => by simp [compat]
  | a :: p, b :: q, p', q', h => by
    simp only [List.cons_append, compat, Bool.and_assoc]
    rw [compat_append p q p' q' (by simpa using h)]
  | [], _ :: _, _, _, h => by simp at h
  | _ :: _, [], _, _, h => by simp at h

/-- Three values, one for each slot of a group. -/
def pick (x0 x1 x2 : Bool) : Fin 3 → Bool := fun i => if i = 0 then x0 else if i = 1 then x1 else x2

theorem fin3_cases (a : Fin 3) : a = 0 ∨ a = 1 ∨ a = 2 := by revert a; decide

theorem pick_eq (f : Fin 3 → Bool) (i : Fin 3) : pick (f 0) (f 1) (f 2) i = f i := by
  rcases fin3_cases i with rfl | rfl | rfl <;> rfl

/-- `S` binds its top: under its laws alone, the three block majorities of any nine values are not
all equal. -/
def BindsTop (S : Pattern) : Prop :=
  ∀ a0 a1 a2 b0 b1 b2 c0 c1 c2 : Bool,
    (∀ i j : Fin 3, S i j = true → nae (pick a0 a1 a2 i) (pick b0 b1 b2 i) (pick c0 c1 c2 j) = true) →
    nae (maj a0 a1 a2) (maj b0 b1 b2) (maj c0 c1 c2) = true

/-- **Each crossing is bound by its own lower copy**: under one upper law `(p, q)`, the crossing
triples on its nine blocks' readings alone bind its reading, whatever the other values. -/
theorem crossing_bound_locally (hS : BindsTop S) (p q : Word) (r : Dist → Bool)
    (hr : ∀ i j : Fin 3, S i j = true → nae (r (.A, p ++ [i])) (r (.B, p ++ [i])) (r (.C, q ++ [j])) = true) :
    nae (up r (.A, p)) (up r (.B, p)) (up r (.C, q)) = true := by
  apply hS
  intro i j hij
  rw [pick_eq (fun i => r (.A, p ++ [i])), pick_eq (fun i => r (.B, p ++ [i])), pick_eq (fun j => r (.C, q ++ [j]))]
  exact hr i j hij

/-- **The crossing triples of a layer alone bind the next**: readings that satisfy the crossing
triples of a layer, whatever their values, satisfy the crossing triples of the layer above. -/
theorem next_layer_bound (hS : BindsTop S) (m : Nat) (r : Dist → Bool) (hr : Allowed (InTower S (m + 1)) r) :
    Allowed (InTower S m) (up r) := by
  intro t ht
  obtain ⟨p, q⟩ := t
  obtain ⟨hl, hc⟩ := ht
  have hpq : p.length = q.length := compat_length p q hc
  apply hS
  intro i j hij
  rw [pick_eq (fun i => r (.A, p ++ [i])), pick_eq (fun i => r (.B, p ++ [i])), pick_eq (fun j => r (.C, q ++ [j]))]
  apply hr (p ++ [i], q ++ [j])
  refine ⟨by simp [hl], ?_⟩
  rw [compat_append p q [i] [j] hpq]
  simp [hc, compat, hij]

/-- **Every crossing triple at every layer is bound.** -/
theorem layers_bound (hS : BindsTop S) (m k : Nat) (x : Dist → Bool) (hx : Allowed (InTower S (m + k)) x) :
    Allowed (InTower S m) (layer k x) := by
  induction k generalizing m with
  | zero => exact hx
  | succ k ih =>
    exact next_layer_bound hS m (layer k x) (ih (m + 1) (by rw [Nat.add_right_comm, Nat.add_assoc] at *; exact hx))

/-- **The top is bound**: every allowed state of the tower at height `h` reads a not-all-equal top. -/
theorem top_bound (hS : BindsTop S) (h : Nat) (x : Dist → Bool) (hx : Allowed (InTower S h) x) :
    nae (layer h x (.A, [])) (layer h x (.B, [])) (layer h x (.C, [])) = true :=
  layers_bound hS 0 h x (by simpa using hx) ([], []) ⟨rfl, rfl⟩

theorem maj_same (v : Bool) : maj v v v = v := by cases v <;> rfl

theorem layer_take (m : Nat) (y : Dist → Bool) :
    ∀ k (g : G) (w : Word), m ≤ w.length →
      layer k (fun d => y (d.1, d.2.take m)) (g, w) = y (g, w.take m) := by
  intro k
  induction k with
  | zero => intro g w _; rfl
  | succ k ih =>
    intro g w hw
    simp only [layer, up]
    rw [ih g _ (by simp; omega), ih g _ (by simp; omega), ih g _ (by simp; omega)]
    simp [List.take_append_of_le_length hw, maj_same]

theorem compat_take : ∀ (m : Nat) (p q : Word), compat S p q = true → compat S (p.take m) (q.take m) = true
  | 0, _, _, _ => by simp [compat]
  | _ + 1, [], [], _ => by simp [compat]
  | m + 1, a :: p, b :: q, h => by
    simp only [compat, Bool.and_eq_true] at h
    simp [compat, h.1, compat_take m p q h.2]
  | _ + 1, [], _ :: _, h => by simp [compat] at h
  | _ + 1, _ :: _, [], h => by simp [compat] at h

/-- **The readings take exactly the allowed states of the tower `k` layers down**: every allowed
state of height `m` is the layer-`k` reading of an allowed state of height `m + k`. With
`layers_bound`, the layer-`k` readings of the tower at height `m + k` are exactly its allowed states
at height `m`. -/
theorem layer_exact (m k : Nat) (y : Dist → Bool) (hy : Allowed (InTower S m) y) :
    ∃ x, Allowed (InTower S (m + k)) x ∧ ∀ g w, w.length = m → layer k x (g, w) = y (g, w) := by
  refine ⟨fun d => y (d.1, d.2.take m), ?_, ?_⟩
  · intro t ht
    obtain ⟨hl, hc⟩ := ht
    have hq : t.2.length = m + k := by rw [← compat_length _ _ hc]; exact hl
    exact hy (t.1.take m, t.2.take m) ⟨by simp [hl], compat_take m _ _ hc⟩
  · intro g w hw
    rw [layer_take m y k g w (by omega)]
    simp [← hw]

/-! ## Every law is needed at the top -/

/-- The same readings computed from the top down: majority over the first letter. -/
def readTop : Nat → (Word → Bool) → Bool
  | 0, f => f []
  | k + 1, f => maj (readTop k (fun u => f (0 :: u))) (readTop k (fun u => f (1 :: u)))
      (readTop k (fun u => f (2 :: u)))

theorem layer_eq_readTop (r : Dist → Bool) :
    ∀ k (g : G) (w : Word), layer k r (g, w) = readTop k (fun u => r (g, w ++ u)) := by
  intro k
  induction k with
  | zero => intro g w; simp [layer, readTop]
  | succ k ih =>
    intro g w
    simp only [layer, up, readTop]
    rw [ih g, ih g, ih g]
    simp

theorem readTop_const (k : Nat) (v : Bool) : readTop k (fun _ => v) = v := by
  induction k with
  | zero => rfl
  | succ k ih => simp [readTop, ih, maj_same]

theorem readTop_and (k : Nat) (b : Bool) (f : Word → Bool) :
    readTop k (fun u => b && f u) = (b && readTop k f) := by
  induction k generalizing f with
  | zero => rfl
  | succ k ih => simp only [readTop, ih]; cases b <;> simp [maj]

/-- The deletion witness of the TWO-STACK referee. `A[p] = B[p] = 0`; for another word `s`, at its
first letter differing from `p`, `A[s] = 1` exactly when that letter is the successor of `p`'s, and
`B[s]` is the opposite. -/
def wA : Word → Word → Bool
  | a :: p, c :: s => if c = a then wA p s else (c == a + 1)
  | _, _ => false

def wB : Word → Word → Bool
  | a :: p, c :: s => if c = a then wB p s else !(c == a + 1)
  | _, _ => false

theorem wA_self : ∀ p, wA p p = false
  | [] => rfl
  | a :: p => by simp [wA, wA_self p]

theorem wB_self : ∀ p, wB p p = false
  | [] => rfl
  | a :: p => by simp [wB, wB_self p]

theorem wA_ne_wB : ∀ p s : Word, s.length = p.length → s ≠ p → wA p s ≠ wB p s
  | [], [], _, h => absurd rfl h
  | a :: p, c :: s, hl, hne => by
    by_cases hc : c = a
    · subst hc
      simp only [wA, wB, if_true]
      exact wA_ne_wB p s (by simpa using hl) (by intro h; exact hne (by rw [h]))
    · simp [wA, wB, hc]
  | [], _ :: _, hl, _ => by simp at hl
  | _ :: _, [], hl, _ => by simp at hl

theorem readTop_wA : ∀ p : Word, readTop p.length (wA p) = false
  | [] => rfl
  | a :: p => by
    have h : ∀ c : Fin 3, readTop p.length (fun u => wA (a :: p) (c :: u)) =
        if c = a then false else (c == a + 1) := by
      intro c
      by_cases hc : c = a
      · simp [wA, hc, readTop_wA p]
      · simp [wA, hc, readTop_const]
    simp only [List.length_cons, readTop, h]
    clear h; revert a; decide

theorem readTop_wB : ∀ p : Word, readTop p.length (wB p) = false
  | [] => rfl
  | a :: p => by
    have h : ∀ c : Fin 3, readTop p.length (fun u => wB (a :: p) (c :: u)) =
        if c = a then false else !(c == a + 1) := by
      intro c
      by_cases hc : c = a
      · simp [wB, hc, readTop_wB p]
      · simp [wB, hc, readTop_const]
    simp only [List.length_cons, readTop, h]
    clear h; revert a; decide

/-- Each `A` slot allows exactly two `C` slots. -/
def TwoChoices (S : Pattern) : Prop := ∀ a : Fin 3, (S a 0).toNat + (S a 1).toNat + (S a 2).toNat = 2

theorem maj_two : ∀ x0 x1 x2 : Bool, x0.toNat + x1.toNat + x2.toNat = 2 → maj x0 x1 x2 = true := by decide

theorem maj_two_but : ∀ x0 x1 x2 : Bool, x0.toNat + x1.toNat + x2.toNat = 2 → ∀ b : Fin 3,
    pick x0 x1 x2 b = true →
    maj (if 0 = b then false else x0) (if 1 = b then false else x1) (if 2 = b then false else x2) = false := by
  decide

/-- Within the choices `p` allows, each majority has a third input `0` and reads the conjunction. -/
theorem readTop_compat (hS : TwoChoices S) : ∀ p : Word, readTop p.length (compat S p) = true
  | [] => rfl
  | a :: p => by
    have h : ∀ c : Fin 3, readTop p.length (fun u => compat S (a :: p) (c :: u)) = S a c := by
      intro c
      simp only [compat]
      rw [readTop_and, readTop_compat hS p]
      simp
    simp only [List.length_cons, readTop, h]
    exact maj_two _ _ _ (hS a)

theorem readTop_compat_but (hS : TwoChoices S) : ∀ p q : Word, compat S p q = true →
    readTop p.length (fun t => if t = q then false else compat S p t) = false
  | [], [], _ => rfl
  | a :: p, b :: q, hpq => by
    simp only [compat, Bool.and_eq_true] at hpq
    have h : ∀ c : Fin 3, readTop p.length (fun u => if c :: u = b :: q then false else compat S (a :: p) (c :: u)) =
        if c = b then false else S a c := by
      intro c
      by_cases hc : c = b
      · subst hc
        simp only [List.cons.injEq, true_and, compat, hpq.1, Bool.true_and, if_true]
        exact readTop_compat_but hS p q hpq.2
      · simp only [List.cons.injEq, hc, false_and, if_false, compat]
        rw [readTop_and, readTop_compat hS p]
        simp
    simp only [List.length_cons, readTop, h]
    exact maj_two_but _ _ _ (hS a) b (by rw [pick_eq (S a)]; exact hpq.1)
  | [], _ :: _, h => by simp [compat] at h
  | _ :: _, [], h => by simp [compat] at h

/-- **Every law of the tower is needed at the top**, at every height: the other laws allow a state
whose three top readings are all `0`. -/
theorem law_needed (hS : TwoChoices S) (h : Nat) (p q : Word) (hpq : InTower S h (p, q)) :
    ∃ x, Allowed (fun t => InTower S h t ∧ t ≠ (p, q)) x ∧
      layer h x (.A, []) = false ∧ layer h x (.B, []) = false ∧ layer h x (.C, []) = false := by
  obtain ⟨hl, hc⟩ := hpq
  refine ⟨fun d => match d with
    | (.A, s) => wA p s
    | (.B, s) => wB p s
    | (.C, t) => if t = q then false else compat S p t, ?_, ?_, ?_, ?_⟩
  · rintro ⟨s, t⟩ ⟨⟨hs, ht⟩, hne⟩
    by_cases hsp : s = p
    · subst hsp
      have htq : t ≠ q := fun h => hne (by rw [h])
      simp [wA_self, wB_self, htq, ht, nae]
    · have := wA_ne_wB p s (by rw [hs, hl]) hsp
      simp only [nae]
      cases h1 : wA p s <;> cases h2 : wB p s <;> simp_all
  · rw [layer_eq_readTop]; simpa [hl] using readTop_wA p
  · rw [layer_eq_readTop]; simpa [hl] using readTop_wB p
  · rw [layer_eq_readTop]; simpa [hl] using readTop_compat_but hS p q hc

/-! ## Growth from one knot -/

/-- Two laws hold a common distinction. -/
def Shares (t t' : Law) : Prop := ∃ d, holds t d ∧ holds t' d

/-- Two laws hold a common pair of distinctions. -/
def PairShares (t t' : Law) : Prop := ∃ d e, d ≠ e ∧ holds t d ∧ holds t e ∧ holds t' d ∧ holds t' e

theorem shares_iff (t t' : Law) : Shares t t' ↔ t.1 = t'.1 ∨ t.2 = t'.2 := by
  constructor
  · rintro ⟨d, h1, h2⟩
    simp only [holds] at h1 h2
    rcases h1 with rfl | rfl | rfl <;> rcases h2 with h | h | h <;> simp_all
  · rintro (h | h)
    · exact ⟨(.A, t.1), by simp [holds], by simp [holds, h]⟩
    · exact ⟨(.C, t.2), by simp [holds], by simp [holds, h]⟩

theorem pairShares_same_ab (t t' : Law) (h : PairShares t t') : t.1 = t'.1 := by
  obtain ⟨d, e, hde, h1, h2, h3, h4⟩ := h
  simp only [holds] at h1 h2 h3 h4
  rcases h1 with rfl | rfl | rfl <;> rcases h2 with rfl | rfl | rfl <;> simp_all

/-- A growth from the founder `t0` under a proposal `R`, newest birth first: each birth is a new law
that `R` relates to some law already held. Every stage of a growth is a growth. -/
inductive Grown (R : Law → Law → Prop) (t0 : Law) : List Law → Prop
  | start : Grown R t0 [t0]
  | birth (l : List Law) (y : Law) : Grown R t0 l → y ∉ l → (∃ s ∈ l, R s y) → Grown R t0 (y :: l)

theorem Grown.founder_mem {R : Law → Law → Prop} {t0 : Law} {l : List Law} (h : Grown R t0 l) : t0 ∈ l := by
  induction h with
  | start => simp
  | birth l y _ _ _ ih => exact List.mem_cons_of_mem y ih

/-- **The gate keeps every birth**: every stage of every growth, under any proposal, is faithful. -/
theorem every_stage_faithful {R : Law → Law → Prop} {t0 : Law} {l : List Law} (_ : Grown R t0 l) :
    Faithful (· ∈ l) :=
  every_set_faithful _

/-- Laws of the tower joined by a chain of laws of the tower, each sharing a distinction with the next. -/
inductive Reach (S : Pattern) (h : Nat) : Law → Law → Prop
  | refl (t : Law) : Reach S h t t
  | step (t t' t'' : Law) : Reach S h t t' → InTower S h t' → InTower S h t'' → Shares t' t'' → Reach S h t t''

theorem Reach.trans {h : Nat} {t t' t'' : Law} (h1 : Reach S h t t') (h2 : Reach S h t' t'') : Reach S h t t'' := by
  induction h2 with
  | refl => exact h1
  | step _ _ _ a b c ih => exact Reach.step _ _ _ ih a b c

theorem Reach.single {h : Nat} {t t' : Law} (a : InTower S h t) (b : InTower S h t') (c : Shares t t') :
    Reach S h t t' := Reach.step _ _ _ (Reach.refl t) a b c

theorem shares_symm {t t' : Law} (h : Shares t t') : Shares t' t := by
  obtain ⟨d, h1, h2⟩ := h; exact ⟨d, h2, h1⟩

theorem Reach.symm {h : Nat} {t t' : Law} (h1 : Reach S h t t') : Reach S h t' t := by
  induction h1 with
  | refl => exact Reach.refl _
  | step t1 t2 _ a b c ih => exact (Reach.single b a (shares_symm c)).trans ih

theorem lift_reach (h : Nat) (a b : Fin 3) (hab : S a b = true) {t t' : Law}
    (r : Reach S h t t') : Reach S (h + 1) (a :: t.1, b :: t.2) (a :: t'.1, b :: t'.2) := by
  induction r with
  | refl => exact Reach.refl _
  | step t1 t2 _ h1 h2 hs ih =>
    refine Reach.step _ _ _ ih ⟨by simp [h1.1], by simp [compat, hab, h1.2]⟩
      ⟨by simp [h2.1], by simp [compat, hab, h2.2]⟩ ?_
    rw [shares_iff] at hs ⊢
    simpa using hs

/-- Laws of a pattern on slots joined by a chain, each sharing a slot with the next. -/
inductive Link (S : Pattern) : Fin 3 × Fin 3 → Fin 3 × Fin 3 → Prop
  | refl (x : Fin 3 × Fin 3) : Link S x x
  | step (x y z : Fin 3 × Fin 3) : Link S x y → S y.1 y.2 = true → S z.1 z.2 = true →
      (y.1 = z.1 ∨ y.2 = z.2) → Link S x z

/-- The pattern's laws are connected by shared slots: each is joined to one of them, the hub. -/
def Connected (S : Pattern) : Prop :=
  ∃ a0 b0 : Fin 3, S a0 b0 = true ∧ ∀ a b, S a b = true → Link S (a, b) (a0, b0)

/-- A chain of the pattern's laws, read with fixed tails, is a chain of the tower's laws. -/
theorem link_reach (h : Nat) (p q : Word) (hpq : InTower S h (p, q)) {x y : Fin 3 × Fin 3}
    (l : Link S x y) : Reach S (h + 1) (x.1 :: p, x.2 :: q) (y.1 :: p, y.2 :: q) := by
  induction l with
  | refl => exact Reach.refl _
  | step y z _ hy hz hs ih =>
    refine Reach.step _ _ _ ih ⟨by simp [hpq.1], by simp [compat, hy, hpq.2]⟩
      ⟨by simp [hpq.1], by simp [compat, hz, hpq.2]⟩ ?_
    rw [shares_iff]; rcases hs with hs | hs <;> simp [hs]

/-- **The tower is connected by shared distinctions** at every height. -/
theorem tower_connected (hS : Connected S) :
    ∀ (h : Nat) (t t' : Law), InTower S h t → InTower S h t' → Reach S h t t'
  | 0, ⟨p, q⟩, ⟨p', q'⟩, ⟨h1, h2⟩, ⟨h1', h2'⟩ => by
    have hp : p = [] := List.eq_nil_of_length_eq_zero h1
    have hp' : p' = [] := List.eq_nil_of_length_eq_zero h1'
    subst hp hp'
    cases q with
    | cons _ _ => simp [compat] at h2
    | nil =>
      cases q' with
      | cons _ _ => simp [compat] at h2'
      | nil => exact Reach.refl _
  | h + 1, ⟨p, q⟩, ⟨p', q'⟩, ⟨h1, h2⟩, ⟨h1', h2'⟩ => by
    cases p with
    | nil => simp at h1
    | cons a p =>
    cases q with
    | nil => simp [compat] at h2
    | cons b q =>
    cases p' with
    | nil => simp at h1'
    | cons a' p' =>
    cases q' with
    | nil => simp [compat] at h2'
    | cons b' q' =>
      simp only [compat, Bool.and_eq_true] at h2 h2'
      simp only [List.length_cons, Nat.add_right_cancel_iff] at h1 h1'
      have hpq : InTower S h (p, q) := ⟨h1, h2.2⟩
      have hpq' : InTower S h (p', q') := ⟨h1', h2'.2⟩
      have r1 : Reach S (h + 1) (a :: p, b :: q) (a :: p', b :: q') :=
        lift_reach h a b h2.1 (tower_connected hS h (p, q) (p', q') hpq hpq')
      obtain ⟨a0, b0, _, hlink⟩ := hS
      have r2 : Reach S (h + 1) (a :: p', b :: q') (a0 :: p', b0 :: q') :=
        link_reach (x := (a, b)) h p' q' hpq' (hlink a b h2.1)
      have r3 : Reach S (h + 1) (a' :: p', b' :: q') (a0 :: p', b0 :: q') :=
        link_reach (x := (a', b')) h p' q' hpq' (hlink a' b' h2'.1)
      exact (r1.trans r2).trans r3.symm

/-- **Growth never stalls inside the tower**: while some law of the tower is not yet held, some law
of the tower not yet held shares a distinction with a held law, so it is a legal
one-distinction birth. -/
theorem can_extend (hS : Connected S) (h : Nat) (l : List Law) (t0 : Law) (h0 : t0 ∈ l) (hl : ∀ t ∈ l, InTower S h t)
    (y : Law) (hy : InTower S h y) (hyl : y ∉ l) : ∃ z, InTower S h z ∧ z ∉ l ∧ ∃ s ∈ l, Shares s z := by
  have r := tower_connected hS h t0 y (hl t0 h0) hy
  induction r with
  | refl => exact absurd h0 hyl
  | step t1 t2 _ _ h2 hs ih =>
    by_cases ht1 : t1 ∈ l
    · exact ⟨t2, h2, hyl, t1, ht1, hs⟩
    · exact ih (by assumption) ht1

/-! ## A whole order exists from every law -/

/-- All words of length `h`. -/
def words : Nat → List Word
  | 0 => [[]]
  | h + 1 => (words h).flatMap (fun w => [0 :: w, 1 :: w, 2 :: w])

theorem mem_words : ∀ (h : Nat) (w : Word), w ∈ words h ↔ w.length = h
  | 0, w => by cases w <;> simp [words]
  | h + 1, w => by
    simp only [words, List.mem_flatMap, List.mem_cons, List.not_mem_nil, or_false]
    constructor
    · rintro ⟨v, hv, rfl | rfl | rfl⟩ <;> simp [(mem_words h v).1 hv]
    · intro hw
      cases w with
      | nil => simp at hw
      | cons a v =>
        refine ⟨v, (mem_words h v).2 (by simpa using hw), ?_⟩
        rcases fin3_cases a with rfl | rfl | rfl <;> simp

/-- The laws of the tower at height `h`, listed. -/
def towerList (S : Pattern) (h : Nat) : List Law :=
  (words h).flatMap (fun p => ((words h).filter (compat S p)).map (fun q => (p, q)))

theorem mem_towerList (h : Nat) (t : Law) : t ∈ towerList S h ↔ InTower S h t := by
  obtain ⟨p, q⟩ := t
  simp only [towerList, List.mem_flatMap, List.mem_map, List.mem_filter, mem_words, InTower]
  constructor
  · rintro ⟨p', hp', q', ⟨_, hc⟩, he⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl⟩ := he
    exact ⟨hp', hc⟩
  · rintro ⟨hp, hc⟩
    exact ⟨p, hp, q, ⟨by rw [← compat_length p q hc, hp], hc⟩, rfl⟩

theorem countP_lt {α : Type} (L : List α) (p q : α → Bool) (hqp : ∀ a ∈ L, q a = true → p a = true)
    (z : α) (hz : z ∈ L) (hp : p z = true) (hq : q z = false) : L.countP q < L.countP p := by
  induction L with
  | nil => simp at hz
  | cons a L ih =>
    have hle : L.countP q ≤ L.countP p :=
      List.countP_mono_left (fun x hx => hqp x (List.mem_cons_of_mem a hx))
    simp only [List.countP_cons]
    rcases List.mem_cons.1 hz with rfl | hz'
    · simp [hp, hq]; omega
    · have := ih (fun x hx => hqp x (List.mem_cons_of_mem a hx)) hz'
      cases hqa : q a <;> cases hpa : p a <;> simp
      · omega
      · omega
      · simp [hqp a (by simp) hqa] at hpa
      · omega

/-- **From every law of the tower, at every height, some order of one-distinction births lists the
whole tower**, each birth sharing a distinction with an earlier one; by `every_stage_faithful` the
gate keeps every birth. -/
theorem whole_order (hS : Connected S) (h : Nat) (t0 : Law) (h0 : InTower S h t0) :
    ∃ l, Grown Shares t0 l ∧ ∀ t, t ∈ l ↔ InTower S h t := by
  have key : ∀ n (l : List Law), Grown Shares t0 l → (∀ t ∈ l, InTower S h t) →
      (towerList S h).countP (fun t => decide (t ∉ l)) ≤ n → ∃ l', Grown Shares t0 l' ∧ ∀ t, t ∈ l' ↔ InTower S h t := by
    intro n
    induction n with
    | zero =>
      intro l hg hl hc
      refine ⟨l, hg, fun t => ⟨hl t, fun ht => ?_⟩⟩
      apply Classical.byContradiction
      intro hn
      have : 0 < (towerList S h).countP (fun t => decide (t ∉ l)) :=
        List.countP_pos_iff.2 ⟨t, (mem_towerList h t).2 ht, by simpa using hn⟩
      omega
    | succ n ih =>
      intro l hg hl hc
      by_cases hall : ∀ t, InTower S h t → t ∈ l
      · exact ⟨l, hg, fun t => ⟨hl t, hall t⟩⟩
      · have : ∃ y, InTower S h y ∧ y ∉ l := by
          apply Classical.byContradiction; intro hn; apply hall; intro t ht
          apply Classical.byContradiction; intro htl; exact hn ⟨t, ht, htl⟩
        obtain ⟨y, hy, hyl⟩ := this
        obtain ⟨z, hz, hzl, s, hs, hsz⟩ := can_extend hS h l t0 hg.founder_mem hl y hy hyl
        refine ih (z :: l) (Grown.birth l z hg hzl ⟨s, hs, hsz⟩) ?_ ?_
        · intro t ht
          rcases List.mem_cons.1 ht with rfl | ht
          · exact hz
          · exact hl t ht
        · have := countP_lt (towerList S h) (fun t => decide (t ∉ l)) (fun t => decide (t ∉ z :: l))
            (fun a _ ha => by simp at ha ⊢; exact ha.2) z ((mem_towerList h z).2 hz) (by simpa using hzl)
            (by simp)
          omega
  exact key _ [t0] Grown.start (fun t ht => by simp at ht; rw [ht]; exact h0) (Nat.le_refl _)

/-! ## Births on held pairs stay among the laws sharing the founder's A and B -/

/-- **Held-pair births from one law of the tower stay among the laws with its `A` and `B` words.** -/
theorem pair_growth_same_ab {t0 : Law} {l : List Law} (g : Grown PairShares t0 l) : ∀ t ∈ l, t.1 = t0.1 := by
  induction g with
  | start => intro t ht; simp at ht; rw [ht]
  | birth l y _ _ hs ih =>
    intro t ht
    rcases List.mem_cons.1 ht with rfl | ht
    · obtain ⟨s, hs, hsy⟩ := hs
      rw [← pairShares_same_ab s t hsy]; exact ih s hs
    · exact ih t ht

theorem some_compat (hS : ∀ a, ∃ b, S a b = true) : ∀ p : Word, ∃ q, compat S p q = true
  | [] => ⟨[], rfl⟩
  | a :: p => by
    obtain ⟨b, hb⟩ := hS a
    obtain ⟨q, hq⟩ := some_compat hS p
    exact ⟨b :: q, by simp [compat, hb, hq]⟩

/-- Any two laws with the same `A` and `B` distinctions share that pair, so held-pair births from one
law can reach every one of them: the part is exactly these laws. -/
theorem same_ab_pairShares (t t' : Law) (h : t.1 = t'.1) : PairShares t t' :=
  ⟨(.A, t.1), (.B, t.1), by simp, by simp [holds], by simp [holds], by simp [holds, h], by simp [holds, h]⟩

/-- From height one those laws are not the whole tower: a law with another `A` word exists. -/
theorem pair_part_proper (hS : ∀ a, ∃ b, S a b = true) (h : Nat) (hh : 1 ≤ h) (p : Word) (hp : p.length = h) :
    ∃ t, InTower S h t ∧ t.1 ≠ p := by
  cases p with
  | nil => simp at hp; omega
  | cons a p =>
    obtain ⟨q, hq⟩ := some_compat hS ((a + 1) :: p)
    refine ⟨((a + 1) :: p, q), ⟨by simpa using hp, hq⟩, ?_⟩
    have : ∀ b : Fin 3, b + 1 ≠ b := by decide
    simpa using this a

theorem two_has_choice (hS : TwoChoices S) (a : Fin 3) : ∃ b, S a b = true := by
  have key : ∀ x0 x1 x2 : Bool, x0.toNat + x1.toNat + x2.toNat = 2 → ∃ b : Fin 3, pick x0 x1 x2 b = true := by
    decide
  obtain ⟨b, hb⟩ := key _ _ _ (hS a)
  exact ⟨b, by rwa [pick_eq (S a)] at hb⟩

/-! ## The tower as the record writes it: a pattern substituted into itself -/

/-- A pattern of this shape on slots: the triples `(A_a, B_b, C_c)` with `a = b` and `S a c`. -/
def slots (S : Pattern) (a b c : Fin 3) : Bool := a == b && S a c

/-- A pattern substituted into itself: a law is a word of the pattern's laws, holding in each group
the word of its slots in that group. -/
def substLaw (P : Fin 3 → Fin 3 → Fin 3 → Bool) : Word → Word → Word → Bool
  | [], [], [] => true
  | a :: pa, b :: pb, c :: pc => P a b c && substLaw P pa pb pc
  | _, _, _ => false

/-- The laws of the pattern substituted `h` times are exactly the laws `NAE(A[p], B[p], C[q])` of
`InTower`. -/
theorem subst_eq : ∀ pa pb pc : Word, substLaw (slots S) pa pb pc = true ↔ pa = pb ∧ compat S pa pc = true
  | [], [], [] => by simp [substLaw, compat]
  | a :: pa, b :: pb, c :: pc => by
    simp only [substLaw, slots, compat, Bool.and_eq_true, subst_eq pa pb pc, List.cons.injEq, beq_iff_eq]
    constructor
    · rintro ⟨⟨rfl, h1⟩, rfl, h2⟩; exact ⟨⟨rfl, rfl⟩, h1, h2⟩
    · rintro ⟨⟨rfl, rfl⟩, h1, h2⟩; exact ⟨⟨rfl, h1⟩, rfl, h2⟩
  | [], [], _ :: _ => by simp [substLaw, compat]
  | [], _ :: _, _ => by simp [substLaw]
  | _ :: _, [], _ => by simp [substLaw]
  | _ :: _, _ :: _, [] => by simp [substLaw, compat]

/-- The top takes exactly the not-all-equal words. -/
theorem top_exact (h : Nat) (u v w : Bool) (huvw : nae u v w = true) :
    ∃ x, Allowed (InTower S h) x ∧ layer h x (.A, []) = u ∧ layer h x (.B, []) = v ∧ layer h x (.C, []) = w := by
  have hy : Allowed (InTower S 0) (fun d => match d.1 with | .A => u | .B => v | .C => w) := by
    rintro ⟨p, q⟩ ⟨hp, hc⟩
    exact huvw
  obtain ⟨x, hx, hr⟩ := layer_exact 0 h _ hy
  exact ⟨x, by simpa using hx, hr .A [] rfl, hr .B [] rfl, hr .C [] rfl⟩

/-! ## The theorem -/

/-- **What the theorem asserts of the tower of `S` at height `h`**:
1. every stage of every growth by laws of this shape, under any relation among them as the proposal,
   is faithful under the registered gate read on any stage;
2. from every law of the tower some order of one-distinction births lists the whole tower;
3. a growth inside the tower never stalls before it is whole;
4. each crossing is bound by its own lower copy: the crossing triples under one upper law alone bind
   its reading, whatever the values;
5. every crossing triple at every layer is bound in every allowed state;
6. every allowed state of the tower `k` layers down is the reading of an allowed state;
7. every allowed state reads a not-all-equal top;
8. every not-all-equal top is read from some allowed state;
9. every law is needed at the top: the others allow a state whose top is all `0`;
10. held-pair births from one law stay among the laws sharing its `A` and `B` distinctions, any two
    of which share that pair;
11. from height one those laws are not the whole tower. -/
def StrictTower (S : Pattern) (h : Nat) : Prop :=
    (∀ (R : Law → Law → Prop) (t0 : Law) (l : List Law), Grown R t0 l → GFaithful (lawStage (· ∈ l))) ∧
    (∀ t0, InTower S h t0 → ∃ l, Grown Shares t0 l ∧ ∀ t, t ∈ l ↔ InTower S h t) ∧
    (∀ (t0 : Law) (l : List Law), Grown Shares t0 l → (∀ t ∈ l, InTower S h t) →
      ∀ y, InTower S h y → y ∉ l → ∃ z, InTower S h z ∧ z ∉ l ∧ ∃ s ∈ l, Shares s z) ∧
    (∀ (p q : Word) (r : Dist → Bool),
      (∀ i j : Fin 3, S i j = true → nae (r (.A, p ++ [i])) (r (.B, p ++ [i])) (r (.C, q ++ [j])) = true) →
      nae (up r (.A, p)) (up r (.B, p)) (up r (.C, q)) = true) ∧
    (∀ (m k : Nat) (x : Dist → Bool), Allowed (InTower S (m + k)) x → Allowed (InTower S m) (layer k x)) ∧
    (∀ (m k : Nat) (y : Dist → Bool), Allowed (InTower S m) y →
      ∃ x, Allowed (InTower S (m + k)) x ∧ ∀ g w, w.length = m → layer k x (g, w) = y (g, w)) ∧
    (∀ x, Allowed (InTower S h) x →
      nae (layer h x (.A, [])) (layer h x (.B, [])) (layer h x (.C, [])) = true) ∧
    (∀ u v w, nae u v w = true → ∃ x, Allowed (InTower S h) x ∧
      layer h x (.A, []) = u ∧ layer h x (.B, []) = v ∧ layer h x (.C, []) = w) ∧
    (∀ p q, InTower S h (p, q) → ∃ x, Allowed (fun t => InTower S h t ∧ t ≠ (p, q)) x ∧
      layer h x (.A, []) = false ∧ layer h x (.B, []) = false ∧ layer h x (.C, []) = false) ∧
    (∀ (t0 : Law) (l : List Law), Grown PairShares t0 l → ∀ t ∈ l, t.1 = t0.1) ∧
    (∀ t t' : Law, t.1 = t'.1 → PairShares t t') ∧
    (1 ≤ h → ∀ p : Word, p.length = h → ∃ t, InTower S h t ∧ t.1 ≠ p)

/-- **A pattern of this shape that binds its top, allows two `C` slots for each `A` slot and is
connected grows a strict tower from one knot at every height.** -/
theorem strict_tower (hb : BindsTop S) (h2 : TwoChoices S) (hc : Connected S) (h : Nat) : StrictTower S h :=
  ⟨fun _ _ _ _ => lawStage_faithful _,
   whole_order hc h,
   fun t0 l g hl y hy hyl => can_extend hc h l t0 g.founder_mem hl y hy hyl,
   crossing_bound_locally hb,
   layers_bound hb,
   layer_exact,
   top_bound hb h,
   top_exact h,
   law_needed h2 h,
   fun _ _ g => pair_growth_same_ab g,
   same_ab_pairShares,
   fun hh p hp => pair_part_proper (two_has_choice h2) h hh p hp⟩

/-! ## The two six-law classes -/

/-- P6 as the record lists it: `(0,3,6), (2,5,6), (2,5,8), (1,4,8), (1,4,7), (0,3,7)`, slots
`0-2` of `A`, `3-5` of `B` and `6-8` of `C` written here as `0-2` in each group. -/
theorem P6_slots : ∀ a b c : Fin 3, slots P6 a b c = true ↔
    (a, b, c) ∈ [(0, 0, 0), (2, 2, 0), (2, 2, 2), (1, 1, 2), (1, 1, 1), (0, 0, 1)] := by
  decide

/-- The second class as the record lists it: `(A_i, B_i, C_j)` with `j` in `{6,7}, {6,7}, {6,8}`. -/
theorem Q6_slots : ∀ a b c : Fin 3, slots Q6 a b c = true ↔
    (a, b, c) ∈ [(0, 0, 0), (0, 0, 1), (1, 1, 0), (1, 1, 1), (2, 2, 0), (2, 2, 2)] := by
  decide

theorem P6_binds : BindsTop P6 := by unfold BindsTop; decide
theorem Q6_binds : BindsTop Q6 := by unfold BindsTop; decide
theorem P6_two : TwoChoices P6 := by unfold TwoChoices; decide
theorem Q6_two : TwoChoices Q6 := by unfold TwoChoices; decide

theorem link_step {S : Pattern} {x y z : Fin 3 × Fin 3} (l : Link S x y) (hy : S y.1 y.2 = true)
    (hz : S z.1 z.2 = true) (hs : y.1 = z.1 ∨ y.2 = z.2) : Link S x z := Link.step x y z l hy hz hs

/-- P6's six laws are joined in one cycle: `(0,0)`, `(0,1)`, `(1,1)`, `(1,2)`, `(2,2)`, `(2,0)`. -/
theorem P6_connected : Connected P6 := by
  refine ⟨0, 0, by decide, ?_⟩
  intro a b hab
  have s := fun (x y : Fin 3 × Fin 3) (hx : P6 x.1 x.2 = true) (hy : P6 y.1 y.2 = true)
    (h : x.1 = y.1 ∨ x.2 = y.2) => link_step (Link.refl x) hx hy h
  rcases fin3_cases a with rfl | rfl | rfl <;> rcases fin3_cases b with rfl | rfl | rfl <;>
    simp [P6] at hab
  · exact Link.refl _
  · exact s (0, 1) (0, 0) (by decide) (by decide) (by decide)
  · exact link_step (s (1, 1) (0, 1) (by decide) (by decide) (by decide)) (by decide) (by decide)
      (show ((0 : Fin 3), (1 : Fin 3)).1 = ((0 : Fin 3), (0 : Fin 3)).1 ∨ _ from Or.inl rfl)
  · exact link_step (link_step (s (1, 2) (1, 1) (by decide) (by decide) (by decide)) (by decide) (by decide)
      (show ((1 : Fin 3), (1 : Fin 3)).1 = ((0 : Fin 3), (1 : Fin 3)).1 ∨ _ from Or.inr rfl)) (by decide)
      (by decide) (show ((0 : Fin 3), (1 : Fin 3)).1 = ((0 : Fin 3), (0 : Fin 3)).1 ∨ _ from Or.inl rfl)
  · exact s (2, 0) (0, 0) (by decide) (by decide) (by decide)
  · exact link_step (s (2, 2) (2, 0) (by decide) (by decide) (by decide)) (by decide) (by decide)
      (show ((2 : Fin 3), (0 : Fin 3)).1 = ((0 : Fin 3), (0 : Fin 3)).1 ∨ _ from Or.inr rfl)

/-- The second class: `(0,1)`, `(1,0)` and `(2,0)` share a slot with `(0,0)`; `(1,1)` and `(2,2)`
reach it in two steps. -/
theorem Q6_connected : Connected Q6 := by
  refine ⟨0, 0, by decide, ?_⟩
  intro a b hab
  have s := fun (x y : Fin 3 × Fin 3) (hx : Q6 x.1 x.2 = true) (hy : Q6 y.1 y.2 = true)
    (h : x.1 = y.1 ∨ x.2 = y.2) => link_step (Link.refl x) hx hy h
  rcases fin3_cases a with rfl | rfl | rfl <;> rcases fin3_cases b with rfl | rfl | rfl <;>
    simp [Q6] at hab
  · exact Link.refl _
  · exact s (0, 1) (0, 0) (by decide) (by decide) (by decide)
  · exact s (1, 0) (0, 0) (by decide) (by decide) (by decide)
  · exact link_step (s (1, 1) (1, 0) (by decide) (by decide) (by decide)) (by decide) (by decide)
      (show ((1 : Fin 3), (0 : Fin 3)).1 = ((0 : Fin 3), (0 : Fin 3)).1 ∨ _ from Or.inr rfl)
  · exact s (2, 0) (0, 0) (by decide) (by decide) (by decide)
  · exact link_step (s (2, 2) (2, 0) (by decide) (by decide) (by decide)) (by decide) (by decide)
      (show ((2 : Fin 3), (0 : Fin 3)).1 = ((0 : Fin 3), (0 : Fin 3)).1 ∨ _ from Or.inr rfl)

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
/-- The record's counts at heights 1 to 3: 6, 36 and 216 laws, listed without repeats, and at height 3
each `A` word in 2^3 = 8 of them. (The counts are not checked at every height.) -/
theorem tower_counts : (towerList P6 1).length = 6 ∧ (towerList P6 2).length = 36 ∧
    (towerList P6 3).length = 216 ∧ (towerList P6 1).Nodup ∧ (towerList P6 2).Nodup ∧ (towerList P6 3).Nodup ∧
    ∀ p ∈ words 3, ((towerList P6 3).filter (fun t => t.1 == p)).length = 8 := by
  decide

/-! ## Every pattern of this shape with two `C` slots for each `A` slot -/

/-- The `C` slot that `A` slot `a` leaves out. -/
def exclAt (e0 e1 e2 a : Fin 3) : Fin 3 := if a = 0 then e0 else if a = 1 then e1 else e2

/-- The pattern in which `A` slot `a` allows every `C` slot but `exclAt e0 e1 e2 a`. These are all
the patterns of this shape with exactly two `C` slots for each `A` slot. -/
def excl (e0 e1 e2 : Fin 3) : Pattern := fun a b => b != exclAt e0 e1 e2 a

theorem excl_two : ∀ e0 e1 e2 : Fin 3, TwoChoices (excl e0 e1 e2) := by
  unfold TwoChoices excl exclAt; decide

set_option maxHeartbeats 0 in
/-- All 27 bind their top (a finite check). -/
theorem excl_binds : ∀ e0 e1 e2 : Fin 3, BindsTop (excl e0 e1 e2) := by
  intro e0 e1 e2
  rcases fin3_cases e0 with rfl | rfl | rfl <;> rcases fin3_cases e1 with rfl | rfl | rfl <;>
    rcases fin3_cases e2 with rfl | rfl | rfl <;> (unfold BindsTop excl exclAt; decide)

/-- Any two `A` slots share an allowed `C` slot, so the laws are connected through `A` slot `0`. -/
theorem excl_connected (e0 e1 e2 : Fin 3) : Connected (excl e0 e1 e2) := by
  have mem : ∀ a c : Fin 3, c ≠ exclAt e0 e1 e2 a → excl e0 e1 e2 a c = true := by
    intro a c h; simp [excl, h]
  have h0 : exclAt e0 e1 e2 0 = e0 := rfl
  have hne : ∀ e : Fin 3, e + 1 ≠ e := by decide
  refine ⟨0, e0 + 1, mem 0 _ (by rw [h0]; exact hne e0), ?_⟩
  intro a b hab
  obtain ⟨c, hc1, hc2⟩ : ∃ c : Fin 3, c ≠ exclAt e0 e1 e2 a ∧ c ≠ e0 := by
    have : ∀ x y : Fin 3, ∃ c : Fin 3, c ≠ x ∧ c ≠ y := by decide
    exact this _ _
  have l1 : Link (excl e0 e1 e2) (a, b) (a, c) := link_step (Link.refl _) hab (mem a c hc1) (Or.inl rfl)
  have l2 : Link (excl e0 e1 e2) (a, b) (0, c) :=
    link_step l1 (mem a c hc1) (mem 0 c (by rw [h0]; exact hc2)) (Or.inr rfl)
  exact link_step l2 (mem 0 c (by rw [h0]; exact hc2)) (mem 0 _ (by rw [h0]; exact hne e0)) (Or.inl rfl)

/-- **Every pattern of this shape with two `C` slots for each `A` slot grows a strict tower from one
knot at every height.** -/
theorem two_choice_towers (e0 e1 e2 : Fin 3) (h : Nat) : StrictTower (excl e0 e1 e2) h :=
  strict_tower (excl_binds e0 e1 e2) (excl_two e0 e1 e2) (excl_connected e0 e1 e2) h

theorem P6_eq : P6 = excl 2 0 1 := by
  funext a b; revert a b; unfold P6 excl exclAt; decide

theorem Q6_eq : Q6 = excl 2 2 1 := by
  funext a b; revert a b; unfold Q6 excl exclAt; decide

/-! ## Controls -/

/-- The diagonal pattern, one `C` slot for each `A` slot: its three laws do not bind their top. -/
theorem one_choice_not_binding : ¬ BindsTop (fun a b => b == a) := by
  unfold BindsTop; decide

/-- Three `C` slots for each `A` slot (all nine laws): the top is bound, but at height one no law is
needed at the top; any eight already bind it. -/
theorem all_choices_binding : BindsTop (fun _ _ => true) := by
  unfold BindsTop; decide

theorem all_choices_none_needed : ∀ i j : Fin 3, ∀ a0 a1 a2 b0 b1 b2 c0 c1 c2 : Bool,
    (∀ i' j' : Fin 3, ¬ (i' = i ∧ j' = j) → nae (pick a0 a1 a2 i') (pick b0 b1 b2 i') (pick c0 c1 c2 j') = true) →
    nae (maj a0 a1 a2) (maj b0 b1 b2) (maj c0 c1 c2) = true := by
  decide

/-- **The built tower (P6 substituted into itself) grows from one knot and is strict, at every
height** (`ONE-HELD-20261202-001`, Theorem 1; `TWO-STACK-20261130-001`'s strictness). -/
theorem built_tower (h : Nat) : StrictTower P6 h := strict_tower P6_binds P6_two P6_connected h

/-- **The second six-law class does the same at every height** (`ONE-HELD-20261202-001`, the
referee's proof). -/
theorem second_class (h : Nat) : StrictTower Q6 h := strict_tower Q6_binds Q6_two Q6_connected h

end TowerKernel
