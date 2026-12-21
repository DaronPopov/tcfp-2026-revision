import Scan
open MAC Scan Scan.Op Function
namespace Slot
/-- Rising edges since the registered launch. Visible completion is one
    edge after commit. A waiting runner sees it on the following edge. -/
def duration : Op → Nat | mask => 21 | _ => 20
inductive Stage
 | issue | accept | mac | start | tile | check | done | launch | fetch | decode | stopped
 deriving DecidableEq, Repr
structure State where
 todo : List Op
 age : Nat
 phase : Grid
def observe (s : State) : Stage :=
  match s.todo with
  | [] => .stopped
  | o::_ =>
    let d := duration o
    match s.age with
    | 0 => .issue | 1 => .accept
    | t => if t < 9 then .mac else if t == 9 then .start else
           if t+1 < d then .tile else if t+1 == d then .check else
           if t == d then .done else if t == d+1 then .launch else
           if t == d+2 then .fetch else .decode
def tick (b : Grid) (s : State) : State :=
  match s.todo with
  | [] => s
  | o::rest =>
    let t := s.age + 1
    if t == duration o + 4 then ⟨rest,0,s.phase⟩
    else ⟨s.todo,t,if t+1 == duration o then cmd b o s.phase else s.phase⟩
def slot (b x : Grid) (o : Op) (rest : List Op) (n : ℕ) :=
  (tick b)^[n] ⟨o::rest,0,x⟩
theorem beforeCommit (b x : Grid) (o : Op) (rest : List Op) (t : ℕ)
    (h : t+1 < duration o) : slot b x o rest t = ⟨o::rest,t,x⟩ := by
  induction t with
  | zero => rfl
  | succ t ih =>
    unfold slot at *
    rw [iterate_succ_apply',ih (by omega)]
    simp [tick,show t+1 ≠ duration o+4 by omega,show t+1+1 ≠ duration o by omega]; omega
theorem commitOnce (b x : Grid) (o : Op) (rest : List Op) :
    slot b x o rest (duration o - 1) = ⟨o::rest,duration o-1,cmd b o x⟩ := by
  have earlier := beforeCommit b x o rest (duration o - 2) (by cases o <;> decide)
  unfold slot at *
  rw [show duration o - 1 = (duration o - 2)+1 by cases o <;> decide,iterate_succ_apply',earlier]
  cases o <;> rfl
theorem retireSlot (b x : Grid) (o : Op) (rest : List Op) :
    (tick b)^[duration o] ⟨o::rest,0,x⟩ = ⟨o::rest,duration o,cmd b o x⟩ ∧
    (tick b)^[duration o + 4] ⟨o::rest,0,x⟩ = ⟨rest,0,cmd b o x⟩ := by
  have h := commitOnce b x o rest
  unfold slot at h
  have e : (tick b)^[duration o] ⟨o::rest,0,x⟩ = ⟨o::rest,duration o,cmd b o x⟩ := by
    calc
      _ = (tick b)^[(duration o - 1)+1] ⟨o::rest,0,x⟩ := by cases o <;> rfl
      _ = _ := by rw [iterate_succ_apply',h]; cases o <;> rfl
  refine ⟨e,?_⟩
  rw [Nat.add_comm,iterate_add_apply,e]
  cases o <;> rfl
def program : ℕ → List Op
  | 0 => []
  | n+1 => mask::copy::inc::program n
theorem block (b x : Grid) (rest : List Op) :
    (tick b)^[73] ⟨mask::copy::inc::rest,0,x⟩ = ⟨rest,0,group b x⟩ := by
  rw [show 73 = (duration inc+4)+((duration copy+4)+(duration mask+4)) by decide,iterate_add_apply,iterate_add_apply (tick b) (duration copy+4) (duration mask+4)]
  rw [(retireSlot b x mask _).2,(retireSlot b _ copy _).2,(retireSlot b _ inc _).2]
  rfl
theorem blocks (n : ℕ) (b x : Grid) (rest : List Op) :
    (tick b)^[73*n] ⟨program n ++ rest,0,x⟩ =
    ⟨rest,0,(group b)^[n] x⟩ := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih =>
    rw [Nat.mul_succ,iterate_add_apply,program,List.cons_append,List.cons_append,List.cons_append,
        block,ih,iterate_succ_apply]
theorem completes (b x : Grid) :
    (tick b)^[507] ⟨program 7,0,x⟩ = ⟨[inc],20,(group b)^[7] x⟩ := by
  change (tick b)^[69+73*6] ⟨program 6 ++ [mask,copy,inc],0,x⟩ = _
  rw [iterate_add_apply,blocks]
  rw [show 69=duration inc+((duration copy+4)+(duration mask+4)) by decide,iterate_add_apply,iterate_add_apply,
    (retireSlot b _ mask _).2,(retireSlot b _ copy _).2,(retireSlot b _ inc _).1]
  rw [show 7 = Nat.succ 6 by decide,iterate_succ_apply']
  rfl
theorem endToEnd (b x : Grid) (r c : Row) :
    let out := (tick b)^[507] ⟨program 7,0,x⟩
    observe out = .done ∧ out.phase (r,c) = Scan.spec b r c := by
  dsimp only
  rw [completes]
  exact ⟨rfl,scan b x r c⟩
end Slot
