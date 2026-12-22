import Spatial
open Spatial MAC
namespace Repair
variable {ι : Type} (g : Net ι) (a b : ι → W)
abbrev State (α : Type) := (α → W) × (α → W)

def incoming (x : ι → W) (i : ι) :=
  add (mul (x (g.parent i false)) (g.coeff i false))
      (mul (x (g.parent i true)) (g.coeff i true))

def rep : State ι := (value g b, incoming g (value g b))
def tick (s : State ι) : State ι := (round2 g b s.1, incoming g s.1)
def steps (s : State ι) : Nat → State ι
  | 0 => s
  | n+1 => tick g b (steps s n)

theorem fixed (i : ι) : value g b i = add (incoming g (value g b) i) (b i) := by
  rw [value]
  unfold incoming
  have tap (d : Bool) : (if g.coeff i d = 0 then (0 : W)
      else mul (value g b (g.parent i d)) (g.coeff i d)) =
      mul (value g b (g.parent i d)) (g.coeff i d) := by
    split
    next hz => rw [hz,zeroMul]
    next => rfl
  simp only [dite_eq_ite,tap]

theorem stable : tick g b (rep g b) = rep g b := by
  apply Prod.ext
  · funext i
    exact (fixed g b i).symm
  · rfl

theorem localEq (x y : ι → W) (i : ι)
    (h : ∀ d, g.coeff i d ≠ 0 → x (g.parent i d) = y (g.parent i d)) :
    incoming g x i = incoming g y i := by
  have same (d : Bool) : mul (x (g.parent i d)) (g.coeff i d) =
      mul (y (g.parent i d)) (g.coeff i d) := by
    by_cases hz : g.coeff i d = 0
    · rw [hz,zeroMul,zeroMul]
    · rw [h d hz]
  unfold incoming
  rw [same,same]

-- A positive parent height propagates to every active child.
def Budget (h : ι → Nat) : Prop :=
  (∀ i, h i = 0 → a i = b i) ∧
  (∀ i d, g.coeff i d ≠ 0 → h (g.parent i d) ≠ 0 → h (g.parent i d) < h i)

def atSite (x y : State ι) (i : ι) := x.1 i = y.1 i ∧ x.2 i = y.2 i

theorem untouched {h : ι → Nat} (ok : Budget g a b h)
    (k : Nat) (i : ι) (r : g.rank i < k) (z : h i = 0) :
    atSite (rep g a) (rep g b) i := by
  induction k generalizing i with
  | zero => omega
  | succ k ih =>
    have eq := localEq g (value g a) (value g b) i (by
      intro d hd
      have l := g.lower i d hd
      have prop := ok.2 i d hd
      exact (ih _ (by omega) (by omega)).1)
    refine ⟨?_,eq⟩
    change value g a i = value g b i
    rw [fixed g a i,fixed g b i,eq,ok.1 i z]

theorem settled {h : ι → Nat} (ok : Budget g a b h) (s : State ι)
    (clean : ∀ i, h i = 0 → atSite s (rep g a) i)
    (t : Nat) (i : ι) (ht : h i ≤ t) :
    atSite (steps g b s t) (rep g b) i := by
  induction t generalizing i with
  | zero =>
    have z : h i = 0 := by omega
    have old := clean i z
    have eq := untouched g a b ok (g.rank i + 1) i (by omega) z
    exact ⟨old.1.trans eq.1,old.2.trans eq.2⟩
  | succ t ih =>
    have eq := localEq g (steps g b s t).1 (value g b) i (by
      intro d hd
      have prop := ok.2 i d hd
      exact (ih _ (by omega)).1)
    exact ⟨(congrArg (fun v => add v (b i)) eq).trans (fixed g b i).symm,eq⟩

theorem repair {h : ι → Nat} (ok : Budget g a b h) (s : State ι)
    (clean : ∀ i, h i = 0 → atSite s (rep g a) i)
    (t : Nat) (bound : ∀ i, h i ≤ t) :
    steps g b s t = rep g b := by
  have eq (i : ι) := settled g a b ok s clean t i (bound i)
  exact Prod.ext (funext fun i => (eq i).1) (funext fun i => (eq i).2)

