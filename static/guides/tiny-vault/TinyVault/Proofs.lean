import TinyVault.Spec

namespace TinyVault

/-! ## 1. Rounding lemmas -/

theorem mulDivFloorNat_spec (x y z : Nat) (hz : z > 0) :
    mulDivFloorNat x y z * z ≤ x * y ∧ x * y < (mulDivFloorNat x y z + 1) * z := by
  unfold mulDivFloorNat
  have hdiv := Nat.div_add_mod (x * y) z
  have hmod := Nat.mod_lt (x * y) hz
  rw [Nat.mul_comm z ((x * y) / z)] at hdiv
  rw [Nat.add_mul, Nat.one_mul]
  omega

theorem mulDivCeilNat_spec (x y z : Nat) (hz : z > 0) :
    x * y ≤ mulDivCeilNat x y z * z ∧ mulDivCeilNat x y z * z < x * y + z := by
  unfold mulDivCeilNat
  have hdiv := Nat.div_add_mod (x * y) z
  have hmod := Nat.mod_lt (x * y) hz
  rw [Nat.mul_comm z ((x * y) / z)] at hdiv
  by_cases hrem : (x * y) % z = 0
  · rw [if_pos hrem]
    omega
  · rw [if_neg hrem, Nat.add_mul, Nat.one_mul]
    omega

/-! ## 2. Capacity: counterexample, soundness, tightness -/

/-- What `mintableCapacitySound` returns when no check fails. -/
def soundCapNat (A S F U : Nat) : Nat :=
  mulDivFloorNat (A - mulDivCeilNat S F U) U F

/-- The largest mint that keeps `S * F ≤ A * U`, computed without intermediate rounding.
    Used only as a yardstick in theorems; the vault does not execute it. -/
def exactCapNat (A S F U : Nat) : Nat :=
  (A * U - S * F) / F

/-- The naive capacity admits a mint that breaks solvency. -/
theorem naiveCapacity_breaks_solvency_example :
    999 * 100 ≤ 100 * 1000 ∧
    mintableCapacityNaive 100 999 100 1000 = .ok 10 ∧
    ¬ ((999 + 10) * 100 ≤ 100 * 1000) :=
  ⟨by decide, rfl, by decide⟩

/-- Soundness: any mint within the sound capacity keeps the vault solvent. -/
theorem soundCap_preserves_solvency {A S F U delta : Nat}
    (hF : F > 0) (hU : U > 0)
    (hinit : S * F ≤ A * U)
    (hdelta : delta ≤ soundCapNat A S F U) :
    (S + delta) * F ≤ A * U := by
  unfold soundCapNat at hdelta
  have hceil := (mulDivCeilNat_spec S F U hU).1
  have hfloor := (mulDivFloorNat_spec (A - mulDivCeilNat S F U) U F hF).1
  have hmul : delta * F ≤ mulDivFloorNat (A - mulDivCeilNat S F U) U F * F :=
    Nat.mul_le_mul_right F hdelta
  rw [Nat.sub_mul] at hfloor
  rw [Nat.add_mul]
  omega

/-- The exact capacity is also safe ... -/
theorem exactCap_preserves_solvency {A S F U delta : Nat}
    (hinit : S * F ≤ A * U)
    (hdelta : delta ≤ exactCapNat A S F U) :
    (S + delta) * F ≤ A * U := by
  unfold exactCapNat at hdelta
  have hq := Nat.div_mul_le_self (A * U - S * F) F
  have hmul : delta * F ≤ (A * U - S * F) / F * F := Nat.mul_le_mul_right F hdelta
  rw [Nat.add_mul]
  omega

/-- ... and it is the maximum: one more atom always breaks solvency. -/
theorem exactCap_is_maximal {A S F U : Nat} (hF : F > 0) :
    A * U < (S + (exactCapNat A S F U + 1)) * F := by
  unfold exactCapNat
  have hdiv := Nat.div_add_mod (A * U - S * F) F
  have hmod := Nat.mod_lt (A * U - S * F) hF
  rw [Nat.mul_comm F ((A * U - S * F) / F)] at hdiv
  rw [Nat.add_mul, Nat.add_mul, Nat.one_mul]
  omega

