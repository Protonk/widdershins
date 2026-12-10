import Widdershins.HarmonicHome

namespace Widdershins.Continuation
open Wheel

/-- Only an acknowledgement closes a word. A trailing run of ticks is still pending. -/
private def frame [DecidableEq α] (tick : α) (count : ℕ) : List α → List (List α)
  | [] => []
  | e::rest => if e = tick then frame tick (count+1) rest
               else (List.replicate count tick ++ [e]) :: frame tick 0 rest

private theorem read_word [DecidableEq α] {tick ack : α} (ha : ack ≠ tick) (q k : ℕ)
    (rest : List α) :
    frame tick k (List.replicate q tick ++ ack :: rest) =
      (List.replicate (k+q) tick ++ [ack]) :: frame tick 0 rest := by
  induction q generalizing k with
  | zero => simp [frame,ha]
  | succ q ih =>
    rw [List.replicate_succ,List.cons_append,frame,if_pos rfl,ih]
    rw [show k+1+q = k+(q+1) by omega]

private theorem read_complete [DecidableEq α] (tick : α) (ws : List (List α))
    (valid : ∀ w ∈ ws, ∃ q ack, ack ≠ tick ∧ w = List.replicate q tick ++ [ack]) :
    frame tick 0 ws.flatten = ws := by
  induction ws with
  | nil => rfl
  | cons w ws ih =>
    obtain ⟨q,ack,ha,rfl⟩ := valid w (List.mem_cons_self ..)
    rw [List.flatten_cons,List.append_assoc,List.singleton_append,read_word ha,Nat.zero_add]
    rw [ih (fun x hx => valid x (List.mem_cons_of_mem _ hx))]

private theorem ordinary_framing (s : ℚ) (N : ℕ) :
    frame Event.tick 0 (record s N).flatten = record s N := by
  apply read_complete
  induction N with
  | zero => simp [record,audit]
  | succ n ih =>
    intro w hw
    rw [record_succ,List.mem_append,List.mem_singleton] at hw
    rcases hw with prev|rfl
    · exact ih w prev
    · exact ⟨_,.complete,by decide,rfl⟩

private theorem home_framing (s : ℚ) (N : ℕ) :
    frame HomeEvent.tick 0 (homeRecord s N).flatten = homeRecord s N := by
  apply read_complete
  induction N with
  | zero => simp [homeRecord,audit]
  | succ n ih =>
    intro w hw
    rw [homeRecord_succ,List.mem_append,List.mem_singleton] at hw
    rcases hw with prev|rfl
    · exact ih w prev
    · exact ⟨_, .complete (decide (current s (n+1) = 0)), (by intro h; cases h), rfl⟩

theorem wire_iff_totals (hs : Phase s) (ht : Phase t) (N : ℕ) :
    (record s N).flatten = (record t N).flatten ↔
      ∀ n, 0 < n → n ≤ N → total s n = total t n := by
  rw [← record_iff_counts hs ht]
  exact ⟨fun h => by simpa only [ordinary_framing] using congrArg (frame Event.tick 0) h,
    congrArg List.flatten⟩

theorem wire_iff_home_record (s t : ℚ) (N : ℕ) :
    (homeRecord s N).flatten = (homeRecord t N).flatten ↔ homeRecord s N = homeRecord t N :=
  ⟨fun h => by simpa only [home_framing] using congrArg (frame HomeEvent.tick 0) h,
    congrArg List.flatten⟩

/-- Also covers a prefix ending before the current request's acknowledgement. -/
theorem ordinary_prefix_ambiguous (p : Point) (N : ℕ) (r : List Event)
    (heard : r <+: (record p.val N).flatten) :
    ∃ q : Point, q ≠ p ∧ r <+: (record q.val N).flatten := by
  classical
  by_contra! only
  apply ordinary_never_identifies N p
  intro q eq
  by_contra diff
  change record p.val N = record q.val N at eq
  exact only q (Ne.symm diff) (by rw [← eq]; exact heard)

end Widdershins.Continuation
