import Widdershins.Closure

namespace Widdershins.Continuation
open Wheel

theorem schedule_sum (N : ℕ) : (schedule N).sum = harmonic N := by
  induction N with
  | zero => simp [schedule]
  | succ n ih => simp [schedule,List.sum_append,ih,harmonic_succ]

theorem schedule_legal (N : ℕ) : Legal (schedule N) := by
  induction N with
  | zero => simp [Legal,schedule]
  | succ n ih =>
    intro u hu
    rcases List.mem_append.mp hu with old|last
    · exact ih u old
    · rw [List.mem_singleton.mp last]; positivity

theorem harmonic_walk (hs : Phase s) (N : ℕ) : walk s (schedule N) = audit s N := by
  obtain ⟨_,_,p⟩ := walk_run hs (schedule_legal N) 0
  exact (actual_audit hs p).1

/-- The same rational is a possible departure and a universally restoring instruction. -/
theorem two_uses (hs : Phase s) (N : ℕ) :
    (s = cut N ↔ current s N = 0) ∧ harmonic N + cut N = ⌈harmonic N⌉₊ :=
  ⟨(home_iff_cut hs N).symm,closing_sum (harmonic_nonneg N)⟩

def closedSchedule (N : ℕ) := schedule N ++ [cut N]
def shortened (N : ℕ) := (schedule N).tail ++ [cut N]

theorem full_close (hs : Phase s) (N : ℕ) :
    walk s (closedSchedule N) = audit s N ++
      [(word (⌈harmonic N⌉₊ - tally (record s N)),s)] := by
  simpa [closedSchedule,record,harmonic_walk hs,schedule_sum,closing,cut] using
    close_account hs (schedule_legal N)

theorem unit_at_front (hN : 0 < N) : schedule N = 1 :: (schedule N).tail := by
  cases N with
  | zero => omega
  | succ n =>
    induction n with
    | zero => decide +kernel
    | succ n ih =>
      change schedule (n+1) ++ [_] = 1 :: (schedule (n+1) ++ [_]).tail
      rw [ih (by omega)]; rfl

theorem unit_run (hs : Phase s) : arrival s 1 = (word 1,s) ∧ remainder s 1 = s := by
  have q : returns s 1 = 1 := (Nat.floor_eq_iff (by linarith [hs.1] : 0 ≤ s+1)).mpr
    ⟨by push_cast; linarith [hs.1],by push_cast; linarith [hs.2]⟩
  simp [arrival,remainder,q]

theorem unit_split (hs : Phase s) (hN : 0 < N) :
    walk s (closedSchedule N) = (word 1,s) :: walk s (shortened N) := by
  unfold closedSchedule
  rw [unit_at_front hN,List.cons_append,walk,(unit_run hs).1,(unit_run hs).2]; rfl

theorem parsed_cut (hs : Phase s) (n : ℕ) :
    frame HomeEvent.tick 0 (heard enriched s (schedule (n+1))).flatten =
      homeRecord s n ++ [homeWord (increment s n) (decide (s = cut (n+1)))] := by
  rw [parsed_enhanced,heard,harmonic_walk hs,← homeRecord,homeRecord_succ]
  simp only [home_iff_cut hs]

/-- The predictor receives the public framed words and the announced horizon. -/
def predictClose (N : ℕ) (ws : List (List HomeEvent)) :=
  homeWord (⌈harmonic N⌉₊ - tally (ws.map (List.map eraseHome)))
    (decide (ws.head? = some (homeWord 1 true)))

theorem parsed_prediction (hs : Phase s) (hN : 0 < N) :
    let ws := frame HomeEvent.tick 0 (heard enriched s (schedule N)).flatten
    frame HomeEvent.tick 0 (heard enriched s (closedSchedule N)).flatten = ws ++ [predictClose N ws] := by
  simp only [parsed_enhanced,predictClose,erase_heard]
  have first : (heard enriched s (schedule N)).head? = some (homeWord 1 (decide (s=0))) := by
    rw [unit_at_front hN,heard,walk,(unit_run hs).1]
    simp [enriched,word,homeWord]
  rw [first]
  have bit : decide (some (homeWord 1 (decide (s=0))) = some (homeWord 1 true)) = decide (s=0) := by
    by_cases h : s=0 <;> simp [h,homeWord]
  rw [bit]
  simpa [schedule_sum,closedSchedule,closing,cut] using enhanced_close hs (schedule_legal N)

theorem closed_partitions (hs : Phase s) (ht : Phase t) (hN : 0 < N) :
    (heard ordinary s (closedSchedule N) = heard ordinary t (closedSchedule N) ↔
      record s N = record t N) ∧
    (heard enriched s (closedSchedule N) = heard enriched t (closedSchedule N) ↔
      homeRecord s N = homeRecord t N) := by
  have ordinary := ordinary_close_iff hs ht (schedule_legal N)
  have stronger := enhanced_close_iff hs ht (schedule_legal N)
  simp only [heard,schedule_sum,closing,harmonic_walk hs,harmonic_walk ht] at ordinary stronger
  refine ⟨ordinary,stronger.trans ⟨And.left,fun h => ⟨h,?_⟩⟩⟩
  simpa only [cut_one] using (home_record_data hs ht N |>.mp h).2 1 (by decide) hN

private theorem tail_reply (hs : Phase s) (hN : 0 < N) :
    walk s (shortened N) = walk s (schedule N).tail ++
      [(word (⌈harmonic N⌉₊ - tally (record s N)),s)] := by
  have eq := (unit_split hs hN).symm.trans (full_close hs N)
  rw [← harmonic_walk hs N] at eq
  conv at eq => rhs; lhs; arg 2; rw [unit_at_front hN]
  rw [walk,(unit_run hs).1,(unit_run hs).2,List.cons_append] at eq
  exact (List.cons.inj eq).2

