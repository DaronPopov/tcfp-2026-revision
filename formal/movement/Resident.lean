import Repair
open Spatial MAC Repair
namespace Resident
variable {ι : Type} (g : Net ι) (a b : ι → W)

-- All received tuples satisfy the two local equations.
theorem certify (s : State ι)
    (coupling : s.2 = incoming g s.1)
    (phase : ∀ i, s.1 i = add (s.2 i) (b i)) :
    s = rep g b := by
  have aux (k : Nat) (i : ι) (r : g.rank i < k) : s.1 i = value g b i := by
    induction k generalizing i with
    | zero => omega
    | succ k ih =>
      have e := localEq g s.1 (value g b) i (by
        intro d hd
        have l := g.lower i d hd
        exact ih _ (by omega))
      rw [phase, coupling, e, fixed g b i]
  have t : s.1 = value g b := funext fun i => aux (g.rank i+1) i (by omega)
  exact Prod.ext t (by rw [coupling,t]; rfl)

-- One scalar earliest edited row suffices even across multiple columns.
theorem suffix (cut n : Nat) (same : ∀ i, g.rank i < cut → a i = b i)
    (size : ∀ i, g.rank i < n) (t : Nat) (fits : n-cut ≤ t+1) :
    steps g b (seed a b (rep g a)) t = rep g b := by
  apply seeded g a b (h := fun i => g.rank i + 1 - cut)
  · constructor
    · intro i z
      dsimp only at z
      exact same i (by omega)
    · intro i d hd h
      dsimp only at h ⊢
      have l := g.lower i d hd
      omega
  · intro i
    dsimp only
    have l := size i
    omega

theorem partition {α : Type} (loaded : ι → Bool) (z q grid : ι → α)
    (hz : ∀ i, loaded i = true → z i = grid i)
    (hq : ∀ i, loaded i = false → q i = grid i) :
    (fun i => if loaded i then z i else q i) = grid := by
  funext i
  cases e : loaded i
  · simp [e,hq i e]
  · simp [e,hz i e]

#print axioms certify
#print axioms suffix
#print axioms partition
end Resident
