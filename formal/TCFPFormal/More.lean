import Clock
open MAC Scan Function
namespace Other
def transpose (x : Grid) : Grid := fun (r,c) => x (c,r)
def west (x : Grid) := epoch x (0,0,0,65536) true
theorem westCopy (x : Grid) (r c : Row) : west x (r,c) = x (r,prev c) := by
  change add (add (add (add 0 (mul _ 0)) (mul _ 0)) (mul _ 0)) (mul (x (r,prev c)) 65536) = _
  rw [zeroMul,zeroMul,zeroMul,fullIdentity,addZero,addZero,addZero,startZero]
def rowBlock (b x : Grid) : Grid :=
  let masked := fun a : Site => mul (x a) (field a.2)
  fun a => add (west masked a) (b a)
theorem transposeStep (b x : Grid) :
    transpose (rowBlock b x) = group (transpose b) (transpose x) := by
  funext ⟨r,c⟩
  change add (west _ (c,r)) _ = add (move _ (r,c)) _
  rw [westCopy,route]
  rfl
theorem rowScan (b x : Grid) (r c : Row) :
    (rowBlock b)^[7] x (r,c) = spec (transpose b) c r := by
  have h : ∀ n : ℕ, transpose ((rowBlock b)^[n] x) =
      (group (transpose b))^[n] (transpose x) := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih => rw [iterate_succ_apply',iterate_succ_apply',transposeStep,ih]
  change transpose ((rowBlock b)^[7] x) (c,r) = _
  rw [h,scan]
def spread (v : Row → W) (x : Grid) : Grid :=
  fun (r,c) => add (move x (r,c)) (if r.val = 0 then v c else 0)
theorem wave (v : Row → W) (n : ℕ) (h : n ≤ 7) (r c : Row) :
    (spread v)^[n] (fun _ => 0) (r,c) = if r.val < n then v c else 0 := by
  induction n generalizing r with
  | zero => simp
  | succ n ih =>
    rw [iterate_succ_apply']
    change add (move _ (r,c)) _ = _
    rw [route, ih (by omega)]
    by_cases e : r.val = 0
    · have u : ¬(prev r).val < n := by simp [prev,e]; omega
      rw [if_neg u, startZero, if_pos e, if_pos (by omega)]
    · rw [if_neg e,addZero]
      have u : (prev r).val < n ↔ r.val < n+1 := by simp only [prev]; omega
      simp only [u]
theorem broadcast (v : Row → W) (r c : Row) :
    (spread v)^[7] (fun _ => 0) (r,c) = v c := by
  rw [wave v 7 le_rfl,if_pos r.isLt]
end Other
