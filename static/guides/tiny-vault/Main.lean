import TinyVault

/-!
# Oracle driver (`Main.lean`)

Parses one query per line and prints one answer per line. All vault logic is
called from `TinyVault.Spec`; this file only parses and formats. Numbers above
`U128_MAX` are parse errors, as they are for a Rust `u128`.
-/

open TinyVault

private def parseU128? (tok : String) : Option Nat := do
  let n ← tok.toNat?
  if n ≤ U128_MAX then some n else none

private def parseUser? : String → Option User
  | "alice" => some .alice
  | "bob"   => some .bob
  | _       => none

private def parseAction? (tok : String) : Option Action :=
  match tok.splitOn ":" with
  | ["fund", aS]       => do pure (.fund (← parseU128? aS))
  | ["mint", uS, aS]   => do pure (.mint (← parseUser? uS) (← parseU128? aS))
  | ["redeem", uS, aS] => do pure (.redeem (← parseUser? uS) (← parseU128? aS))
  | ["xfer", uS, aS]   => do pure (.transfer (← parseUser? uS) (← parseU128? aS))
  | ["pause"]          => some .pause
  | ["unpause"]        => some .unpause
  | _                  => none

private def fmtErr : VaultError → String
  | .paused              => "err_paused"
  | .zeroAmount          => "err_zero"
  | .insufficientBalance => "err_balance"
  | .insufficientAssets  => "err_assets"
  | .exceedsCapacity     => "err_capacity"
  | .badConfig           => "err_config"
  | .overflow            => "err_overflow"

private def fmtReceipt : Option VaultError → String
  | none   => "ok"
  | some e => fmtErr e

private def evalCap (toks : List String) : Option String := do
  match toks with
  | [aS, sS, fS, uS] =>
    let a ← parseU128? aS
    let s ← parseU128? sS
    let f ← parseU128? fS
    let u ← parseU128? uS
    match mintableCapacitySound a s f u with
    | .ok cap  => pure s!"ok {cap}"
    | .error e => pure (fmtErr e)
  | _ => none

private def evalBlock (toks : List String) : Option String := do
  match toks with
  | aS :: fS :: uS :: aliceS :: bobS :: pS :: actToks =>
    let assets ← parseU128? aS
    let navFloor ← parseU128? fS
    let unitScale ← parseU128? uS
    let alice ← parseU128? aliceS
    let bob ← parseU128? bobS
    let paused ← (match pS with | "0" => some false | "1" => some true | _ => none)
    if alice + bob > U128_MAX then none
    let acts ← actToks.mapM parseAction?
    let s0 : VaultState :=
      { assets, navFloor, unitScale, totalSupply := alice + bob,
        aliceBalance := alice, bobBalance := bob, paused }
    let (sF, receipts) := execBlock s0 acts
    let tags := String.intercalate "," (receipts.map fmtReceipt)
    let p := if sF.paused then 1 else 0
    -- Report whether the full invariant held before and after, so the other
    -- implementation can be compared on that as well.
    let inv0 := if decide (Inv s0) then 1 else 0
    let invF := if decide (Inv sF) then 1 else 0
    pure s!"{tags} | {sF.assets} {sF.totalSupply} {sF.aliceBalance} {sF.bobBalance} {p} | inv {inv0} {invF}"
  | _ => none

private def evalOracleLine (line : String) : String :=
  let toks := (line.splitOn " ").filter (fun s => !s.isEmpty)
  let answer := match toks with
    | "cap" :: rest   => evalCap rest
    | "block" :: rest => evalBlock rest
    | _               => none
  answer.getD "parse_err"

def main (args : List String) : IO Unit := do
  match args with
  | ["--oracle", path] =>
    let content ← IO.FS.readFile path
    for line in content.splitOn "\n" do
      if !line.trim.isEmpty then
        IO.println (evalOracleLine line.trim)
  | _ =>
    IO.println "TinyVault capacities at (assets, supply, navFloor, unitScale) = (100, 999, 100, 1000):"
    IO.println s!"  naive  = {repr (mintableCapacityNaive 100 999 100 1000)}"
    IO.println s!"  sound  = {repr (mintableCapacitySound 100 999 100 1000)}"
    IO.println "Run with --oracle <vectors.txt> for differential testing."
