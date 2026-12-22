import PipelineStep
namespace P03
variable {V : Type}
def mark (raw : V → Int) (i : V) : Bool := decide (10 ≤ raw i)
def patch (b c : V → Bool) (i : V) := if b i != c i then c i else b i

theorem reconstruct (b c : V → Bool) : patch b c = c := by
  funext i
  unfold patch
  cases b i <;> cases c i <;> rfl

def trip (column : V → Prop) (x : V → Bool) := ∀ i, column i → x i = true

theorem observe (E : (V → Bool) → V → Bool) (column : V → Prop)
    (prev : V → Bool) (raw : V → Int) :
    trip column (E (patch prev (mark raw))) ↔ trip column (E (mark raw)) := by
  rw [reconstruct]

-- The P02 homogeneous three-stage cohort can never receive a publication at launch.
inductive Phase where | launch | add | publish
def step : Phase → Phase
  | .launch => .add
  | .add => .publish
  | .publish => .launch

theorem collision (p : Phase) (pending arrive : Bool)
    (launch : pending = true → p = .launch)
    (delivery : arrive = true → p = .publish) :
    (arrive && !pending) = arrive := by
  cases pending <;> cases arrive <;> simp_all

-- Constant sender gates. Every new selective step agrees with a dense sweep.
theorem sweep (F : (V → Bool) → V → Bool)
    (x : V → Bool) (p : V → Prop) [DecidablePred p]
    (h : P01.safe F x p) :
    (fun i => if p i ∧ F x i ≠ x i then F x i else x i) = F x :=
  P02.publish F x p h (F x) (by intros; rfl)

-- Seed-free self-support in a two-row ring is a fixed point distinct from bottom.
theorem unsupported_cycle :
    (fun i : Bool => (fun _ => true) (!i)) = (fun _ => true) ∧
    (fun _ : Bool => true) ≠ (fun _ => false) := by
  exact ⟨rfl, fun h => Bool.noConfusion (congrFun h true)⟩
end P03
#print axioms P03.reconstruct
#print axioms P03.observe
#print axioms P03.collision
#print axioms P03.sweep
#print axioms P03.unsupported_cycle
