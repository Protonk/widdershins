import Widdershins.Closure
import Widdershins.Spokes
import Mathlib.Data.Finset.Max
import Mathlib.Tactic.FinCases

namespace Widdershins.Dial
open Wheel Continuation

abbrev Setting := Fin 12
abbrev Report := Fin 3 × Bool

/-- In increasing order of initial setting, the two interior tick thresholds. -/
structure Card where
  lo : Setting
  hi : Setting
  pos : 0 < lo.val
  ordered : lo.val < hi.val

def Card.credits (c : Card) := [12-c.hi.val,c.hi.val-c.lo.val,c.lo.val]

theorem all_triples {i j k : ℕ} (hi : 0 < i) (hj : 0 < j) (hk : 0 < k) (sum : i+j+k=12) :
    ∃ c : Card, c.credits = [i,j,k] := by
  exact ⟨⟨⟨k,by omega⟩,⟨j+k,by omega⟩,hk,by simp; omega⟩, by simp [Card.credits]; omega⟩

def reportAt (c : Card) (a : Setting) (on : Bool) : Report :=
  if c.hi ≤ a then (0,on && decide (a=c.hi))
  else if c.lo ≤ a then (1,on && decide (a=c.lo))
  else (2,on && decide (a=0))

def report (c : Card) (a : Setting) := reportAt c a true

def expand (r : Report) := ([0,1,2] : List (Fin 3)).map fun i =>
  homeWord (if i=r.1 then 1 else 0) (decide (i=r.1) && r.2)

/-- The existing grid simulator emits exactly the three expanded words and restores the residue. -/
theorem lap (c : Card) (a : Setting) :
    simulateHome 12 a.val true c.credits = (expand (report c a),a.val) := by
  have table : ∀ l h x : Fin 12, ∀ (hp : 0 < l.val) (ho : l.val < h.val),
      let card : Card := ⟨l,h,hp,ho⟩
      simulateHome 12 x.val true card.credits = (expand (report card x),x.val) := by
    decide +kernel
  exact table c.lo c.hi a c.pos c.ordered

def first : Card := ⟨2,6,by decide,by decide⟩
def atTwo : Card := ⟨8,10,by decide,by decide⟩
def atEight : Card := ⟨2,4,by decide,by decide⟩

def second (r : Report) := if r.1=1 then atEight else atTwo
def reports (a : Setting) : Report × Report := (report first a,report (second (report first a)) a)

/-- Public decoder. Lookup compares only the two supplied reports with the twelve legal rows. -/
def decode (r t : Report) : Option Setting := (List.finRange 12).find? (fun a => reports a = (r,t))

theorem decode_correct : ∀ a : Setting, decode (reports a).1 (reports a).2 = some a := by decide +kernel

def readLap (wire : List HomeEvent) : Option Report :=
  ((List.finRange 3).flatMap fun i => [(i,false),(i,true)]).find? fun r => (expand r).flatten = wire

theorem read_expand : ∀ r : Report, readLap (expand r).flatten = some r := by decide +kernel

/-- Raw deliveries at the two known lap boundaries are the decoder's entire input. -/
def name (one two : List HomeEvent) : Option Setting := do
  let r ← readLap one
  let t ← readLap two
  decode r t

theorem wire_decoder (a : Setting) :
    name (expand (reports a).1).flatten (expand (reports a).2).flatten = some a := by
  simp [name,read_expand,decode_correct]

def phase (a : Setting) : ℚ := (a.val:ℚ)/12

theorem actual_lap {audit : List Arrival} (a : Setting) (c : Card) (run : Session 12 j (phase a) c.credits audit f) :
    audit.map enriched = expand (report c a) ∧ f = phase a := by
  have ⟨valid,cell,slackEq⟩ := cell_point (M := 12) (by decide) a (d := 0) (by norm_num [Phase])
  simp only [add_zero] at valid cell slackEq
  change Phase (phase a) at valid
  change residue 12 (phase a) = a.val at cell
  change slack 12 (phase a) = 0 at slackEq
  have alignedStart : aligned 12 (phase a) = true := by simp [aligned,slackEq]
  obtain ⟨data,alignedEnd⟩ := home_session (by decide) valid run
  rw [cell,alignedStart,lap] at data
  obtain ⟨words,res⟩ := Prod.mk.inj data
  rw [alignedStart] at alignedEnd
  have off : slack 12 f = 0 := of_decide_eq_true alignedEnd
  unfold slack at off
  rw [← res] at off
  norm_num at off
  exact ⟨words.symm,by unfold phase; linarith⟩

