namespace CryptoHardness.QuantumResourceBounds

/-!
# Quantum Resource-Estimation Scaling & Mempool-Window Separation

We formalize fault-tolerant quantum resource inequalities for Shor's algorithm
targeting 256-bit ECDLP (`secp256k1`) and contrast them against Grover / BHT
bounds for `SHA-256`:
1. Spacetime volume `S = Q * T` and exact scaling under fractional reductions
   (certifying the 86.1% reduction in `arXiv:2609.09582`).
2. Rotated 2D surface-code physical-qubit scaling `N_phys = 2 * d^2 * Q_tot`
   and the exact distance envelope `d <= 14` implied by Google Quantum AI's
   March 2026 `< 500,000` physical-qubit estimate at `Q_tot = 1,200`.
3. Formal separation between offline static-key risk and 10-minute mempool
   on-spend risk (`600 s`).
4. Exact query-depth separation between Shor (`256^3`) and Grover/BHT (`2^85`, `2^128`).
-/

/-- Spacetime volume `S = Q * T` (logical qubits times Toffoli gates). -/
def spacetimeVolume (Q T : Nat) : Nat := Q * T

theorem spacetime_monotone {Q1 Q2 T1 T2 : Nat} (hQ : Q1 ≤ Q2) (hT : T1 ≤ T2) :
    spacetimeVolume Q1 T1 ≤ spacetimeVolume Q2 T2 :=
  Nat.mul_le_mul hQ hT

/--
**Theorem 1 (Open Autoresearch / `ECDSA.Fail` 86.1% Reduction Verification):**
- Retaining `139 / 1000` of baseline `10,750,000,000` equals `1,494,250,000 < 1,500,000,000`.
- The reported July 26, 2026 record `(Q = 1151, T = 1299453)` satisfies
  `spacetimeVolume 1151 1299453 = 1,495,670,403 < 1,500,000,000`.
-/
theorem ecdsa_fail_86_1_pct_exact :
    10750000000 * 139 / 1000 = 1494250000 := by
  decide

theorem ecdsa_fail_record_below_1_5B :
    spacetimeVolume 1151 1299453 < 1500000000 := by
  decide

/-- Rotated 2D surface-code physical qubit count: `2 * d^2` physical per logical qubit. -/
def surfaceCodePhysQubits (d Q_tot : Nat) : Nat := 2 * d * d * Q_tot

theorem surfaceCode_monotone_d {d1 d2 Q : Nat} (hd : d1 ≤ d2) :
    surfaceCodePhysQubits d1 Q ≤ surfaceCodePhysQubits d2 Q := by
  unfold surfaceCodePhysQubits
  have h1 : 2 * d1 ≤ 2 * d2 := Nat.mul_le_mul_left 2 hd
  have h2 : 2 * d1 * d1 ≤ 2 * d2 * d2 := Nat.mul_le_mul h1 hd
  exact Nat.mul_le_mul_right Q h2

theorem surfaceCode_monotone_Q {d Q1 Q2 : Nat} (hQ : Q1 ≤ Q2) :
    surfaceCodePhysQubits d Q1 ≤ surfaceCodePhysQubits d Q2 :=
  Nat.mul_le_mul_left (2 * d * d) hQ

/--
**Theorem 2 (Google Quantum AI March 2026 Code-Distance Envelope):**
At `Q_tot = 1,200` logical qubits (with zero extra magic-state factory buffer),
fitting under `500,000` physical qubits on a rotated 2D surface code holds
if and only if the code distance satisfies `d <= 14`.
(`d = 14` gives `470,400`; `d = 15` requires `540,000`.)
-/
theorem google_mar2026_d14_fits :
    surfaceCodePhysQubits 14 1200 ≤ 500000 := by
  decide

theorem google_mar2026_d15_exceeds :
    surfaceCodePhysQubits 15 1200 > 500000 := by
  decide

theorem google_mar2026_distance_envelope (d : Nat) :
    surfaceCodePhysQubits d 1200 ≤ 500000 ↔ d ≤ 14 := by
  constructor
  · intro h
    by_cases hle : d ≤ 14
    · exact hle
    · have h15 : 15 ≤ d := by omega
      have hge : surfaceCodePhysQubits 15 1200 ≤ surfaceCodePhysQubits d 1200 :=
        surfaceCode_monotone_d h15
      have hgt500 : surfaceCodePhysQubits 15 1200 > 500000 := google_mar2026_d15_exceeds
      omega
  · intro hle
    exact Nat.le_trans (surfaceCode_monotone_d hle) google_mar2026_d14_fits

/-- Feasibility predicates separating offline static-key risk from 10-min mempool risk. -/
abbrev StaticKeyFeasible (runtimeSec offlineHorizonSec : Nat) : Prop :=
  runtimeSec ≤ offlineHorizonSec

abbrev MempoolOnSpendFeasible (runtimeSec blockIntervalSec : Nat) : Prop :=
  runtimeSec < blockIntervalSec

/-- Every mempool-window-feasible CRQC is also static-key-feasible when block < horizon. -/
theorem mempool_implies_static_feasible
    {t blockSec horizonSec : Nat}
    (hmem : MempoolOnSpendFeasible t blockSec)
    (hwin : blockSec ≤ horizonSec) :
    StaticKeyFeasible t horizonSec := by
  unfold MempoolOnSpendFeasible StaticKeyFeasible at *
  omega

/-- Static-key feasibility (30 days = 2,592,000 s) does NOT imply 10-min (600 s) mempool feasibility. -/
theorem static_not_implies_mempool :
    ∃ t : Nat, StaticKeyFeasible t 2592000 ∧ ¬ MempoolOnSpendFeasible t 600 := by
  refine ⟨3600, ?_, ?_⟩
  · decide
  · decide

/--
**Theorem 3 (Query-Depth Separation: Shor ECDLP vs. Grover / BHT SHA-256 at n = 256):**
`256^3 = 16,777,216 < 2^25 < 2^85 < 2^128`.
-/
theorem shor_poly_lt_2_pow_25 : 256 ^ 3 < 2 ^ 25 := by decide
theorem bht_lt_grover_256 : 2 ^ 85 < 2 ^ 128 := by decide
theorem shor_lt_bht_256 : 256 ^ 3 < 2 ^ 85 := by
  have h1 : 256 ^ 3 < 2 ^ 25 := shor_poly_lt_2_pow_25
  have h2 : 2 ^ 25 ≤ 2 ^ 85 := Nat.pow_le_pow_right (by decide : 0 < 2) (by decide : 25 ≤ 85)
  exact Nat.lt_of_lt_of_le h1 h2

end CryptoHardness.QuantumResourceBounds
