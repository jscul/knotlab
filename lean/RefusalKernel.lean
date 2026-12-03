/-
Where the registered gate refuses: held pairs against the gate (ticket LEAN-REFUSE-20261203-001).

A law is a knot read under not-all-equal, here one distinction from each of three groups `A`, `B`,
`C`. The gate (`GFaithful`, KNOTS-ALONE's `read_law_sat`, as in `TowerKernel.lean`) keeps a stage
when some state is allowed, every knot's pairs are free, no distinction is frozen, no two are tied,
and every triple whose pairs are free and which no knot holds takes all eight words.

* `self_forcing_refused`: a set of laws each implied by the others (a self-forcing set) can never
  be completed by births from one knot with every stage kept, under any proposal and any order;
  the stage just before its last law arrives already implies that law (TAKE-UP's Lemma 4 at
  `k = 0`, ONE-HELD's Lemma 1, first half); `self_forcing_refused_from` is the same from any start
  missing a member of the set;
* `single_law_kept`: a control, the gate keeps a single knot, so the refusals are not the gate
  refusing everything;
* `k222_self_forcing`: the eight laws across two distinctions of each group form such a set;
* `pairs_in_each_group`, `tower_refused`: if a pattern's laws are connected by shared pairs and
  it holds two slots of each group, its tower from height 3 holds that eight-law set, so no growth
  from one knot reaches a stage holding the tower (ONE-HELD's Theorem 2, first case; TAKE-UP's
  Theorem 6 at `k = 0` for T7); `T7_refused`, `N7_refused` are the record's two patterns;
* `refused_on_stage`, `self_forcing_refused_any`, `tower_refused_any`, `T7_refused_any`,
  `N7_refused_any`: the same when the stages may also hold knots of any other shape, such as the
  bridges of ONE-HELD's held-pair construction;
* `pair_growth_stays_in_part`, `pair_growth_not_whole`: if the pattern's laws fall into parts
  that share no pair across, held-pair births from one law keep the part of the first letter at
  every height and never reach the whole tower (ONE-HELD's Theorem 2, second case, with the parts
  given as a labeling).

Scope: a growth adds one knot at a time and the gate reads every stage, as in the record's orders
of births. A rule that adds two knots between readings, or reads the gate once a layer, is not
covered (the eight-law set less two laws with no common distinction is kept, and so is the whole
set). The gate is defined as in `TowerKernel.lean`, repeated here so that each file checks alone.
-/
namespace RefusalKernel

/-! ## Stages and the gate -/

inductive G | A | B | C
  deriving DecidableEq, Repr

abbrev Word := List (Fin 3)
abbrev Dist := G × Word

def nae (a b c : Bool) : Bool := !(a == b && b == c)

/-- A stage: a set of knots, each a triple of distinctions. -/
abbrev Stage := Dist × Dist × Dist → Prop

def GAllowed (T : Stage) (x : Dist → Bool) : Prop := ∀ a b c, T (a, b, c) → nae (x a) (x b) (x c) = true

def GHeld (T : Stage) (d : Dist) : Prop := ∃ a b c, T (a, b, c) ∧ (d = a ∨ d = b ∨ d = c)

def GPairFree (T : Stage) (d e : Dist) : Prop := ∀ u v : Bool, ∃ x, GAllowed T x ∧ x d = u ∧ x e = v

def GTripleFull (T : Stage) (a b c : Dist) : Prop :=
  ∀ u v w : Bool, ∃ x, GAllowed T x ∧ x a = u ∧ x b = v ∧ x c = w

def GIsKnot (T : Stage) (a b c : Dist) : Prop :=
  ∃ a' b' c', T (a', b', c') ∧ (a = a' ∨ a = b' ∨ a = c') ∧ (b = a' ∨ b = b' ∨ b = c') ∧ (c = a' ∨ c = b' ∨ c = c')

structure GFaithful (T : Stage) : Prop where
  allowed : ∃ x, GAllowed T x
  native : ∀ a b c, T (a, b, c) → GPairFree T a b ∧ GPairFree T a c ∧ GPairFree T b c
  not_frozen : ∀ d, GHeld T d → ∀ u : Bool, ∃ x, GAllowed T x ∧ x d = u
  no_tie : ∀ d e, GHeld T d → GHeld T e → d ≠ e → GPairFree T d e
  no_extra_bond : ∀ a b c, GHeld T a → GHeld T b → GHeld T c → a ≠ b → b ≠ c → a ≠ c →
    GPairFree T a b → GPairFree T b c → GPairFree T a c → ¬ GIsKnot T a b c → GTripleFull T a b c

/-- A law with one distinction in each group, named by its three words. -/
structure Law where
  pa : Word
  pb : Word
  pc : Word
  deriving DecidableEq

def Law.a (k : Law) : Dist := (.A, k.pa)
def Law.b (k : Law) : Dist := (.B, k.pb)
def Law.c (k : Law) : Dist := (.C, k.pc)

/-- The stage of a set of laws. -/
def stageOf (P : Law → Prop) : Stage := fun t => ∃ k, P k ∧ t = (k.a, k.b, k.c)

/-- A state allowed by a set of laws, read law by law. -/
def Sat (x : Dist → Bool) (k : Law) : Prop := nae (x k.a) (x k.b) (x k.c) = true

theorem stageOf_allowed (P : Law → Prop) (x : Dist → Bool) : GAllowed (stageOf P) x ↔ ∀ k, P k → Sat x k := by
  constructor
  · intro h k hk; exact h _ _ _ ⟨k, hk, rfl⟩
  · rintro h a b c ⟨k, hk, he⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl, rfl⟩ := he
    exact h k hk

/-! ## A self-forcing set blocks every order -/

/-- Each law of `C` is implied by the others, and each of its distinctions is held by another. -/
structure SelfForcing (C : List Law) : Prop where
  forced : ∀ k ∈ C, ∀ x, (∀ k' ∈ C, k' ≠ k → Sat x k') → Sat x k
  held_a : ∀ k ∈ C, ∃ k' ∈ C, k' ≠ k ∧ (k'.pa = k.pa)
  held_b : ∀ k ∈ C, ∃ k' ∈ C, k' ≠ k ∧ (k'.pb = k.pb)
  held_c : ∀ k ∈ C, ∃ k' ∈ C, k' ≠ k ∧ (k'.pc = k.pc)

/-- A growth from the founder `t0` under a proposal `R`, newest birth first. -/
inductive Grown (R : Law → Law → Prop) (t0 : Law) : List Law → Prop
  | start : Grown R t0 [t0]
  | birth (l : List Law) (y : Law) : Grown R t0 l → y ∉ l → (∃ s ∈ l, R s y) → Grown R t0 (y :: l)

/-- The stage just before a law arrives is refused if it holds the rest of a self-forcing set. -/
theorem refused_before_last (C : List Law) (hC : SelfForcing C) (l : List Law) (y : Law) (hy : y ∈ C)
    (hyl : y ∉ l) (hrest : ∀ k ∈ C, k ≠ y → k ∈ l) : ¬ GFaithful (stageOf (· ∈ l)) := by
  intro hF
  have heldOf : ∀ d, (∃ k ∈ C, k ≠ y ∧ (d = k.a ∨ d = k.b ∨ d = k.c)) → GHeld (stageOf (· ∈ l)) d := by
    rintro d ⟨k, hk, hne, hd⟩
    exact ⟨k.a, k.b, k.c, ⟨k, hrest k hk hne, rfl⟩, hd⟩
  obtain ⟨ka, hka, hna, ea⟩ := hC.held_a y hy
  obtain ⟨kb, hkb, hnb, eb⟩ := hC.held_b y hy
  obtain ⟨kc, hkc, hnc, ec⟩ := hC.held_c y hy
  have ha := heldOf y.a ⟨ka, hka, hna, Or.inl (by simp [Law.a, ea])⟩
  have hb := heldOf y.b ⟨kb, hkb, hnb, Or.inr (Or.inl (by simp [Law.b, eb]))⟩
  have hc := heldOf y.c ⟨kc, hkc, hnc, Or.inr (Or.inr (by simp [Law.c, ec]))⟩
  have d1 : y.a ≠ y.b := by simp [Law.a, Law.b]
  have d2 : y.b ≠ y.c := by simp [Law.b, Law.c]
  have d3 : y.a ≠ y.c := by simp [Law.a, Law.c]
  have nk : ¬ GIsKnot (stageOf (· ∈ l)) y.a y.b y.c := by
    rintro ⟨a', b', c', ⟨k, hk, he⟩, h1, h2, h3⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl, rfl⟩ := he
    have : k = y := by
      cases k; cases y
      simp [Law.a, Law.b, Law.c] at h1 h2 h3
      simp_all
    exact hyl (this ▸ hk)
  obtain ⟨x, hx, e1, e2, e3⟩ := hF.no_extra_bond _ _ _ ha hb hc d1 d2 d3 (hF.no_tie _ _ ha hb d1)
    (hF.no_tie _ _ hb hc d2) (hF.no_tie _ _ ha hc d3) nk false false false
  have hsat := hC.forced y hy x (fun k' hk' hne => (stageOf_allowed _ x).1 hx k' (hrest k' hk' hne))
  simp [Sat, e1, e2, e3, nae] at hsat

/-- **A self-forcing set is never completed from one knot**: in every growth from one knot, under
any proposal, that comes to hold all of a self-forcing set with a law other than the founder, some
stage is refused by the gate. -/
theorem self_forcing_refused (C : List Law) (hC : SelfForcing C) (R : Law → Law → Prop) (t0 : Law)
    (l : List Law) (g : Grown R t0 l) (hall : ∀ k ∈ C, k ∈ l) (hmore : ∃ k ∈ C, k ≠ t0) :
    ∃ l', Grown R t0 l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (stageOf (· ∈ l')) := by
  induction g with
  | start =>
    obtain ⟨k, hk, hne⟩ := hmore
    have := hall k hk
    simp at this
    exact absurd this hne
  | birth l y g' hyl _ ih =>
    by_cases hin : ∀ k ∈ C, k ∈ l
    · obtain ⟨l', g'', hs, hn⟩ := ih hin
      exact ⟨l', g'', hs.trans (List.suffix_cons y l), hn⟩
    · have hyC : y ∈ C := by
        apply Classical.byContradiction; intro hyC; apply hin; intro k hk
        rcases List.mem_cons.1 (hall k hk) with rfl | h
        · exact absurd hk hyC
        · exact h
      have hrest : ∀ k ∈ C, k ≠ y → k ∈ l := by
        intro k hk hne
        rcases List.mem_cons.1 (hall k hk) with rfl | h
        · exact absurd rfl hne
        · exact h
      exact ⟨l, g', List.suffix_cons y l, refused_before_last C hC l y hyC hyl hrest⟩

/-- A growth from any start, under a proposal `R`, newest birth first. -/
inductive GrownFrom (R : Law → Law → Prop) (s0 : List Law) : List Law → Prop
  | start : GrownFrom R s0 s0
  | birth (l : List Law) (y : Law) : GrownFrom R s0 l → y ∉ l → (∃ s ∈ l, R s y) → GrownFrom R s0 (y :: l)

/-- **From any start missing a member of a self-forcing set** (the record's form: "no stage containing
the eight-law set grows from a faithful start missing a member of that set"), every growth that
comes to hold the whole set has a refused stage. -/
theorem self_forcing_refused_from (C : List Law) (hC : SelfForcing C) (R : Law → Law → Prop) (s0 : List Law)
    (l : List Law) (g : GrownFrom R s0 l) (hall : ∀ k ∈ C, k ∈ l) (hmiss : ∃ k ∈ C, k ∉ s0) :
    ∃ l', GrownFrom R s0 l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (stageOf (· ∈ l')) := by
  induction g with
  | start =>
    obtain ⟨k, hk, hn⟩ := hmiss
    exact absurd (hall k hk) hn
  | birth l y g' hyl _ ih =>
    by_cases hin : ∀ k ∈ C, k ∈ l
    · obtain ⟨l', g'', hs, hn⟩ := ih hin
      exact ⟨l', g'', hs.trans (List.suffix_cons y l), hn⟩
    · have hyC : y ∈ C := by
        apply Classical.byContradiction; intro hyC; apply hin; intro k hk
        rcases List.mem_cons.1 (hall k hk) with rfl | h
        · exact absurd hk hyC
        · exact h
      have hrest : ∀ k ∈ C, k ≠ y → k ∈ l := by
        intro k hk hne
        rcases List.mem_cons.1 (hall k hk) with rfl | h
        · exact absurd rfl hne
        · exact h
      exact ⟨l, g', List.suffix_cons y l, refused_before_last C hC l y hyC hyl hrest⟩

/-- A control: the gate keeps a single knot, so a refusal above is not the gate refusing everything. -/
theorem single_law_kept (k : Law) : GFaithful (stageOf (· = k)) := by
  have hab : k.a ≠ k.b := by simp [Law.a, Law.b]
  have hbc : k.b ≠ k.c := by simp [Law.b, Law.c]
  have hac : k.a ≠ k.c := by simp [Law.a, Law.c]
  let st : Bool → Bool → Bool → Dist → Bool := fun u v w d => if d = k.a then u else if d = k.b then v else w
  have sa : ∀ u v w, st u v w k.a = u := by intro u v w; simp [st]
  have sb : ∀ u v w, st u v w k.b = v := by intro u v w; simp [st, Ne.symm hab]
  have sc : ∀ u v w, st u v w k.c = w := by intro u v w; simp [st, Ne.symm hac, Ne.symm hbc]
  have allowed : ∀ u v w, nae u v w = true → GAllowed (stageOf (· = k)) (st u v w) := by
    intro u v w h
    rw [stageOf_allowed]
    rintro k' rfl
    simp only [Sat, sa, sb, sc]; exact h
  have held : ∀ d, GHeld (stageOf (· = k)) d → d = k.a ∨ d = k.b ∨ d = k.c := by
    rintro d ⟨a, b, c, ⟨k', rfl, he⟩, hd⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl, rfl⟩ := he
    exact hd
  have pair : ∀ d e, (d = k.a ∨ d = k.b ∨ d = k.c) → (e = k.a ∨ e = k.b ∨ e = k.c) → d ≠ e →
      GPairFree (stageOf (· = k)) d e := by
    intro d e hd he hde u v
    rcases hd with rfl | rfl | rfl <;> rcases he with rfl | rfl | rfl
    all_goals first
      | exact absurd rfl hde
      | exact ⟨st u v (!u), allowed _ _ _ (by cases u <;> cases v <;> rfl), sa .., sb ..⟩
      | exact ⟨st v u (!v), allowed _ _ _ (by cases u <;> cases v <;> rfl), sb .., sa ..⟩
      | exact ⟨st u (!u) v, allowed _ _ _ (by cases u <;> cases v <;> rfl), sa .., sc ..⟩
      | exact ⟨st v (!v) u, allowed _ _ _ (by cases u <;> cases v <;> rfl), sc .., sa ..⟩
      | exact ⟨st (!u) u v, allowed _ _ _ (by cases u <;> cases v <;> rfl), sb .., sc ..⟩
      | exact ⟨st (!v) v u, allowed _ _ _ (by cases u <;> cases v <;> rfl), sc .., sb ..⟩
  refine ⟨⟨st true true false, allowed _ _ _ rfl⟩, ?_, ?_, ?_, ?_⟩
  · rintro a b c ⟨k', rfl, he⟩
    simp only [Prod.mk.injEq] at he
    obtain ⟨rfl, rfl, rfl⟩ := he
    exact ⟨pair _ _ (Or.inl rfl) (Or.inr (Or.inl rfl)) hab, pair _ _ (Or.inl rfl) (Or.inr (Or.inr rfl)) hac,
      pair _ _ (Or.inr (Or.inl rfl)) (Or.inr (Or.inr rfl)) hbc⟩
  · intro d hd u
    rcases held d hd with rfl | rfl | rfl
    · exact ⟨st u u (!u), allowed _ _ _ (by cases u <;> rfl), sa ..⟩
    · exact ⟨st u u (!u), allowed _ _ _ (by cases u <;> rfl), sb ..⟩
    · exact ⟨st (!u) (!u) u, allowed _ _ _ (by cases u <;> rfl), sc ..⟩
  · intro d e hd he hde; exact pair d e (held d hd) (held e he) hde
  · intro a b c ha hb hc d1 d2 d3 _ _ _ hk
    exfalso; apply hk
    refine ⟨k.a, k.b, k.c, ⟨k, rfl, rfl⟩, held a ha, held b hb, held c hc⟩

/-! ## The eight laws across two distinctions of each group -/

/-- Not-all-equal on all eight triples across two values of each group, but one, forces the last. -/
theorem k222_forced : ∀ a0 a1 b0 b1 c0 c1 : Bool, ∀ i j k : Bool,
    (∀ i' j' k' : Bool, ¬ (i' = i ∧ j' = j ∧ k' = k) →
      nae (if i' then a1 else a0) (if j' then b1 else b0) (if k' then c1 else c0) = true) →
    nae (if i then a1 else a0) (if j then b1 else b0) (if k then c1 else c0) = true := by
  decide

/-- The eight laws across `A`-words `a0, a1`, `B`-words `b0, b1` and `C`-words `c0, c1`. -/
def k222 (a0 a1 b0 b1 c0 c1 : Word) : List Law :=
  [false, true].flatMap fun i => [false, true].flatMap fun j => [false, true].map fun k =>
    ⟨if i then a1 else a0, if j then b1 else b0, if k then c1 else c0⟩

theorem mem_k222 (a0 a1 b0 b1 c0 c1 : Word) (k : Law) :
    k ∈ k222 a0 a1 b0 b1 c0 c1 ↔ ∃ i j l : Bool,
      k = ⟨if i then a1 else a0, if j then b1 else b0, if l then c1 else c0⟩ := by
  simp only [k222, List.mem_flatMap, List.mem_cons, List.mem_map, List.not_mem_nil, or_false]
  constructor
  · rintro ⟨i, _, j, _, l, _, rfl⟩; exact ⟨i, j, l, rfl⟩
  · rintro ⟨i, j, l, rfl⟩
    exact ⟨i, by cases i <;> simp, j, by cases j <;> simp, l, by cases l <;> simp, rfl⟩

theorem cond_inj {w0 w1 : Word} (h : w0 ≠ w1) {i i' : Bool}
    (e : (if i then w1 else w0) = (if i' then w1 else w0)) : i = i' := by
  cases i <;> cases i' <;> simp_all [Ne.symm h]

/-- **The eight laws are a self-forcing set** whenever the two words of each group differ. -/
theorem k222_self_forcing (a0 a1 b0 b1 c0 c1 : Word) (ha : a0 ≠ a1) (hb : b0 ≠ b1) (hc : c0 ≠ c1) :
    SelfForcing (k222 a0 a1 b0 b1 c0 c1) := by
  have key : ∀ i j l i' j' l' : Bool,
      (⟨if i' then a1 else a0, if j' then b1 else b0, if l' then c1 else c0⟩ : Law) =
        ⟨if i then a1 else a0, if j then b1 else b0, if l then c1 else c0⟩ ↔ (i' = i ∧ j' = j ∧ l' = l) := by
    intro i j l i' j' l'
    constructor
    · intro e
      simp only [Law.mk.injEq] at e
      exact ⟨cond_inj ha e.1, cond_inj hb e.2.1, cond_inj hc e.2.2⟩
    · rintro ⟨rfl, rfl, rfl⟩; rfl
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro k hk x hx
    obtain ⟨i, j, l, rfl⟩ := (mem_k222 _ _ _ _ _ _ k).1 hk
    have := k222_forced (x (.A, a0)) (x (.A, a1)) (x (.B, b0)) (x (.B, b1)) (x (.C, c0)) (x (.C, c1)) i j l
      (fun i' j' l' hne => by
        have h := hx ⟨if i' then a1 else a0, if j' then b1 else b0, if l' then c1 else c0⟩
          ((mem_k222 _ _ _ _ _ _ _).2 ⟨i', j', l', rfl⟩) (fun e => hne ((key i j l i' j' l').1 e))
        simp only [Sat, Law.a, Law.b, Law.c] at h
        cases i' <;> cases j' <;> cases l' <;> simpa using h)
    simp only [Sat, Law.a, Law.b, Law.c]
    cases i <;> cases j <;> cases l <;> simpa using this
  · intro k hk
    obtain ⟨i, j, l, rfl⟩ := (mem_k222 _ _ _ _ _ _ k).1 hk
    exact ⟨_, (mem_k222 _ _ _ _ _ _ _).2 ⟨i, j, !l, rfl⟩,
      fun e => by have := ((key i j l i j (!l)).1 e).2.2; cases l <;> simp at this, rfl⟩
  · intro k hk
    obtain ⟨i, j, l, rfl⟩ := (mem_k222 _ _ _ _ _ _ k).1 hk
    exact ⟨_, (mem_k222 _ _ _ _ _ _ _).2 ⟨i, j, !l, rfl⟩,
      fun e => by have := ((key i j l i j (!l)).1 e).2.2; cases l <;> simp at this, rfl⟩
  · intro k hk
    obtain ⟨i, j, l, rfl⟩ := (mem_k222 _ _ _ _ _ _ k).1 hk
    exact ⟨_, (mem_k222 _ _ _ _ _ _ _).2 ⟨!i, j, l, rfl⟩,
      fun e => by have := ((key i j l (!i) j l).1 e).1; cases i <;> simp at this, rfl⟩

/-! ## Towers of patterns -/

/-- A pattern: which slot triples `(A_a, B_b, C_c)` are laws. -/
abbrev Pattern := Fin 3 → Fin 3 → Fin 3 → Bool

abbrev Slots := Fin 3 × Fin 3 × Fin 3

/-- A pattern substituted into itself: a law is a word of the pattern's laws, holding in each group
the word of its slots in that group. -/
def substLaw (P : Pattern) : Word → Word → Word → Bool
  | [], [], [] => true
  | a :: pa, b :: pb, c :: pc => P a b c && substLaw P pa pb pc
  | _, _, _ => false

/-- The laws of the tower of `P` at height `h`. -/
def InTower (P : Pattern) (h : Nat) (k : Law) : Prop := k.pa.length = h ∧ substLaw P k.pa k.pb k.pc = true

/-- Two slot triples share a pair: two of their three slots agree. -/
def SharePair (m n : Slots) : Prop :=
  (m.1 = n.1 ∧ m.2.1 = n.2.1) ∨ (m.1 = n.1 ∧ m.2.2 = n.2.2) ∨ (m.2.1 = n.2.1 ∧ m.2.2 = n.2.2)

/-- The pattern's laws joined by a chain, each sharing a pair with the next. -/
inductive PLink (P : Pattern) : Slots → Slots → Prop
  | refl (m : Slots) : PLink P m m
  | step (l m n : Slots) : PLink P l m → P m.1 m.2.1 m.2.2 = true → P n.1 n.2.1 n.2.2 = true → SharePair m n →
      PLink P l n

def slot : G → Slots → Fin 3
  | .A, m => m.1
  | .B, m => m.2.1
  | .C, m => m.2.2

/-- Two laws of the pattern that differ only in group `g`. -/
def DifferOnly (g : G) (m n : Slots) : Prop := slot g m ≠ slot g n ∧ ∀ g', g' ≠ g → slot g' m = slot g' n

/-- **If the pattern's laws are joined by shared pairs and two of them differ in group `g`, two of
them differ only in `g`** (ONE-HELD's Theorem 2, the first step). -/
theorem pairs_in_each_group (P : Pattern) (g : G) {l n : Slots}
    (r : PLink P l n) (hn : P n.1 n.2.1 n.2.2 = true) (hd : slot g l ≠ slot g n) :
    ∃ m m', P m.1 m.2.1 m.2.2 = true ∧ P m'.1 m'.2.1 m'.2.2 = true ∧ DifferOnly g m m' := by
  induction r with
  | refl => exact absurd rfl hd
  | step m n _ hm hn' hs ih =>
    by_cases hmn : slot g m = slot g n
    · exact ih hm (by rw [hmn]; exact hd)
    · refine ⟨m, n, hm, hn', hmn, ?_⟩
      obtain ⟨m1, m2, m3⟩ := m
      obtain ⟨n1, n2, n3⟩ := n
      intro g' hg'
      cases g <;> cases g' <;> simp_all [slot, SharePair]

/-- The founder's letter repeated: a law of the tower at every height. -/
theorem substLaw_replicate (P : Pattern) (f : Slots) (hf : P f.1 f.2.1 f.2.2 = true) (n : Nat) :
    substLaw P (List.replicate n f.1) (List.replicate n f.2.1) (List.replicate n f.2.2) = true := by
  induction n with
  | zero => rfl
  | succ n ih => simp [List.replicate_succ, substLaw, hf, ih]

/-- **From height 3 the tower of a pattern with a pair of laws differing only in each group holds
the eight-law set**, at three letters, the other letters a law of the pattern. -/
theorem tower_holds_k222 (P : Pattern) (xa xa' xb xb' xc xc' f : Slots)
    (pa : P xa.1 xa.2.1 xa.2.2 = true) (pa' : P xa'.1 xa'.2.1 xa'.2.2 = true)
    (pb : P xb.1 xb.2.1 xb.2.2 = true) (pb' : P xb'.1 xb'.2.1 xb'.2.2 = true)
    (pc : P xc.1 xc.2.1 xc.2.2 = true) (pc' : P xc'.1 xc'.2.1 xc'.2.2 = true)
    (pf : P f.1 f.2.1 f.2.2 = true)
    (da : DifferOnly .A xa xa') (db : DifferOnly .B xb xb') (dc : DifferOnly .C xc xc') (n : Nat) :
    let r := fun (g : Slots → Fin 3) => List.replicate n (g f)
    ∀ k ∈ k222 ([xa.1, xb.1, xc.1] ++ r (·.1)) ([xa'.1, xb.1, xc.1] ++ r (·.1))
        ([xa.2.1, xb.2.1, xc.2.1] ++ r (·.2.1)) ([xa.2.1, xb'.2.1, xc.2.1] ++ r (·.2.1))
        ([xa.2.2, xb.2.2, xc.2.2] ++ r (·.2.2)) ([xa.2.2, xb.2.2, xc'.2.2] ++ r (·.2.2)),
      InTower P (n + 3) k := by
  intro r k hk
  obtain ⟨i, j, l, rfl⟩ := (mem_k222 _ _ _ _ _ _ k).1 hk
  obtain ⟨_, ea⟩ := da; obtain ⟨_, eb⟩ := db; obtain ⟨_, ec⟩ := dc
  have ab := ea .B (by decide); have ac := ea .C (by decide)
  have ba := eb .A (by decide); have bc := eb .C (by decide)
  have ca := ec .A (by decide); have cb := ec .B (by decide)
  simp only [slot] at ab ac ba bc ca cb
  have rep := substLaw_replicate P f pf n
  refine ⟨by cases i <;> simp [r] <;> omega, ?_⟩
  cases i <;> cases j <;> cases l <;>
    simp only [substLaw, r, Bool.false_eq_true, if_false, if_true, List.cons_append,
      List.nil_append, rep, Bool.and_true] <;>
    simp_all

/-- **ONE-HELD's Theorem 2, first case.** If the pattern has, in each group, two laws differing only
there, then for every height `h ≥ 3`, no growth from one knot, under any proposal and in any order,
comes to hold every law of the tower with every stage kept by the gate: some stage is refused. -/
theorem tower_refused (P : Pattern) (xa xa' xb xb' xc xc' f : Slots)
    (pa : P xa.1 xa.2.1 xa.2.2 = true) (pa' : P xa'.1 xa'.2.1 xa'.2.2 = true)
    (pb : P xb.1 xb.2.1 xb.2.2 = true) (pb' : P xb'.1 xb'.2.1 xb'.2.2 = true)
    (pc : P xc.1 xc.2.1 xc.2.2 = true) (pc' : P xc'.1 xc'.2.1 xc'.2.2 = true)
    (pf : P f.1 f.2.1 f.2.2 = true)
    (da : DifferOnly .A xa xa') (db : DifferOnly .B xb xb') (dc : DifferOnly .C xc xc')
    (h : Nat) (hh : 3 ≤ h) (R : Law → Law → Prop) (t0 : Law) (l : List Law) (g : Grown R t0 l)
    (hall : ∀ k, InTower P h k → k ∈ l) :
    ∃ l', Grown R t0 l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (stageOf (· ∈ l')) := by
  obtain ⟨n, rfl⟩ : ∃ n, h = n + 3 := ⟨h - 3, by omega⟩
  have hin := tower_holds_k222 P xa xa' xb xb' xc xc' f pa pa' pb pb' pc pc' pf da db dc n
  have ne : ∀ (x y : Fin 3) (u v : List (Fin 3)), x ≠ y → x :: u ≠ y :: v := by
    intro x y u v hxy e; exact hxy (List.cons.inj e).1
  refine self_forcing_refused _ (k222_self_forcing _ _ _ _ _ _ (ne _ _ _ _ da.1) ?_ ?_) R t0 l g
    (fun k hk => hall k (hin k hk)) ?_
  · intro e; exact db.1 (List.cons.inj (List.cons.inj e).2).1
  · intro e; exact dc.1 (List.cons.inj (List.cons.inj (List.cons.inj e).2).2).1
  · by_cases h0 : t0 = ⟨[xa.1, xb.1, xc.1] ++ List.replicate n f.1, [xa.2.1, xb.2.1, xc.2.1] ++ List.replicate n f.2.1,
        [xa.2.2, xb.2.2, xc.2.2] ++ List.replicate n f.2.2⟩
    · refine ⟨_, (mem_k222 _ _ _ _ _ _ _).2 ⟨true, false, false, rfl⟩, ?_⟩
      rw [h0]; intro e; simp only [Law.mk.injEq] at e; exact ne _ _ _ _ da.1 e.1.symm
    · exact ⟨_, (mem_k222 _ _ _ _ _ _ _).2 ⟨false, false, false, rfl⟩, Ne.symm h0⟩

/-- The same from connectivity: a pattern whose laws are joined by shared pairs and which holds two
slots of each group. -/
theorem tower_refused_of_connected (P : Pattern) (hconn : ∀ m n : Slots, P m.1 m.2.1 m.2.2 = true →
      P n.1 n.2.1 n.2.2 = true → PLink P m n)
    (two : ∀ g : G, ∃ m n : Slots, P m.1 m.2.1 m.2.2 = true ∧ P n.1 n.2.1 n.2.2 = true ∧ slot g m ≠ slot g n)
    (h : Nat) (hh : 3 ≤ h) (R : Law → Law → Prop) (t0 : Law) (l : List Law) (g : Grown R t0 l)
    (hall : ∀ k, InTower P h k → k ∈ l) :
    ∃ l', Grown R t0 l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (stageOf (· ∈ l')) := by
  have get : ∀ g : G, ∃ m m', P m.1 m.2.1 m.2.2 = true ∧ P m'.1 m'.2.1 m'.2.2 = true ∧ DifferOnly g m m' := by
    intro g
    obtain ⟨m, n, hm, hn, hd⟩ := two g
    exact pairs_in_each_group P g (hconn m n hm hn) hn hd
  obtain ⟨xa, xa', pa, pa', da⟩ := get .A
  obtain ⟨xb, xb', pb, pb', db⟩ := get .B
  obtain ⟨xc, xc', pc, pc', dc⟩ := get .C
  exact tower_refused P xa xa' xb xb' xc xc' xa pa pa' pb pb' pc pc' pa da db dc h hh R t0 l g hall

/-! ## The record's two patterns -/

/-- T7, the pair rule's grown first layer: `(0,3,6), (0,3,8), (0,4,8), (1,4,7), (2,4,7), (2,4,8), (2,5,8)`,
written here with slots `0-2` in each group. -/
def T7 : Pattern := fun a b c =>
  (a, b, c) == (0, 0, 0) || (a, b, c) == (0, 0, 2) || (a, b, c) == (0, 1, 2) || (a, b, c) == (1, 1, 1) ||
  (a, b, c) == (2, 1, 1) || (a, b, c) == (2, 1, 2) || (a, b, c) == (2, 2, 2)

/-- N7: `(0,3,6), (0,3,7), (0,3,8), (0,4,6), (0,5,6), (1,3,6), (2,3,6)`. -/
def N7 : Pattern := fun a b c =>
  (a, b, c) == (0, 0, 0) || (a, b, c) == (0, 0, 1) || (a, b, c) == (0, 0, 2) || (a, b, c) == (0, 1, 0) ||
  (a, b, c) == (0, 2, 0) || (a, b, c) == (1, 0, 0) || (a, b, c) == (2, 0, 0)

theorem differOnly_of (g : G) (m n : Slots) (h1 : slot g m ≠ slot g n)
    (h2 : ∀ g', g' ≠ g → slot g' m = slot g' n) : DifferOnly g m n := ⟨h1, h2⟩

/-- **T7's tower is refused from height 3**, whatever the proposal and the order (ONE-HELD's
Theorem 2; TAKE-UP's Theorem 6 at `k = 0`: the refusing rule cannot grow S_3). -/
theorem T7_refused (h : Nat) (hh : 3 ≤ h) (R : Law → Law → Prop) (t0 : Law) (l : List Law)
    (g : Grown R t0 l) (hall : ∀ k, InTower T7 h k → k ∈ l) :
    ∃ l', Grown R t0 l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (stageOf (· ∈ l')) :=
  tower_refused T7 (1, 1, 1) (2, 1, 1) (0, 0, 2) (0, 1, 2) (0, 0, 0) (0, 0, 2) (0, 0, 0)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot]))
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot]))
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot])) h hh R t0 l g hall

/-- **N7's tower is refused from height 3.** -/
theorem N7_refused (h : Nat) (hh : 3 ≤ h) (R : Law → Law → Prop) (t0 : Law) (l : List Law)
    (g : Grown R t0 l) (hall : ∀ k, InTower N7 h k → k ∈ l) :
    ∃ l', Grown R t0 l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (stageOf (· ∈ l')) :=
  tower_refused N7 (0, 0, 0) (1, 0, 0) (0, 0, 0) (0, 1, 0) (0, 0, 0) (0, 0, 1) (0, 0, 0)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot]))
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot]))
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot])) h hh R t0 l g hall

