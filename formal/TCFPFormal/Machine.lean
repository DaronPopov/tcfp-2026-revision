import Std
namespace MAC
abbrev W := BitVec 32
def clip (x : Int) : W := BitVec.ofInt 32 (max (-2147483648) (min 2147483647 x))
def add (x y : W) := clip (x.toInt + y.toInt)
def mul (x y : W) := clip (x.toInt * y.toInt / 65536)
structure Input where
  reset : Bool
  start : Bool
  full : Bool
  words : Array W
def tap (i : Input) (k : Nat) : W :=
  let q := fun (x : W) => if i.full then x else x &&& 0xfffff000
  mul (q (i.words[k]?.getD 0)) (q (i.words[k+4]?.getD 0))
def retire (i : Input) := add (add (add (add 0 (tap i 0)) (tap i 1)) (tap i 2)) (tap i 3)
structure State where
  pending : Option (Nat × Input)
  acc : W
  out : W
  done : Bool
def init : State := ⟨none,0,0,false⟩
def step (s : State) (i : Input) : State :=
  if i.reset then init else
  match s.pending with
  | none => if i.start then ⟨some (0,i),0,s.out,false⟩ else {s with done := false}
  | some (k,j) =>
    let a := if k < 2 then s.acc else add s.acc (tap j (k-2))
    if k == 5 then ⟨none,a,a,true⟩ else ⟨some (k+1,j),a,s.out,false⟩
theorem resetClears (s : State) (i : Input) : step s {i with reset := true} = init := rfl
def live (i : Input) := {i with reset := false}
theorem timing (i a b c d e f : Input) (old : W) :
    let j := {i with reset := false, start := true}
    let s := step {init with out := old} j
    let t := [a,b,c,d,e].foldl (fun x y => step x (live y)) s
    (t.out,t.done) = (old,false) ∧
    step t (live f) = (⟨none,retire j,retire j,true⟩ : State) := by
  exact ⟨rfl,rfl⟩
theorem extend (x : W) : (x.signExtend 64).truncate 32 = x := by
  apply BitVec.eq_of_getElem_eq
  intro i hi
  have h : i < 64 := by omega
  rw [BitVec.getElem_setWidth, BitVec.getLsbD_eq_getElem h, BitVec.getElem_signExtend, dif_pos hi]
theorem range32 (x : W) : -2147483648 ≤ x.toInt ∧ x.toInt ≤ 2147483647 := by
  have h := BitVec.toInt_lt (x := x)
  have l := BitVec.le_toInt x
  omega
end MAC
namespace MAC
theorem roundtrip (x : W) : BitVec.ofInt 32 x.toInt = x := BitVec.ofInt_toInt
theorem clipping (z : Int) :
    (clip z).toInt = max (-2147483648) (min 2147483647 z) := by
  apply BitVec.toInt_ofInt_eq_self (by decide) <;> omega
theorem floorBound (x y : W)
    (lo : -2147483648 ≤ x.toInt * y.toInt / 65536)
    (hi : x.toInt * y.toInt / 65536 ≤ 2147483647) :
    let e := x.toInt * y.toInt - 65536 * (mul x y).toInt
    0 ≤ e ∧ e < 65536 := by
  unfold mul
  rw [clipping]
  omega
theorem zeroMul (x : W) : mul x 0 = 0 := by
  simp [mul]
  rfl
theorem fullIdentity (x : W) : mul x 65536 = x := by
  have h := range32 x
  have d : (65536 : W).toInt = 65536 := by decide
  apply BitVec.eq_of_toInt_eq
  unfold mul
  rw [clipping, d]
  omega
end MAC

namespace MAC
theorem addZero (x : W) : add x 0 = x := by
  apply BitVec.eq_of_toInt_eq
  have h := range32 x
  unfold add
  rw [clipping, show (0 : W).toInt = 0 by decide]
  omega
theorem startZero (x : W) : add 0 x = x := by
  rw [add, Int.add_comm]
  exact addZero x
def north (p s e w : W) : Input :=
  ⟨false,true,true,#[p,s,e,w,65536,0,0,0]⟩
