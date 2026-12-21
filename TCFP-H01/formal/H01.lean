import Machine
open MAC
namespace H01
abbrev Cell := Bool × Bool
abbrev Plane := Cell → W
def addr (p : Cell) := 16*p.1.toNat+p.2.toNat
def v (p : Cell) : Cell := (!p.1,p.2)
def h (p : Cell) : Cell := (p.1,!p.2)
theorem address (x y : Cell) (a : addr x = addr y) : x = y := by
  revert a
  obtain ⟨i,j⟩ := x
  obtain ⟨k,l⟩ := y
  cases i <;> cases j <;> cases k <;> cases l <;> decide
theorem neighbors (x : Bool) :
 ((x.toNat+2-1)%2 = (!x).toNat) ∧ ((x.toNat+1)%2 = (!x).toNat) := by
 cases x <;> decide
def mask (axis : Cell → Bool) (x : Plane) (p : Cell) :=
 mul (x p) (if axis p then 0 else 65536)
def group (axis : Cell → Bool) (tap : Cell → Cell) (b x : Plane) (p : Cell) :=
 add (mask axis x (tap p)) (b p)
def col := group Prod.fst v
def row := group Prod.snd h
theorem vertical (b x : Plane) (i j : Bool) :
 col b (col b x) (i,j) =
 if i then add (b (false,j)) (b (true,j)) else b (false,j) := by
 cases i <;> simp only [col,group,v,mask,Bool.not_false,Bool.not_true,Bool.false_eq_true,if_false,if_true,zeroMul,fullIdentity,startZero]
theorem horizontal (b x : Plane) (i j : Bool) :
 row b (row b x) (i,j) =
 if j then add (b (i,false)) (b (i,true)) else b (i,false) := by
 cases j <;> simp only [row,group,h,mask,Bool.not_false,Bool.not_true,Bool.false_eq_true,if_false,if_true,zeroMul,fullIdentity,startZero]
theorem forget (b x y : Plane) : col b (col b x) = col b (col b y) := by
 funext ⟨i,j⟩
 rw [vertical,vertical]
theorem short : col (fun _ => 0) (fun _ => 1) (true,false) ≠
 col (fun _ => 0) (fun _ => 2) (true,false) := by decide
theorem exactPair (a b : W) (l : -2147483648 ≤ a.toInt+b.toInt)
 (u : a.toInt+b.toInt ≤ 2147483647) : (add a b).toInt = a.toInt+b.toInt := by
 rw [add,clipping];omega
theorem overflow : (add 2147483647 1).toInt = 2147483647 := by decide
def send (b : Bool → W) (x : Plane) (p : Cell) :=
 add (x (v p)) (if p.1 then 0 else b p.2)
theorem broadcast (b : Bool → W) (i j : Bool) :
 send b (send b (fun _ => 0)) (i,j) = b j := by
 cases i <;> simp only [send,v,Bool.not_false,Bool.not_true,Bool.false_eq_true,if_false,if_true,startZero,addZero]
theorem halves (x : W) : mul x 32768 = x ↔ x.toInt = -1 ∨ x.toInt = 0 := halfFixed x
theorem single (b x : W) : add (mul x 0) b = b := by rw [zeroMul,startZero]
def ticks : List Nat → Nat
 | [] => 0
 | [d] => d
 | d::e::r => d+4+ticks (e::r)
theorem budget : ticks [21,20,20,21,20,20] = 142 ∧ ticks [21,20,20] = 69 := by decide
end H01
