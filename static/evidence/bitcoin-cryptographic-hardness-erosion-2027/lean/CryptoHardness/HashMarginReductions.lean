namespace CryptoHardness.HashMarginReductions

/-!
# Iterated Hash Security Hierarchy and Reduced-Round Margin Monotonicity

We formalize standard security notions for an iterated compression function
`f : S → B → S` (such as SHA-256's 64-step Davies-Meyer compression function)
with fixed initial chaining value `iv : S`, prove the strict implication chain
`StdIVCollision → SFSCollision → FreeStartCollision`, prove via an explicit
finite counterexample that `SFSCollision` does NOT imply `StdIVCollision`
(formally separating Benisek's 42-round SFS result from Goldzweig's 38-step
standard-IV result), and formalize residual round-margin bounds.
-/

/-- A compression function mapping chaining state `S` and message block `B` to `S`. -/
abbrev CompressionFn (S B : Type) := S → B → S

/-- Standard-IV collision: distinct blocks colliding from the fixed NIST IV. -/
def StdIVCollision {S B : Type} (f : CompressionFn S B) (iv : S) : Prop :=
  ∃ m1 m2 : B, m1 ≠ m2 ∧ f iv m1 = f iv m2

/-- Semi-free-start (SFS) collision: attacker chooses a shared chaining state `h`. -/
def SFSCollision {S B : Type} (f : CompressionFn S B) : Prop :=
  ∃ (h : S) (m1 m2 : B), m1 ≠ m2 ∧ f h m1 = f h m2

/-- Free-start collision: attacker chooses both chaining states and blocks. -/
def FreeStartCollision {S B : Type} (f : CompressionFn S B) : Prop :=
  ∃ (h1 h2 : S) (m1 m2 : B), (h1 ≠ h2 ∨ m1 ≠ m2) ∧ f h1 m1 = f h2 m2

/-- Second-preimage for a fixed standard IV and target block `m1`. -/
def SecondPreimage {S B : Type} (f : CompressionFn S B) (iv : S) (m1 : B) : Prop :=
  ∃ m2 : B, m2 ≠ m1 ∧ f iv m2 = f iv m1

/-- Every standard-IV collision is a semi-free-start collision. -/
theorem stdIV_implies_sfs {S B : Type} (f : CompressionFn S B) (iv : S) :
    StdIVCollision f iv → SFSCollision f := by
  rintro ⟨m1, m2, hne, heq⟩
  exact ⟨iv, m1, m2, hne, heq⟩

/-- Every semi-free-start collision is a free-start collision. -/
theorem sfs_implies_freeStart {S B : Type} (f : CompressionFn S B) :
    SFSCollision f → FreeStartCollision f := by
  rintro ⟨h, m1, m2, hne, heq⟩
  exact ⟨h, h, m1, m2, Or.inr hne, heq⟩

/-- Every second preimage from `iv` induces a standard-IV collision. -/
theorem secondPreimage_implies_stdIV {S B : Type} (f : CompressionFn S B) (iv : S) (m1 : B) :
    SecondPreimage f iv m1 → StdIVCollision f iv := by
  rintro ⟨m2, hne, heq⟩
  exact ⟨m1, m2, Ne.symm hne, heq.symm⟩

/--
Explicit finite compression function on `Fin 4`:
- At the fixed IV `0`, it acts as the identity `m ↦ m` (injective: ZERO Std-IV collisions).
- At chaining state `1`, it collapses every block to `0` (trivial SFS collision).
-/
def counterexampleSFS : CompressionFn (Fin 4) (Fin 4)
  | ⟨0, _⟩, m => m
  | ⟨_ + 1, _⟩, _ => ⟨0, by decide⟩

/--
**Theorem 1 (Formal Separation: SFS Collision ⇏ Standard-IV Collision):**
There exists a compression function and fixed IV admitting a semi-free-start
collision while remaining strictly collision-free from the fixed IV.
-/
theorem sfs_not_implies_stdIV :
    ∃ (f : CompressionFn (Fin 4) (Fin 4)) (iv : Fin 4),
      SFSCollision f ∧ ¬ StdIVCollision f iv := by
  refine ⟨counterexampleSFS, ⟨0, by decide⟩, ?_, ?_⟩
  · refine ⟨⟨1, by decide⟩, ⟨0, by decide⟩, ⟨1, by decide⟩, ?_, rfl⟩
    intro h
    cases h
  · rintro ⟨m1, m2, hne, heq⟩
    exact hne heq

/--
Explicit finite compression function separating Free-Start from SFS:
`f(h, m) = m` is injective in `m` for every fixed `h` (no SFS collision),
yet `f(0, 0) = f(1, 0)` (trivial Free-Start collision).
-/
def counterexampleFreeStart : CompressionFn (Fin 4) (Fin 4) :=
  fun _ m => m

theorem freeStart_not_implies_sfs :
    ∃ (f : CompressionFn (Fin 4) (Fin 4)),
      FreeStartCollision f ∧ ¬ SFSCollision f := by
  refine ⟨counterexampleFreeStart, ?_, ?_⟩
  · refine ⟨⟨0, by decide⟩, ⟨1, by decide⟩, ⟨0, by decide⟩, ⟨0, by decide⟩, ?_, rfl⟩
    left
    intro h
    cases h
  · rintro ⟨_, m1, m2, hne, heq⟩
    exact hne heq

/-- Residual unanalyzed rounds for an `R`-round hash with `r` analyzed rounds. -/
def remainingMargin (R r : Nat) : Nat := R - r

/-- Security margin is monotonically non-increasing as analyzed rounds increase. -/
theorem margin_monotone {R r1 r2 : Nat} (h : r1 ≤ r2) :
    remainingMargin R r2 ≤ remainingMargin R r1 :=
  Nat.sub_le_sub_left h R

/-- Margin is exhausted iff analyzed rounds reach or exceed total rounds `R`. -/
theorem margin_exhaustion_iff (R r : Nat) :
    remainingMargin R r = 0 ↔ R ≤ r :=
  Nat.sub_eq_zero_iff_le

/-- Concrete late-2026 SHA-256 (64-round) residual margins. -/
theorem sha256_goldzweig_residual_26 : remainingMargin 64 38 = 26 := rfl
theorem sha256_benisek_sfs_residual_22 : remainingMargin 64 42 = 22 := rfl

/--
**Convex Per-Round Differential Barrier Bound:**
If each unanalyzed round beyond `r` multiplies attack work by at least `2^gamma`,
then `m = R - r` remaining rounds preserve a multiplicative barrier of `2^(gamma * m)`,
and reducing `r` by `k` rounds increases remaining barrier exponentially by `2^(gamma * k)`.
-/
def roundBarrierPow2 (gamma R r : Nat) : Nat :=
  2 ^ (gamma * remainingMargin R r)

theorem roundBarrier_monotone (gamma R r1 r2 : Nat) (h : r1 ≤ r2) :
    roundBarrierPow2 gamma R r2 ≤ roundBarrierPow2 gamma R r1 := by
  unfold roundBarrierPow2
  apply Nat.pow_le_pow_right (by decide : 0 < 2)
  exact Nat.mul_le_mul_left gamma (margin_monotone h)

theorem roundBarrier_split (gamma R r1 r2 : Nat) (h1 : r1 ≤ r2) (h2 : r2 ≤ R) :
    roundBarrierPow2 gamma R r1 =
      roundBarrierPow2 gamma R r2 * 2 ^ (gamma * (r2 - r1)) := by
  unfold roundBarrierPow2 remainingMargin
  rw [← Nat.pow_add, ← Nat.mul_add]
  have hsub : (R - r2) + (r2 - r1) = R - r1 := by omega
  rw [hsub]

end CryptoHardness.HashMarginReductions
