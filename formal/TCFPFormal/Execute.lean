import Scan
open MAC Scan
def tabulate (g : Grid) : Array W :=
  Array.ofFn (n := 49) fun i => g (⟨i.val / 7, by omega⟩,⟨i.val % 7, by omega⟩)
def fromWords (a : Array W) (off : Nat) : Grid :=
  fun (r,c) => a[off+7*r.val+c.val]!
def evaluateScan : IO Unit := do
  let out ← IO.FS.Handle.mk "lean.out" .write
  for l in ← IO.FS.lines "lean.in" do
    let v := (l.splitOn " ").toArray.map fun s => BitVec.ofInt 32 s.toInt!
    if v.size != 98 then throw (IO.userError "wrong length")
    let b := fromWords v 49
    let mut x := fromWords v 0
    for _ in [:7] do
      for op in [Op.mask, Op.copy, Op.inc] do
        let a := tabulate (cmd b op x)
        out.putStrLn (String.intercalate " " (a.toList.map fun u => toString u.toInt))
        x := fromWords a 0
  out.flush
#eval evaluateScan
