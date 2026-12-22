import Dynamic
namespace P01
variable {V A : Type}
def safe (F : (V → A) → V → A) (x : V → A) (p : V → Prop) :=
  ∀ i, ¬p i → F x i = x i

def step (F : (V → A) → V → A) (x : V → A) (p : V → Prop)
    [DecidablePred p] : V → A := fun i => if p i then F x i else x i

theorem equivalent (F : (V → A) → V → A) (x : V → A) (p : V → Prop)
    [DecidablePred p] (h : safe F x p) : step F x p = F x := by
  funext i
  by_cases a : p i
  · simp [step,a]
  · simp [step,a,h i a]

theorem preserve (F : (V → A) → V → A) (edge : V → V → Prop)
    (dep : ∀ x y i, (∀ j, edge j i → x j = y j) → F x i = F y i)
    (x y : V → A) (p q : V → Prop) [DecidablePred p]
    (h : safe F x p) (tick : y = step F x p)
    (notify : ∀ j i, edge j i → x j ≠ y j → q i) : safe F y q := by
  intro i idle
  have eq : y = F x := tick.trans (equivalent F x p h)
  exact (dep y x i (fun j e => (Classical.byContradiction
    (fun ne => idle (notify j i e ne)) : x j = y j).symm)).trans (congrFun eq.symm i)

theorem done (F : (V → A) → V → A) (x : V → A) (p : V → Prop)
    (h : safe F x p) (empty : ∀ i, ¬p i) : F x = x :=
  funext fun i => h i (empty i)
#print axioms equivalent
#print axioms preserve
#print axioms done
end P01
