import Widdershins.HarmonicWire

namespace Widdershins.Continuation
open Wheel

def Legal (us : List ℚ) := ∀ u ∈ us, 0 ≤ u

def walk (s : ℚ) : List ℚ → List Arrival
  | [] => []
  | u :: us => arrival s u :: walk (remainder s u) us

def closing (U : ℚ) : ℚ := ⌈U⌉ - U

theorem closing_phase (U : ℚ) : Phase (closing U) :=
  ⟨sub_nonneg.mpr (Int.le_ceil U), sub_lt_iff_lt_add'.mpr (Int.ceil_lt_add_one U)⟩

theorem walk_run (hs : Phase s) (legal : Legal us) (j : ℕ) :
    ∃ k f, Requests j s us (walk s us) k f := by
  induction us generalizing j s with
  | nil => exact ⟨_, _, .nil⟩
  | cons u us ih =>
    obtain ⟨hu, tail⟩ := List.forall_mem_cons.mp legal
    obtain ⟨valid, leg⟩ := completion j hs hu
    obtain ⟨k, f, rest⟩ := ih valid tail (j + returns s u)
    exact ⟨k, f, .cons hu leg rest⟩

def tally (ws : List (List Event)) := ws.flatten.count .tick

@[simp] theorem tally_cons (q : ℕ) (ws : List (List Event)) :
    tally (word q :: ws) = q + tally ws := by simp [tally, word]

theorem Requests.balance (hs : Phase s) (run : Requests j s us a k f) :
    let T := tally (a.map ordinary)
    Phase f ∧ k = j + T ∧ f + T = s + us.sum := by
  induction run with
  | nil => simpa [tally] using hs
  | cons hu leg _ ih =>
    obtain ⟨rfl,rfl,rfl⟩ := completed_request hs hu leg
    obtain ⟨valid,count,dist⟩ := ih (completion 0 hs hu).1
    simp only [List.map_cons, ordinary, tally_cons, List.sum_cons, Nat.cast_add]
    exact ⟨valid, by omega, by unfold remainder at dist; linarith⟩

theorem Requests.integer_lap {m : ℕ} (hs : Phase s) (run : Requests j s us a k f)
    (len : us.sum = (m : ℚ)) : k = j+m ∧ f=s := by
  obtain ⟨hf,count,bal⟩ := run.balance hs
  rw [len] at bal
  have total : ⌊s+(m:ℚ)⌋₊ = tally (a.map ordinary) :=
    (Nat.floor_eq_iff (add_nonneg hs.1 (Nat.cast_nonneg m))).mpr ⟨by linarith [hf.1],by linarith [hf.2]⟩
  have whole : ⌊s+(m:ℚ)⌋₊ = m :=
    (Nat.floor_eq_iff (add_nonneg hs.1 (Nat.cast_nonneg m))).mpr ⟨by linarith [hs.1],by linarith [hs.2]⟩
  rw [← total,whole] at count bal
  exact ⟨count,by linarith⟩

theorem legal_sum (h : Legal us) : 0 ≤ us.sum := List.sum_nonneg h

theorem closing_sum (h : 0 ≤ U) : U + closing U = ⌈U⌉₊ := by
  unfold closing
  rw [← Int.natCast_ceil_eq_ceil h]
  push_cast
  ring

/-- Completed requests, including the last acknowledgement, have quiescent endpoints. -/
theorem Requests.close (hs : Phase s) (legal : Legal us) (run : Requests j s us a k f) :
    let m := ⌈us.sum⌉₊
    let T := tally (a.map ordinary)
    Requests j s (us ++ [closing us.sum]) (a ++ [(word (m-T), s)]) (j+m) s := by
  let T := tally (a.map ordinary)
  let m := ⌈us.sum⌉₊
  have ⟨hf, count, bal⟩ := run.balance hs
  have hm : us.sum + closing us.sum = m := closing_sum (legal_sum legal)
  have lt : (T:ℚ) < m + 1 := by dsimp [T]; linarith [hs.2, hf.1, (closing_phase us.sum).1]
  have bound : T ≤ m := by exact Nat.le_of_lt_succ (by exact_mod_cast lt)
  have sub := Nat.cast_sub (R := ℚ) bound
  have pos := (closing_phase us.sum).1
  have crossed : returns f (closing us.sum) = m - T := by
    apply (Nat.floor_eq_iff (add_nonneg hf.1 pos)).mpr
    rw [sub]
    change f + (T:ℚ) = _ at bal
    constructor <;> linarith [hs.1,hs.2]
  have fin : remainder f (closing us.sum) = s := by
    change f + (T:ℚ) = _ at bal
    rw [remainder,crossed,sub]; linarith
  have cycles : k + (m-T) = j+m := by change k = j+T at count; omega
  simpa only [arrival,crossed,fin,cycles] using
    run.thenRun (single k hf pos)

