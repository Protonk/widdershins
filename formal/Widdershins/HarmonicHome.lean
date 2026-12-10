import Widdershins.HarmonicCells

namespace Widdershins.Continuation
open Wheel

theorem home_iff_cut (hs : Phase s) (n : ℕ) : current s n = 0 ↔ s = cut n := by
  constructor
  · intro zero
    unfold current at zero
    have ceiling : ⌈harmonic n⌉ = (total s n:ℤ) := by
      apply Int.ceil_eq_iff.mpr
      push_cast
      constructor <;> linarith [hs.1,hs.2]
    unfold cut; rw [ceiling]; push_cast; linarith
  · rintro rfl
    have eq := threshold hs n
    rw [if_pos le_rfl] at eq
    have rat : (total (cut n) n:ℚ) = (⌈harmonic n⌉:ℤ) := by exact_mod_cast eq
    unfold current; rw [rat]; unfold cut; ring

theorem home_iff_integer (hs : Phase s) (n : ℕ) :
    current s n = 0 ↔ ∃ z : ℤ, s + harmonic n = z := by
  constructor
  · intro h; refine ⟨total s n,?_⟩
    unfold current at h; push_cast; linarith
  · rintro ⟨z,h⟩
    have eq := Int.natCast_floor_eq_floor (add_nonneg hs.1 (harmonic_nonneg n))
    rw [h,Int.floor_intCast] at eq
    unfold current total; rw [h]; norm_cast; omega

theorem certificate (hs : Phase s) (h : current s n = 0) :
    s = (total s n:ℚ)-harmonic n ∧ s = cut n := by
  refine ⟨?_,(home_iff_cut hs n).mp h⟩
  unfold current at h; linarith

def homeRecord (s : ℚ) (N : ℕ) := (audit s N).map enriched

/-- Project any admitted execution onto either delivered port. -/
theorem delivered_views (hs : Phase s) (run : Requests j s (schedule N) a k t) :
    a.map ordinary = record s N ∧ a.map enriched = homeRecord s N ∧
    k = j + total s N ∧ t = current s N := by
  obtain ⟨rfl,rfl,rfl⟩ := actual_audit hs run
  exact ⟨rfl,rfl,rfl,rfl⟩

theorem homeRecord_succ (s : ℚ) (n : ℕ) :
    homeRecord s (n+1) = homeRecord s n ++
      [homeWord (increment s n) (decide (current s (n+1) = 0))] := by
  simp [homeRecord,audit,enriched,homeWord,word]

theorem first_responses (hs : Phase s) :
    record s 1 = [word 1] ∧ homeRecord s 1 = [homeWord 1 (decide (s = 0))] := by
  have eq := threshold hs 1
  rw [cut_one,if_pos hs.1,show ⌈harmonic 1⌉ = 1 by decide +kernel] at eq
  have count : total s 1 = 1 := by exact_mod_cast eq
  have one : increment s 0 = 1 := by change total s 1 - total s 0 = 1; rw [count,initial_count hs]
  have home := (home_iff_cut hs 1).trans (by rw [cut_one])
  rw [record_succ,homeRecord_succ,one]
  simp [record,homeRecord,audit,home]

private theorem same_home_word :
    homeWord q (decide (x = (0:ℚ))) = homeWord k (decide (y = (0:ℚ))) ↔
    word q = word k ∧ (x = 0 ↔ y = 0) := by
  constructor
  · intro h
    obtain ⟨rfl,flags⟩ := home_word_eq h
    exact ⟨rfl,by simpa using (Bool.eq_iff_iff.mp flags)⟩
  · rintro ⟨h,iff⟩
    rw [word_injective h]
    simp [iff]

theorem home_record_data (hs : Phase s) (ht : Phase t) (N : ℕ) :
    homeRecord s N = homeRecord t N ↔
    record s N = record t N ∧ ∀ n, 0 < n → n ≤ N → (s = cut n ↔ t = cut n) := by
  induction N with
  | zero => exact ⟨fun _ => ⟨rfl,fun n hp hn => by omega⟩,fun _ => rfl⟩
  | succ n ih =>
    rw [homeRecord_succ,homeRecord_succ,record_succ,record_succ,
      List.append_singleton_inj,List.append_singleton_inj,ih,same_home_word,
      home_iff_cut hs,home_iff_cut ht,through_succ]
    tauto

