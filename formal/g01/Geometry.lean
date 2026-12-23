import Std
namespace Geometry
variable {V P : Type}
def eval (edge : V → V → Prop) (b x : V → Prop) (i : V) : Prop :=
  b i ∨ ∃ j, edge j i ∧ x j

def run (edge : V → V → Prop) (b x : V → Prop) : Nat → V → Prop
  | 0 => x
  | k+1 => eval edge b (run edge b x k)

-- Port multiplicity disappears only in the existential Boolean rule.
theorem ports (parent : V → P → V) (active : V → P → Prop)
    (b x : V → Prop) (i : V) :
    eval (fun j v => ∃ p, active v p ∧ parent v p = j) b x i ↔
    b i ∨ ∃ p, active i p ∧ x (parent i p) := by
  constructor
  · rintro (h | ⟨j, ⟨p, a, rfl⟩, v⟩)
    · exact .inl h
    · exact .inr ⟨p,a,v⟩
  · rintro (h | ⟨p,a,v⟩)
    · exact .inl h
    · exact .inr ⟨_,⟨p,a,rfl⟩,v⟩

variable (e : V → V → Prop)
def near (s : V) : Nat → V → Prop
  | 0 => fun i => s = i
  | k+1 => fun i => s = i ∨ ∃ j, e j i ∧ near s k j

theorem cone (b c x y : V → Prop) (k : Nat) (i : V)
    (agree : ∀ s, near e s k i → (b s ↔ c s) ∧ (x s ↔ y s)) :
    run e b x k i ↔ run e c y k i := by
  induction k generalizing i with
  | zero => exact (agree i rfl).2
  | succ k ih =>
    have h := (agree i (.inl rfl)).1
    have sub (j : V) (a : e j i) := ih j (fun s w => agree s (.inr ⟨j,a,w⟩))
    simp only [run,eval,h]
    exact or_congr Iff.rfl (exists_congr fun j => and_congr_right (sub j))

theorem forget (rank : V → Nat) (inc : ∀ u v, e u v → rank u < rank v)
    (b x y : V → Prop) (k : Nat) (i : V) (h : rank i < k) :
    run e b x k i ↔ run e b y k i := by
  induction k generalizing i with
  | zero => omega
  | succ k ih =>
    simp only [run,eval]
    exact or_congr Iff.rfl (exists_congr fun j => and_congr_right fun a =>
      ih j (by have := inc j i a; omega))

def bottom (b : V → Prop) (k : Nat) := run e b (fun _ => False) k
theorem wave (b : V → Prop) (k : Nat) (i : V) :
    bottom e b (k+1) i ↔ ∃ s, b s ∧ near e s k i := by
  induction k generalizing i with
  | zero => simp [bottom,run,eval,near]
  | succ k ih =>
    change (b i ∨ ∃ j, e j i ∧ bottom e b (k+1) j) ↔ _
    constructor
    · rintro (a | ⟨j,h,u⟩)
      · exact ⟨i,a,.inl rfl⟩
      · obtain ⟨s,v,w⟩ := (ih j).mp u
        exact ⟨s,v,.inr ⟨j,h,w⟩⟩
    · rintro ⟨s,v,r⟩
      change s = i ∨ ∃ j, e j i ∧ near e s k j at r
      rcases r with h | ⟨j,h,w⟩
      · exact .inl (h ▸ v)
      · exact .inr ⟨j,h,(ih j).mpr ⟨s,v,w⟩⟩

theorem minimal (b x : V → Prop) (closed : ∀ i, eval e b x i → x i)
    (k : Nat) (i : V) : bottom e b k i → x i := by
  induction k generalizing i with
  | zero => exact False.elim
  | succ k ih =>
    rintro (h | ⟨j,a,v⟩)
    · exact closed i (.inl h)
    · exact closed i (.inr ⟨j,a,ih j v⟩)