theorem close_account (hs : Phase s) (legal : Legal us) :
    let a := walk s us
    walk s (us ++ [closing us.sum]) =
      a ++ [(word (⌈us.sum⌉₊ - tally (a.map ordinary)),s)] := by
  obtain ⟨_,_,p⟩ := walk_run hs legal 0
  have h : Legal (us ++ [closing us.sum]) := by
    intro u hu
    rcases List.mem_append.mp hu with inList | last
    · exact legal u inList
    · exact List.mem_singleton.mp last ▸ (closing_phase us.sum).1
  obtain ⟨_,_,q⟩ := walk_run hs h 0
  exact (q.unique hs (p.close hs legal)).1

/-- Even restoration for a single legal starting phase forces this credit in [0,1). -/
theorem closing_unique (hs : Phase s) (hv : Phase v)
    (run : Requests j s (us ++ [v]) a k s) : v = closing us.sum := by
  obtain ⟨_,_,balance⟩ := run.balance hs
  simp only [List.sum_append,List.sum_singleton] at balance
  have ce : ⌈us.sum⌉ = (tally (a.map ordinary) : ℤ) := by
    apply Int.ceil_eq_iff.mpr; push_cast; constructor <;> linarith [hv.1,hv.2]
  unfold closing; rw [ce]; push_cast; linarith

def heard (port : Arrival → α) (s : ℚ) (us : List ℚ) := (walk s us).map port

theorem ordinary_close_iff (hs : Phase s) (ht : Phase t) (legal : Legal us) :
    heard ordinary s (us ++ [closing us.sum]) = heard ordinary t (us ++ [closing us.sum]) ↔
      heard ordinary s us = heard ordinary t us := by
  simp only [heard, close_account hs legal, close_account ht legal, List.map_append,
    List.map_singleton, List.append_singleton_inj, ordinary]
  exact ⟨And.left, fun h => ⟨h, by rw [h]⟩⟩

theorem enhanced_close (hs : Phase s) (legal : Legal us) :
    heard enriched s (us ++ [closing us.sum]) = heard enriched s us ++
      [homeWord (⌈us.sum⌉₊ - tally (heard ordinary s us)) (decide (s=0))] := by
  simp [heard,close_account hs legal,enriched,homeWord,word]

/-- Distances to the next *strictly* greater integer. The initial entry is included. -/
def margin (s : ℚ) : List ℚ → ℚ
  | [] => 1-s
  | u :: us => min (1-s) (margin (remainder s u) us)

theorem margin_bounds (hs : Phase s) (legal : Legal us) :
    0 < margin s us ∧ margin s us ≤ 1-s := by
  induction us generalizing s with
  | nil => exact ⟨by simpa [margin] using sub_pos.mpr hs.2,le_rfl⟩
  | cons u us ih =>
    obtain ⟨hu,tail⟩ := List.forall_mem_cons.mp legal
    exact ⟨lt_min (sub_pos.mpr hs.2) (ih (completion 0 hs hu).1 tail).1,min_le_left ..⟩

theorem walk_shift (hs : Phase s) (legal : Legal us) (hd : 0 ≤ d) (small : d < margin s us) :
    walk (s+d) us = (walk s us).map (fun a => (a.1,a.2+d)) := by
  induction us generalizing s with
  | nil => rfl
  | cons u us ih =>
    obtain ⟨hu,tail⟩ := List.forall_mem_cons.mp legal
    have valid := (completion 0 hs hu).1
    have next := lt_of_lt_of_le small (min_le_right ..)
    have lim := (margin_bounds valid tail).2
    have q : returns (s+d) u = returns s u := by
      apply (Nat.floor_eq_iff (by linarith [hs.1] : 0 ≤ s+d+u)).mpr
      unfold remainder at lim valid next
      constructor <;> linarith [valid.1]
    have r : remainder (s+d) u = remainder s u+d := by simp only [remainder,q]; ring
    simp only [walk,arrival,List.map_cons,q,r,ih valid tail next]

theorem ordinary_rival (hs : Phase s) (legal : Legal us) :
    ∃ t, Phase t ∧ s < t ∧ heard ordinary s us = heard ordinary t us := by
  obtain ⟨pos,cap⟩ := margin_bounds hs legal
  let d := margin s us / 2
  have hd : 0 < d := half_pos pos
  refine ⟨s+d,⟨by linarith [hs.1],by dsimp [d]; linarith⟩,by linarith,?_⟩
  simp [heard,walk_shift hs legal hd.le (half_lt_self pos),List.map_map,ordinary,Function.comp_def]

def eraseHome : HomeEvent → Event
  | .tick => .tick
  | .complete _ => .complete

theorem erase_heard (s : ℚ) (us : List ℚ) :
    (heard enriched s us).map (List.map eraseHome) = heard ordinary s us := by
  unfold heard
  rw [List.map_map]
  apply List.map_congr_left
  intro a _
  change (a.1.map _).map eraseHome = a.1
  rw [List.map_map]
  conv_rhs => rw [← List.map_id a.1]
  apply List.map_congr_left
  intro e _; cases e <;> rfl