/-- The sound capacity never exceeds the exact capacity ... -/
theorem soundCap_le_exactCap {A S F U : Nat} (hU : U > 0) :
    soundCapNat A S F U ≤ exactCapNat A S F U := by
  unfold soundCapNat exactCapNat mulDivFloorNat
  apply Nat.div_le_div_right
  have hceil := (mulDivCeilNat_spec S F U hU).1
  rw [Nat.sub_mul]
  omega

/-- ... and gives up at most `U / F + 1` atoms of it. -/
theorem exactCap_le_soundCap_add {A S F U : Nat} (hF : F > 0) (hU : U > 0) :
    exactCapNat A S F U ≤ soundCapNat A S F U + U / F + 1 := by
  have hceil := (mulDivCeilNat_spec S F U hU).2
  have hgap : A * U - S * F < (A - mulDivCeilNat S F U) * U + U := by
    by_cases hle : mulDivCeilNat S F U ≤ A
    · rw [Nat.sub_mul]
      have := Nat.mul_le_mul_right U hle
      omega
    · have hlt : A + 1 ≤ mulDivCeilNat S F U := by omega
      have := Nat.mul_le_mul_right U hlt
      rw [Nat.add_mul, Nat.one_mul] at this
      omega
  unfold soundCapNat exactCapNat mulDivFloorNat
  have hN := Nat.div_mul_le_self (A * U - S * F) F
  have hM := (mulDivFloorNat_spec (A - mulDivCeilNat S F U) U F hF).2
  have hQ := (mulDivFloorNat_spec U 1 F hF).2
  unfold mulDivFloorNat at hM hQ
  rw [Nat.mul_one] at hQ
  have hlt : (A * U - S * F) / F * F
      < ((A - mulDivCeilNat S F U) * U / F + U / F + 2) * F := by
    rw [Nat.add_mul] at hM hQ
    rw [Nat.add_mul, Nat.add_mul]
    omega
  have := Nat.lt_of_mul_lt_mul_right hlt
  omega

/-- A successful capacity call pins down the configuration and the returned value. -/
theorem mintableCapacitySound_ok {A S F U cap : Nat}
    (h : mintableCapacitySound A S F U = .ok cap) :
    F > 0 ∧ U > 0 ∧ cap = soundCapNat A S F U := by
  unfold mintableCapacitySound mulDivCeil at h
  by_cases hU : U = 0
  · simp [hU] at h
  · by_cases hov : S * F > U128_MAX
    · simp [hU, hov] at h
    · simp only [hU, hov, if_false] at h
      unfold mulDivFloor at h
      by_cases hF : F = 0
      · simp [hF] at h
      · by_cases hov2 : (A - mulDivCeilNat S F U) * U > U128_MAX
        · simp [hF, hov2] at h
        · simp only [hF, hov2, if_false, Except.ok.injEq] at h
          exact ⟨Nat.pos_of_ne_zero hF, Nat.pos_of_ne_zero hU, h.symm⟩

/-- A successful checked floor division really is a floor: `q * z ≤ x * y`. -/
theorem mulDivFloor_ok {x y z q : Nat} (h : mulDivFloor x y z = .ok q) : q * z ≤ x * y := by
  unfold mulDivFloor at h
  split at h
  · cases h
  · split at h
    · cases h
    · rename_i hz _
      simp only [Except.ok.injEq] at h
      subst h
      exact (mulDivFloorNat_spec x y z (Nat.pos_of_ne_zero hz)).1

/-! ## 3. State-machine invariants -/

/-- Balances add up to the supply. -/
def Conserved (s : VaultState) : Prop :=
  s.aliceBalance + s.bobBalance = s.totalSupply

/-- Every token atom is backed at the NAV floor. -/
def Solvent (s : VaultState) : Prop :=
  s.totalSupply * s.navFloor ≤ s.assets * s.unitScale

/-- The two running totals fit in a `u128`. -/
def InRange (s : VaultState) : Prop :=
  s.assets ≤ U128_MAX ∧ s.totalSupply ≤ U128_MAX

/-- What a fixed-width implementation needs: balances add up and totals fit. -/
def Bounded (s : VaultState) : Prop :=
  Conserved s ∧ InRange s

/-- The full vault invariant. -/
def Inv (s : VaultState) : Prop :=
  Bounded s ∧ Solvent s