theorem shift (p s e w : W) : retire (north p s e w) = p := by
  change add (add (add (add 0 (mul p 65536)) (mul s 0)) (mul e 0)) (mul w 0) = p
  rw [fullIdentity, startZero, zeroMul, zeroMul, zeroMul, addZero, addZero, addZero]
theorem stall : mul 0xffffffff 32768 = 0xffffffff ∧ mul 1 32768 = 0 := by decide
theorem notAdditive : mul (add 1 1) 32768 ≠ add (mul 1 32768) (mul 1 32768) := by decide
end MAC

namespace MAC
abbrev Site := Fin 7 × Fin 7
abbrev Grid := Site → W
def prev (i : Fin 7) : Fin 7 := ⟨(i.val+6)%7, by omega⟩
def next (i : Fin 7) : Fin 7 := ⟨(i.val+1)%7, by omega⟩
def epoch (g : Grid) (weights : W × W × W × W) (full : Bool) : Grid :=
  fun (r,c) =>
    let (a,b,d,e) := weights
    retire ⟨false,true,full,#[g (prev r,c),g (next r,c),g (r,next c),g (r,prev c),a,b,d,e]⟩
def move (g : Grid) := epoch g (65536,0,0,0) true
theorem route (g : Grid) (r c : Fin 7) : move g (r,c) = g (prev r,c) :=
  shift _ _ _ _
theorem period (g : Grid) : move (move (move (move (move (move (move g)))))) = g := by
  have h : ∀ i : Fin 7, prev (prev (prev (prev (prev (prev (prev i)))))) = i := by decide
  funext ⟨r,c⟩
  simp only [route,h]
theorem halve (x : W) : (mul x 32768).toInt = x.toInt / 2 := by
  have h := range32 x
  unfold mul
  rw [clipping, show (32768 : W).toInt = 32768 by decide]
  omega
theorem halfFixed (x : W) : mul x 32768 = x ↔ x.toInt = -1 ∨ x.toInt = 0 := by
  constructor
  · intro h
    have e := halve x
    rw [h] at e
    omega
  · intro h
    apply BitVec.eq_of_toInt_eq
    rw [halve]
    omega
end MAC

namespace MAC
/-- Valid-data projection. Discard invalid register contents and redundant W issues. -/
structure Pipe where
  job : Option Input
  index : Fin 5
  product : Option W
  capture : Option W
  acc : W
  out : W
  done : Bool
def idle (v : W) : Pipe := ⟨none,0,none,none,0,v,false⟩
def cycle (s : Pipe) (i : Input) : Pipe :=
  if i.reset then idle 0 else
  match s.job with
  | none => if i.start then {idle s.out with job := some i} else idle s.out
  | some j =>
    let z := s.capture.elim s.acc (add s.acc)
    if h : s.index.val < 4 then
      ⟨some j,⟨s.index.val+1, by omega⟩,some (tap j s.index.val),s.product,z,s.out,false⟩
    else if s.product.isSome then
      ⟨some j,4,none,s.product,z,s.out,false⟩
    else {idle z with done := true}
theorem drained (v : W) (i a b c d e f : Input) :
    let j := {i with reset := false, start := true}
    let run := fun k => ([a,b,c,d,e,f].take k).foldl (fun s x => cycle s (live x)) (cycle (idle v) j)
    (∀ k : Fin 6, ((run k.val).done,(run k.val).out) = (false,v)) ∧
      run 6 = {idle (retire j) with done := true} := by
  refine ⟨?_, rfl⟩
  intro k
  match k with
  | 0 | 1 | 2 | 3 | 4 | 5 => rfl
end MAC

open MAC
def main (args : List String) : IO Unit := do
  let mut s := init
  let mut p := idle 0
  for line in ← IO.FS.lines args.head! do
    let v := (line.splitOn " ").toArray.map String.toInt!
    let i := Input.mk (v[1]! == 1) (v[2]! == 1) (v[3]! == 1)
      ((v.extract 4 12).map (BitVec.ofInt 32))
    s := step s i
    p := cycle p i
    unless (p.done,p.out) == (s.done,s.out) do throw (IO.userError "pipeline mismatch")
    IO.println s!"{v[0]!} {s.out.toInt} {if s.done then 1 else 0}"

