import Machine
open MAC
namespace Spatial

-- Zero coefficient severs an outgoing edge. Two ports include a disabled west port.
structure Net (ι : Type) where
  parent : ι → Bool → ι
  coeff : ι → Bool → W
  rank : ι → Nat
  lower : ∀ i d, coeff i d ≠ 0 → rank (parent i d) < rank i

variable {ι : Type} (g : Net ι) (b : ι → W)

def round2 (x : ι → W) (i : ι) : W :=
  let tap := fun d => mul (x (g.parent i d)) (g.coeff i d)
  add (add (tap false) (tap true)) (b i)

def run (x : ι → W) : Nat → ι → W
  | 0 => x
  | k+1 => round2 g b (run x k)

-- Independent well-founded evaluation, no initial phase argument.
def value (i : ι) : W :=
  let tap := fun d =>
    if _h : g.coeff i d = 0 then (0 : W)
    else mul (value (g.parent i d)) (g.coeff i d)
  add (add (tap false) (tap true)) (b i)
termination_by g.rank i
decreasing_by all_goals exact g.lower _ _ _h

theorem exactAt (x : ι → W) (k : Nat) (i : ι) (h : g.rank i < k) :
    run g b x k i = value g b i := by
  induction k generalizing i with
  | zero => omega
  | succ k ih =>
    have link (d : Bool) :
        mul (run g b x k (g.parent i d)) (g.coeff i d) =
        (if g.coeff i d = 0 then 0 else mul (value g b (g.parent i d)) (g.coeff i d)) := by
      split
      next hz => rw [hz,zeroMul]
      next hn => rw [ih _ (by have := g.lower i d hn; omega)]
    rw [run,round2,value]
    simp only [link,dite_eq_ite]

theorem forget (x y : ι → W) (k : Nat) (h : ∀ i, g.rank i < k) :
    run g b x k = run g b y k := by
  funext i
  rw [exactAt g b x k i (h i),exactAt g b y k i (h i)]

theorem source (i : ι) (hi : g.rank i = 0) : value g b i = b i := by
  have off (d : Bool) : g.coeff i d = 0 := by
    apply Classical.byContradiction
    intro hn
    have := g.lower i d hn
    omega
  rw [value]
  simp [off]
  exact (congrArg (fun x => add x (b i)) (startZero 0)).trans (startZero _)

-- The actual full-precision N,S,E,W MAC on the masked snapshot.
theorem twoPorts (a s e w : W) :
    retire ⟨false,true,true,#[a,s,e,w,65536,0,0,65536]⟩ = add a w := by
  change add (add (add (add 0 (mul a 65536)) (mul s 0)) (mul e 0)) (mul w 65536) = _
  rw [fullIdentity,fullIdentity,zeroMul,zeroMul,startZero,addZero,addZero]

theorem binary (a b : W) (ha : a = 0 ∨ a = 2147483647)
    (hb : b = 0 ∨ b = 2147483647) :
    add a b = (if a = 0 ∧ b = 0 then 0 else 2147483647) := by
  rcases ha with rfl | rfl <;> rcases hb with rfl | rfl <;> decide

theorem ordered (x y : W) (l : -2147483648 ≤ x.toInt+y.toInt)
    (u : x.toInt+y.toInt ≤ 2147483647) :
    (add x y).toInt = x.toInt+y.toInt := by
  unfold add
  rw [clipping]
  omega

-- Rank schedules on concrete coordinates. Both parents drop diagonal rank.
def diag (n r c : Nat) := (r+c)%n
def seg (n r : Nat) := if n = 2 then 0 else if r < 3 then r else r-3
def predN (n r : Nat) := (r+n-1)%n
def valid (n : Nat) : Prop := ∀ r c : Fin n,
  let a := predN n r.val
  let w := predN n c.val
  let k := diag n r.val c.val
  (diag n a c.val = n-1 ∨ diag n a c.val < k) ∧
  (diag n r.val w = n-1 ∨ diag n r.val w < k) ∧
  (n = 2 ∨ a = 2 ∨ a = 6 ∨ seg n a < seg n r.val) ∧
  seg n r.val < (if n = 2 then 1 else 4) ∧ k < n

theorem layouts : valid 2 ∧ valid 7 := by unfold valid; decide
-- Construct the concrete networks. False selects the north port.
abbrev Cell (n : Nat) := Fin n × Fin n
def before (n : Nat) (i : Fin n) : Fin n :=
  ⟨predN n i.val, Nat.mod_lt _ (Nat.zero_lt_of_lt i.isLt)⟩

def cone (n : Nat) (ok : valid n) : Net (Cell n) where
  parent i d := if d then (i.1,before n i.2) else (before n i.1,i.2)
  coeff i d :=
    let r := if d then diag n i.1.val (predN n i.2.val) else diag n (predN n i.1.val) i.2.val
    if r = n-1 then 0 else 65536
  rank i := diag n i.1.val i.2.val
  lower := by
    intro i d h
    obtain ⟨hn,hw,_⟩ := ok i.1 i.2
    cases d
    · exact hn.resolve_left (fun e => h (if_pos e))
    · exact hw.resolve_left (fun e => h (if_pos e))

def splitNet (n : Nat) (ok : valid n) : Net (Cell n) where
  parent i _ := (before n i.1,i.2)
  coeff i d :=
    let a := predN n i.1.val
    if d = true ∨ n = 2 ∨ a = 2 ∨ a = 6 then 0 else 65536
  rank i := seg n i.1.val
  lower := by
    intro i d h
    have l := (ok i.1 i.2).2.2.1
    rcases l with e|e|e|e
    · exact False.elim (h (if_pos (.inr (.inl e))))
    · exact False.elim (h (if_pos (.inr (.inr (.inl e)))))
    · exact False.elim (h (if_pos (.inr (.inr (.inr e)))))
    · exact e

theorem grids (n : Nat) (size : n = 2 ∨ n = 7) (bias initial : Cell n → W) :
    let ok : valid n := by rcases size with h|h <;> subst n; exact layouts.1; exact layouts.2
    run (cone n ok) bias initial n = value (cone n ok) bias ∧
    run (splitNet n ok) bias initial (if n = 2 then 1 else 4) = value (splitNet n ok) bias := by
  intro ok
  constructor
  · funext i
    exact exactAt _ _ _ _ _ (ok i.1 i.2).2.2.2.2
  · funext i
    exact exactAt _ _ _ _ _ (ok i.1 i.2).2.2.2.1

theorem relevant (i : ι) (hi : g.rank i = 0) (b' : ι → W) (h : b i ≠ b' i) :
    value g b i ≠ value g b' i := by
  rw [source g b i hi, source g b' i hi]
  exact h

#print axioms grids
#print axioms relevant
#print axioms exactAt
#print axioms forget
#print axioms source
#print axioms twoPorts
#print axioms binary
#print axioms ordered
#print axioms layouts
end Spatial
