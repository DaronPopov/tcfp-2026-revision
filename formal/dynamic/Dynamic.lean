import Bounds
namespace Dynamic
open MAC

def bit (b : Bool) : W := if b then 2147483647 else 0

theorem boolean (a b c : Bool) :
    add (add (bit a) (bit b)) (bit c) = bit (a || b || c) := by
  cases a <;> cases b <;> cases c <;> decide

theorem gate (a g : Bool) :
    mul (bit a) (if g then 65536 else 0) = bit (a && g) := by
  cases a <;> cases g <;> decide

variable {V A E : Type}

-- A reference satisfying the ranked equations agrees with every sufficiently old run.
theorem settle (F : (V → A) → V → A) (rank : V → ℕ)
    (dep : ∀ x y i, (∀ j, rank j < rank i → x j = y j) → F x i = F y i)
    (z x : V → A) (fixed : F z = z) (t : ℕ) (i : V) (hi : rank i < t) :
    (F^[t] x) i = z i := by
  induction t generalizing i with
  | zero => omega
  | succ t ih =>
    rw [Function.iterate_succ_apply']
    exact (dep _ z i (fun j hj => ih j (by omega))).trans (congrFun fixed i)

-- Only cells marked D may be stale. Agreement expands one rank each iteration.
theorem repair (F : (V → A) → V → A) (rank : V → ℕ) (D : V → Prop)
    (safe : ∀ x y i, ¬D i → (∀ j, ¬D j → x j = y j) → F x i = F y i)
    (dep : ∀ x y i, (∀ j, rank j < rank i → x j = y j) → F x i = F y i)
    (z x : V → A) (fixed : F z = z) (init : ∀ i, ¬D i → x i = z i)
    (m : ℕ) (floorRank : ∀ i, D i → m ≤ rank i) (t : ℕ) :
    ∀ i, ¬D i ∨ rank i < m+t → (F^[t] x) i = z i := by
  induction t with
  | zero =>
    intro i hi
    apply init i
    intro h
    have := floorRank i h
    have below := hi.resolve_left (fun hn => hn h)
    omega
  | succ t ih =>
    intro i hi
    rw [Function.iterate_succ_apply']
    apply Eq.trans _ (congrFun fixed i)
    rcases hi with h | h
    · exact safe _ _ i h (fun j hj => ih j (Or.inl hj))
    · exact dep _ _ i (fun j hj => ih j (Or.inr (by omega)))

-- Time-dependent rules may differ off the backward cone.
theorem history (d : V → V → ℕ) (refl : ∀ i, d i i = 0)
    (tri : ∀ i j k, d i k ≤ d i j + d j k)
    (step : E → (V → A) → V → A)
    (locality : ∀ e x y i, (∀ j, d i j ≤ 1 → x j = y j) → step e x i = step e y i)
    (u v : ℕ → E) (x y : ℕ → V → A)
    (hx : ∀ t, x (t+1) = step (u t) (x t)) (hy : ∀ t, y (t+1) = step (v t) (y t))
    (T : ℕ) (i : V) (init : ∀ j, d i j ≤ T → x 0 j = y 0 j)
    (events : ∀ t j, d i j + t < T → ∀ z, step (u t) z j = step (v t) z j) :
    x T i = y T i := by
  have aux : ∀ t j, d i j + t ≤ T → x t j = y t j := by
    intro t
    induction t with
    | zero => exact fun j h => init j (by omega)
    | succ t ih =>
      intro j h
      rw [hx,hy]
      apply Eq.trans _ (events t j (by omega) _)
      apply locality
      intro k hk
      have := tri i j k
      exact ih k (by omega)
  exact aux T i (by simp [refl])

#print axioms boolean
#print axioms gate
#print axioms settle
#print axioms repair
#print axioms history
end Dynamic