def Card.orders (c : Card) := c.credits.map (credit 12)

theorem orders_sum (c : Card) : c.orders.sum = 1 := by
  have a := c.hi.isLt
  have b := c.ordered
  have sum : 12-c.hi.val+(c.hi.val-c.lo.val)+c.lo.val=12 := by omega
  have rat : ((12-c.hi.val:ℕ):ℚ)+((c.hi.val-c.lo.val:ℕ):ℚ)+c.lo.val = 12 := by exact_mod_cast sum
  simp only [Card.orders,Card.credits,List.map_cons,List.map_nil,List.sum_cons,List.sum_nil,add_zero,credit]
  norm_num at *; linarith

private theorem grid_execution {ks : List ℕ} (run : Requests j s (ks.map (credit 12)) a k f) :
    Session 12 j s ks a f := by
  induction ks generalizing j s a k f with
  | nil => cases run; exact .nil
  | cons i ks ih => cases run with | cons _ leg rest => exact .cons leg (ih rest)

theorem request_lap (a : Setting) (c : Card) (run : Requests j (phase a) c.orders log k f) :
    log.map enriched = expand (report c a) ∧ k=j+1 ∧ f=phase a := by
  have valid : Phase (phase a) := by
    simpa [phase] using (cell_point (M := 12) (by decide) a (d := 0) (by norm_num [Phase])).1
  exact ⟨(actual_lap a c (grid_execution run)).1,
    run.integer_lap valid (m := 1) (by simpa using orders_sum c)⟩

/-- The chosen departure is labelled outer zero on each card. Carrying the executor
across that seam realizes equality of the two incoming spoke labels. -/
theorem lap_spoke_transfer (a : Setting) (c : Card) (run : Requests j (phase a) c.orders log k f)
    {h g : ZMod 12} (firstSpoke : 0-h = (a.val : ZMod 12))
    (nextSpoke : 0-g = (residue 12 f : ZMod 12)) : h=g := by
  obtain ⟨_,_,rfl⟩ := request_lap a c run
  have cell : residue 12 (phase a) = a.val := by
    simpa [phase] using (cell_point (M := 12) (by decide) a (d := 0) (by norm_num [Phase])).2.1
  exact (Spokes.carried_spoke 0 h g).mp (firstSpoke.trans (cell ▸ nextSpoke).symm)

/-- Dido chooses the second card from a parsed first wire. The same executor accepts it. -/
theorem public_strategy (a : Setting) (one : Requests j (phase a) first.orders log₁ k f) :
    ∃ r, readLap (log₁.map enriched).flatten = some r ∧ k=j+1 ∧ f=phase a ∧
      ∀ log₂ l g, Requests k f (second r).orders log₂ l g →
        l=k+1 ∧ g=phase a ∧ name (log₁.map enriched).flatten (log₂.map enriched).flatten = some a := by
  obtain ⟨w,cycles,rfl⟩ := request_lap a first one
  refine ⟨report first a,by rw [w,read_expand],cycles,rfl,?_⟩
  intro log₂ l g two
  obtain ⟨v,cycle₂,home⟩ := request_lap a _ two
  exact ⟨cycle₂,home,by rw [w,v]; exact wire_decoder a⟩

def jointCuts (c d : Card) : Finset Setting := {0,c.lo,c.hi,d.lo,d.hi}

private theorem cut_bound (c d : Card) : (jointCuts c d).card ≤ 5 := by
  unfold jointCuts
  repeat apply le_trans (Finset.card_insert_le ..) (Nat.succ_le_succ _)
  simp