theorem home_label (hN : 0 < N) (p q : Point) :
    homeRecord p.val N = homeRecord q.val N ↔
    lower hN p = lower hN q ∧ (p.val = lower hN p ↔ q.val = lower hN q) := by
  rw [home_record_data p.property q.property,ordinary_label hN]
  have located (a : Point) {x : ℚ} (hx : x ∈ cuts N) (eq : a.val = x) : lower hN a = x :=
    le_antisymm ((lower_spec hN a).2.trans_eq eq) ((below_lower hN a hx).mp eq.ge)
  constructor
  · rintro ⟨cell,flags⟩
    obtain ⟨i,hi,hn,eq⟩ := mem_cuts.mp (lower_spec hN p).1
    have test := flags i hi hn
    refine ⟨cell,?_⟩
    rw [← cell,← eq]; exact test
  · rintro ⟨cell,boundary⟩
    refine ⟨cell,?_⟩
    intro n hp hn
    have h := mem_cuts.mpr ⟨n,hp,hn,rfl⟩
    constructor
    · intro eq
      have l := located p h eq
      exact ((boundary.mp (eq.trans l.symm)).trans cell.symm).trans l
    · intro eq
      have l := located q h eq
      exact ((boundary.mpr (eq.trans l.symm)).trans cell).trans l

theorem home_cell (hN : 0 < N) (p q : Point) :
    homeRecord p.val N = homeRecord q.val N ↔
      if p.val = lower hN p then q.val = p.val else
        lower hN p < q.val ∧ q.val < upper N (lower hN p) := by
  split <;> rename_i boundary
  · constructor
    · intro h
      obtain ⟨same,flag⟩ := (home_label hN p q).mp h
      exact ((flag.mp boundary).trans same.symm).trans boundary.symm
    · intro eq; rw [eq]
  · constructor
    · intro h
      obtain ⟨same,flag⟩ := (home_label hN p q).mp h
      obtain ⟨lo,hi⟩ := (interval_record hN p q).mp ((ordinary_label hN p q).mpr same)
      exact ⟨lt_of_le_of_ne lo (fun eq => boundary (flag.mpr (eq.symm.trans same))),hi⟩
    · rintro ⟨lo,hi⟩
      have eq := (ordinary_label hN p q).mp ((interval_record hN p q).mpr ⟨lo.le,hi⟩)
      exact (home_label hN p q).mpr ⟨eq,iff_of_false boundary (fun h => lo.ne (eq.trans h.symm))⟩

theorem midpoint_in_cell (hN : 0 < N) (x : ↥(cuts N)) :
    let m := (x.val+upper N x.val)/2
    x.val < m ∧ m < upper N x.val ∧ Phase m := by
  have gap := (cell_bounds hN (leftPoint x)).2
  rw [realizes_left] at gap
  change x.val < upper N x.val at gap
  have nonneg := (cuts_phase x.property).1
  have unit := upper_le_one N x.val
  dsimp only
  refine ⟨by linarith,by linarith,by constructor <;> linarith⟩

theorem home_cost (hN : 0 < N) (K : ℕ) :
    Messages (fun p => homeRecord p.val N) K ↔ 2*N ≤ K := by
  let label (p : Point) : ↥(cuts N) × Bool :=
    (⟨lower hN p,(lower_spec hN p).1⟩,decide (p.val = lower hN p))
  have onto : Function.Surjective label := by
    rintro ⟨x,b⟩
    cases b with
    | true =>
      refine ⟨leftPoint x,Prod.ext (Subtype.ext (realizes_left hN x)) ?_⟩
      change decide (_ = lower hN (leftPoint x)) = true
      rw [realizes_left]; exact decide_eq_true rfl
    | false =>
      obtain ⟨l,r,valid⟩ := midpoint_in_cell hN x
      let p : Point := ⟨_,valid⟩
      have ordinaryEq : record (leftPoint x).val N = record p.val N := by
        apply (interval_record hN _ _).mpr
        rw [realizes_left]; exact ⟨l.le,r⟩
      have lo := (ordinary_label hN _ _).mp ordinaryEq
      rw [realizes_left] at lo
      refine ⟨p,Prod.ext (Subtype.ext lo.symm) ?_⟩
      change decide (p.val = lower hN p) = false
      rw [← lo]; exact decide_eq_false (ne_of_gt l)
  have classes (p q : Point) : homeRecord p.val N = homeRecord q.val N ↔ label p = label q := by
    rw [home_label hN,Prod.ext_iff]
    apply and_congr
    · exact ⟨fun h => Subtype.ext h,fun h => congrArg Subtype.val h⟩
    · change (_ ↔ _) ↔ decide _ = decide _
      rw [Bool.eq_iff_iff]
      simp only [decide_eq_true_eq]
  simpa [cuts_card,Nat.mul_comm] using label_cost (K := K) label onto _ classes

