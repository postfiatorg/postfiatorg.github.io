import Lean
import TinyVault

/-!
# Build-time audit (`Audit.lean`)

This is the only file in the project allowed to run metaprograms. It contains no
definitions the vault uses and no theorems, and it is not linked into the oracle
binary. `lake build` fails if

1. a theorem listed in `requiredTheorems` is missing or is no longer a theorem,
2. any constant in the `TinyVault` namespace (definitions and theorems alike,
   discovered automatically) depends on an axiom outside Lean's three standard
   ones (`sorry` shows up here as the axiom `sorryAx`), or
3. the number of hand-written theorems in the namespace differs from the length
   of `requiredTheorems`, so a new theorem cannot go unlisted.

4. `TinyVault/Spec.lean` or `TinyVault/Proofs.lean` declares anything outside
   the `TinyVault` namespace, where checks 2 and 3 would not see it.
-/

open Lean

/-- Theorems the project promises. Deleting or renaming one fails the build.
    Changing what one *states* does not: review statement diffs by hand. -/
def requiredTheorems : Array Name := #[
  `TinyVault.mulDivFloorNat_spec,
  `TinyVault.mulDivCeilNat_spec,
  `TinyVault.naiveCapacity_breaks_solvency_example,
  `TinyVault.soundCap_preserves_solvency,
  `TinyVault.exactCap_preserves_solvency,
  `TinyVault.exactCap_is_maximal,
  `TinyVault.soundCap_le_exactCap,
  `TinyVault.exactCap_le_soundCap_add,
  `TinyVault.mintableCapacitySound_ok,
  `TinyVault.mulDivFloor_ok,
  `TinyVault.step_preserves_bounded,
  `TinyVault.step_preserves_solvent,
  `TinyVault.step_preserves_inv,
  `TinyVault.applyAction_preserves_bounded,
  `TinyVault.applyAction_preserves_inv,
  `TinyVault.execBlock_preserves_bounded,
  `TinyVault.execBlock_preserves_inv,
  `TinyVault.bounded_balances_fit,
  `TinyVault.redeem_never_short_of_assets,
  `TinyVault.paused_rejects_value_actions,
  `TinyVault.pause_reaches_paused,
  `TinyVault.soundCap_witness,
  `TinyVault.capacity_comparison_example,
  `TinyVault.naive_vault_breaks_solvency,
  `TinyVault.execBlock_witness,
  `TinyVault.execBlock_bounded_witness,
  `TinyVault.redeem_witness,
  `TinyVault.exactCap_witness,
  `TinyVault.paused_witness,
  `TinyVault.overflow_witness
]

#eval show MetaM Unit from do
  let env ← getEnv
  let allowed : Array Name := #[``propext, ``Classical.choice, ``Quot.sound]
  for thm in requiredTheorems do
    match env.find? thm with
    | some (.thmInfo _) => pure ()
    | _ => throwError "required theorem {thm} is missing or is not a theorem"
  let names := env.constants.fold (init := (#[] : Array Name)) fun acc name _ =>
    -- Skip compiler-generated helpers such as `_cstage1`: they are code-generation
    -- artefacts, not part of the logic the kernel checks. Everything a human-written
    -- definition or theorem depends on is still reached through `collectAxioms`.
    if (`TinyVault).isPrefixOf name && !name.isInternal then acc.push name else acc
  -- Check 4: every declaration of the two vault modules lives in the namespace.
  for modName in [`TinyVault.Spec, `TinyVault.Proofs] do
    let some idx := env.getModuleIdx? modName
      | throwError "module {modName} is not imported"
    for name in env.header.moduleData[idx.toNat]!.constNames do
      unless (`TinyVault).isPrefixOf name || name.isInternal do
        throwError "{name} is declared in {modName} outside namespace TinyVault"
  let mut theorems := 0
  for name in names do
    for ax in ← collectAxioms name do
      unless allowed.contains ax do
        throwError "{name} depends on disallowed axiom {ax}"
    -- Count hand-written theorems (`TinyVault.<name>`); derived ones such as
    -- `TinyVault.VaultState.mk.injEq` sit one level deeper.
    if let some (.thmInfo _) := env.find? name then
      if name.getPrefix == `TinyVault then theorems := theorems + 1
  unless theorems == requiredTheorems.size do
    throwError "found {theorems} top-level theorems in namespace TinyVault but {requiredTheorems.size} are listed in requiredTheorems; list every theorem"
  logInfo m!"[TinyVault] audit passed: {names.size} constants axiom-checked, {theorems} theorems, all {requiredTheorems.size} required theorems present"
