import Mathlib.Data.Complex.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

namespace Widdershins.Planar

structure Direct where
  q : ℂ
  shift : ℂ
  nonzero : q ≠ 0

def Direct.act (f : Direct) (z : ℂ) := f.q*z+f.shift
def Direct.after (f g : Direct) : Direct :=
  ⟨f.q*g.q, f.act g.shift, mul_ne_zero f.nonzero g.nonzero⟩

theorem act_after (f g : Direct) (z : ℂ) : (f.after g).act z = f.act (g.act z) := by
  simp only [Direct.act, Direct.after]; ring

theorem direct_injective (f : Direct) : Function.Injective f.act := by
  intro a b eq
  exact mul_left_cancel₀ f.nonzero (add_right_cancel eq)

theorem fixed_pair (f : Direct) (ab : a ≠ b) (ha : f.act a = a) (hb : f.act b = b) :
    ∀ z, f.act z = z := by
  have cancel : (f.q-1)*(a-b) = 0 := calc
    _ = (f.act a-a) - (f.act b-b) := by unfold Direct.act; ring
    _ = 0 := by rw [ha,hb]; ring
  have scale := sub_eq_zero.mp ((mul_eq_zero.mp cancel).resolve_right (sub_ne_zero.mpr ab))
  simp [Direct.act,scale] at ha
  simp [Direct.act,scale,ha]

structure Circuit (a b c : ℂ) where
  fa : Direct
  fb : Direct
  fc : Direct
  atA : fa.act a = b ∧ fa.act b = c
  atB : fb.act b = c ∧ fb.act c = a
  atC : fc.act c = a ∧ fc.act a = b

noncomputable def comparison (a b s t : ℂ) (ab : a ≠ b) (st : s ≠ t) : Direct :=
  let q := (t-s)/(b-a)
  ⟨q, s-q*a, div_ne_zero (sub_ne_zero.mpr st.symm) (sub_ne_zero.mpr ab.symm)⟩

theorem incidences (ab : a ≠ b) (st : s ≠ t) :
    (comparison a b s t ab st).act a = s ∧ (comparison a b s t ab st).act b = t := by
  unfold comparison Direct.act
  constructor
  · ring
  · field_simp [sub_ne_zero.mpr ab.symm]; ring

noncomputable def fromPoints (ab : a ≠ b) (bc : b ≠ c) (ca : c ≠ a) : Circuit a b c :=
  ⟨_,_,_,incidences ab bc,incidences bc ca,incidences ca ab⟩

theorem closes (maps : Circuit a b c) (ab : a ≠ b) (z : ℂ) :
    maps.fc.act (maps.fb.act (maps.fa.act z)) = z := by
  let loop := maps.fc.after (maps.fb.after maps.fa)
  have expand (w) : loop.act w = maps.fc.act (maps.fb.act (maps.fa.act w)) := by
    simp [loop,act_after]
  rw [← expand]
  exact fixed_pair loop ab (by rw [expand,maps.atA.1,maps.atB.1,maps.atC.1])
    (by rw [expand,maps.atA.2,maps.atB.2,maps.atC.2]) z

def halfTurn (a : ℂ) : Direct := ⟨-1,2*a,by norm_num⟩

theorem weakened (maps : Circuit a b c) (ab : a ≠ b) (z : ℂ) :
    ((halfTurn a).after maps.fc).act (maps.fb.act (maps.fa.act z)) = 2*a-z := by
  rw [act_after,closes maps ab]; unfold halfTurn Direct.act; ring

theorem next_images_differ (maps : Circuit a b c) (ab : a ≠ b) :
    maps.fb.act (2*a-b) ≠ maps.fb.act b := by
  intro eq
  have mark := direct_injective maps.fb eq
  have prod : (2:ℂ)*(a-b) = 0 := calc
    _ = (2*a-b)-b := by ring
    _ = 0 := sub_eq_zero.mpr mark
  exact ab (sub_eq_zero.mp ((mul_eq_zero.mp prod).resolve_left (by norm_num)))

end Widdershins.Planar
