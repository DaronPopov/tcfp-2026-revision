import Local
namespace P02
open P01
variable {V A : Type} (F : (V → A) → V → A)
-- The operands and enabled set belong to one transaction until publication.
theorem publish [DecidableEq A] (x : V → A) (p : V → Prop) [DecidablePred p]
    (h : safe F x p) (buf : V → A)
    (arith : ∀ i, p i → buf i = F x i) :
    (fun i => if p i ∧ buf i ≠ x i then buf i else x i) = F x := by
  funext i
  by_cases hi : p i
  · by_cases e : buf i = x i
    · simp [e, ← arith i hi]
    · simp [hi,e]; exact arith i hi
  · simp [hi,h i hi]

theorem frontier (x y : V → A) (p q : V → Prop) [DecidablePred p]
    (h : safe F x p) (edge : V → V → Prop)
    (dep : ∀ a b i, (∀ j, edge j i → a j = b j) → F a i = F b i)
    (tick : y = F x) (send : ∀ j i, edge j i → x j ≠ y j → q i) :
    safe F y q := by
  exact preserve F edge dep x y p q h (tick.trans (equivalent F x p h).symm) send

theorem drain (x : V → A) (p : V → Prop) (v w : V → Prop)
    (h : safe F x (fun i => p i ∨ v i ∨ w i))
    (empty : ∀ i, ¬p i ∧ ¬v i ∧ ¬w i) : F x = x :=
  done F x _ h (fun i => by specialize empty i; tauto)
#print axioms publish
#print axioms frontier
#print axioms drain
end P02
