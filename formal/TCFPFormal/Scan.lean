import TCFPFormal
open MAC Function
namespace Scan
abbrev Row := Fin 7
inductive Op | mask | copy | inc deriving DecidableEq, Repr
open Op
def encode : Op → BitVec 32
 | mask => 0x44a
 | copy => 0x42b
 | inc => 0x4c8
def decode (w : BitVec 32) : Option Op :=
  if w == 0x44a then some mask else if w == 0x42b then some copy else
  if w == 0x4c8 then some inc else none
theorem code (o : Op) : decode (encode o) = some o := by cases o <;> rfl
def field (r : Row) : W := if r.val = 6 then 0 else 65536
def cmd (b : Grid) (o : Op) (x : Grid) : Grid :=
  match o with
  | mask => fun rc => mul (x rc) (field rc.1)
  | copy => move x
  | inc => fun rc => add (x rc) (b rc)
def group (b x : Grid) := cmd b inc (cmd b copy (cmd b mask x))
def col (g : Grid) (c : Row) (k : ℕ) := g (⟨k%7, by omega⟩,c)
def spec (b : Grid) (r c : Row) := Prefix.total (col b c) r.val
theorem cut (b x : Grid) (c : Row) : group b x (0,c) = b (0,c) := by
  change add (move _ (0,c)) _ = _
  rw [route]
  change add (mul _ 0) _ = _
  rw [zeroMul,startZero]
theorem link (b x : Grid) (c : Row) (r : ℕ) (h : r+1 < 7) :
    col (group b x) c (r+1) = add (col x c r) (col b c (r+1)) := by
  let u : Row := ⟨(r+1)%7, by omega⟩
  have hu : prev u = (⟨r%7,by omega⟩ : Row) := by
    apply Fin.ext
    simp only [prev,u]
    omega
  have hf : field (prev u) = 65536 := by
    rw [hu]
    simp [field,show r%7 ≠ 6 by omega]
  change add (move (cmd b mask x) (u,c)) _ = _
  rw [route]
  change add (mul (x (prev u,c)) (field (prev u))) _ = _
  rw [hf,fullIdentity,hu]
  rfl
theorem simulation (b x : Grid) (c : Row) (n k : ℕ) (h : k < 7) :
    col ((group b)^[n] x) c k = (Prefix.sweep (col b c))^[n] (col x c) k := by
  induction n generalizing k with
  | zero => rfl
  | succ n ih =>
    rw [iterate_succ_apply',iterate_succ_apply']
    cases k with
    | zero => exact cut b _ c
    | succ k => rw [link _ _ _ _ h, ih k (by omega)]; rfl
theorem scan (b x : Grid) (r c : Row) :
    (group b)^[7] x (r,c) = spec b r c := by
  have v := (simulation b x c 7 r.val r.isLt).trans (Prefix.ready _ _ _ _ r.isLt)
  simpa only [spec,col,Nat.mod_eq_of_lt r.isLt,Fin.eta] using v
theorem isolated (b d x y : Grid) (r c : Row) (h : ∀ i, b (i,c) = d (i,c)) :
    (group b)^[7] x (r,c) = (group d)^[7] y (r,c) := by
  have e : col b c = col d c := funext fun _ => h _
  rw [scan,scan,spec,spec,e]
theorem exact (b x : Grid) (r c : Row)
    (safe : ∀ k ≤ r.val, let s := ∑ i ∈ Finset.range (k+1), (col b c i).toInt;
                         -2147483648 ≤ s ∧ s ≤ 2147483647) :
    ((group b)^[7] x (r,c)).toInt = ∑ i ∈ Finset.range (r.val+1), (col b c i).toInt := by
  rw [scan,spec,Prefix.exactSum _ _ safe]
end Scan