theorem enhanced_close_iff (hs : Phase s) (ht : Phase t) (legal : Legal us) :
    heard enriched s (us ++ [closing us.sum]) = heard enriched t (us ++ [closing us.sum]) ↔
      heard enriched s us = heard enriched t us ∧ (s=0 ↔ t=0) := by
  rw [enhanced_close hs legal,enhanced_close ht legal,List.append_singleton_inj]
  constructor
  · rintro ⟨eq,h⟩
    exact ⟨eq,by simpa using Bool.eq_iff_iff.mp (home_word_eq h).2⟩
  · rintro ⟨eq,bit⟩
    exact ⟨eq,by rw [← erase_heard s us,← erase_heard t us,eq]; simp [bit]⟩

theorem parsed_ordinary (s : ℚ) (us : List ℚ) :
    frame Event.tick 0 (heard ordinary s us).flatten = heard ordinary s us := by
  apply read_complete
  induction us generalizing s with
  | nil => simp [heard,walk]
  | cons u us ih =>
    intro w hw
    rcases List.mem_cons.mp hw with rfl|h
    · exact ⟨_,.complete,by decide,rfl⟩
    · exact ih _ _ h

theorem parsed_enhanced (s : ℚ) (us : List ℚ) :
    frame HomeEvent.tick 0 (heard enriched s us).flatten = heard enriched s us := by
  apply read_complete
  induction us generalizing s with
  | nil => simp [heard,walk]
  | cons u us ih =>
    intro w hw
    rcases List.mem_cons.mp hw with rfl|h
    · exact ⟨returns s u,.complete (decide (remainder s u = 0)),(by intro h; cases h),enriched_arrival ..⟩
    · exact ih _ _ h

theorem parsed_eq_iff {tick : α} [DecidableEq α] {a b : List (List α)}
    (ha : frame tick 0 a.flatten = a) (hb : frame tick 0 b.flatten = b) :
    a.flatten = b.flatten ↔ a = b :=
  ⟨fun h => ha.symm.trans ((congrArg (frame tick 0) h).trans hb),congrArg List.flatten⟩

/-- One positive answer pins the original phase even for an irregular schedule. -/
theorem home_hit_unique (hs : Phase s) (ht : Phase t) (legal : Legal us)
    (same : heard enriched s us = heard enriched t us)
    (hit : HomeEvent.complete true ∈ (heard enriched s us).flatten) : s = t := by
  induction us generalizing s t with
  | nil => simp [heard,walk] at hit
  | cons u us ih =>
    obtain ⟨hu,tail⟩ := List.forall_mem_cons.mp legal
    change enriched (arrival s u) :: _ = enriched (arrival t u) :: _ at same
    obtain ⟨wordEq,rest⟩ := List.cons.inj same
    rw [enriched_arrival,enriched_arrival] at wordEq
    obtain ⟨count,bit⟩ := home_word_eq wordEq
    have recover (h : remainder s u = remainder t u) : s = t := by
      unfold remainder at h; rw [count] at h; linarith
    apply recover
    change _ ∈ enriched (arrival s u) ++ _ at hit
    rcases List.mem_append.mp hit with first|later
    · rw [enriched_arrival] at first
      have h : remainder s u = 0 := by simpa [homeWord] using first
      rw [h]; symm; simpa [h] using bit
    · exact ih (completion 0 hs hu).1 (completion 0 ht hu).1 tail rest later

private theorem walk_phases (hs : Phase s) (legal : Legal us) :
    ∀ a ∈ walk s us, Phase a.2 := by
  induction us generalizing s with
  | nil => simp [walk]
  | cons u us ih =>
    obtain ⟨hu,tail⟩ := List.forall_mem_cons.mp legal
    intro a h
    rcases List.mem_cons.mp h with rfl|h
    · exact (completion 0 hs hu).1
    · exact ih (completion 0 hs hu).1 tail _ h

/-- Away from all measured equalities the same open right-hand margin works on the home port. -/
theorem enhanced_rival (hs : Phase s) (legal : Legal us)
    (away : HomeEvent.complete true ∉ (heard enriched s us).flatten) :
    ∃ t, Phase t ∧ s < t ∧ heard enriched s us = heard enriched t us := by
  obtain ⟨pos,cap⟩ := margin_bounds hs legal
  let d := margin s us / 2
  have hd : 0 < d := half_pos pos
  refine ⟨s+d,⟨by linarith [hs.1],by dsimp [d]; linarith⟩,by linarith,?_⟩
  unfold heard
  rw [walk_shift hs legal hd.le (half_lt_self pos),List.map_map]
  apply List.map_congr_left
  intro a ha
  have nz : a.2 ≠ 0 ∨ Event.complete ∉ a.1 := by
    by_contra! h
    apply away
    apply List.mem_flatten.mpr ⟨enriched a,List.mem_map_of_mem ha,?_⟩
    exact List.mem_map.mpr ⟨.complete,h.2,by simp [h.1]⟩
  have shifted : a.2+d ≠ 0 := by linarith [(walk_phases hs legal a ha).1]
  unfold enriched
  apply List.map_congr_left
  intro e he
  cases e with
  | tick => rfl
  | complete => simp [nz.resolve_right (fun h => h he),shifted]

end Widdershins.Continuation