/-! ## Held pairs stay in their part -/

/-- Two laws hold a common pair of distinctions. -/
def LPairShares (k k' : Law) : Prop :=
  (k.pa = k'.pa ∧ k.pb = k'.pb) ∨ (k.pa = k'.pa ∧ k.pc = k'.pc) ∨ (k.pb = k'.pb ∧ k.pc = k'.pc)

/-- A law's first letter, a slot triple. -/
def firstSlots (k : Law) : Slots := (k.pa.headD 0, k.pb.headD 0, k.pc.headD 0)

theorem first_in_pattern (P : Pattern) (h : Nat) (k : Law) (hk : InTower P (h + 1) k) :
    P (firstSlots k).1 (firstSlots k).2.1 (firstSlots k).2.2 = true := by
  obtain ⟨pa, pb, pc⟩ := k
  obtain ⟨hl, hs⟩ := hk
  match pa, pb, pc, hl, hs with
  | a :: _, b :: _, c :: _, _, hs =>
    simp only [substLaw, Bool.and_eq_true] at hs
    exact hs.1
  | [], _, _, hl, _ => simp at hl
  | _ :: _, [], _, _, hs => simp [substLaw] at hs
  | _ :: _, _ :: _, [], _, hs => simp [substLaw] at hs

/-- **ONE-HELD's Theorem 2, second case.** Label the pattern's laws so that laws sharing a pair get
the same label (possible with two labels exactly when the laws are not joined by shared pairs).
Then births on a held pair from one law, using only laws of the tower, keep the label of the first
letter, at every height. -/
theorem pair_growth_stays_in_part (P : Pattern) (part : Slots → Nat)
    (hpart : ∀ m n : Slots, P m.1 m.2.1 m.2.2 = true → P n.1 n.2.1 n.2.2 = true → SharePair m n → part m = part n)
    (h : Nat) (t0 : Law) (l : List Law) (g : Grown LPairShares t0 l) (hl : ∀ k ∈ l, InTower P (h + 1) k) :
    ∀ k ∈ l, part (firstSlots k) = part (firstSlots t0) := by
  induction g with
  | start => intro k hk; simp at hk; rw [hk]
  | birth l y _ _ hs ih =>
    have ih' := ih (fun k hk => hl k (List.mem_cons_of_mem y hk))
    intro k hk
    rcases List.mem_cons.1 hk with rfl | hk
    · obtain ⟨s, hsl, hsy⟩ := hs
      rw [← ih' s hsl]
      apply hpart _ _ (first_in_pattern P h _ (hl _ (List.mem_cons_self ..)))
        (first_in_pattern P h _ (hl s (List.mem_cons_of_mem _ hsl)))
      simp only [SharePair, firstSlots]
      rcases hsy with ⟨e1, e2⟩ | ⟨e1, e2⟩ | ⟨e1, e2⟩ <;> simp [e1, e2]
    · exact ih' k hk

/-- So from height one they never reach the whole tower when two labels occur. -/
theorem pair_growth_not_whole (P : Pattern) (part : Slots → Nat)
    (hpart : ∀ m n : Slots, P m.1 m.2.1 m.2.2 = true → P n.1 n.2.1 n.2.2 = true → SharePair m n → part m = part n)
    (m f : Slots) (hm : P m.1 m.2.1 m.2.2 = true) (hf : P f.1 f.2.1 f.2.2 = true)
    (h : Nat) (t0 : Law) (l : List Law) (g : Grown LPairShares t0 l) (hl : ∀ k ∈ l, InTower P (h + 1) k)
    (hdiff : part m ≠ part (firstSlots t0)) :
    ∃ k, InTower P (h + 1) k ∧ k ∉ l := by
  refine ⟨⟨m.1 :: List.replicate h f.1, m.2.1 :: List.replicate h f.2.1, m.2.2 :: List.replicate h f.2.2⟩,
    ⟨by simp, by simp [substLaw, hm, substLaw_replicate P f hf h]⟩, fun hk => hdiff ?_⟩
  have := pair_growth_stays_in_part P part hpart h t0 l g hl _ hk
  simpa [firstSlots] using this

/-- P6's laws share pairs only within the pairs `(A_i, B_i, C_i)`, `(A_i, B_i, C_(i+1))`: three parts,
so held pairs from one law never grow the built tower whole (ONE-HELD's Theorem 1, step 5). -/
theorem P6_parts : ∀ m n : Slots,
    (m.1 == m.2.1 && (m.2.2 == m.1 || m.2.2 == m.1 + 1)) = true →
    (n.1 == n.2.1 && (n.2.2 == n.1 || n.2.2 == n.1 + 1)) = true → SharePair m n → m.1.val = n.1.val := by
  intro m n; obtain ⟨a, b, c⟩ := m; obtain ⟨a', b', c'⟩ := n
  revert a b c a' b' c'; simp only [SharePair]; decide

/-- The built tower's pattern P6 on slots. -/
def P6 : Pattern := fun a b c => a == b && (c == a || c == a + 1)

/-- **Held pairs never grow the built tower whole**, at any height from one: they stay among the laws
whose first letter has the founder's `A` slot. -/
theorem P6_pairs_not_whole (h : Nat) (t0 : Law) (l : List Law) (g : Grown LPairShares t0 l)
    (hl : ∀ k ∈ l, InTower P6 (h + 1) k) : ∃ k, InTower P6 (h + 1) k ∧ k ∉ l := by
  let a := (firstSlots t0).1
  have hm : P6 (a + 1) (a + 1) (a + 1) = true := by
    have : ∀ x : Fin 3, P6 x x x = true := by decide
    exact this _
  have hne : (a + 1).val ≠ a.val := by
    have : ∀ x : Fin 3, (x + 1).val ≠ x.val := by decide
    exact this a
  exact pair_growth_not_whole P6 (fun m => m.1.val) (fun m n hm hn hs => P6_parts m n hm hn hs)
    (a + 1, a + 1, a + 1) (a + 1, a + 1, a + 1) hm hm h t0 l g hl hne

/-! ## Stages with knots of any shape

The record's stages can hold knots of other shapes beside the laws, such as the bridges
`(A[p], C[q], z)` of ONE-HELD's held-pair construction. Here a growth adds triples of any
distinctions, each a knot not already held, and the refusal holds the same way. -/

abbrev Trip := Dist × Dist × Dist

def listStage (l : List Trip) : Stage := fun t => t ∈ l

/-- A growth of knots of any shape from a start `s0`, newest first: each birth is a knot whose three
distinctions no knot already holds together. -/
inductive GrownT (R : Trip → Trip → Prop) (s0 : List Trip) : List Trip → Prop
  | start : GrownT R s0 s0
  | birth (l : List Trip) (y : Trip) : GrownT R s0 l → ¬ GIsKnot (listStage l) y.1 y.2.1 y.2.2 →
      (∃ s ∈ l, R s y) → GrownT R s0 (y :: l)

theorem cover3 {u v w t1 t2 t3 z : Dist} (hu : u = t1 ∨ u = t2 ∨ u = t3) (hv : v = t1 ∨ v = t2 ∨ v = t3)
    (hw : w = t1 ∨ w = t2 ∨ w = t3) (huv : u ≠ v) (hvw : v ≠ w) (huw : u ≠ w)
    (hz : z = t1 ∨ z = t2 ∨ z = t3) : z = u ∨ z = v ∨ z = w := by
  rcases hz with rfl | rfl | rfl <;> rcases hu with rfl | rfl | rfl <;> rcases hv with rfl | rfl | rfl <;>
    rcases hw with rfl | rfl | rfl <;> simp_all

/-- A knot holding three distinct distinctions constrains them as it constrains its own. -/
theorem nae_of_cover {x : Dist → Bool} {u v w a b c : Dist} (hu : u = a ∨ u = b ∨ u = c)
    (hv : v = a ∨ v = b ∨ v = c) (hw : w = a ∨ w = b ∨ w = c) (huv : u ≠ v) (hvw : v ≠ w) (huw : u ≠ w)
    (h : nae (x a) (x b) (x c) = true) : nae (x u) (x v) (x w) = true := by
  rcases hu with rfl | rfl | rfl <;> rcases hv with rfl | rfl | rfl <;> rcases hw with rfl | rfl | rfl <;>
    simp_all <;> revert h <;> cases x u <;> cases x v <;> cases x w <;> decide

theorem law_distinct (k : Law) : k.a ≠ k.b ∧ k.b ≠ k.c ∧ k.a ≠ k.c := by
  simp [Law.a, Law.b, Law.c]

/-- The stage-level refusal: a stage holding every other member of a self-forcing set as a knot,
and not the last, is refused. -/
theorem refused_on_stage (C : List Law) (hC : SelfForcing C) (T : Stage) (y : Law) (hy : y ∈ C)
    (hothers : ∀ k ∈ C, k ≠ y → GIsKnot T k.a k.b k.c) (hyT : ¬ GIsKnot T y.a y.b y.c) : ¬ GFaithful T := by
  intro hF
  have heldOf : ∀ k ∈ C, k ≠ y → ∀ d, (d = k.a ∨ d = k.b ∨ d = k.c) → GHeld T d := by
    intro k hk hne d hd
    obtain ⟨a', b', c', hT, h1, h2, h3⟩ := hothers k hk hne
    refine ⟨a', b', c', hT, ?_⟩
    rcases hd with rfl | rfl | rfl
    · exact h1
    · exact h2
    · exact h3
  obtain ⟨ka, hka, hna, ea⟩ := hC.held_a y hy
  obtain ⟨kb, hkb, hnb, eb⟩ := hC.held_b y hy
  obtain ⟨kc, hkc, hnc, ec⟩ := hC.held_c y hy
  have ha := heldOf ka hka hna y.a (Or.inl (by simp [Law.a, ea]))
  have hb := heldOf kb hkb hnb y.b (Or.inr (Or.inl (by simp [Law.b, eb])))
  have hc := heldOf kc hkc hnc y.c (Or.inr (Or.inr (by simp [Law.c, ec])))
  obtain ⟨d1, d2, d3⟩ := law_distinct y
  obtain ⟨x, hx, e1, e2, e3⟩ := hF.no_extra_bond _ _ _ ha hb hc d1 d2 d3 (hF.no_tie _ _ ha hb d1)
    (hF.no_tie _ _ hb hc d2) (hF.no_tie _ _ ha hc d3) hyT false false false
  have hsat := hC.forced y hy x (fun k hk hne => by
    obtain ⟨a', b', c', hT, h1, h2, h3⟩ := hothers k hk hne
    obtain ⟨f1, f2, f3⟩ := law_distinct k
    exact nae_of_cover h1 h2 h3 f1 f2 f3 (hx a' b' c' hT))
  simp [Sat, e1, e2, e3, nae] at hsat

theorem group_a {k k' : Law} (h : k'.a = k.a ∨ k'.a = k.b ∨ k'.a = k.c) : k'.pa = k.pa := by
  simp [Law.a, Law.b, Law.c] at h; exact h
theorem group_b {k k' : Law} (h : k'.b = k.a ∨ k'.b = k.b ∨ k'.b = k.c) : k'.pb = k.pb := by
  simp [Law.a, Law.b, Law.c] at h; exact h
theorem group_c {k k' : Law} (h : k'.c = k.a ∨ k'.c = k.b ∨ k'.c = k.c) : k'.pc = k.pc := by
  simp [Law.a, Law.b, Law.c] at h; exact h

/-- **A self-forcing set is never completed with every stage kept, whatever else the stages hold**:
from any start of knots of any shape missing a member of the set as a knot, every growth by one knot
at a time, under any proposal, that comes to hold every member has a refused stage. -/
theorem self_forcing_refused_any (C : List Law) (hC : SelfForcing C) (R : Trip → Trip → Prop)
    (s0 l : List Trip) (g : GrownT R s0 l) (hall : ∀ k ∈ C, GIsKnot (listStage l) k.a k.b k.c)
    (hmiss : ∃ k ∈ C, ¬ GIsKnot (listStage s0) k.a k.b k.c) :
    ∃ l', GrownT R s0 l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (listStage l') := by
  induction g with
  | start =>
    obtain ⟨k, hk, hn⟩ := hmiss
    exact absurd (hall k hk) hn
  | birth l y g' hy _ ih =>
    by_cases hin : ∀ k ∈ C, GIsKnot (listStage l) k.a k.b k.c
    · obtain ⟨l', g'', hs, hn⟩ := ih hin
      exact ⟨l', g'', hs.trans (List.suffix_cons y l), hn⟩
    · have : ∃ k ∈ C, ¬ GIsKnot (listStage l) k.a k.b k.c := by
        apply Classical.byContradiction; intro hn; apply hin; intro k hk
        apply Classical.byContradiction; intro h; exact hn ⟨k, hk, h⟩
      obtain ⟨k, hk, hkl⟩ := this
      -- the new knot `y` holds `k`'s three distinctions
      obtain ⟨a', b', c', hmem, h1, h2, h3⟩ := hall k hk
      have hyk : (a', b', c') = y := by
        rcases List.mem_cons.1 hmem with e | e
        · exact e
        · exact absurd ⟨a', b', c', e, h1, h2, h3⟩ hkl
      obtain ⟨f1, f2, f3⟩ := law_distinct k
      refine ⟨l, g', List.suffix_cons y l, refused_on_stage C hC (listStage l) k hk ?_ hkl⟩
      intro k' hk' hne
      obtain ⟨a'', b'', c'', hmem', g1, g2, g3⟩ := hall k' hk'
      rcases List.mem_cons.1 hmem' with e | e
      · exfalso; apply hne
        rw [← hyk] at e
        simp only [Prod.mk.injEq] at e
        obtain ⟨rfl, rfl, rfl⟩ := e
        have pa := group_a (cover3 h1 h2 h3 f1 f2 f3 g1)
        have pb := group_b (cover3 h1 h2 h3 f1 f2 f3 g2)
        have pc := group_c (cover3 h1 h2 h3 f1 f2 f3 g3)
        cases k; cases k'; simp_all
      · exact ⟨a'', b'', c'', e, g1, g2, g3⟩

/-- One knot holds at most one law: two laws whose distinctions one knot holds are equal. -/
theorem one_knot_one_law (t : Trip) (k k' : Law) (h : GIsKnot (listStage [t]) k.a k.b k.c)
    (h' : GIsKnot (listStage [t]) k'.a k'.b k'.c) : k = k' := by
  obtain ⟨a', b', c', hm, h1, h2, h3⟩ := h
  obtain ⟨a'', b'', c'', hm', g1, g2, g3⟩ := h'
  simp only [listStage, List.mem_cons, List.not_mem_nil, or_false] at hm hm'
  rw [← hm'] at hm
  simp only [Prod.mk.injEq] at hm
  obtain ⟨rfl, rfl, rfl⟩ := hm
  obtain ⟨f1, f2, f3⟩ := law_distinct k
  have pa := group_a (cover3 h1 h2 h3 f1 f2 f3 g1)
  have pb := group_b (cover3 h1 h2 h3 f1 f2 f3 g2)
  have pc := group_c (cover3 h1 h2 h3 f1 f2 f3 g3)
  cases k; cases k'; simp_all

/-- **ONE-HELD's Theorem 2, first case, with knots of any shape.** If the pattern has, in each group,
two laws differing only there, then for every `h ≥ 3`, every growth from one knot of any shape, one
knot at a time under any proposal, with outside knots of any shape allowed, that comes to hold every
law of the tower has a refused stage. -/
theorem tower_refused_any (P : Pattern) (xa xa' xb xb' xc xc' f : Slots)
    (pa : P xa.1 xa.2.1 xa.2.2 = true) (pa' : P xa'.1 xa'.2.1 xa'.2.2 = true)
    (pb : P xb.1 xb.2.1 xb.2.2 = true) (pb' : P xb'.1 xb'.2.1 xb'.2.2 = true)
    (pc : P xc.1 xc.2.1 xc.2.2 = true) (pc' : P xc'.1 xc'.2.1 xc'.2.2 = true)
    (pf : P f.1 f.2.1 f.2.2 = true)
    (da : DifferOnly .A xa xa') (db : DifferOnly .B xb xb') (dc : DifferOnly .C xc xc')
    (h : Nat) (hh : 3 ≤ h) (R : Trip → Trip → Prop) (t : Trip) (l : List Trip) (g : GrownT R [t] l)
    (hall : ∀ k, InTower P h k → GIsKnot (listStage l) k.a k.b k.c) :
    ∃ l', GrownT R [t] l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (listStage l') := by
  obtain ⟨n, rfl⟩ : ∃ n, h = n + 3 := ⟨h - 3, by omega⟩
  have hin := tower_holds_k222 P xa xa' xb xb' xc xc' f pa pa' pb pb' pc pc' pf da db dc n
  have ne : ∀ (x y : Fin 3) (u v : List (Fin 3)), x ≠ y → x :: u ≠ y :: v := by
    intro x y u v hxy e; exact hxy (List.cons.inj e).1
  refine self_forcing_refused_any _ (k222_self_forcing _ _ _ _ _ _ (ne _ _ _ _ da.1) ?_ ?_) R [t] l g
    (fun k hk => hall k (hin k hk)) ?_
  · intro e; exact db.1 (List.cons.inj (List.cons.inj e).2).1
  · intro e; exact dc.1 (List.cons.inj (List.cons.inj (List.cons.inj e).2).2).1
  · refine Classical.byContradiction fun hn => ?_
    have all_held : ∀ k ∈ k222 ([xa.1, xb.1, xc.1] ++ List.replicate n f.1) ([xa'.1, xb.1, xc.1] ++ List.replicate n f.1)
        ([xa.2.1, xb.2.1, xc.2.1] ++ List.replicate n f.2.1) ([xa.2.1, xb'.2.1, xc.2.1] ++ List.replicate n f.2.1)
        ([xa.2.2, xb.2.2, xc.2.2] ++ List.replicate n f.2.2) ([xa.2.2, xb.2.2, xc'.2.2] ++ List.replicate n f.2.2),
        GIsKnot (listStage [t]) k.a k.b k.c := by
      intro k hk
      exact Classical.byContradiction fun h => hn ⟨k, hk, h⟩
    have e := one_knot_one_law t _ _ (all_held _ ((mem_k222 _ _ _ _ _ _ _).2 ⟨false, false, false, rfl⟩))
      (all_held _ ((mem_k222 _ _ _ _ _ _ _).2 ⟨true, false, false, rfl⟩))
    simp only [Law.mk.injEq] at e
    exact ne _ _ _ _ da.1 e.1

/-- **T7's tower is refused from height 3 even with outside knots of any shape.** -/
theorem T7_refused_any (h : Nat) (hh : 3 ≤ h) (R : Trip → Trip → Prop) (t : Trip) (l : List Trip)
    (g : GrownT R [t] l) (hall : ∀ k, InTower T7 h k → GIsKnot (listStage l) k.a k.b k.c) :
    ∃ l', GrownT R [t] l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (listStage l') :=
  tower_refused_any T7 (1, 1, 1) (2, 1, 1) (0, 0, 2) (0, 1, 2) (0, 0, 0) (0, 0, 2) (0, 0, 0)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot]))
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot]))
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot])) h hh R t l g hall

/-- **N7's tower likewise.** -/
theorem N7_refused_any (h : Nat) (hh : 3 ≤ h) (R : Trip → Trip → Prop) (t : Trip) (l : List Trip)
    (g : GrownT R [t] l) (hall : ∀ k, InTower N7 h k → GIsKnot (listStage l) k.a k.b k.c) :
    ∃ l', GrownT R [t] l' ∧ l'.IsSuffix l ∧ ¬ GFaithful (listStage l') :=
  tower_refused_any N7 (0, 0, 0) (1, 0, 0) (0, 0, 0) (0, 1, 0) (0, 0, 0) (0, 0, 1) (0, 0, 0)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot]))
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot]))
    (differOnly_of _ _ _ (by decide) (by intro g' h; cases g' <;> simp_all [slot])) h hh R t l g hall

end RefusalKernel
