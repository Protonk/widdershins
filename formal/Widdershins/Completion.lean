import Widdershins.Wheel
import Mathlib.Algebra.Order.Floor.Semiring

namespace Widdershins.Wheel

def accounted : State → ℚ
  | .idle j s | .ackDue j s => j+s
  | .moving j s c => j+s+c
  | .tickDue j c | .ticked j c => j+c

theorem step_conserves (h : Step a e b) : accounted b = accounted a := by
  cases h <;> simp [accounted] <;> ring

/-- Prefixes of a multi-request history. The index sums admissions, including unfinished work. -/
inductive History (start : State) : ℚ → State → Prop where
  | root : History start 0 start
  | accept {total j s u} (prior : History start total (.idle j s)) (legal : 0 ≤ u) :
      History start (total+u) (.moving j s u)
  | act {total a e b} (prior : History start total a) (step : Step a e b) :
      History start total b

theorem conservation (h : History (.idle j s) total st) : accounted st = j+s+total := by
  induction h with
  | root => simp [accounted]
  | accept _ _ ih => simp [accounted] at ih ⊢; linarith
  | act _ step ih => rw [step_conserves step, ih]

theorem step_unique (x : Step a e b) (y : Step a e' b') : e = e' ∧ b = b' := by
  cases x <;> cases y <;> first
    | exact ⟨rfl, rfl⟩
    | (exfalso; unfold gate at *; split_ifs at * <;> linarith)
    | (exfalso; linarith)

theorem idle_inert (h : Step (.idle j s) e b) : False := by cases h

private theorem unique_normal (p : Runs a xs f) (q : Runs a ys g)
    (hf : ∀ e b, ¬ Step f e b) (hg : ∀ e b, ¬ Step g e b) : xs = ys ∧ f = g := by
  induction p generalizing ys g with
  | stop =>
    cases q with
    | stop => exact ⟨rfl, rfl⟩
    | cons step _ => exact (hf _ _ step).elim
  | cons step _ ih =>
    cases q with
    | stop => exact (hg _ _ step).elim
    | cons other tail =>
      obtain ⟨rfl, rfl⟩ := step_unique step other
      obtain ⟨rfl, rfl⟩ := ih tail hf hg
      exact ⟨rfl, rfl⟩

def word (q : ℕ) := List.replicate q Event.tick ++ [.complete]

/-- Before the next whole return, at most one reversal remains. -/
private theorem below_home {s c : ℚ} (j : ℕ) (h : s+c < 1) :
    Runs (.moving j s c) (word 0) (.idle j (s+c)) := by
  by_cases short : s+c < gate s
  · exact .cons (.exhaust short) (.cons .deliverAck (.stop _))
  · have out : s < 1/2 := by
      by_contra! hin
      rw [gate, if_neg (not_lt.mpr hin)] at short
      exact short h
    have hit : 1/2 ≤ s+c := by rw [gate, if_pos out] at short; exact le_of_not_gt short
    have rem : (1/2 : ℚ) + (s+c-1/2) = s+c := by ring
    have endLt : (1/2 : ℚ) + (s+c-1/2) < gate (1/2) := by simpa [gate, rem] using h
    have finish := Runs.cons (Step.exhaust (j := j) endLt)
      (Runs.cons Step.deliverAck (.stop _))
    rw [rem] at finish
    exact .cons (.reverse out hit) finish

private theorem across_home {s c : ℚ} (j : ℕ) (hit : 1 ≤ s+c)
    (tail : Runs (.moving (j+1) 0 (s+c-1)) xs f) :
    Runs (.moving j s c) (.tick :: xs) f := by
  have deliver : Runs (.tickDue (j+1) (s+c-1)) (.tick :: xs) f :=
    .cons .deliverTick (.cons .resume tail)
  by_cases out : s < 1/2
  · have rem : (1/2 : ℚ) + (s+c-1/2) = s+c := by ring
    have issue := Step.issue (j := j) (s := (1/2 : ℚ)) (c := s+c-1/2) le_rfl
      (by rw [rem]; exact hit)
    rw [rem] at issue
    exact .cons (.reverse out (by linarith)) (.cons issue deliver)
  · exact .cons (.issue (le_of_not_gt out) hit) deliver

