import Pipeline
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
open MAC Spatial
namespace Screen

def cap (z : ℤ) := min 2147483647 z

theorem adc (k : ℤ) (lo : -32768 ≤ k) (hi : k ≤ 32767)
    (w : W) (packed : w.toInt = 256*k) : (mul w w).toInt = k^2 := by
  have upper : k^2 ≤ 1073741824 := by nlinarith
  have lower : 0 ≤ k^2 := sq_nonneg _
  have e : 256*k*(256*k) = k^2 * 65536 := by ring
  unfold mul
  rw [clipping,packed,e,Int.mul_ediv_cancel _ (by decide : (65536 : ℤ) ≠ 0)]
  omega

theorem join (x y : ℤ) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    cap (cap x + cap y) = cap (x+y) := by
  unfold cap
  omega

theorem lane (x y : W) (hx : 0 ≤ x.toInt) (hy : 0 ≤ y.toInt) :
    (add x y).toInt = cap (x.toInt+y.toInt) := by
  unfold add cap
  rw [clipping]
  omega

theorem merge (xs : List ℤ) (h : ∀ x ∈ xs, 0 ≤ x) :
    cap (xs.map cap).sum = cap xs.sum := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    have a := h x (by simp)
    have b : ∀ y ∈ xs, 0 ≤ y := fun y hy => h y (by simp [hy])
    have e : 0 ≤ xs.sum := List.sum_nonneg b
    have f := ih b
    simp only [List.map_cons,List.sum_cons]
    unfold cap at *
    omega

def upper (e bound : ℤ) := if cap e = 2147483647 then bound else cap e

theorem safeBlock (e bound : ℤ) (h : e ≤ bound) : e ≤ upper e bound := by
  unfold upper cap
  split <;> omega

variable {ι : Type}
theorem screen (s : Finset ι) (f g : ι → ℤ) (u v k : ℤ)
    (a : ∑ i ∈ s, f i ^ 2 ≤ u) (b : ∑ i ∈ s, g i ^ 2 ≤ v) :
    (k^2 ≤ u*v ∧ k^2 ≤ (∑ i ∈ s, f i * g i)^2) ↔
      k^2 ≤ (∑ i ∈ s, f i * g i)^2 := by
  have nn (z : ι → ℤ) : 0 ≤ ∑ i ∈ s, z i ^ 2 :=
    Finset.sum_nonneg (fun _ _ => sq_nonneg _)
  exact ⟨And.right,fun h => ⟨h.trans ((Finset.sum_mul_sq_le_sq_mul_sq s f g).trans
    (mul_le_mul a b (nn g) ((nn f).trans a))),h⟩⟩

theorem disjoint (id : ℕ → ℕ) (inj : Function.Injective id)
    (i j p q : ℕ) (a : i < j) (b : p < q) (different : (i,j) ≠ (p,q)) :
    (min (id i) (id j),max (id i) (id j)) ≠
    (min (id p) (id q),max (id p) (id q)) := by
  intro eq
  have same : (id i = id p ∧ id j = id q) ∨ (id i = id q ∧ id j = id p) := by
    simp only [Prod.mk.injEq] at eq
    omega
  rcases same with h | h
  · exact different (Prod.ext (inj h.1) (inj h.2))
  · have := inj h.1
    have := inj h.2
    omega

theorem settled (net : Net ι) (energy : ι → W) (n : ℕ)
    (bound : ∀ i, net.rank i ≤ n) :
    run net energy energy n = value net energy :=
  funext fun i => Pipeline.initialized net energy energy (fun _ _ => rfl) n i (bound i)

theorem clippedBound : cap (2*1073741824) < 2147483648 := by decide

-- Outside the diagonal cone even an arbitrary changing boundary is harmless.
def column (x edge : ℕ → ℤ) : ℕ → ℕ → ℤ
  | 0, i => cap (x i)
  | k+1, 0 => edge k
  | k+1, i+1 => cap (column x edge k i + x (i+1))

theorem terminal (x edge : ℕ → ℤ) (hx : ∀ i, 0 ≤ x i) (k : ℕ) :
    column x edge k k = cap (∑ i ∈ Finset.range (k+1), x i) := by
  induction k with
  | zero => simp [column]
  | succ k ih =>
    rw [column,ih,Finset.sum_range_succ x (k+1)]
    have a : 0 ≤ ∑ i ∈ Finset.range (k+1), x i := Finset.sum_nonneg (fun i _ => hx i)
    have b := hx (k+1)
    unfold cap
    omega

#print axioms terminal
#print axioms adc
#print axioms join
#print axioms lane
#print axioms merge
#print axioms safeBlock
#print axioms screen
#print axioms disjoint
#print axioms settled
#print axioms clippedBound
end Screen