theorem shortened_partitions (hs : Phase s) (ht : Phase t) (hN : 0 < N) :
    (heard ordinary s (shortened N) = heard ordinary t (shortened N) ↔ record s N = record t N) ∧
    (heard enriched s (shortened N) = heard enriched t (shortened N) ↔
      homeRecord s N = homeRecord t N) := by
  obtain ⟨ord,enh⟩ := closed_partitions hs ht hN
  simp only [heard,unit_split hs hN,unit_split ht hN,List.map_cons,List.cons.injEq] at ord enh
  refine ⟨(and_iff_right rfl).symm.trans ord,?_⟩
  constructor
  · intro h
    apply enh.mp
    refine ⟨?_,h⟩
    have last := h
    simp only [heard,tail_reply hs hN,tail_reply ht hN,List.map_append,List.map_singleton,
      List.append_singleton_inj] at last
    have flag : decide (s=0) = decide (t=0) := (home_word_eq (by
      simpa [enriched,homeWord,word] using last.2 :
        homeWord _ (decide (s=0)) = homeWord _ (decide (t=0)))).2
    simp [enriched,flag]
  · exact fun h => (enh.mpr h).2

theorem shortened_wires (hs : Phase s) (ht : Phase t) (hN : 0 < N) :
    ((heard ordinary s (shortened N)).flatten = (heard ordinary t (shortened N)).flatten ↔
      (record s N).flatten = (record t N).flatten) ∧
    ((heard enriched s (shortened N)).flatten = (heard enriched t (shortened N)).flatten ↔
      (homeRecord s N).flatten = (homeRecord t N).flatten) := by
  rw [parsed_eq_iff (parsed_ordinary ..) (parsed_ordinary ..),
    parsed_eq_iff (parsed_enhanced ..) (parsed_enhanced ..),
    wire_iff_totals hs ht,← record_iff_counts hs ht,wire_iff_home_record]
  exact shortened_partitions hs ht hN

theorem closed_identification (p : Point) (hN : 0 < N) :
    Identifies (fun q => (heard enriched q.val (closedSchedule N)).flatten) p ↔ p.val ∈ cuts N := by
  rw [← exact_iff_cut_all N p]
  unfold Identifies
  apply forall_congr'; intro q
  rw [parsed_eq_iff (parsed_enhanced ..) (parsed_enhanced ..),
    (closed_partitions p.property q.property hN).2]

def third : Point := ⟨1/3,by norm_num [Phase]⟩

theorem third_closed_interval (hN : 0 < N) (q : Point) :
    (heard enriched third.val (closedSchedule N)).flatten =
      (heard enriched q.val (closedSchedule N)).flatten ↔
    lower hN third < q.val ∧ q.val < upper N (lower hN third) := by
  have away : third.val ≠ lower hN third := by
    intro eq
    obtain ⟨i,hp,_,hit⟩ := mem_cuts.mp (lower_spec hN third).1
    exact third_never_home i hp ((home_iff_cut third.property i).mpr (eq.trans hit.symm))
  rw [parsed_eq_iff (parsed_enhanced ..) (parsed_enhanced ..),
    (closed_partitions third.property q.property hN).2,home_cell hN,if_neg away]

theorem third_closed_rival (hN : 0 < N) :
    ∃ q : Point, third.val < q.val ∧ (heard enriched third.val (closedSchedule N)).flatten =
      (heard enriched q.val (closedSchedule N)).flatten := by
  let u := upper N (lower hN third)
  obtain ⟨lo,hi⟩ := (third_closed_interval hN third).mp rfl
  change third.val < u at hi
  have cap : u ≤ 1 := upper_le_one ..
  let q : Point := ⟨(third.val+u)/2,⟨by linarith [third.property.1],by linarith⟩⟩
  have mid : q.val = (third.val+u)/2 := rfl
  exact ⟨q,by linarith,(third_closed_interval hN q).mpr ⟨by linarith,by change q.val < u; linarith⟩⟩

theorem shortened_length (hN : 0 < N) : (shortened N).sum = ((⌈harmonic N⌉₊ - 1 : ℕ) : ℚ) := by
  have tail := schedule_sum N
  conv at tail => lhs; arg 1; rw [unit_at_front hN]
  rw [List.sum_cons] at tail
  have legal : Legal (schedule N).tail := by
    intro u hu; exact schedule_legal N u (List.mem_of_mem_tail hu)
  have nonneg := legal_sum legal
  have len := closing_sum (harmonic_nonneg N)
  have one : 1 ≤ ⌈harmonic N⌉₊ := by
    have := Nat.le_ceil (harmonic N)
    exact_mod_cast (show (1:ℚ) ≤ ⌈harmonic N⌉₊ by linarith)
  simp only [shortened,List.sum_append,List.sum_singleton,Nat.cast_sub one,Nat.cast_one]
  change harmonic N + cut N = _ at len
  linarith

theorem shortened_restores (hs : Phase s) (hN : 0 < N)
    (run : Requests j s (shortened N) a k f) : k = j + (⌈harmonic N⌉₊-1) ∧ f = s :=
  run.integer_lap hs (shortened_length hN)

theorem triangle_collision :
    shortened 1 = [0] ∧ shortened 3 = [1/2,1/3,1/6] ∧
    heard enriched (1/4) (shortened 3) = [homeWord 0 false,homeWord 1 false,homeWord 0 false] ∧
    heard enriched (1/3) (shortened 3) = heard enriched (1/4) (shortened 3) := by decide +kernel

end Widdershins.Continuation
