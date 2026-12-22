namespace H05

-- Saturating increment projected onto reachable natural counter values.
def advance (limit : Nat) : Nat → Nat → Nat
  | 0, x => x
  | n+1, x => advance limit n (if x < limit then x+1 else x)

theorem counter (limit n x : Nat) (h : x ≤ limit) :
    advance limit n x = min limit (x+n) := by
  induction n generalizing x with
  | zero => simp [advance, Nat.min_eq_right h]
  | succ n ih =>
    simp only [advance]
    rw [ih _ (by split <;> omega)]
    split <;> omega

theorem bound (n : Nat) (h : 272186 ≤ n) :
    advance 262144 (n-2) 0 = 262144 ∧
    advance 10039 (n-2-262144-1) 0 = 10039 := by
  rw [counter _ _ _ (by omega), counter _ _ _ (by omega)]
  omega

#print axioms counter
#print axioms bound
end H05
