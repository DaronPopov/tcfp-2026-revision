import Std
example (x : BitVec 32) : (x.signExtend 64) = x.zeroExtend 64 := by bv_decide
