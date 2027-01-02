namespace CryptoHardness.StochasticBounds

/-!
# Exact Fixed-Point Probability Invariants for Competing-Risks & Epistemic Mixtures

Our stochastic simulation combines independent threat channels (competing risks)
and conditions classical ECDLP trajectories on the epistemic probability `p_v`
that an unverified subexponential preprint is mathematically sound.

Representing probabilities as scaled naturals `p ∈ [0, S]` with scale `S > 0`
(meaning real probability `p / S`), we prove exact invariants with zero `sorry`:
1. Independent competing-risks probability lies in `[max(p1, p2), min(S, p1 + p2)]`.
2. Epistemic Bayesian mixture `p_v * p_valid + (1 - p_v) * p_invalid` is bounded
   by `[min(p_invalid, p_valid), max(p_invalid, p_valid)]` and is monotone in `p_v`
   whenever `p_valid >= p_invalid`.
-/

/-- Independent competing-risks numerator at scale `S^2`: `S*(p1 + p2) - p1*p2`. -/
def jointRiskNum (S p1 p2 : Nat) : Nat :=
  S * p1 + S * p2 - p1 * p2

/-- Joint competing-risks probability is at least channel 1's probability. -/
theorem jointRisk_ge_left {S p1 p2 : Nat} (h1 : p1 ≤ S) :
    S * p1 ≤ jointRiskNum S p1 p2 := by
  unfold jointRiskNum
  have hprod : p1 * p2 ≤ S * p2 := Nat.mul_le_mul_right p2 h1
  omega

/-- Joint competing-risks probability is at least channel 2's probability. -/
theorem jointRisk_ge_right {S p1 p2 : Nat} (h2 : p2 ≤ S) :
    S * p2 ≤ jointRiskNum S p1 p2 := by
  unfold jointRiskNum
  have hprod : p1 * p2 ≤ p1 * S := Nat.mul_le_mul_left p1 h2
  have hcomm : p1 * S = S * p1 := Nat.mul_comm p1 S
  omega

/-- Joint competing-risks probability obeys the union upper bound `p1 + p2`. -/
theorem jointRisk_le_union (S p1 p2 : Nat) :
    jointRiskNum S p1 p2 ≤ S * (p1 + p2) := by
  unfold jointRiskNum
  rw [Nat.mul_add]
  exact Nat.sub_le _ _

/-- Joint competing-risks probability never exceeds `1` (i.e., `S^2` at scale `S^2`). -/
theorem jointRisk_le_one {S p1 p2 : Nat} (h1 : p1 ≤ S) (h2 : p2 ≤ S) :
    jointRiskNum S p1 p2 ≤ S * S := by
  unfold jointRiskNum
  have hcomp : (S - p1) * (S - p2) ≥ 0 := Nat.zero_le _
  have hmul : (S - p1) * S = S * S - p1 * S := Nat.sub_mul S p1 S
  have hsub2 : p1 * p2 ≤ S * p2 := Nat.mul_le_mul_right p2 h1
  have hrem : S * p2 - p1 * p2 = (S - p1) * p2 := (Nat.sub_mul S p1 p2).symm
  have hbound : (S - p1) * p2 ≤ (S - p1) * S := Nat.mul_le_mul_left (S - p1) h2
  have hle : S * p1 ≤ S * S := Nat.mul_le_mul_left S h1
  have hps : p1 * S = S * p1 := Nat.mul_comm p1 S
  omega

/-- Epistemic mixture numerator at scale `S^2`: `pv * pValid + (S - pv) * pInvalid`. -/
def epistemicMixNum (S pv pValid pInvalid : Nat) : Nat :=
  pv * pValid + (S - pv) * pInvalid

/-- When `pInvalid <= pValid`, the epistemic mixture is bounded below by `pInvalid`. -/
theorem epistemicMix_ge_invalid {S pv pValid pInvalid : Nat}
    (hpv : pv ≤ S) (hord : pInvalid ≤ pValid) :
    S * pInvalid ≤ epistemicMixNum S pv pValid pInvalid := by
  unfold epistemicMixNum
  have h1 : pv * pInvalid ≤ pv * pValid := Nat.mul_le_mul_left pv hord
  have hsplit : S * pInvalid = pv * pInvalid + (S - pv) * pInvalid := by
    rw [← Nat.add_mul, Nat.add_sub_cancel' hpv]
  omega

/-- When `pInvalid <= pValid`, the epistemic mixture is bounded above by `pValid`. -/
theorem epistemicMix_le_valid {S pv pValid pInvalid : Nat}
    (hpv : pv ≤ S) (hord : pInvalid ≤ pValid) :
    epistemicMixNum S pv pValid pInvalid ≤ S * pValid := by
  unfold epistemicMixNum
  have h1 : (S - pv) * pInvalid ≤ (S - pv) * pValid := Nat.mul_le_mul_left (S - pv) hord
  have hsplit : S * pValid = pv * pValid + (S - pv) * pValid := by
    rw [← Nat.add_mul, Nat.add_sub_cancel' hpv]
  omega

/-- Increasing the prior validity probability `pv` monotonically increases the mixture. -/
theorem epistemicMix_monotone_pv {S pv1 pv2 pValid pInvalid : Nat}
    (h12 : pv1 ≤ pv2) (h2S : pv2 ≤ S) (hord : pInvalid ≤ pValid) :
    epistemicMixNum S pv1 pValid pInvalid ≤ epistemicMixNum S pv2 pValid pInvalid := by
  unfold epistemicMixNum
  have hd : pv2 = pv1 + (pv2 - pv1) := (Nat.add_sub_cancel' h12).symm
  have hs : S - pv1 = (pv2 - pv1) + (S - pv2) := by omega
  have hmul : (pv2 - pv1) * pInvalid ≤ (pv2 - pv1) * pValid :=
    Nat.mul_le_mul_left (pv2 - pv1) hord
  calc
    pv1 * pValid + (S - pv1) * pInvalid
      = pv1 * pValid + ((pv2 - pv1) + (S - pv2)) * pInvalid := by rw [hs]
    _ = pv1 * pValid + (pv2 - pv1) * pInvalid + (S - pv2) * pInvalid := by
        rw [Nat.add_mul, Nat.add_assoc]
    _ ≤ pv1 * pValid + (pv2 - pv1) * pValid + (S - pv2) * pInvalid := by omega
    _ = (pv1 + (pv2 - pv1)) * pValid + (S - pv2) * pInvalid := by rw [← Nat.add_mul]
    _ = pv2 * pValid + (S - pv2) * pInvalid := by rw [← hd]

end CryptoHardness.StochasticBounds