def seed (s : State ι) : State ι :=
  (fun i => if a i = b i then s.1 i else add (s.2 i) (b i), s.2)

theorem seeded {h : ι → Nat} (ok : Budget g a b h) (t : Nat)
    (bound : ∀ i, h i ≤ t+1) :
    steps g b (seed a b (rep g a)) t = rep g b := by
  have first : seed a b (rep g a) = tick g b (rep g a) := by
    apply Prod.ext
    · funext i
      change (if a i = b i then value g a i else _) =
        add (incoming g (value g a) i) (b i)
      split
      next e => rw [fixed g a i,e]
      next => rfl
    · rfl
  have shift (k : Nat) : steps g b (tick g b (rep g a)) k = steps g b (rep g a) (k+1) := by
    induction k with
    | zero => rfl
    | succ k ih => exact congrArg (tick g b) ih
  rw [first,shift]
  exact repair g a b ok _ (fun _ _ => ⟨rfl,rfl⟩) _ bound

theorem reload (s : State ι) (t : Nat) (bound : ∀ i, g.rank i < t) :
    steps g b s t = rep g b := by
  apply repair g b b (h := fun i => g.rank i+1) _ s _ t bound
  · exact ⟨fun _ _ => rfl,fun i d hd _ => Nat.succ_lt_succ (g.lower i d hd)⟩
  · intro i hz
    simp at hz

-- Each version selects a certified transfer. This includes zero-step seeded edits.
theorem chain (inputs : Nat → ι → W) (states : Nat → State ι)
    (initial : states 0 = rep g (inputs 0))
    (h : Nat → ι → Nat) (t : Nat → Nat)
    (ok : ∀ k, Budget g (inputs k) (inputs (k+1)) (h k))
    (bound : ∀ k i, h k i ≤ t k + 1)
    (advance : ∀ k, states (k+1) =
      steps g (inputs (k+1)) (seed (inputs k) (inputs (k+1)) (states k)) (t k))
    (k : Nat) : states k = rep g (inputs k) := by
  induction k with
  | zero => exact initial
  | succ k ih =>
    rw [advance,ih]
    exact seeded _ _ _ (ok k) _ (bound k)

def fold (xs : List W) (p : W) := xs.foldl add p

def Fits : List W → Int → Prop
  | [], _ => True
  | x::xs, s => -2147483648 ≤ s+x.toInt ∧ s+x.toInt ≤ 2147483647 ∧ Fits xs (s+x.toInt)

theorem exactFold (xs : List W) (p : W) (h : Fits xs p.toInt) :
    (fold xs p).toInt = p.toInt + (xs.map BitVec.toInt).sum := by
  induction xs generalizing p with
  | nil => simp [fold]
  | cons x xs ih =>
    rw [Fits] at h
    have e := ordered p x h.1 h.2.1
    change (fold xs (add p x)).toInt = _
    rw [ih _ (e.symm ▸ h.2.2),e]
    simp [Int.add_assoc]

theorem safeDelta (x y d : W)
    (lo : -2147483648 ≤ x.toInt+d.toInt) (hi : x.toInt+d.toInt ≤ 2147483647)
    (exactSum : y.toInt = x.toInt+d.toInt) : add x d = y :=
  BitVec.eq_of_toInt_eq ((ordered x d lo hi).trans exactSum.symm)

theorem prefixDelta (old new : List W) (p d : W)
    (ho : Fits old p.toInt) (hn : Fits new p.toInt)
    (hd : d.toInt = (new.map BitVec.toInt).sum - (old.map BitVec.toInt).sum) :
    add (fold old p) d = fold new p := by
  have x := exactFold old p ho
  have y := exactFold new p hn
  have z := range32 (fold new p)
  apply safeDelta <;> omega

theorem clipped :
    let f := fun (m : W) => add (add 2147483647 m) 0xffffffff
    f 0 = f 1 ∧ add (f 1) 0xffffffff ≠ f 0 := by decide
#print axioms fixed
#print axioms stable
#print axioms localEq
#print axioms untouched
#print axioms settled
#print axioms repair
#print axioms seeded
#print axioms reload
#print axioms chain
#print axioms exactFold
#print axioms safeDelta
#print axioms prefixDelta
#print axioms clipped
end Repair
