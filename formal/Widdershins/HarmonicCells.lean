import Widdershins.ReciprocalBlock

namespace Widdershins.Continuation
open Wheel

def cuts (N : ℕ) := (Finset.range N).image (fun i => cut (i+1))

theorem mem_cuts : x ∈ cuts N ↔ ∃ n, 0 < n ∧ n ≤ N ∧ cut n = x := by
  simp only [cuts,Finset.mem_image,Finset.mem_range]
  constructor
  · rintro ⟨i,hi,eq⟩; exact ⟨i+1, by omega, by omega, eq⟩
  · rintro ⟨_ | n,h,hn,eq⟩
    · omega
    · exact ⟨n,by omega,eq⟩

theorem cuts_card (N : ℕ) : (cuts N).card = N := by
  unfold cuts
  rw [Finset.card_image_of_injOn,Finset.card_range]
  intro a _ b _ eq
  exact Nat.succ.inj (cut_injective (Nat.succ_pos a) (Nat.succ_pos b) eq)

theorem cuts_phase (h : x ∈ cuts N) : Phase x := by
  obtain ⟨n,_,_,rfl⟩ := mem_cuts.mp h; exact cut_phase n

theorem threshold (hs : Phase s) (n : ℕ) :
    (total s n : ℤ) = if cut n ≤ s then ⌈harmonic n⌉ else ⌈harmonic n⌉-1 := by
  rw [total, Int.natCast_floor_eq_floor (add_nonneg hs.1 (harmonic_nonneg _))]
  have low := Int.le_ceil (harmonic n)
  have high := Int.ceil_lt_add_one (harmonic n)
  split <;> rename_i h <;> unfold cut at h <;> apply Int.floor_eq_iff.mpr <;>
    push_cast <;> constructor <;> linarith [hs.1,hs.2]

theorem same_side (hs : Phase s) (ht : Phase t) (n : ℕ) :
    total s n = total t n ↔ (cut n ≤ s ↔ cut n ≤ t) := by
  have a := threshold hs n
  have b := threshold ht n
  by_cases l : cut n ≤ s <;> by_cases r : cut n ≤ t <;>
    simp [l,r] at a b ⊢ <;> omega

theorem record_iff_sides (hs : Phase s) (ht : Phase t) (N : ℕ) :
    record s N = record t N ↔ ∀ x ∈ cuts N, (x ≤ s ↔ x ≤ t) := by
  rw [record_iff_counts hs ht]
  constructor
  · rintro h x hx
    obtain ⟨n,hp,hn,rfl⟩ := mem_cuts.mp hx
    exact (same_side hs ht n).mp (h n hp hn)
  · intro h n hp hn
    exact (same_side hs ht n).mpr (h _ (mem_cuts.mpr ⟨n,hp,hn,rfl⟩))

private theorem below_nonempty (hN : 0 < N) (p : Point) :
    ((cuts N).filter (· ≤ p.val)).Nonempty :=
  ⟨0, Finset.mem_filter.mpr ⟨mem_cuts.mpr ⟨1,by omega,hN,cut_one⟩,p.property.1⟩⟩

/-- Largest cut at or to the left of the initial phase. -/
def lower (hN : 0 < N) (p : Point) :=
  ((cuts N).filter (· ≤ p.val)).max' (below_nonempty hN p)

