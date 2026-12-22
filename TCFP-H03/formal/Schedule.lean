namespace H03
def span (gap : Nat) (durations : List Nat) : Nat :=
  durations.sum + gap * (durations.length - 1)

theorem saved (ds : List Nat) :
    span 4 ds = span 3 ds + (ds.length - 1) := by
  unfold span
  omega

theorem envelope (ds : List Nat) :
    3 + span 4 ds + 1 = 3 + span 3 ds + 1 + (ds.length - 1) := by
  rw [saved]
  omega

theorem single (d : Nat) : span 4 [d] = span 3 [d] := by
  simp [span]

theorem prefixSpan : span 3 [21,20,20,21,20,20] = 137 := by decide

def advance (i start stop left : Nat) : Option Nat :=
 if i+1 < stop then some (i+1) else if left > 1 then some start else none

theorem addressInProgram (i start stop left j : Nat)
 (inside : start ≤ i) (limit : i < stop) (step : advance i start stop left = some j) :
 start ≤ j ∧ j < stop := by
 unfold advance at step
 split at step
 · simp at step
   omega
 · split at step
   · simp at step
     omega
   · contradiction
#print axioms saved
#print axioms envelope
#print axioms single
#print axioms prefixSpan
#print axioms addressInProgram
end H03
