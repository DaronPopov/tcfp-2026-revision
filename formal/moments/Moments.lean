import Screen
namespace Moments

def energy (xs : List ℤ) := (xs.map fun x => x^2).sum
def loss (xs : List ℤ) (c : ℤ) := (xs.map fun x => (x-c)^2).sum
def query (s e t c : ℤ) := e-2*c*s+t*c^2

theorem sufficient (xs : List ℤ) (c : ℤ) :
    loss xs c = query xs.sum (energy xs) xs.length c := by
  unfold loss query energy
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons,List.length_cons,Nat.cast_add,Nat.cast_one]
    rw [ih]
    ring

theorem necessary (s e u v t : ℤ)
    (h : ∀ c ∈ ([0,1] : List ℤ), query s e t c = query u v t c) :
    s=u ∧ e=v := by
  have a := h 0 (by simp)
  have b := h 1 (by simp)
  simp [query] at a b
  omega

theorem merge (xs ys : List ℤ) :
    ((xs++ys).sum,energy (xs++ys)) = (xs.sum+ys.sum,energy xs+energy ys) := by
  simp [energy]

def clip (x : ℤ) := max (-2147483648) (min 2147483647 x)
def scan (x edge : ℕ → ℤ) : ℕ → ℕ → ℤ
  | 0,i => x i
  | k+1,0 => edge k
  | k+1,i+1 => clip (scan x edge k i + x (i+1))

theorem diagonal (x edge : ℕ → ℤ) (h : ∀ i, |x i| ≤ 268435456)
    (k : ℕ) (hk : k ≤ 6) :
    scan x edge k k = ∑ i ∈ Finset.range (k+1), x i ∧
    |scan x edge k k| ≤ (k+1:ℤ)*268435456 := by
  induction k with
  | zero => simp [scan,h]
  | succ k ih =>
    obtain ⟨a,b⟩ := ih (by omega)
    have c := h (k+1)
    rw [scan,Finset.sum_range_succ x (k+1),← a]
    unfold clip
    rw [abs_le] at b c
    rw [abs_le]
    omega

theorem joint (x left right : ℕ → ℤ) (h : ∀ i, |x i| ≤ 16384)
    (k : ℕ) (hk : k ≤ 6) :
    (scan (fun i => 256*x i) left k k,scan (fun i => (x i)^2) right k k) =
    (256*(∑ i ∈ Finset.range (k+1), x i),∑ i ∈ Finset.range (k+1), (x i)^2) := by
  have a : ∀ i, |256*x i| ≤ 268435456 := by
    intro i
    have := abs_le.mp (h i)
    rw [abs_le]
    omega
  have b : ∀ i, |(x i)^2| ≤ 268435456 := by
    intro i
    rw [abs_of_nonneg (sq_nonneg _)]
    have := abs_le.mp (h i)
    nlinarith
  rw [(diagonal _ left a k hk).1,(diagonal _ right b k hk).1,Finset.mul_sum]

theorem orderCollision :
    energy [1,0] = energy [0,1] ∧ ([1,0] : List ℤ).sum = ([0,1] : List ℤ).sum ∧
    loss [0] 0 ≠ loss [1] 0 := by decide

theorem signCollision :
    energy [1] = energy [-1] ∧ (1:ℤ)*1 ≠ (-1)*1 ∧ loss [1] 1 ≠ loss [-1] 1 := by decide

#print axioms sufficient
#print axioms necessary
#print axioms merge
#print axioms diagonal
#print axioms joint
#print axioms orderCollision
#print axioms signCollision
end Moments