theorem lower_spec (hN : 0 < N) (p : Point) :
    lower hN p ∈ cuts N ∧ lower hN p ≤ p.val :=
  Finset.mem_filter.mp (Finset.max'_mem _ _)

theorem below_lower (hN : 0 < N) (p : Point) (hx : x ∈ cuts N) :
    x ≤ p.val ↔ x ≤ lower hN p :=
  ⟨fun h => Finset.le_max' _ _ (Finset.mem_filter.mpr ⟨hx,h⟩),
    fun h => h.trans (lower_spec hN p).2⟩

theorem ordinary_label (hN : 0 < N) (p q : Point) :
    record p.val N = record q.val N ↔ lower hN p = lower hN q := by
  rw [record_iff_sides p.property q.property]
  constructor
  · intro h
    have side (a b : Point) (ab : ∀ x ∈ cuts N, (x ≤ a.val ↔ x ≤ b.val)) :
        lower hN a ≤ lower hN b :=
      (below_lower hN b (lower_spec hN a).1).mp
        ((ab _ (lower_spec hN a).1).mp (lower_spec hN a).2)
    exact le_antisymm (side p q h) (side q p (fun x hx => (h x hx).symm))
  · intro h x hx
    rw [below_lower hN p hx,below_lower hN q hx,h]

/-- First strictly later cut, with 1 adjoined as a terminal endpoint. -/
def upper (N : ℕ) (x : ℚ) :=
  (insert 1 ((cuts N).filter (x < ·))).min' (Finset.insert_nonempty ..)

theorem lt_upper (ht : t < 1) :
    t < upper N x ↔ ∀ c ∈ cuts N, x < c → t < c := by
  change t < Finset.min' _ _ ↔ _
  rw [Finset.lt_min'_iff]
  simp [ht]

theorem interval_record (hN : 0 < N) (p q : Point) :
    record p.val N = record q.val N ↔
      lower hN p ≤ q.val ∧ q.val < upper N (lower hN p) := by
  rw [record_iff_sides p.property q.property,lt_upper q.property.2]
  constructor
  · intro sides
    exact ⟨(sides _ (lower_spec hN p).1).mp (lower_spec hN p).2,
      fun c hc lt => lt_of_not_ge (fun h => (not_le.mpr lt)
        ((below_lower hN p hc).mp ((sides c hc).mpr h)))⟩
  · rintro ⟨low,high⟩ c hc
    rw [below_lower hN p hc]
    exact ⟨fun h => h.trans low, fun h => le_of_not_gt (fun lt => (high c hc lt).not_ge h)⟩

theorem cell_bounds (hN : 0 < N) (p : Point) :
    lower hN p ≤ p.val ∧ p.val < upper N (lower hN p) :=
  (interval_record hN p p).mp rfl

theorem upper_le_one (N : ℕ) (x : ℚ) : upper N x ≤ 1 :=
  Finset.min'_le _ 1 (Finset.mem_insert_self ..)

def leftPoint (x : ↥(cuts N)) : Point := ⟨x.val,cuts_phase x.property⟩

theorem realizes_left (hN : 0 < N) (x : ↥(cuts N)) : lower hN (leftPoint x) = x.val :=
  le_antisymm (lower_spec hN _).2 ((below_lower hN _ x.property).mp le_rfl)

/-- Dido tests a candidate against only the tallies she has received. -/
theorem tally_interval (hs : Phase s) (ht : Phase t) (N : ℕ) :
    record s N = record t N ↔ ∀ n, 0 < n → n ≤ N →
      (total s n:ℚ)-harmonic n ≤ t ∧ t < total s n+1-harmonic n := by
  rw [record_iff_counts hs ht]
  apply forall_congr'; intro n
  apply forall_congr'; intro _
  apply forall_congr'; intro _
  change (total s n = ⌊t+harmonic n⌋₊) ↔ _
  rw [eq_comm, Nat.floor_eq_iff (add_nonneg ht.1 (harmonic_nonneg _))]
  constructor <;> rintro ⟨a,b⟩ <;> constructor <;> linarith

/-- Only the initial message may depend on the phase. The horizon is a parameter of the port. -/
def Messages (view : Point → α) (K : ℕ) :=
  ∃ (encode : Point → Fin K) (decode : Fin K → α), ∀ p, decode (encode p) = view p

theorem label_cost {ι : Type} [Fintype ι] (label : Point → ι) (onto : Function.Surjective label)
    (view : Point → α) (classes : ∀ p q, view p = view q ↔ label p = label q) :
    Messages view K ↔ Fintype.card ι ≤ K := by
  classical
  let rep (i : ι) := Classical.choose (onto i)
  have repr (i : ι) : label (rep i) = i := Classical.choose_spec (onto i)
  constructor
  · rintro ⟨encode,decode,ok⟩
    have inj : Function.Injective (fun i => encode (rep i)) := by
      intro i j eq
      have h := congrArg decode eq
      rw [ok,ok] at h
      simpa only [repr] using (classes _ _).mp h
    simpa using Fintype.card_le_of_injective _ inj
  · intro bound
    let ix := Fintype.equivFin ι
    let encode (p : Point) := Fin.castLE bound (ix (label p))
    let decode (m : Fin K) :=
      if h : m.val < Fintype.card ι then view (rep (ix.symm ⟨m.val,h⟩)) else view ⟨0,by norm_num [Phase]⟩
    refine ⟨encode,decode,?_⟩
    intro p
    have lt : (encode p).val < Fintype.card ι := (ix (label p)).isLt
    simp only [decode,dif_pos lt]
    apply (classes _ _).mpr
    rw [repr]
    exact ix.symm_apply_apply _

theorem ordinary_cost (hN : 0 < N) (K : ℕ) :
    Messages (fun p => record p.val N) K ↔ N ≤ K := by
  let label (p : Point) : ↥(cuts N) := ⟨lower hN p,(lower_spec hN p).1⟩
  have onto : Function.Surjective label := fun x => ⟨leftPoint x,Subtype.ext (realizes_left hN x)⟩
  have h := label_cost (K := K) label onto (fun p => record p.val N)
    (fun p q => (ordinary_label hN p q).trans ⟨fun h => Subtype.ext h,fun h => congrArg Subtype.val h⟩)
  simpa [cuts_card] using h

theorem empty_record (p q : Point) : record p.val 0 = record q.val 0 := rfl

theorem empty_cost (K : ℕ) : Messages (fun p => record p.val 0) K ↔ 1 ≤ K := by
  let label (_ : Point) := Unit.unit
  have onto : Function.Surjective label := fun _ => ⟨⟨0,by norm_num [Phase]⟩,rfl⟩
  simpa using label_cost (K := K) label onto (fun p => record p.val 0)
    (fun _ _ => ⟨fun _ => rfl,fun _ => rfl⟩)

theorem ordinary_phase_bits (hN : 0 < N) (b : ℕ) :
    Messages (fun p => record p.val N) (2^b) ↔ N ≤ 2^b := ordinary_cost hN _

theorem next_cut_fresh (N : ℕ) : cut (N+1) ∉ cuts N := by
  intro h
  obtain ⟨i,hi,hn,eq⟩ := mem_cuts.mp h
  have := cut_injective hi (Nat.succ_pos _) eq
  omega

theorem next_split (p q : Point) (N : ℕ) :
    record p.val (N+1) = record q.val (N+1) ↔
    record p.val N = record q.val N ∧ (cut (N+1) ≤ p.val ↔ cut (N+1) ≤ q.val) := by
  rw [record_iff_counts p.property q.property,through_succ,← record_iff_counts p.property q.property,
    same_side p.property q.property]

theorem split_cell (hN : 0 < N) :
    let p : Point := ⟨cut (N+1), cut_phase _⟩
    lower hN p < p.val ∧ p.val < upper N (lower hN p) := by
  intro p
  obtain ⟨lo,hi⟩ := cell_bounds hN p
  exact ⟨lt_of_le_of_ne lo (fun eq => next_cut_fresh N (show p.val ∈ cuts N by rw [← eq]; exact (lower_spec hN p).1)),hi⟩

end Widdershins.Continuation