-- All five predicates are plain comparisons, so `decide` can evaluate them on concrete states.
instance (s : VaultState) : Decidable (Conserved s) := by unfold Conserved; exact inferInstance
instance (s : VaultState) : Decidable (Solvent s) := by unfold Solvent; exact inferInstance
instance (s : VaultState) : Decidable (InRange s) := by unfold InRange; exact inferInstance
instance (s : VaultState) : Decidable (Bounded s) := by unfold Bounded; exact inferInstance
instance (s : VaultState) : Decidable (Inv s) := by unfold Inv; exact inferInstance

/-- Conservation and the `u128` range are preserved by every accepted action,
    from ANY state: this theorem does not assume solvency. -/
theorem step_preserves_bounded {s s' : VaultState} {act : Action}
    (hb : Bounded s) (hstep : step s act = .ok s') : Bounded s' := by
  obtain ⟨hc, hr1, hr2⟩ := hb
  unfold Conserved at hc
  unfold Bounded Conserved InRange
  unfold step stepWith at hstep
  cases act with
  | pause =>
    simp only [Except.ok.injEq] at hstep
    subst hstep
    exact ⟨hc, hr1, hr2⟩
  | unpause =>
    simp only [Except.ok.injEq] at hstep
    subst hstep
    exact ⟨hc, hr1, hr2⟩
  | fund amt =>
    simp only at hstep
    split at hstep
    · cases hstep
    · split at hstep
      · cases hstep
      · split at hstep
        · cases hstep
        · simp only [Except.ok.injEq] at hstep
          subst hstep
          exact ⟨hc, by show s.assets + amt ≤ U128_MAX; omega, hr2⟩
  | mint who amt =>
    simp only at hstep
    split at hstep
    · cases hstep
    · split at hstep
      · cases hstep
      · cases hcap : mintableCapacitySound s.assets s.totalSupply s.navFloor s.unitScale with
        | error e => simp [hcap] at hstep
        | ok cap =>
          simp only [hcap] at hstep
          split at hstep
          · cases hstep
          · split at hstep
            · cases hstep
            · cases who <;> simp only [Except.ok.injEq] at hstep <;> subst hstep
              · exact ⟨by show s.aliceBalance + amt + s.bobBalance = s.totalSupply + amt; omega,
                  hr1, by show s.totalSupply + amt ≤ U128_MAX; omega⟩
              · exact ⟨by show s.aliceBalance + (s.bobBalance + amt) = s.totalSupply + amt; omega,
                  hr1, by show s.totalSupply + amt ≤ U128_MAX; omega⟩
  | redeem who amt =>
    -- Alice and Bob differ only in which balance field changes, so one script
    -- handles both: `all_goals` runs it on each of the two goals `cases` made.
    cases who <;> simp only at hstep
    all_goals
      split at hstep
      · cases hstep
      · split at hstep
        · cases hstep
        · split at hstep
          · cases hstep
          · cases hpay : mulDivFloor amt s.navFloor s.unitScale with
            | error e => simp [hpay] at hstep
            | ok payout =>
              simp only [hpay] at hstep
              split at hstep
              · cases hstep
              · simp only [Except.ok.injEq] at hstep
                subst hstep
                exact ⟨by dsimp only; omega, by dsimp only; omega, by dsimp only; omega⟩
  | transfer fromUser amt =>
    simp only at hstep
    split at hstep
    · cases hstep
    · split at hstep
      · cases hstep
      · cases fromUser <;> simp only at hstep <;> split at hstep
        · cases hstep
        · simp only [Except.ok.injEq] at hstep
          subst hstep
          exact ⟨by show s.aliceBalance - amt + (s.bobBalance + amt) = s.totalSupply; omega,
            hr1, hr2⟩
        · cases hstep
        · simp only [Except.ok.injEq] at hstep
          subst hstep
          exact ⟨by show s.aliceBalance + amt + (s.bobBalance - amt) = s.totalSupply; omega,
            hr1, hr2⟩

/-- Solvency is preserved by every accepted action. This is where the rounding
    direction matters: `mint` relies on the ceiling, `redeem` on the floor. -/
theorem step_preserves_solvent {s s' : VaultState} {act : Action}
    (hs : Solvent s) (hstep : step s act = .ok s') : Solvent s' := by
  unfold Solvent at hs
  unfold Solvent
  unfold step stepWith at hstep
  cases act with
  | pause =>
    simp only [Except.ok.injEq] at hstep
    subst hstep
    exact hs
  | unpause =>
    simp only [Except.ok.injEq] at hstep
    subst hstep
    exact hs
  | fund amt =>
    simp only at hstep
    split at hstep
    · cases hstep
    · split at hstep
      · cases hstep
      · split at hstep
        · cases hstep
        · simp only [Except.ok.injEq] at hstep
          subst hstep
          show s.totalSupply * s.navFloor ≤ (s.assets + amt) * s.unitScale
          rw [Nat.add_mul]
          omega
  | mint who amt =>
    simp only at hstep
    split at hstep
    · cases hstep
    · split at hstep
      · cases hstep
      · cases hcap : mintableCapacitySound s.assets s.totalSupply s.navFloor s.unitScale with
        | error e => simp [hcap] at hstep
        | ok cap =>
          obtain ⟨hF, hU, hcapEq⟩ := mintableCapacitySound_ok hcap
          simp only [hcap] at hstep
          split at hstep
          · cases hstep
          · split at hstep
            · cases hstep
            · have hsolv : (s.totalSupply + amt) * s.navFloor ≤ s.assets * s.unitScale :=
                soundCap_preserves_solvency hF hU hs (by omega)
              cases who <;> simp only [Except.ok.injEq] at hstep <;> subst hstep <;> exact hsolv
  | redeem who amt =>
    cases who <;> simp only at hstep
    all_goals
      split at hstep
      · cases hstep
      · split at hstep
        · cases hstep
        · split at hstep
          · cases hstep
          · cases hpay : mulDivFloor amt s.navFloor s.unitScale with
            | error e => simp [hpay] at hstep
            | ok payout =>
              have hpayle := mulDivFloor_ok hpay
              simp only [hpay] at hstep
              split at hstep
              · cases hstep
              · simp only [Except.ok.injEq] at hstep
                subst hstep
                show (s.totalSupply - amt) * s.navFloor ≤ (s.assets - payout) * s.unitScale
                rw [Nat.sub_mul, Nat.sub_mul]
                omega
  | transfer fromUser amt =>
    simp only at hstep
    split at hstep
    · cases hstep
    · split at hstep
      · cases hstep
      · cases fromUser <;> simp only at hstep <;> split at hstep
        · cases hstep
        · simp only [Except.ok.injEq] at hstep
          subst hstep
          exact hs
        · cases hstep
        · simp only [Except.ok.injEq] at hstep
          subst hstep
          exact hs

/-- Every accepted action preserves the full invariant. -/
theorem step_preserves_inv {s s' : VaultState} {act : Action}
    (hinv : Inv s) (hstep : step s act = .ok s') : Inv s' :=
  ⟨step_preserves_bounded hinv.1 hstep, step_preserves_solvent hinv.2 hstep⟩

/-- Applying one action block-style (a rejection leaves the state alone)
    preserves the bounded invariant ... -/
theorem applyAction_preserves_bounded {s : VaultState} (act : Action) (hb : Bounded s) :
    Bounded (applyAction s act).1 := by
  unfold applyAction
  cases hstep : step s act with
  | error e => exact hb
  | ok s' => exact step_preserves_bounded hb hstep

/-- ... and the full invariant. -/
theorem applyAction_preserves_inv {s : VaultState} (act : Action) (hinv : Inv s) :
    Inv (applyAction s act).1 := by
  unfold applyAction
  cases hstep : step s act with
  | error e => exact hinv
  | ok s' => exact step_preserves_inv hinv hstep

/-- From ANY state whose balances add up and whose totals fit in a `u128`
    (solvent or not), every block ends in such a state. -/
theorem execBlock_preserves_bounded {s : VaultState} (acts : List Action) (hb : Bounded s) :
    Bounded (execBlock s acts).1 := by
  induction acts generalizing s with
  | nil => exact hb
  | cons act rest ih => exact ih (applyAction_preserves_bounded act hb)

/-- Main theorem: from a state satisfying `Inv`, a block of any length, mixing
    accepted and rejected actions, ends in a state satisfying `Inv`: balances add
    up, totals fit in a `u128`, and every token atom is backed.
    `execBlock` is the function `Main.lean` runs for the differential oracle. -/
theorem execBlock_preserves_inv {s : VaultState} (acts : List Action) (hinv : Inv s) :
    Inv (execBlock s acts).1 := by
  induction acts generalizing s with
  | nil => exact hinv
  | cons act rest ih => exact ih (applyAction_preserves_inv act hinv)

/-- What `Bounded` gives a fixed-width implementation: each balance fits in a
    `u128`, although `step` never bound-checks a balance. -/
theorem bounded_balances_fit {s : VaultState} (hb : Bounded s) :
    s.aliceBalance ≤ U128_MAX ∧ s.bobBalance ≤ U128_MAX := by
  obtain ⟨hc, _, hr2⟩ := hb
  unfold Conserved at hc
  omega

/-- In a state satisfying `Inv`, a redemption is never refused for lack of
    assets. (It can still be refused as `overflow` or `badConfig`.) -/
theorem redeem_never_short_of_assets {s : VaultState} (who : User) (amt : Nat) (hinv : Inv s) :
    step s (.redeem who amt) ≠ .error .insufficientAssets := by
  obtain ⟨⟨hc, _, _⟩, hs⟩ := hinv
  unfold Conserved at hc
  unfold Solvent at hs
  intro hstep
  unfold step stepWith at hstep
  cases who <;> simp only at hstep
  all_goals
    split at hstep
    · cases hstep
    · split at hstep
      · cases hstep
      · split at hstep
        · cases hstep
        · rename_i hbal
          cases hpay : mulDivFloor amt s.navFloor s.unitScale with
          | error e =>
            simp only [hpay] at hstep
            unfold mulDivFloor at hpay
            split at hpay
            · cases hpay; cases hstep
            · split at hpay
              · cases hpay; cases hstep
              · cases hpay
          | ok payout =>
            have hpayle := mulDivFloor_ok hpay
            simp only [hpay] at hstep
            split at hstep
            · rename_i hshort
              have hU : s.unitScale > 0 := by
                unfold mulDivFloor at hpay
                split at hpay
                · cases hpay
                · rename_i hz; exact Nat.pos_of_ne_zero hz
              have hamt : amt ≤ s.totalSupply := by omega
              have h1 := Nat.mul_le_mul_right s.navFloor hamt
              have h2 : (s.assets + 1) * s.unitScale ≤ payout * s.unitScale :=
                Nat.mul_le_mul_right s.unitScale (by omega)
              rw [Nat.add_mul, Nat.one_mul] at h2
              omega
            · cases hstep

/-- A paused vault rejects every fund, mint, redeem and transfer. -/
theorem paused_rejects_value_actions (s : VaultState) (act : Action)
    (hp : s.paused = true) (h1 : act ≠ .pause) (h2 : act ≠ .unpause) :
    step s act = .error .paused := by
  cases act <;> simp [step, stepWith, hp] at *

/-- `pause` is always accepted and always lands in a paused state, so the
    `Paused` state is reachable from every state. -/
theorem pause_reaches_paused (s : VaultState) :
    ∃ s', step s .pause = .ok s' ∧ s'.paused = true :=
  ⟨{ s with paused := true }, rfl, rfl⟩

/-! ## 4. Non-vacuity witnesses

A theorem whose hypotheses can never hold proves nothing. Each universal
theorem above gets a concrete instance here. -/

/-- The soundness theorem applies with a non-zero capacity and a non-zero mint:
    at `(A, S, F, U) = (200, 999, 100, 1000)` the capacity is 1000 atoms. -/
theorem soundCap_witness :
    999 * 100 ≤ 200 * 1000 ∧
    mintableCapacitySound 200 999 100 1000 = .ok 1000 ∧
    (999 + 1000) * 100 ≤ 200 * 1000 :=
  ⟨by decide, rfl, by decide⟩

/-- The three capacities on the counterexample input: naive 10 (breaks solvency),
    exact 1 (the true maximum), sound 0 (safe, one atom below the maximum). -/
theorem capacity_comparison_example :
    mintableCapacityNaive 100 999 100 1000 = .ok 10 ∧
    exactCapNat 100 999 100 1000 = 1 ∧
    mintableCapacitySound 100 999 100 1000 = .ok 0 :=
  ⟨rfl, by decide, rfl⟩

/-- The same bug on the state machine: from a state satisfying `Inv`, the naive
    vault accepts a mint that lands in an insolvent state, and the real vault
    rejects that mint. -/
theorem naive_vault_breaks_solvency :
    let s : VaultState :=
      { assets := 100, navFloor := 100, unitScale := 1000,
        totalSupply := 999, aliceBalance := 999, bobBalance := 0, paused := false }
    Inv s ∧
    (∃ s', stepNaive s (.mint .alice 10) = .ok s' ∧ ¬ Solvent s') ∧
    step s (.mint .alice 10) = .error .exceedsCapacity :=
  ⟨by decide, ⟨_, rfl, by decide⟩, rfl⟩

/-- A block that exercises every action, three different rejections and the
    pause/unpause round trip, starting and ending in states satisfying `Inv`. -/
theorem execBlock_witness :
    let s0 : VaultState :=
      { assets := 0, navFloor := 100, unitScale := 1000,
        totalSupply := 0, aliceBalance := 0, bobBalance := 0, paused := false }
    let block : List Action :=
      [.fund 200, .mint .alice 1000, .transfer .alice 400, .redeem .bob 150,
       .pause, .mint .alice 1, .unpause, .mint .alice 2000, .redeem .bob 9999]
    Inv s0 ∧
    execBlock s0 block =
      ({ assets := 185, navFloor := 100, unitScale := 1000,
         totalSupply := 850, aliceBalance := 600, bobBalance := 250, paused := false },
       [none, none, none, none, none, some .paused, none,
        some .exceedsCapacity, some .insufficientBalance]) ∧
    Inv (execBlock s0 block).1 :=
  ⟨by decide, by decide, by decide⟩

/-- Outside `Inv` only the bounded invariant applies. This block starts
    under-backed: the redemption is refused for lack of assets (so the error
    `redeem_never_short_of_assets` rules out under `Inv` is reachable without
    it), and balances still add up afterwards. -/
theorem execBlock_bounded_witness :
    let s0 : VaultState :=
      { assets := 50, navFloor := 100, unitScale := 1000,
        totalSupply := 1000, aliceBalance := 600, bobBalance := 400, paused := false }
    let block : List Action := [.redeem .alice 600, .fund 10, .mint .bob 1, .transfer .bob 400]
    Bounded s0 ∧ ¬ Inv s0 ∧
    execBlock s0 block =
      ({ assets := 60, navFloor := 100, unitScale := 1000,
         totalSupply := 1000, aliceBalance := 1000, bobBalance := 0, paused := false },
       [some .insufficientAssets, none, some .exceedsCapacity, none]) ∧
    Bounded (execBlock s0 block).1 ∧
    (execBlock s0 block).1.aliceBalance ≤ U128_MAX :=
  ⟨by decide, by decide, by decide, by decide, by decide⟩

/-- A redemption from a state satisfying `Inv` that is paid in full. -/
theorem redeem_witness :
    let s : VaultState :=
      { assets := 100, navFloor := 100, unitScale := 1000,
        totalSupply := 1000, aliceBalance := 1000, bobBalance := 0, paused := false }
    Inv s ∧ ∃ s', step s (.redeem .alice 1000) = .ok s' ∧ s'.assets = 0 ∧ Inv s' :=
  ⟨by decide, _, rfl, rfl, by decide⟩

/-- The exact capacity is tight on a concrete input: 1 atom is safe, 2 are not. -/
theorem exactCap_witness :
    exactCapNat 100 999 100 1000 = 1 ∧
    (999 + 1) * 100 ≤ 100 * 1000 ∧ ¬ ((999 + 2) * 100 ≤ 100 * 1000) := by
  decide

/-- A paused vault with funds: the transfer is refused although the balance is there. -/
theorem paused_witness :
    let s : VaultState :=
      { assets := 100, navFloor := 100, unitScale := 1000,
        totalSupply := 1000, aliceBalance := 1000, bobBalance := 0, paused := true }
    Inv s ∧ step s (.transfer .alice 1) = .error .paused ∧
    ∃ s', step s .unpause = .ok s' ∧ ∃ s'', step s' (.transfer .alice 1) = .ok s'' :=
  ⟨by decide, rfl, _, rfl, _, rfl⟩

/-- The `u128` boundary is live: one more asset atom than `U128_MAX` is rejected. -/
theorem overflow_witness :
    let s : VaultState :=
      { assets := U128_MAX, navFloor := 1, unitScale := 1,
        totalSupply := 0, aliceBalance := 0, bobBalance := 0, paused := false }
    Inv s ∧ step s (.fund 1) = .error .overflow ∧
    mulDivCeil U128_MAX 2 3 = .error .overflow :=
  ⟨by decide, rfl, rfl⟩

end TinyVault