/-- A driver always taking the next enabled movement, delivery or resume reaches idle.
The induction bound counts whole returns. No fairness is attributed to an idle observer. -/
private theorem drive_bounded (n : ℕ) (j : ℕ) (s c : ℚ) (hs : Phase s) (hc : 0 ≤ c)
    (bound : s+c < n) :
    ∃ (q : ℕ) (t : ℚ), Phase t ∧ s+c = q+t ∧ Runs (.moving j s c) (word q) (.idle (j+q) t) := by
  induction n generalizing j s c with
  | zero => obtain ⟨_, _⟩ := hs; norm_num at bound; linarith
  | succ n ih =>
    by_cases small : s+c < 1
    · exact ⟨0, s+c, ⟨add_nonneg hs.1 hc, small⟩, by simp, by simpa using below_home j small⟩
    · have hit := le_of_not_gt small
      have less : (0:ℚ)+(s+c-1) < n := by push_cast at bound; linarith
      obtain ⟨q,t,ht,sum,tail⟩ := ih (j+1) 0 (s+c-1) (by norm_num [Phase]) (by linarith) less
      refine ⟨q+1,t,ht,by push_cast; linarith, ?_⟩
      have hj : j + (q+1) = (j+1)+q := by omega
      rw [hj]
      simpa [word, List.replicate_succ] using across_home j hit tail

def returns (s u : ℚ) : ℕ := ⌊s+u⌋₊
def remainder (s u : ℚ) : ℚ := s+u-returns s u

/-- Existence includes the actual delivery word. The driver executes all enabled acts. -/
theorem completion (j : ℕ) (hs : Phase s) (hu : 0 ≤ u) :
    Phase (remainder s u) ∧ Runs (.moving j s u) (word (returns s u))
      (.idle (j+returns s u) (remainder s u)) := by
  have bound : s+u < (↑(⌊s+u⌋₊+1) : ℚ) := by
    push_cast
    exact Nat.lt_floor_add_one _
  obtain ⟨q,t,ht,hsum,run⟩ := drive_bounded _ j s u hs hu bound
  have qeq : returns s u = q := (Nat.floor_eq_iff (add_nonneg hs.1 hu)).2
    ⟨by linarith [ht.1], by linarith [ht.2]⟩
  have teq : remainder s u = t := by unfold remainder; rw [qeq]; linarith
  rw [teq, qeq]
  exact ⟨ht, run⟩

/-- Every run that acknowledges a request obeys the same count, phase and delivery order. -/
theorem completed_request (hs : Phase s) (hu : 0 ≤ u)
    (run : Runs (.moving j s u) es (.idle j' t)) :
    es = word (returns s u) ∧ j' = j+returns s u ∧ t = remainder s u := by
  obtain ⟨words, states⟩ := unique_normal run (completion j hs hu).2
    (fun _ _ => idle_inert) (fun _ _ => idle_inert)
  exact ⟨words, State.idle.inj states⟩

private theorem extend_prefix (cut : Runs a seen b) (full : Runs a all f)
    (inert : ∀ e c, ¬ Step f e c) :
    ∃ rest, Runs b rest f ∧ all = seen ++ rest := by
  induction cut generalizing all with
  | stop => exact ⟨_, full, rfl⟩
  | cons step _ ih =>
    cases full with
    | stop => exact (inert _ _ step).elim
    | cons other tail =>
      obtain ⟨rfl,rfl⟩ := step_unique step other
      obtain ⟨rest,run,eq⟩ := ih tail
      exact ⟨rest,run,by rw [eq,List.append_assoc]⟩

/-- Every finite cut of an admitted request has its promised suffix after a private transfer. -/
theorem handoff_completion (hs : Phase s) (hu : 0 ≤ u) (cut : Runs (.moving j s u) seen b) :
    let order := match b with | .idle _ _ => none | _ => some u
    ∃ rest, Runs (unpack (pack order b)).2 rest (.idle (j+returns s u) (remainder s u)) ∧
      word (returns s u) = seen ++ rest := by
  simp only [unpack_pack]
  exact extend_prefix cut (completion j hs hu).2 (fun _ _ => idle_inert)

end Widdershins.Wheel
