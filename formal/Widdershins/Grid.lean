import Widdershins.Completion
import Mathlib.Data.Fintype.Card
import Mathlib.Tactic.Positivity

namespace Widdershins.Wheel

abbrev Point := {s : ℚ // Phase s}
abbrev Arrival := List Event × ℚ

def credit (M k : ℕ) : ℚ := (k : ℚ) / M
def residue (M : ℕ) (s : ℚ) : ℕ := ⌊M*s⌋₊
def slack (M : ℕ) (s : ℚ) : ℚ := M*s - residue M s

theorem credit_nonneg (M k) : 0 ≤ credit M k := by unfold credit; positivity

theorem residue_lt (hm : 0 < M) (hs : Phase s) : residue M s < M := by
  apply (Nat.floor_lt (mul_nonneg (Nat.cast_nonneg _) hs.1)).2
  simpa using mul_lt_mul_of_pos_left hs.2 (Nat.cast_pos.mpr hm : (0:ℚ) < M)

theorem slack_phase (M : ℕ) (hs : Phase s) : Phase (slack M s) := by
  have lo := Nat.floor_le (mul_nonneg (Nat.cast_nonneg M : (0:ℚ) ≤ M) hs.1)
  have hi := Nat.lt_floor_add_one ((M:ℚ)*s)
  unfold Phase slack residue
  constructor <;> linarith

/-- Scaled phase splits into an integer residue and a fraction in [0,1).
The fraction survives a complete grid request. -/
theorem grid_step (hm : 0 < M) (hs : Phase s) (k : ℕ) :
    let r := residue M s
    let u := credit M k
    returns s u = (r+k)/M ∧ residue M (remainder s u) = (r+k)%M ∧
      slack M (remainder s u) = slack M s := by
  let r := residue M s
  let q := (r+k)/M
  let a := (r+k)%M
  have pos : (0:ℚ) < M := Nat.cast_pos.mpr hm
  have decomp : (a:ℚ) + M*q = r+k := by exact_mod_cast Nat.mod_add_div (r+k) M
  have small : (a:ℚ)+1 ≤ M := by exact_mod_cast Nat.succ_le_of_lt (Nat.mod_lt (r+k) hm)
  have a0 : (0:ℚ) ≤ a := Nat.cast_nonneg _
  have d := slack_phase M hs
  have sum : (M:ℚ)*(s+credit M k) = M*q + (a+slack M s) := by
    have cancel : (M:ℚ)*credit M k = k := by unfold credit; field_simp
    rw [mul_add, cancel]
    change (M:ℚ)*s+k = M*q + (a+((M:ℚ)*s-r))
    linarith
  have ge : (q:ℚ) ≤ s+credit M k := by
    apply le_of_mul_le_mul_left (a := (M:ℚ)) _ pos
    linarith [d.1]
  have lt : s+credit M k < (q:ℚ)+1 := by
    apply lt_of_mul_lt_mul_left (a := (M:ℚ)) _ pos.le
    rw [sum, mul_add, mul_one]
    linarith [d.2]
  have count : returns s (credit M k) = q :=
    (Nat.floor_eq_iff (add_nonneg hs.1 (credit_nonneg M k))).2 ⟨ge,lt⟩
  have balance : (M:ℚ)*remainder s (credit M k) = a+slack M s := by
    rw [remainder, count, mul_sub]; linarith
  have next : residue M (remainder s (credit M k)) = a := by
    unfold residue
    rw [balance]
    apply (Nat.floor_eq_iff (add_nonneg a0 d.1)).2
    constructor <;> linarith [d.1, d.2]
  exact ⟨count,next,by unfold slack at ⊢; rw [balance,next]; unfold slack; ring⟩

/-- Each entry is a private audit pair of the delivered word and the final phase.
The next instruction is admitted only at the idle endpoint of the previous run. -/
inductive Session (M : ℕ) : ℕ → ℚ → List ℕ → List Arrival → ℚ → Prop where
  | nil {j s} : Session M j s [] [] s
  | cons {j s k j' t es ks audit f}
      (first : Runs (.moving j s (credit M k)) es (.idle j' t))
      (rest : Session M j' t ks audit f) :
      Session M j s (k::ks) ((es,t)::audit) f

theorem session_exists (hs : Phase s) (ks : List ℕ) (j : ℕ) :
    ∃ audit f, Session M j s ks audit f := by
  induction ks generalizing s j with
  | nil => exact ⟨[], s, .nil⟩
  | cons k ks ih =>
    obtain ⟨valid,first⟩ := completion j hs (credit_nonneg M k)
    obtain ⟨audit,f,rest⟩ := ih valid (j + returns s (credit M k))
    exact ⟨_, f, .cons first rest⟩

def ordinary (a : Arrival) := a.1

def simulate (M r : ℕ) : List ℕ → List (List Event) × ℕ
  | [] => ([],r)
  | k::ks =>
    let tail := simulate M ((r+k)%M) ks
    (word ((r+k)/M) :: tail.1, tail.2)

/-- Reusable receiver correct at every completed-request boundary. -/
theorem grid_session (hm : 0 < M) (hs : Phase s) (run : Session M j s ks audit f) :
    simulate M (residue M s) ks = (audit.map ordinary, residue M f) := by
  induction run with
  | nil => rfl
  | @cons j s k j' t es ks audit f first _ ih =>
    obtain ⟨rfl,_,rfl⟩ := completed_request hs (credit_nonneg M k) first
    obtain ⟨count,next,_⟩ := grid_step hm hs k
    have tail := ih (completion j hs (credit_nonneg M k)).1
    simp only [simulate, List.map_cons, ordinary]
    rw [← next, tail, count]

theorem cell_point (hm : 0 < M) (r : Fin M) (hd : Phase d) :
    let s := ((r.val:ℚ)+d)/M
    Phase s ∧ residue M s = r.val ∧ slack M s = d := by
  have pos : (0:ℚ) < M := Nat.cast_pos.mpr hm
  have bound : (r.val:ℚ)+1 ≤ M := by exact_mod_cast r.isLt
  have r0 : (0:ℚ) ≤ r.val := Nat.cast_nonneg _
  have h : Phase (((r.val:ℚ)+d)/M) := ⟨div_nonneg (add_nonneg r0 hd.1) pos.le,
    (div_lt_iff₀ pos).2 (by linarith [hd.2])⟩
  have scaled : (M:ℚ)*(((r.val:ℚ)+d)/M) = r.val+d := by field_simp
  have cell : residue M (((r.val:ℚ)+d)/M) = r.val := by
    unfold residue; rw [scaled]
    apply (Nat.floor_eq_iff (add_nonneg r0 hd.1)).2
    constructor <;> linarith [hd.1,hd.2]
  exact ⟨h,cell,by unfold slack; rw [scaled,cell]; ring⟩

def representative (hm : 0 < M) (r : Fin M) (d : ℚ) (hd : Phase d) : Point :=
  ⟨_, (cell_point hm r hd).1⟩

theorem grid_separator (hm : 0 < M) (hs : Phase s) (ht : Phase t)
    (lt : residue M s < residue M t) :
    let k := M - residue M t
    returns s (credit M k) = 0 ∧ returns t (credit M k) = 1 := by
  dsimp only
  rw [(grid_step hm hs _).1, (grid_step hm ht _).1]
  have bound := residue_lt hm ht
  have sum : residue M t + (M - residue M t) = M := by omega
  rw [sum, Nat.div_self hm]
  exact ⟨Nat.div_eq_of_lt (by omega), rfl⟩

theorem integer_session (hs : Phase s) (run : Session 1 j s ks audit f) :
    audit.map ordinary = ks.map word := by
  induction run with
  | nil => rfl
  | @cons j s k j' t es ks audit f first _ ih =>
    obtain ⟨rfl,_,rfl⟩ := completed_request hs (credit_nonneg 1 k) first
    have h := (grid_step (M := 1) (by decide) hs k).1
    have z : residue 1 s = 0 := by have := residue_lt (M := 1) (by decide) hs; omega
    simpa [ordinary, h, z] using congrArg (List.cons (word k))
      (ih (completion j hs (credit_nonneg 1 k)).1)

def arrival (s u : ℚ) : Arrival := (word (returns s u), remainder s u)

theorem singleton_session (p : Point) (M k j : ℕ) :
    Session M j p.val [k] [arrival p.val (credit M k)] (remainder p.val (credit M k)) :=
  .cons (completion j p.property (credit_nonneg M k)).2 .nil

/-- Even an unrestricted deterministic processor sees only the message and public inputs. -/
def CanServe (view : Arrival → α) (M N : ℕ) : Prop :=
  ∃ (encode : Point → Fin N) (read : Fin N → List ℕ → List α),
    ∀ (p : Point) (j ks audit f), Session M j p.val ks audit f →
      read (encode p) ks = audit.map view

theorem messages_needed {ι : Type} [Fintype ι] {view : Arrival → α}
    (reps : ι → Point) (distinct : ∀ i l, i ≠ l → ∃ k,
      view (arrival (reps i).val (credit M k)) ≠ view (arrival (reps l).val (credit M k)))
    (serves : CanServe view M N) : Fintype.card ι ≤ N := by
  obtain ⟨encode,read,correct⟩ := serves
  have inj : Function.Injective (fun i => encode (reps i)) := by
    intro i l collision
    by_contra ne
    obtain ⟨k,diff⟩ := distinct i l ne
    have x := correct _ _ _ _ _ (singleton_session (reps i) M k 0)
    have y := correct _ _ _ _ _ (singleton_session (reps l) M k 0)
    change encode (reps i) = encode (reps l) at collision
    rw [collision, y] at x
    exact diff (List.cons.inj x.symm).1
  simpa using Fintype.card_le_of_injective _ inj

theorem word_injective : Function.Injective word := by
  intro p q eq
  have len := congrArg List.length eq
  simpa [word] using len

theorem ordinary_messages (hm : 0 < M) : CanServe ordinary M N ↔ M ≤ N := by
  constructor
  · intro serves
    let reps (r : Fin M) := representative hm r 0 (by norm_num [Phase])
    have cell (r : Fin M) : residue M (reps r).val = r.val := (cell_point hm r (d := 0)
      (by norm_num [Phase])).2.1
    have sep (i l : Fin M) (lt : i.val < l.val) : ∃ k,
        ordinary (arrival (reps i).val (credit M k)) ≠ ordinary (arrival (reps l).val (credit M k)) := by
      have h := grid_separator hm (reps i).property (reps l).property (by simpa [cell] using lt)
      obtain ⟨lo,hi⟩ := h
      refine ⟨M - residue M (reps l).val, fun eq => ?_⟩
      have counts := word_injective eq
      omega
    have enough := messages_needed reps (fun i l ne => by
      rcases lt_or_gt_of_ne (Fin.val_ne_of_ne ne) with lt|gt
      · exact sep i l lt
      · obtain ⟨k,h⟩ := sep l i gt; exact ⟨k,Ne.symm h⟩) serves
    simpa using enough
  · intro bound
    refine ⟨fun p => ⟨residue M p.val, lt_of_lt_of_le (residue_lt hm p.property) bound⟩,
      fun r ks => (simulate M r.val ks).1, ?_⟩
    intro p j ks audit f run
    exact congrArg Prod.fst (grid_session hm p.property run)

theorem ordinary_bits (hm : 0 < M) (b : ℕ) : CanServe ordinary M (2^b) ↔ M ≤ 2^b :=
  ordinary_messages hm

theorem rational_separator (hs : Phase s) (ht : Phase t) (lt : s < t) :
    0 ≤ 1-t ∧ returns s (1-t) = 0 ∧ returns t (1-t) = 1 := by
  have u : 0 ≤ 1-t := by linarith [ht.2]
  refine ⟨u,(Nat.floor_eq_iff (add_nonneg hs.1 u)).2 ?_,
    (Nat.floor_eq_iff (add_nonneg ht.1 u)).2 ?_⟩
  · constructor <;> push_cast <;> linarith [hs.1]
  · constructor <;> push_cast <;> linarith

/-- A common challenge is chosen after a collision, independently of the receiver. -/
theorem no_finite_rational {ι : Type} [Fintype ι] (encode : Point → ι) (read : ι → ℚ → List Event)
    (correct : ∀ (p : Point) u, 0 ≤ u → ∀ es j t,
      Runs (.moving 0 p.val u) es (.idle j t) → read (encode p) u = es) : False := by
  let M := Fintype.card ι + 1
  have hm : 0 < M := Nat.succ_pos _
  let reps (r : Fin M) := representative hm r 0 (by norm_num [Phase])
  have order (i l : Fin M) (lt : i.val < l.val) : (reps i).val < (reps l).val := by
    change ((i.val:ℚ)+0)/M < ((l.val:ℚ)+0)/M
    exact div_lt_div_of_pos_right (by simpa using (Nat.cast_lt.mpr lt : (i.val:ℚ) < l.val)) (Nat.cast_pos.mpr hm)
  have avoid (i l : Fin M) (lt : i.val < l.val) : encode (reps i) ≠ encode (reps l) := by
    intro eq
    obtain ⟨hu,low,high⟩ := rational_separator (reps i).property (reps l).property (order i l lt)
    have x := correct (reps i) _ hu _ _ _ (completion 0 (reps i).property hu).2
    have y := correct (reps l) _ hu _ _ _ (completion 0 (reps l).property hu).2
    rw [eq,y] at x
    have := word_injective x
    omega
  have inj : Function.Injective (fun i => encode (reps i)) := by
    intro i l eq
    by_contra ne
    rcases lt_or_gt_of_ne (Fin.val_ne_of_ne ne) with h|h
    · exact avoid i l h eq
    · exact avoid l i h eq.symm
  have impossible := Fintype.card_le_of_injective _ inj
  simp [M] at impossible

end Widdershins.Wheel
