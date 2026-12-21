import Machine
import Mathlib.Topology.MetricSpace.Contracting
import Mathlib.Data.Matrix.Mul
open Function Filter Topology
open scoped NNReal
namespace Ideal
variable {V : Type} [AddCommGroup V] (A B : V →+ V) (b c x : V)
def affine (L : V →+ V) (d y : V) := L y + d
theorem composition : affine B c (affine A b x) = affine (B.comp A) (B b + c) x := by
  simp [affine, add_assoc]
theorem expand (n : ℕ) :
    (affine A b)^[n] x = A^[n] x + ∑ i ∈ Finset.range n, A^[i] b := by
  induction n generalizing x with
  | zero => simp
  | succ n ih =>
    rw [iterate_succ_apply, ih, Finset.sum_range_succ, iterate_succ_apply]
    have h : ∀ k : ℕ, ∀ y z, A^[k] (y + z) = A^[k] y + A^[k] z := by
      intro k
      induction k with
      | zero => simp
      | succ k hk => simp [iterate_succ_apply', hk]
    unfold affine
    rw [h]
    ac_rfl
theorem forget (n : ℕ) :
    (∀ y z, (affine A b)^[n] y = (affine A b)^[n] z) ↔ ∀ y, A^[n] y = 0 := by
  constructor
  · intro h y
    have e := h y 0
    rw [expand, expand] at e
    exact (add_right_cancel e).trans (iterate_fixed (map_zero A) n)
  · intro h y z
    rw [expand, expand, h y, h z]
theorem solve (n : ℕ) (h : ∀ y, A^[n] y = 0) :
    IsFixedPt (affine A b) ((affine A b)^[n] x) ∧
    ∀ y, IsFixedPt (affine A b) y → y = (affine A b)^[n] x := by
  have t := (forget A b n).mpr h
  constructor
  · unfold IsFixedPt
    rw [← iterate_succ_apply' (affine A b) n x, iterate_succ_apply, t (affine A b x) x]
  · intro y hy
    exact (iterate_fixed hy n).symm.trans (t y x)
theorem certificate {X : Type} [MetricSpace X] [CompleteSpace X] [Nonempty X]
    {f : X → X} {q : ℝ≥0} (h : ContractingWith q f) (u : X) :
    ∃ p, IsFixedPt f p ∧ (∀ y, IsFixedPt f y → y = p) ∧
    Tendsto (fun n => f^[n] u) atTop (𝓝 p) ∧ dist u p ≤ dist u (f u) / (1 - q) :=
  ⟨_,h.fixedPoint_isFixedPt,fun _ => h.fixedPoint_unique,h.tendsto_iterate_fixedPoint u,
    h.dist_fixedPoint_le u⟩
end Ideal
#print axioms MAC.extend
#print axioms MAC.range32
#print axioms MAC.resetClears
#print axioms MAC.timing
#print axioms Ideal.composition
#print axioms Ideal.expand
#print axioms Ideal.forget
#print axioms Ideal.solve
#print axioms Ideal.certificate
#print axioms MAC.roundtrip
#print axioms MAC.clipping
#print axioms MAC.floorBound
#print axioms MAC.zeroMul
#print axioms MAC.fullIdentity
#print axioms MAC.addZero
#print axioms MAC.startZero
#print axioms MAC.shift
#print axioms MAC.stall
#print axioms MAC.notAdditive

theorem accumulation (E : ℕ → ℝ) (q ε : ℝ) (hq : 0 ≤ q) (lt : q < 1)
    (step : ∀ n, E (n+1) ≤ q * E n + ε) (t : ℕ) :
    E t ≤ q^t * E 0 + ε * (1 - q^t) / (1 - q) := by
  induction t with
  | zero => simp
  | succ t ih =>
    calc
      _ ≤ q * E t + ε := step t
      _ ≤ q * (q^t * E 0 + ε * (1 - q^t) / (1 - q)) + ε := by gcongr
      _ = _ := by
        have hn : 1 - q ≠ 0 := (sub_pos.mpr lt).ne'
        rw [pow_succ]
        field_simp
        ring
#print axioms accumulation
#print axioms MAC.route
#print axioms MAC.period
#print axioms MAC.halve
#print axioms MAC.halfFixed

theorem repeats {S : Type} [Finite S] (f : S → S) (x : S) :
    ∃ i j : ℕ, i < j ∧ ∀ n, f^[n+i] x = f^[n+j] x := by
  obtain ⟨i,j,hij,he⟩ := Finite.exists_ne_map_eq_of_infinite (fun i : ℕ => f^[i] x)
  have aux : ∀ a b : ℕ, a < b → f^[a] x = f^[b] x →
      ∃ i j : ℕ, i < j ∧ ∀ n, f^[n+i] x = f^[n+j] x := by
    intro a b h e
    exact ⟨a,b,h,fun n => by rw [iterate_add_apply, iterate_add_apply, e]⟩
  rcases lt_or_gt_of_ne hij with h|h
  · exact aux i j h he
  · exact aux j i h he.symm
#print axioms repeats

namespace Prefix
open MAC
/-- One column indexed from the cut. Rows 0..6 participate in hardware. -/
def sweep (b x : ℕ → W) : ℕ → W
  | 0 => b 0
  | r+1 => add (x r) (b (r+1))
def total (b : ℕ → W) : ℕ → W
  | 0 => b 0
  | r+1 => add (total b r) (b (r+1))
theorem ready (b x : ℕ → W) (r n : ℕ) (h : r < n) :
    (sweep b)^[n] x r = total b r := by
  induction r generalizing n with
  | zero =>
    cases n with
    | zero => omega
    | succ k => rw [iterate_succ_apply']; rfl
  | succ r ih =>
    cases n with
    | zero => omega
    | succ k =>
      rw [iterate_succ_apply', sweep, total, ih k (by omega)]
theorem exactSum (b : ℕ → W) (r : ℕ)
    (h : ∀ k ≤ r, let s := ∑ i ∈ Finset.range (k+1), (b i).toInt;
                   -2147483648 ≤ s ∧ s ≤ 2147483647) :
    (total b r).toInt = ∑ i ∈ Finset.range (r+1), (b i).toInt := by
  induction r with
  | zero => simp [total]
  | succ r ih =>
    have bound := h (r+1) le_rfl
    dsimp only at bound
    rw [Finset.sum_range_succ] at bound
    rw [total, add, clipping, ih (fun k hk => h k (by omega)), Finset.sum_range_succ _ (r+1)]
    omega
end Prefix
#print axioms Prefix.ready
#print axioms Prefix.exactSum
#print axioms MAC.drained
theorem disjoint (g : MAC.Grid) (a b : MAC.Site) (x y : MAC.W) (h : a ≠ b) :
    Function.update (Function.update g a x) b y =
    Function.update (Function.update g b y) a x := by
  funext i
  by_cases ha : i = a
  · subst i
    simp [h]
  · by_cases hb : i = b
    · subst i
      simp [ha]
    · simp [ha,hb]
#print axioms disjoint
