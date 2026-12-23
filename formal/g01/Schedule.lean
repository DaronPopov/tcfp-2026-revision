import Geometry
namespace Geometry
variable {V : Type} (e : V → V → Prop)

-- Reachability is the target even for a ranked deletion from an arbitrary map.
theorem ranked_result (rank : V → Nat) (inc : ∀ u v, e u v → rank u < rank v)
    (b x : V → Prop) (k : Nat) (i : V) (h : rank i < k) :
    run e b x k i ↔ reach e b i := by
  have stable (t : Nat) (v : V) : run e b (reach e b) t v ↔ reach e b v := by
    induction t generalizing v with
    | zero => exact Iff.rfl
    | succ t ih =>
      apply Iff.trans _ (fixed e b v)
      exact or_congr Iff.rfl (exists_congr fun j => and_congr_right fun _ => ih j)
  exact (forget e rank inc b x (reach e b) k i h).trans (stable k i)

-- A diameter bound on a connected directed graph gives the closed-form alarm.
theorem alarm (k : Nat) (cover : ∀ u v, near e u k v)
    (b : V → Prop) (i : V) : reach e b i ↔ ∃ s, b s := by
  constructor
  · rintro ⟨t, w⟩
    exact minimal e b (fun _ => ∃ s, b s)
      (fun j a => a.elim (fun h => ⟨j,h⟩) (fun ⟨_,_,h⟩ => h)) t i w
  · rintro ⟨s,h⟩
    exact ⟨k+1,(wave e b k i).mpr ⟨s,h,cover s i⟩⟩

-- Distances need only be bounded for reachable pairs. Disconnected components
-- (including the E column rings) need no artificial intercomponent links.
theorem component_horizon (d : Nat)
    (diam : ∀ s i k, near e s k i → near e s d i)
    (b x : V → Prop) (init : ∀ i, x i → reach e b i) (i : V) :
    run e b x (d+1) i ↔ reach e b i := by
  have sandwich (k : Nat) (j : V) :
      (bottom e b k j → run e b x k j) ∧ (run e b x k j → reach e b j) := by
    induction k generalizing j with
    | zero => exact ⟨False.elim,init j⟩
    | succ k ih =>
      constructor
      · intro a
        exact a.imp id (fun ⟨u,h,v⟩ => ⟨u,h,(ih u).1 v⟩)
      · intro a
        apply (fixed e b j).mp
        exact a.imp id (fun ⟨u,h,v⟩ => ⟨u,h,(ih u).2 v⟩)
  refine ⟨(sandwich (d+1) i).2, ?_⟩
  rintro ⟨k,w⟩
  cases k with
  | zero => exact False.elim w
  | succ k =>
    obtain ⟨s,h,path⟩ := (wave e b k i).mp w
    exact (sandwich (d+1) i).1 ((wave e b d i).mpr ⟨s,h,diam s i k path⟩)

-- Sinks may change on the stopping sweep. No active sender may change.
theorem no_send (b x y : V → Prop) (step : ∀ i, y i ↔ eval e b x i)
    (silent : ∀ j i, e j i → (x j ↔ y j)) (i : V) : eval e b y i ↔ y i := by
  apply Iff.trans _ (step i).symm
  exact or_congr Iff.rfl (exists_congr fun j =>
    and_congr_right fun a => (silent j i a).symm)

-- A dirty schedule may include redundant work. Every affected receiver must
-- be marked even if that receiver is simultaneously committing its own value.
open scoped Classical
variable (b : V → Prop) (x dirty : Nat → V → Prop)
    (start : ∀ i, ¬ dirty 0 i → (eval e b (x 0) i ↔ x 0 i))
    (commit : ∀ t i, x (t+1) i ↔ if dirty t i then eval e b (x t) i else x t i)
    (publish : ∀ t j i, e j i → ¬(x t j ↔ x (t+1) j) → dirty (t+1) i)
include start commit publish

theorem schedule (t : Nat) :
    (∀ i, x t i ↔ run e b (x 0) t i) ∧
    (∀ i, ¬ dirty t i → (eval e b (x t) i ↔ x t i)) := by
  induction t with
  | zero => exact ⟨fun _ => Iff.rfl,start⟩
  | succ t ih =>
    refine ⟨?_,frontier e b (x t) (x (t+1)) (dirty t) (dirty (t+1)) ih.2
      (commit t) (publish t)⟩
    intro i
    have step : x (t+1) i ↔ eval e b (x t) i := by
      rw [commit t i]
      split
      · exact Iff.rfl
      · exact (ih.2 i (by assumption)).symm
    exact step.trans (or_congr Iff.rfl (exists_congr fun j =>
      and_congr_right fun _ => ih.1 j))

theorem drained (init : ∀ i, x 0 i → reach e b i)
    (t : Nat) (done : ∀ i, ¬ dirty t i) (i : V) : x t i ↔ reach e b i := by
  obtain ⟨eq,safe⟩ := schedule e b x dirty start commit publish t
  refine (eq i).trans (sound e b (x 0) init t ?_ i)
  intro j h
  apply (eq j).mp
  apply (safe j (done j)).mp
  exact h.imp id (fun ⟨u,a,h'⟩ => ⟨u,a,(eq u).mpr h'⟩)
-- Sound omission alone need not terminate. If each subsequent mark has
-- a real cause, an already correct iterate has no marks one edge later.
theorem drain_bound (t : Nat)
    (exact_mark : ∀ i, dirty (t+1) i → ∃ j, e j i ∧ ¬(x t j ↔ x (t+1) j))
    (ready : ∀ j, run e b (x 0) t j ↔ reach e b j) (i : V) : ¬ dirty (t+1) i := by
  intro mark
  obtain ⟨j,_,changed⟩ := exact_mark i mark
  have now := (schedule e b x dirty start commit publish t).1 j
  have later := (schedule e b x dirty start commit publish (t+1)).1 j
  apply changed
  apply (now.trans (ready j)).trans
  apply Iff.symm
  apply later.trans
  apply Iff.trans _ (fixed e b j)
  exact or_congr Iff.rfl (exists_congr fun u => and_congr_right fun _ => ready u)
end Geometry

#print axioms Geometry.ranked_result
#print axioms Geometry.alarm
#print axioms Geometry.schedule
#print axioms Geometry.drained

#print axioms Geometry.component_horizon
#print axioms Geometry.no_send
#print axioms Geometry.drain_bound