theorem home_phase_bits (hN : 0 < N) (b : ℕ) :
    Messages (fun p => homeRecord p.val N) (2^b) ↔ 2*N ≤ 2^b := home_cost hN _

/-- Uniqueness among all legal initial phases under the indicated public record. -/
def Identifies (view : Point → α) (p : Point) := ∀ q, view p = view q → p = q

theorem ordinary_never_identifies (N : ℕ) (p : Point) :
    ¬ Identifies (fun q => record q.val N) p := by
  cases N with
  | zero =>
    intro unique
    have h0 := unique ⟨0,by norm_num [Phase]⟩ rfl
    have h1 := unique ⟨1/2,by norm_num [Phase]⟩ rfl
    have v := congrArg Subtype.val (h0.symm.trans h1)
    norm_num at v
  | succ n =>
    let h := Nat.succ_pos n
    let u := upper (n+1) (lower h p)
    have gap : p.val < u := (cell_bounds h p).2
    have cap : u ≤ 1 := upper_le_one ..
    let q : Point := ⟨(p.val+u)/2, by constructor <;> linarith [p.property.1]⟩
    intro unique
    have eq := unique q ((interval_record h p q).mpr ⟨(lower_spec h p).2.trans (by dsimp [q]; linarith),
      by change (p.val+u)/2 < u; linarith⟩)
    have : p.val = (p.val+u)/2 := congrArg Subtype.val eq
    linarith

theorem exact_iff_cut (hN : 0 < N) (p : Point) :
    Identifies (fun q => homeRecord q.val N) p ↔ p.val ∈ cuts N := by
  constructor
  · intro unique
    by_contra miss
    have lowerLt : lower hN p < p.val := lt_of_le_of_ne (lower_spec hN p).2
      (fun eq => miss (eq ▸ (lower_spec hN p).1))
    let m := (lower hN p+p.val)/2
    have between : lower hN p < m ∧ m < p.val := by dsimp [m]; constructor <;> linarith
    let q : Point := ⟨m,⟨(cuts_phase (lower_spec hN p).1).1.trans between.1.le,
      between.2.trans p.property.2⟩⟩
    have ordinaryEq := (interval_record hN p q).mpr ⟨between.1.le,between.2.trans (cell_bounds hN p).2⟩
    have same := (ordinary_label hN p q).mp ordinaryEq
    have bit : p.val = lower hN p ↔ q.val = lower hN q := by
      rw [← same]; exact iff_of_false lowerLt.ne' between.1.ne'
    have eq := congrArg Subtype.val (unique q ((home_label hN p q).mpr ⟨same,bit⟩))
    exact between.2.ne eq.symm
  · intro mem q eq
    obtain ⟨n,hp,hn,event⟩ := mem_cuts.mp mem
    exact Subtype.ext (event.symm.trans (((home_record_data p.property q.property N).mp eq).2 n hp hn |>.mp event.symm).symm)

theorem exact_iff_cut_all (N : ℕ) (p : Point) :
    Identifies (fun q => homeRecord q.val N) p ↔ p.val ∈ cuts N := by
  cases N with
  | zero =>
    simp only [cuts,Finset.range_zero,Finset.image_empty,Finset.notMem_empty,iff_false]
    exact fun h => ordinary_never_identifies 0 p (fun q _ => h q rfl)
  | succ n => exact exact_iff_cut (Nat.succ_pos _) p

theorem harmonic_den_even (hn : 2 ≤ n) : Even (harmonic n).den := by
  by_contra notEven
  have bad := interval_odd_multiplier_nonintegral (n := 0) hn (Nat.not_even_iff_odd.mp notEven) (harmonic n).num
  simp only [harmonic_zero,sub_zero] at bad
  have repr := (harmonic n).num_div_den
  have nz : ((harmonic n).den:ℚ) ≠ 0 := Nat.cast_ne_zero.mpr (harmonic n).den_ne_zero
  exact bad (by rw [mul_comm]; exact ((div_eq_iff nz).mp repr).symm)

theorem third_never_home (n : ℕ) (hn : 0 < n) : current (1/3) n ≠ 0 := by
  by_cases h : n = 1
  · subst n; decide +kernel
  · intro home
    obtain ⟨z,eq⟩ := (home_iff_integer (s := 1/3) (by norm_num [Phase]) n).mp home
    have bad := interval_odd_multiplier_nonintegral (n := 0) (by omega : 0+2 ≤ n)
      (show Odd (3:ℕ) from ⟨1,rfl⟩) (3*z-1)
    apply bad; simp only [harmonic_zero,sub_zero]; push_cast; norm_num at eq ⊢; linarith

end Widdershins.Continuation
