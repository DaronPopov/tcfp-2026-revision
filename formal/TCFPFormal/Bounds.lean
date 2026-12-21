import More
open Function MAC Scan

namespace Bounds
-- Saturation can destroy linearity. This argument only uses the actual word map.
theorem fixed (b x : Grid) :
    let y := (group b)^[7] x
    group b y = y ∧ ∀ z, group b z = z → z = y := by
  have same (u v : Grid) : (group b)^[7] u = (group b)^[7] v := by
    funext ⟨r,c⟩
    rw [scan, scan]
  constructor
  · change group b ((group b)^[7] x) = (group b)^[7] x
    rw [← iterate_succ_apply' (group b) 7 x, iterate_succ_apply, same (group b x) x]
  · intro z hz
    exact (iterate_fixed hz 7).symm.trans (same z x)

-- After n rounds the old row zero still reaches row n if n < 7.
theorem diagonal (v : W) (n : ℕ) (hn : n < 7) (c : Row) :
    col ((group (fun _ => 0))^[n] (fun _ => v)) c n = v := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [iterate_succ_apply', link _ _ _ _ hn, ih (by omega)]
    exact addZero v

theorem sharp (n : ℕ) (hn : n < 7) :
    ∃ b x y : Grid, (group b)^[n] x ≠ (group b)^[n] y := by
  refine ⟨fun _ => 0, fun _ => 0, fun _ => 1, ?_⟩
  intro h
  have e := congrArg (fun g : Grid => col g 0 n) h
  change col ((group (fun _ => 0))^[n] (fun _ => 0)) 0 n =
         col ((group (fun _ => 0))^[n] (fun _ => 1)) 0 n at e
  rw [diagonal _ _ hn, diagonal _ _ hn] at e
  exact (by decide : (0 : W) ≠ 1) e

theorem broadcastEarly (n : ℕ) (hn : n < 7) (c : Row) (v : Row → W) (h : v c ≠ 0) :
    (Other.spread v)^[n] (fun _ => 0) (6,c) ≠ v c := by
  rw [Other.wave v n (by omega)]
  have h6 : ¬ (6 : Row).val < n := by change ¬ 6 < n; omega
  rw [if_neg h6]
  exact Ne.symm h

theorem broadcastWrap (v : Row → W) (c : Row) :
    (Other.spread v)^[8] (fun _ => 0) (0,c) = add (v c) (v c) := by
  rw [show 8 = Nat.succ 7 by rfl, iterate_succ_apply']
  change add (move _ (0,c)) (v c) = _
  rw [route, Other.broadcast]
end Bounds

namespace Ordered
variable {V : Type} [AddCommGroup V]
-- Head is issued first. Each later operator acts on the accumulated offset.
abbrev Stage (U : Type) [AddCommGroup U] := (U →+ U) × U
def run : List (Stage V) → V → V
  | [], x => x
  | (a,b)::rest, x => run rest (a x + b)
def linear : List (Stage V) → V →+ V
  | [] => AddMonoidHom.id V
  | (a,_)::rest => (linear rest).comp a
theorem split (stages : List (Stage V)) (x : V) :
    run stages x = linear stages x + run stages 0 := by
  induction stages generalizing x with
  | nil => simp [run, linear]
  | cons stage rest ih =>
    obtain ⟨a,b⟩ := stage
    simp only [run, linear, AddMonoidHom.comp_apply, map_zero, zero_add]
    rw [ih (a x + b), ih b, map_add, add_assoc]
end Ordered
