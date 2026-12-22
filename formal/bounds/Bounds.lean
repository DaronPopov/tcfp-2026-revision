import Moments
namespace Resident
open Moments
variable {V A : Type}

-- distance is measured from observation back toward inputs.
theorem cone (d : V → V → ℕ) (refl : ∀ i, d i i = 0)
    (tri : ∀ i j k, d i k ≤ d i j + d j k)
    (r : ℕ) (F : (V → A) → V → A)
    (radius : ∀ x y i, (∀ j, d i j ≤ r → x j = y j) → F x i = F y i)
    (x y : V → A) (t : ℕ) (i : V)
    (same : ∀ j, d i j ≤ t*r → x j = y j) :
    (F^[t] x) i = (F^[t] y) i := by
  induction t generalizing i with
  | zero => exact same i (by simp [refl])
  | succ t ih =>
    rw [Function.iterate_succ_apply',Function.iterate_succ_apply']
    apply radius
    intro j hj
    apply ih
    intro k hk
    apply same
    have := tri i j k
    rw [Nat.succ_mul]
    omega

theorem affine (xs : List ℤ) (a b : ℤ) :
    let ys := xs.map fun x => a*x+b
    ys.sum = a*xs.sum+xs.length*b ∧
    energy ys = a^2*energy xs+2*a*b*xs.sum+xs.length*b^2 := by
  induction xs with
  | nil => simp [energy]
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons,List.length_cons,Nat.cast_add,Nat.cast_one,energy] at *
    rw [ih.1,ih.2]
    constructor <;> ring

theorem serial (p q : (V → A) → V → A) (x : V → A)
    (keep : (V → A) → V → A) (h : ∀ i, keep (p x) i = p x i) :
    q (keep (p x)) = (q ∘ p) x := by
  rw [funext h]
  rfl

theorem noCrossover (initCPU initDevice later : ℕ) (h : initCPU < initDevice) :
    initCPU + later < initDevice + later := by omega

theorem lossOfOrder :
    energy [0,1] = energy [1,0] ∧
    energy [0,1] ≠ energy [1,1] := by decide

#print axioms cone
#print axioms affine
#print axioms serial
#print axioms noCrossover
#print axioms lossOfOrder
end Resident