-- Every new stale equation is covered, even when a receiver just committed.
theorem frontier (b x y dirty next : V → Prop) [DecidablePred dirty]
    (safe : ∀ i, ¬ dirty i → (eval e b x i ↔ x i))
    (commit : ∀ i, y i ↔ if dirty i then eval e b x i else x i)
    (publish : ∀ j i, e j i → ¬(x j ↔ y j) → next i)
    (i : V) (idle : ¬ next i) : eval e b y i ↔ y i := by
  classical
  have h (j : V) (a : e j i) : y j ↔ x j :=
    (Classical.byContradiction (fun ne => idle (publish j i a ne)) : x j ↔ y j).symm
  have eq : eval e b y i ↔ eval e b x i :=
    or_congr Iff.rfl (exists_congr fun j => and_congr_right (h j))
  rw [eq,commit]
  split
  · exact Iff.rfl
  · exact safe i (by assumption)

-- A path of length at most k witnesses all contributions from a fresh source.
def reach (b : V → Prop) (i : V) := ∃ k, bottom e b k i

theorem fixed (b : V → Prop) (i : V) :
    eval e b (reach e b) i ↔ reach e b i := by
  constructor
  · rintro (a | ⟨j,h,k,v⟩)
    · exact ⟨1,.inl a⟩
    · exact ⟨k+1,.inr ⟨j,h,v⟩⟩
  · rintro ⟨k,v⟩
    cases k with
    | zero => exact False.elim v
    | succ k =>
      rcases v with a | ⟨j,h,u⟩
      · exact .inl a
      · exact .inr ⟨j,h,k,u⟩

theorem insertion (b c : V → Prop) (add : ∀ i, b i → c i)
    (i : V) : reach e b i → reach e c i := by
  rintro ⟨k,h⟩
  apply minimal e b (reach e c) _ k i h
  intro j v
  apply (fixed e c j).mp
  exact v.imp (add j) id

-- At a fixed point any supported initial state below reachability gives the
-- least answer: the invariant never exceeds reach, and closure gives the reverse.
theorem sound (b x : V → Prop) (init : ∀ i, x i → reach e b i)
    (k : Nat) (closed : ∀ i, eval e b (run e b x k) i → run e b x k i)
    (i : V) : run e b x k i ↔ reach e b i := by
  constructor
  · clear closed
    induction k generalizing i with
    | zero => exact init i
    | succ k ih =>
      intro v
      apply (fixed e b i).mp
      rcases v with a | ⟨j,h,w⟩
      · exact .inl a
      · exact .inr ⟨j,h,ih j w⟩
  · rintro ⟨s,v⟩
    exact minimal e b _ closed s i v

-- Strictness of rank bound on the unidirectional prefix, with zero input.
theorem insufficient (k : Nat) :
    run (fun j i : Nat => i = j+1) (fun _ => False) (fun i => i = 0) k k ∧
    ¬ run (fun j i : Nat => i = j+1) (fun _ => False) (fun _ => False) k k := by
  induction k with
  | zero => exact ⟨rfl,id⟩
  | succ k ih =>
    constructor
    · exact .inr ⟨k,rfl,ih.1⟩
    · rintro (h | ⟨j,eq,w⟩)
      · exact h
      · have hj : k = j := Nat.succ.inj eq
        subst j
        exact ih.2 w

theorem site_bound (n a b : Nat) (positive : 0 < n) :
    (a % n)*n + b % n < n*n := by
  have h := Nat.mod_lt a positive
  have v := Nat.mod_lt b positive
  calc
    _ < (a%n)*n+n := Nat.add_lt_add_left v _
    _ = (a%n+1)*n := by rw [Nat.succ_mul]
    _ ≤ n*n := Nat.mul_le_mul_right n h

theorem wrap (x n : Nat) (h : x < n) : ((x+1)%n+n-1)%n = x := by
  by_cases h' : x+1 = n
  · rw [h',Nat.mod_self,Nat.zero_add,Nat.mod_eq_of_lt (by omega)]
    omega
  · rw [Nat.mod_eq_of_lt (by omega : x+1<n),show x+1+n-1=x+n by omega,
        Nat.add_mod_right,Nat.mod_eq_of_lt h]
end Geometry
#print axioms Geometry.ports
#print axioms Geometry.cone
#print axioms Geometry.forget
#print axioms Geometry.wave
#print axioms Geometry.minimal
#print axioms Geometry.frontier
#print axioms Geometry.fixed
#print axioms Geometry.insertion
#print axioms Geometry.sound
#print axioms Geometry.insufficient
#print axioms Geometry.site_bound
#print axioms Geometry.wrap
