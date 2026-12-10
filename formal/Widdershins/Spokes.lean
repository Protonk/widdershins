import Widdershins.Tiles

namespace Widdershins.Spokes

inductive Corner where | inner | incoming | outgoing deriving DecidableEq
abbrev Loose := Fin 3 × Corner
def next (i : Fin 3) := i+1

/-- Both ends of the outgoing spoke are identified with the corresponding ends of the next. -/
inductive Seam : Loose → Loose → Prop where
  | tip (i) : Seam (i,.inner) (next i,.inner)
  | rim (i) : Seam (i,.outgoing) (next i,.incoming)

abbrev Glued := Relation.EqvGen Seam

def vertex : Loose → Option (Fin 3)
  | (_,.inner) => none
  | (i,.incoming) => some i
  | (i,.outgoing) => some (next i)

private def represent : Option (Fin 3) → Loose
  | none => (0,.inner)
  | some i => (i,.incoming)

private theorem to_vertex (p : Loose) : Glued p (represent (vertex p)) := by
  obtain ⟨i,c⟩ := p
  cases c with
  | incoming => exact .refl _
  | outgoing => exact .rel _ _ (.rim i)
  | inner =>
    fin_cases i
    · exact .refl _
    · exact .symm _ _ (.rel _ _ (.tip 0))
    · exact .rel _ _ (.tip 2)

theorem glued_iff (p q : Loose) : Glued p q ↔ vertex p = vertex q := by
  constructor
  · intro h
    induction h with
    | rel _ _ seam => cases seam <;> rfl
    | refl => rfl
    | symm _ _ _ ih => exact ih.symm
    | trans _ _ _ _ _ ih jk => exact ih.trans jk
  · intro eq
    exact .trans _ _ _ (to_vertex p) (eq ▸ .symm _ _ (to_vertex q))

/-- Local additions along a finite path, including its last update. -/
def Follows {D : ℕ} (n : ℕ) (k a : ℕ → ZMod D) :=
  ∀ i, i < n → a (i+1) = a i + k i

theorem label_classification {D n : ℕ} [NeZero D] {p k a : ℕ → ZMod D}
    (root : p 0 = 0) (rim : Follows n k p) (spoke : Follows n k a) :
    ∃! h, ∀ i ≤ n, a i = p i - h := by
  refine ⟨-a 0,?_,?_⟩
  · intro i hi
    induction i with
    | zero => simp [root]
    | succ i ih =>
      rw [spoke i hi,rim i hi,ih (by omega)]
      ring
  · intro h ok
    have z := ok 0 (Nat.zero_le _)
    rw [root,zero_sub] at z
    rw [z,neg_neg]

theorem legal_labels {D n : ℕ} [NeZero D] {p k : ℕ → ZMod D}
    (rim : Follows n k p) (closed : p n = p 0) (h : ZMod D) :
    Follows n k (fun i => p i-h) ∧ p n-h = p 0-h := by
  refine ⟨fun i hi => ?_,by rw [closed]⟩
  change p (i+1)-h = (p i-h)+k i
  rw [rim i hi]; ring

theorem home_certificate {D : ℕ} (p h : ZMod D) : p-h = 0 ↔ h=p :=
  sub_eq_zero.trans eq_comm

/-- With only an outer edge in common, arbitrary choices for both interiors extend. -/
theorem shared_edge {D : ℕ} (p k h g : ZMod D) :
    (p+k)-h = (p-h)+k ∧ (p+k)-g = (p-g)+k := by constructor <;> ring

theorem carried_spoke {D : ℕ} (p h g : ZMod D) : p-h = p-g ↔ h=g := sub_right_inj

end Widdershins.Spokes
