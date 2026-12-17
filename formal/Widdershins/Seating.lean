import Std

/-! The six arrangements in *When, Again?*. A slip names the single
    acceptable seat for each possible seat of the other guest. -/
namespace Widdershins.Seating

inductive Seat | A | B | C deriving DecidableEq, Repr
open Seat

structure Slip where
  atA : Bool
  atB : Bool
  atC : Bool
deriving DecidableEq

def choice (s : Slip) : Seat → Seat
  | A => if s.atA then B else C
  | B => if s.atB then C else A
  | C => if s.atC then A else B

abbrev Pair := Seat × Seat

def seats : List Pair := [(A,B), (C,B), (C,A), (B,A), (B,C), (A,C)]

-- In particular the list used to check the promise contains every
-- possible placement, regardless of how the guests answer.
theorem complete (x y : Seat) : (x,y) ∈ seats ↔ x ≠ y := by
  cases x <;> cases y <;> decide

def approves (a d : Slip) (s : Pair) : Bool :=
  s.1 == choice a s.2 || s.2 == choice d s.1

def first : Slip := ⟨true,true,true⟩
def mirror : Slip := ⟨false,false,false⟩

theorem two_pairs (a d : Slip) :
    seats.all (approves a d) = true ↔
    (a = first ∧ d = first) ∨ (a = mirror ∧ d = mirror) := by
  obtain ⟨i,j,k⟩ := a
  obtain ⟨l,m,n⟩ := d
  cases i <;> cases j <;> cases k <;> cases l <;> cases m <;> cases n <;> decide

def alice (a : Slip) (alsoA : Bool) (s : Pair) : Bool :=
  s.1 == choice a s.2 || (alsoA && s == (A,B))

def dido (d : Slip) (s : Pair) : Bool :=
  s.2 == choice d s.1

/-- All objections give independent options. Allowing A as well as C
    opposite B removes an objection without changing a requested seat. -/
def corrections (a d : Slip) (alsoA : Bool) (s : Pair) : List Pair :=
  (if alice a alsoA s then [] else [(choice a s.2,s.2)]) ++
  (if dido d s then [] else [(s.1,choice d s.1)])

/-- The sender approves the new arrangement. Until delivery the listener
    still approves the old one. This uses only coverage at the departure. -/
theorem in_flight (a d : Slip) (alsoA : Bool) (s t : Pair)
    (cover : alice a alsoA s = true ∨ dido d s = true)
    (move : t ∈ corrections a d alsoA s) :
    (alice a alsoA s = false ∧ alice a alsoA t = true ∧ dido d s = true) ∨
    (dido d s = false ∧ dido d t = true ∧ alice a alsoA s = true) := by
  unfold corrections at move
  rw [List.mem_append] at move
  rcases move with move | move
  · cases h : alice a alsoA s with
    | true => simp [h] at move
    | false =>
      simp [h] at move
      subst t
      exact Or.inl ⟨rfl, by simp [alice], by simpa [h] using cover⟩
  · cases h : dido d s with
    | true => simp [h] at move
    | false =>
      simp [h] at move
      subst t
      exact Or.inr ⟨rfl, by simp [dido], by simpa [h] using cover⟩

theorem every_correction (a d : Slip) (h : seats.all (approves a d) = true) :
    seats.map (corrections a d false) =
      (if a = first then seats.rotateLeft 1 else seats.rotateRight 1).map
        (fun s => [s]) := by
  rcases (two_pairs a d).mp h with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;> decide

theorem concession :
    seats.map (corrections first first true) =
      [[], [(C,A)], [(B,A)], [(B,C)], [(A,C)], [(A,B)]] := by decide

end Widdershins.Seating
