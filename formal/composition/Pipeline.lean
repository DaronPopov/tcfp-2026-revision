import Repair
open Spatial Repair MAC
namespace Pipeline
variable {ι : Type} (g : Net ι) (x b : ι → W)

-- Phase already agrees at sources. One less round suffices.
theorem initialized (init : ∀ i, g.rank i = 0 → x i = b i)
    (k : Nat) (i : ι) (bound : g.rank i ≤ k) :
    run g b x k i = value g b i := by
  induction k generalizing i with
  | zero =>
    have h : g.rank i = 0 := by omega
    rw [run,init i h,source g b i h]
  | succ k ih =>
    have eq := localEq g (run g b x k) (value g b) i (by
      intro d hd
      have l := g.lower i d hd
      exact ih _ (by omega))
    change add (incoming g (run g b x k) i) (b i) = _
    rw [eq, fixed g b i]

-- The handoff writes velocity to bias while leaving the masked prior phase.
def hand (mask : ι → W) (k : Nat) (i : ι) :=
  mul (run g b x k i) (mask i)

theorem compose (mask : ι → W)
    (init : ∀ i, g.rank i = 0 → x i = b i)
    (keep : ∀ i, g.rank i = 0 → mask i = 65536)
    (k : Nat) (size : ∀ i, g.rank i ≤ k+1) :
    let velocity := run g b x (k+1)
    velocity = value g b ∧
    run g velocity (hand g x b mask k) (k+1) = value g (value g b) := by
  have v : run g b x (k+1) = value g b :=
    funext fun i => initialized g x b init _ i (size i)
  refine ⟨v, ?_⟩
  dsimp only
  rw [v]
  have h : ∀ i, g.rank i = 0 → hand g x b mask k i = value g b i := by
    intro i hi
    unfold hand
    rw [keep i hi,fullIdentity,initialized g x b init k i (by omega)]
  exact funext fun i => initialized g _ _ h _ i (size i)

theorem quarter (a : W) : (mul a 16384).toInt = a.toInt / 4 := by
  have h := range32 a
  have d : (16384 : W).toInt = 16384 := by decide
  unfold mul
  rw [clipping,d]
  omega

def sub (a b : W) := clip (a.toInt - b.toInt)
def detail (blur : (ι → W) → ι → W) (original scratch : ι → W) (i : ι) :=
  sub (original i) (blur scratch i)

theorem consume (blur : (ι → W) → ι → W) (saved scratch : ι → W)
    (original : saved = x) (first : scratch = blur x) :
    detail blur saved scratch = fun i => sub (x i) (blur (blur x) i) := by
  rw [original,first]
  rfl

theorem orderMatters :
    add (add 2147483647 1) 4294967295 ≠ add 2147483647 (add 1 4294967295) := by decide

#print axioms initialized
#print axioms compose
#print axioms quarter
#print axioms consume
#print axioms orderMatters
end Pipeline
