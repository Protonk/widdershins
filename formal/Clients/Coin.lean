import Widdershins.Dial

namespace Widdershins.Clients.Coin
open Dial

/-- The two coordinates on the unfolded game board are the rim and the centre. -/
abbrev Point := Setting × Setting

inductive Move where | right | up | left | down
inductive Rule where | rim | hand
inductive Face where | heads | tails deriving DecidableEq

def step (x : Point) : Move → Point
  | .right => (x.1 + 1, x.2)
  | .up    => (x.1, x.2 + 1)
  | .left  => (x.1 - 1, x.2)
  | .down  => (x.1, x.2 - 1)

def reading : Rule → Point → Setting
  | .rim, x => x.1
  | .hand, x => x.1 - x.2

def crosses (a b : Setting) : Bool :=
  decide ((a = 11 ∧ b = 0) ∨ (a = 0 ∧ b = 11))

/-- Private execution counts actual seam crossings in either direction. -/
def walk (r : Rule) : Point → List Move → Point × ℕ
  | x, [] => (x, 0)
  | x, m :: ms =>
    let y := step x m
    let rest := walk r y ms
    (rest.1, (crosses (reading r x) (reading r y)).toNat + rest.2)

/-- Heads at entry. The listener can see the final face only at a closed join. -/
def reveal (r : Rule) (x : Point) (ms : List Move) : Option Face :=
  let (y, n) := walk r x ms
  if y = x then some (if n % 2 = 0 then .heads else .tails) else none

theorem walk_append (r : Rule) (x : Point) (u v : List Move) :
    walk r x (u ++ v) =
      let first := walk r x u
      let last := walk r first.1 v
      (last.1, first.2 + last.2) := by
  induction u generalizing x with
  | nil => simp [walk]
  | cons m ms ih => simp [walk, ih, Nat.add_assoc]

section
open Fin.NatCast

/-- A rim step spends one mark at fixed centre. A row step holds the rim fixed. -/
theorem circuit_positions (r : Rule) (p h : Setting) (n : ℕ) :
    (walk r (p, h) (List.replicate n .right)).1 = (p + (n : Setting), h) ∧
    (walk r (p, h) (List.replicate n .up)).1 = (p, h + (n : Setting)) := by
  induction n generalizing p h with
  | zero => simp [walk]
  | succ n ih =>
    simp only [List.replicate_succ, walk, step, Nat.cast_succ]
    rw [(ih (p + 1) h).1, (ih p (h + 1)).2]
    constructor <;> congr 1 <;> ac_rfl

/-- Starting anywhere on the marked torus, each coordinate first returns after twelve steps. -/
theorem circuit_returns (r : Rule) (p h : Setting) (n : ℕ) :
    ((walk r (p, h) (List.replicate n .right)).1 = (p, h) ↔ 12 ∣ n) ∧
    ((walk r (p, h) (List.replicate n .up)).1 = (p, h) ↔ 12 ∣ n) := by
  obtain ⟨rim, rows⟩ := circuit_positions r p h n
  simp [rim, rows, Fin.natCast_eq_zero]

/-- At a fixed rim position the hand retreats one mark for each row increase. -/
theorem hand_after_row_steps (r : Rule) (p h : Setting) (n : ℕ) :
    reading .hand (walk r (p, h) (List.replicate n .up)).1 =
      reading .hand (p, h) - (n : Setting) := by
  rw [(circuit_positions r p h n).2]
  simp [reading, sub_add_eq_sub_sub]

end

def cardWalk (c : Card) : List Move :=
  c.credits.flatMap (fun n => List.replicate n .right)

theorem card_units (c : Card) : cardWalk c = List.replicate 12 .right := by
  have total : 12 - c.hi.val + (c.hi.val - c.lo.val + c.lo.val) = 12 := by
    have := c.ordered
    have := c.hi.isLt
    omega
  simp [cardWalk, Card.credits, total]

theorem one_lap : ∀ p h : Setting,
    walk .rim (p,h) (List.replicate 12 .right) = ((p,h),1) ∧
    walk .hand (p,h) (List.replicate 12 .right) = ((p,h),1) := by decide +kernel

theorem card_laps (r : Rule) (x : Point) (cards : List Card) :
    walk r x (cards.flatMap cardWalk) = (x, cards.length) := by
  induction cards with
  | nil => rfl
  | cons c cs ih =>
    have lap : walk r x (cardWalk c) = (x,1) := by
      rw [card_units]
      cases r with
      | rim => exact (one_lap x.1 x.2).1
      | hand => exact (one_lap x.1 x.2).2
    simp [List.flatMap_cons, walk_append, lap, ih, Nat.add_comm]

/-- For any actual list of cards, even if the next departure was selected from its
previous replies, either rule can give the same full wire and the same final face. -/
def cardObservation (r : Rule) (a : Setting) (cards : List Card) :=
  (cards.flatMap (fun c => (expand (report c a)).flatten),
   reveal r (0, -a) (cards.flatMap cardWalk))

theorem same_cards (a : Setting) (cards : List Card) :
    cardObservation .rim a cards = cardObservation .hand a cards := by
  simp [cardObservation, reveal, card_laps]

def square : List Move := [.right, .up, .left, .down]

theorem little_squares : ∀ p h : Setting,
    reveal .rim (p,h) square = some .heads ∧ reveal .hand (p,h) square = some .heads := by
  decide +kernel

theorem up_twelve : ∀ p h : Setting,
    walk .rim (p,h) (List.replicate 12 .up) = ((p,h),0) ∧
    walk .hand (p,h) (List.replicate 12 .up) = ((p,h),1) := by decide +kernel

theorem read_rule (x : Point) :
    reveal .rim x (List.replicate 12 .up) = some .heads ∧
    reveal .hand x (List.replicate 12 .up) = some .tails := by
  rcases x with ⟨p,h⟩
  unfold reveal
  rw [(up_twelve p h).1, (up_twelve p h).2]
  simp

#print axioms circuit_positions
#print axioms circuit_returns
#print axioms hand_after_row_steps
#print axioms card_laps
#print axioms same_cards
#print axioms little_squares
#print axioms read_rule
end Widdershins.Clients.Coin