/-- The greatest common cut below a setting and an equality bit determine both replies. -/
theorem fixed_bound (c d : Card) :
    (Finset.univ.image (fun a => (report c a,report d a))).card ≤ 10 := by
  classical
  let S := jointCuts c d
  let decodeCut (i : ↥S × Bool) := (reportAt c i.1.val i.2,reportAt d i.1.val i.2)
  have subset : Finset.univ.image (fun a => (report c a,report d a)) ⊆ Finset.univ.image decodeCut := by
    intro r hr
    obtain ⟨a,_,rfl⟩ := Finset.mem_image.mp hr
    let B := S.filter (· ≤ a)
    have nonempty : B.Nonempty := ⟨0,Finset.mem_filter.mpr ⟨by simp [S,jointCuts],Fin.zero_le _⟩⟩
    let b := B.max' nonempty
    obtain ⟨inS,leA⟩ : b ∈ S ∧ b ≤ a := Finset.mem_filter.mp (Finset.max'_mem ..)
    have side (x) (hx : x ∈ S) : x ≤ b ↔ x ≤ a :=
      ⟨(·.trans leA),fun h => Finset.le_max' _ _ (Finset.mem_filter.mpr ⟨hx,h⟩)⟩
    have bit (x) (hx : x ∈ S) : (a=b ∧ b=x) ↔ a=x := by
      constructor
      · exact fun h => h.1.trans h.2
      · rintro rfl; exact ⟨le_antisymm ((side a hx).mpr le_rfl) leA,le_antisymm leA ((side a hx).mpr le_rfl)⟩
    have same (e : Card) (lo : e.lo ∈ S) (hi : e.hi ∈ S) :
        reportAt e b (decide (a=b)) = report e a := by
      have z : (0 : Setting) ∈ S := by simp [S,jointCuts]
      have flag (x) (hx : x ∈ S) : (decide (a=b) && decide (b=x)) = decide (a=x) := by
        apply Bool.eq_iff_iff.mpr
        simpa using bit x hx
      simp [report,reportAt,side e.lo lo,side e.hi hi,flag _ lo,flag _ hi,flag _ z]
    exact Finset.mem_image.mpr ⟨(⟨b,inS⟩,decide (a=b)),Finset.mem_univ _,
      Prod.ext (same c (by simp [S,jointCuts]) (by simp [S,jointCuts]))
        (same d (by simp [S,jointCuts]) (by simp [S,jointCuts]))⟩
  calc
    _ ≤ _ := Finset.card_le_card subset
    _ ≤ _ := Finset.card_image_le
    _ = S.card*2 := by simp
    _ ≤ 10 := by have := cut_bound c d; dsimp [S]; omega

theorem no_fixed_decoder (c d : Card) :
    ¬ ∃ read : Report × Report → Setting, ∀ a, read (report c a,report d a) = a := by
  rintro ⟨read,ok⟩
  have inj : Function.Injective (fun a => (report c a,report d a)) := Function.LeftInverse.injective ok
  have bound := fixed_bound c d
  rw [Finset.card_image_of_injective _ inj] at bound
  simp at bound

theorem ten_attained :
    (Finset.univ.image (fun a => (report first a,report ⟨4,8,by decide,by decide⟩ a))).card = 10 := by
  decide +kernel

theorem ordinary_adaptive_bound (c : Card) (choose : Fin 3 → Card) :
    (Finset.univ.image (fun a => ((report c a).1,(report (choose (report c a).1) a).1))).card ≤ 9 := by
  apply le_trans (Finset.card_le_univ _)
  decide

def tickWire (leg : Fin 3) :=
  (([0,1,2] : List (Fin 3)).map (fun i => word (if i=leg then 1 else 0))).flatten

theorem erased_wire : ∀ r : Report, (expand r).flatten.map eraseHome = tickWire r.1 := by
  decide +kernel

/-- The next choice may be an arbitrary function of the entire first ordinary wire. -/
theorem ordinary_wire_bound (c : Card) (choose : List Event → Card) :
    (Finset.univ.image (fun a =>
      let one := tickWire (report c a).1
      (one,tickWire (report (choose one) a).1))).card ≤ 9 := by
  let io (legs : Fin 3 × Fin 3) := (tickWire legs.1,tickWire legs.2)
  let legs (a : Setting) :=
    let i := (report c a).1
    (i,(report (choose (tickWire i)) a).1)
  change (Finset.univ.image (io ∘ legs)).card ≤ 9
  rw [← Finset.image_image]
  exact le_trans Finset.card_image_le (ordinary_adaptive_bound c (fun i => choose (tickWire i)))

end Widdershins.Dial
