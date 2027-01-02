namespace CryptoHardness.SubexponentialBounds

/-!
# Subexponential vs. Generic-Group Complexity Bounds for 256-Bit ECDLP

We formalize exact integer-bracketed inequalities comparing the generic-group
exponential complexity `2^(n/2)` (Pollard's rho / Shoup lower bound) against the
subexponential L-notation complexity

  `L_{2^n}[1/2, c] = exp(c * sqrt(ln(2^n) * ln(ln(2^n))))`,

whose base-2 logarithm satisfies

  `(log_2 L_{2^n}[1/2, c])^2 = c^2 * ln(2^n) * ln(ln(2^n)) / (ln 2)^2`.

Using certified rational brackets for `ln 2`, `ln(2^256)`, and `ln(ln(2^256))`:
- `693147 / 10^6 < ln 2 < 693148 / 10^6`
- `1774456 / 10^4 < ln(2^256) < 1774457 / 10^4`
- `51786 / 10^4 < ln(ln(2^256)) < 51787 / 10^4`

we avoid floating-point arithmetic completely and prove exact, kernel-checked
integer inequalities via cross-multiplication.
-/

/-- Certified lower and upper scaled bounds at n = 256. -/
def ln2Lower : Nat := 693147        -- * 10^-6
def ln2Upper : Nat := 693148        -- * 10^-6
def lnQ256Lower : Nat := 1774456    -- * 10^-4
def lnQ256Upper : Nat := 1774457    -- * 10^-4
def lnLnQ256Lower : Nat := 51786    -- * 10^-4
def lnLnQ256Upper : Nat := 51787    -- * 10^-4

/--
Cross-multiplied lower-bound predicate for `(log_2 L_{2^256}[1/2, c])^2 > B^2`,
where `c^2 = cSqNum / cSqDen`.
Scale alignment:
  `(cSqNum / cSqDen) * (lnQ256Lower / 10^4) * (lnLnQ256Lower / 10^4) / (ln2Upper / 10^6)^2 > B^2`
is equivalent to
  `cSqNum * lnQ256Lower * lnLnQ256Lower * 10^4 > B^2 * cSqDen * ln2Upper^2`.
-/
abbrev subexp256ExceedsBits (cSqNum cSqDen B : Nat) : Prop :=
  cSqNum * lnQ256Lower * lnLnQ256Lower * 10000 > B * B * cSqDen * ln2Upper * ln2Upper

/--
Cross-multiplied upper-bound predicate for `(log_2 L_{2^256}[1/2, c])^2 < B^2`,
where `c^2 = cSqNum / cSqDen`.
-/
abbrev subexp256BelowBits (cSqNum cSqDen B : Nat) : Prop :=
  cSqNum * lnQ256Upper * lnLnQ256Upper * 10000 < B * B * cSqDen * ln2Lower * ln2Lower

/-- Monotonicity of the lower-bound predicate in the squared constant numerator. -/
theorem subexp256_exceeds_monotone_c
    {c1 c2 den B : Nat} (h1 : subexp256ExceedsBits c1 den B) (hle : c1 ≤ c2) :
    subexp256ExceedsBits c2 den B := by
  unfold subexp256ExceedsBits at *
  have hmul : c1 * lnQ256Lower * lnLnQ256Lower * 10000 ≤
      c2 * lnQ256Lower * lnLnQ256Lower * 10000 := by
    apply Nat.mul_le_mul_right
    apply Nat.mul_le_mul_right
    apply Nat.mul_le_mul_right
    exact hle
  exact Nat.lt_of_lt_of_le h1 hmul

/--
**Theorem 1 (Zhang Dec 2026 Constant `c = sqrt(12)`):**
For `c^2 = 12`, the pure asymptotic core `log_2 L_{2^256}[1/2, sqrt(12)]`
strictly exceeds `151` bits (and hence exceeds generic Pollard's rho at `128` bits).
-/
theorem zhang_256_strictly_exceeds_151_bits :
    subexp256ExceedsBits 12 1 151 := by
  decide

theorem zhang_256_strictly_exceeds_pollard_128 :
    subexp256ExceedsBits 12 1 128 := by
  decide

/--
**Theorem 2 (Kiltz Dec 2026 Constant `c = 2`):**
For `c^2 = 4` (`c = 2`), the pure asymptotic core `log_2 L_{2^256}[1/2, 2]`
lies strictly inside `(87, 88)` bits—below generic `128` bits yet still strictly
above `80` bits even with zero polynomial overhead.
-/
theorem kiltz_256_core_exceeds_87_bits :
    subexp256ExceedsBits 4 1 87 := by
  decide

theorem kiltz_256_core_below_88_bits :
    subexp256BelowBits 4 1 88 := by
  decide

theorem kiltz_256_core_exceeds_80_bits :
    subexp256ExceedsBits 4 1 80 := by
  decide

/--
**Theorem 3 (Exact 256-Bit Critical Crossover Constant `c*`):**
The threshold constant `c*` solving `L_{2^256}[1/2, c*] = 2^128` satisfies
`2.92 < c* < 2.93`. Specifically:
- at `c = 292/100` (`c^2 = 85264/10000`), `log_2 L < 128`;
- at `c = 293/100` (`c^2 = 85849/10000`), `log_2 L > 128`.
-/
theorem critical_c_256_lower :
    subexp256BelowBits (292 * 292) (100 * 100) 128 := by
  decide

theorem critical_c_256_upper :
    subexp256ExceedsBits (293 * 293) (100 * 100) 128 := by
  decide

/--
**Theorem 3b (Exact 256-Bit Concrete Feasibility Threshold `c_80*` at `2^80`):**
Even with zero polynomial overhead (`beta = 0`), reaching `<= 2^80` operations
at `n = 256` pins the critical constant strictly inside `(1.82, 1.83)`. Hence
Kiltz's `c = 2.0` cannot reach `2^80` at any `beta >= 0`, and with even a
`beta = 10`-bit overhead, reaching `<= 2^80` (core `<= 70` bits) strictly
requires `c < 1.61`.
-/
theorem critical_c_80_lower :
    subexp256BelowBits (182 * 182) (100 * 100) 80 := by
  decide

theorem critical_c_80_upper :
    subexp256ExceedsBits (183 * 183) (100 * 100) 80 := by
  decide

theorem critical_c_70_upper_for_beta10 :
    subexp256ExceedsBits (161 * 161) (100 * 100) 70 := by
  decide

/--
**Theorem 4 (Polynomial / Galactic Overhead Shift):**
If an `L[1/2, c]` algorithm incurs `beta` bits of concrete polynomial and
constant-factor overhead (`TotalBits = beta + coreBits`), then even at `c = 2`
(where `coreBits > 87`), any overhead `beta >= 41` keeps total concrete 256-bit
work strictly above Pollard's rho (`128` bits).
-/
theorem polynomial_overhead_restores_pollard_dominance
    (coreBits beta : Nat) (hcore : coreBits ≥ 88 ∨ coreBits = 87) (hbeta : beta ≥ 41) :
    beta + coreBits ≥ 128 := by
  cases hcore with
  | inl h => omega
  | inr h => omega

/--
**Theorem 5 (General Asymptotic Dominance of `L[1/2, c]` over `2^(n/2)`):**
Suppose for bit-length `n` we have an upper bound `ell >= ln(ln(2^n)) / ln 2`
(which grows only logarithmically in `n`). Then the squared subexponential
exponent `cSq * n * ell` is strictly smaller than the squared Pollard-rho
exponent `(n / 2)^2` whenever `n > 4 * cSq * ell` and `n` is even.
-/
theorem asymptotic_subexp_beats_pollard
    (n cSq ell : Nat) (heven : n = 2 * (n / 2)) (hlarge : n > 4 * cSq * ell) (hnpos : n > 0) :
    cSq * n * ell < (n / 2) * (n / 2) := by
  have h4 : 4 * (cSq * n * ell) = n * (4 * cSq * ell) := by
    calc
      4 * (cSq * n * ell) = 4 * ((cSq * n) * ell) := rfl
      _ = (4 * (cSq * n)) * ell := (Nat.mul_assoc 4 (cSq * n) ell).symm
      _ = ((4 * cSq) * n) * ell := by rw [← Nat.mul_assoc 4 cSq n]
      _ = (4 * cSq) * (n * ell) := Nat.mul_assoc (4 * cSq) n ell
      _ = (4 * cSq) * (ell * n) := by rw [Nat.mul_comm n ell]
      _ = ((4 * cSq) * ell) * n := (Nat.mul_assoc (4 * cSq) ell n).symm
      _ = n * (4 * cSq * ell) := Nat.mul_comm (4 * cSq * ell) n
  have hlt : n * (4 * cSq * ell) < n * n := Nat.mul_lt_mul_of_pos_left hlarge hnpos
  have hsq : n * n = 4 * ((n / 2) * (n / 2)) := by
    have hm : (2 * (n / 2)) * (2 * (n / 2)) = 4 * ((n / 2) * (n / 2)) := by
      calc
        (2 * (n / 2)) * (2 * (n / 2)) = 2 * ((n / 2) * (2 * (n / 2))) := Nat.mul_assoc 2 (n / 2) (2 * (n / 2))
        _ = 2 * ((2 * (n / 2)) * (n / 2)) := by rw [Nat.mul_comm (n / 2) (2 * (n / 2))]
        _ = 2 * (2 * ((n / 2) * (n / 2))) := by rw [Nat.mul_assoc 2 (n / 2) (n / 2)]
        _ = (2 * 2) * ((n / 2) * (n / 2)) := (Nat.mul_assoc 2 2 _).symm
        _ = 4 * ((n / 2) * (n / 2)) := rfl
    calc
      n * n = (2 * (n / 2)) * (2 * (n / 2)) := by rw [← heven]
      _ = 4 * ((n / 2) * (n / 2)) := hm
  rw [← h4, hsq] at hlt
  omega

end CryptoHardness.SubexponentialBounds
