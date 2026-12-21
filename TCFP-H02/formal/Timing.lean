namespace H02
def period : Nat := 2^64
def elapsed (a b : Nat) := (b + period - a) % period
theorem bounded (a d : Nat) (ha : a < period) (hd : d < period) :
    elapsed a ((a+d)%period) = d := by
  unfold elapsed period at *
  omega
theorem composition (a b c : Nat) (h : a ≤ b) (g : b ≤ c) :
    b-a + (c-b) = c-a := by omega
theorem projection {X Y : Type} (f : X → X) (g : X → Y → Y) (x : X) (y : Y) :
    Prod.fst (f x,g x y) = f x := rfl
#print axioms bounded
#print axioms composition
#print axioms projection
end H02
