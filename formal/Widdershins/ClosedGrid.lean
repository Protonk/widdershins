import Widdershins.ClosedHarmonic

namespace Widdershins.Continuation
open Wheel

def denominator (N : ℕ) := (Finset.Ioc 0 N).lcm id
def mesh (N : ℕ) := 2 * denominator N
def OnGrid (D : ℕ) (x : ℚ) := ∃ z : ℤ, (D:ℚ)*x=z

theorem denominator_pos (N : ℕ) : 0 < denominator N := Nat.pos_of_ne_zero
  (Finset.lcm_ne_zero_iff.mpr (fun _ hi => (Finset.mem_Ioc.mp hi).1.ne'))

theorem cut_on_grid {n N : ℕ} (hn : n ≤ N) : OnGrid (denominator N) (cut n) := by
  have scaled (i : ℕ) (hi : i ≤ N) : OnGrid (denominator N) (harmonic i) := by
    induction i with
    | zero => exact ⟨0,by simp⟩
    | succ i ih =>
      obtain ⟨z,hz⟩ := ih (by omega)
      have dvd : i+1 ∣ denominator N := Finset.dvd_lcm (Finset.mem_Ioc.mpr ⟨by omega,hi⟩)
      have eq : (denominator N : ℚ) * (↑(i+1) : ℚ)⁻¹ = (denominator N/(i+1) : ℕ) := by
        rw [← div_eq_mul_inv,div_eq_iff (by positivity)]
        exact_mod_cast (Nat.div_mul_cancel dvd).symm
      refine ⟨z+↑(denominator N/(i+1)),?_⟩
      rw [harmonic_succ,mul_add,hz,eq]; push_cast; rfl
  obtain ⟨z,hz⟩ := scaled n hn
  refine ⟨(denominator N : ℤ)*⌈harmonic n⌉-z,?_⟩
  unfold cut; push_cast; rw [mul_sub,hz]

theorem mesh_representatives (x : ↥(cuts N)) :
    OnGrid (mesh N) x.val ∧ OnGrid (mesh N) ((x.val+upper N x.val)/2) := by
  have at_cut {c : ℚ} (hc : c ∈ cuts N) : OnGrid (denominator N) c := by
    obtain ⟨n,_,hn,rfl⟩ := mem_cuts.mp hc
    exact cut_on_grid hn
  obtain ⟨z,hz⟩ := at_cut x.property
  have endpoint : OnGrid (denominator N) (upper N x.val) := by
    have hu : upper N x.val ∈ insert 1 ((cuts N).filter (x.val < ·)) := Finset.min'_mem ..
    rcases Finset.mem_insert.mp hu with eq|inCuts
    · exact ⟨denominator N,by simp [eq]⟩
    · exact at_cut (Finset.mem_filter.mp inCuts).1
  obtain ⟨w,hw⟩ := endpoint
  constructor
  · refine ⟨2*z,?_⟩
    unfold mesh; push_cast; rw [mul_assoc,hz]
  · refine ⟨z+w,?_⟩
    unfold mesh; push_cast; rw [← hz,← hw]; ring

def gridPoint (hD : 0 < D) (a : Fin D) : Point := representative hD a 0 (by norm_num [Phase])

theorem realize_grid (hD : 0 < D) (p : Point) (hp : OnGrid D p.val) :
    ∃ a : Fin D, gridPoint hD a = p := by
  obtain ⟨z,hz⟩ := hp
  have pos : (0:ℚ) < D := Nat.cast_pos.mpr hD
  have nonneg : (0:ℤ) ≤ z := by exact_mod_cast hz ▸ mul_nonneg pos.le p.property.1
  lift z to ℕ using nonneg with a
  have lt : (a:ℚ) < D := by push_cast at hz; linarith [mul_lt_mul_of_pos_left p.property.2 pos]
  refine ⟨⟨a,by exact_mod_cast lt⟩,Subtype.ext ?_⟩
  change ((a:ℚ)+0)/D=p.val
  rw [add_zero,div_eq_iff (ne_of_gt pos),mul_comm]; exact_mod_cast hz.symm

theorem grid_covers (hN : 0 < N) (p : Point) :
    let hD : 0 < mesh N := Nat.mul_pos (by decide) (denominator_pos _)
    ∃ a : Fin (mesh N), homeRecord (gridPoint hD a).val N = homeRecord p.val N := by
  intro hD
  let x : ↥(cuts N) := ⟨lower hN p,(lower_spec hN p).1⟩
  obtain ⟨onLeft,onMid⟩ := mesh_representatives x
  by_cases eq : p.val = lower hN p
  · have on : OnGrid (mesh N) p.val := by rwa [eq]
    obtain ⟨a,rfl⟩ := realize_grid hD p on
    exact ⟨a,rfl⟩
  · obtain ⟨lo,hi,valid⟩ := midpoint_in_cell hN x
    let mid : Point := ⟨_,valid⟩
    obtain ⟨a,rep⟩ := realize_grid hD mid onMid
    refine ⟨a,?_⟩
    rw [rep,eq_comm,home_cell hN,if_neg eq]
    exact ⟨lo,hi⟩

private theorem count_image {D n : ℕ} {β : Type} [DecidableEq β] (points : Fin D → Point)
    (view : Point → α) (wire : Point → β)
    (same : ∀ p q, wire p = wire q ↔ view p = view q)
    (cover : ∀ p, ∃ a, view (points a) = view p)
    (cost : ∀ k, Messages view k ↔ n ≤ k) :
    (Finset.univ.image (fun a => wire (points a))).card = n := by
  classical
  let S := Finset.univ.image (fun a => wire (points a))
  have mem (p : Point) : wire p ∈ S := by
    obtain ⟨a,rep⟩ := cover p
    exact Finset.mem_image.mpr ⟨a,Finset.mem_univ _,(same ..).mpr rep⟩
  let label (p : Point) : ↥S := ⟨wire p,mem p⟩
  have onto : Function.Surjective label := by
    intro i
    obtain ⟨a,_,eq⟩ := Finset.mem_image.mp i.property
    exact ⟨points a,Subtype.ext eq⟩
  have minimal (k : ℕ) : Messages view k ↔ S.card ≤ k := by
    simpa using label_cost (K := k) label onto view (fun p q =>
      (same p q).symm.trans ⟨fun eq => Subtype.ext eq, fun eq => congrArg Subtype.val eq⟩)
  exact le_antisymm ((minimal n).mp ((cost n).mpr le_rfl))
    ((cost S.card).mp ((minimal S.card).mpr le_rfl))

/-- Support size of the closed sum, counting distinct ordered, delivered records. -/
theorem closed_grid_counts (hN : 0 < N) :
    let pt := gridPoint (D := mesh N) (Nat.mul_pos (by decide) (denominator_pos _))
    (Finset.univ.image (fun a => (heard ordinary (pt a).val (shortened N)).flatten)).card = N ∧
    (Finset.univ.image (fun a => (heard enriched (pt a).val (shortened N)).flatten)).card = 2*N := by
  intro pt
  constructor
  · apply count_image pt (fun p => record p.val N) (fun p => (heard ordinary p.val (shortened N)).flatten)
    · intro p q
      rw [parsed_eq_iff (parsed_ordinary ..) (parsed_ordinary ..)]
      exact (shortened_partitions p.property q.property hN).1
    · intro p
      obtain ⟨a,h⟩ := grid_covers hN p
      exact ⟨a,((home_record_data (pt a).property p.property N).mp h).1⟩
    · exact ordinary_cost hN
  · apply count_image pt (fun p => homeRecord p.val N) (fun p => (heard enriched p.val (shortened N)).flatten)
    · intro p q
      rw [parsed_eq_iff (parsed_enhanced ..) (parsed_enhanced ..)]
      exact (shortened_partitions p.property q.property hN).2
    · exact grid_covers hN
    · exact home_cost hN

end Widdershins.Continuation
