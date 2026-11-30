namespace TinyVault

/-!
# TinyVault specification (`TinyVault/Spec.lean`)

A pure, executable Lean 4 model of a two-user vault whose token supply must stay
backed by reserve assets at a NAV floor:

    assets * unitScale ≥ totalSupply * navFloor

Every arithmetic step mirrors Rust checked `u128` arithmetic: a product that does
not fit in 128 bits is an `overflow` error, not a silently larger number.
-/

/-- Largest value a Rust `u128` can hold. -/
def U128_MAX : Nat := 2 ^ 128 - 1

inductive VaultError where
  | paused
  | zeroAmount
  | insufficientBalance
  | insufficientAssets
  | exceedsCapacity
  | badConfig
  | overflow
  deriving Repr, DecidableEq

/-- `floor(x * y / z)` over unbounded naturals (meaningful for `z > 0`). -/
def mulDivFloorNat (x y z : Nat) : Nat :=
  (x * y) / z

/-- `ceil(x * y / z)` over unbounded naturals (meaningful for `z > 0`). -/
def mulDivCeilNat (x y z : Nat) : Nat :=
  if (x * y) % z = 0 then (x * y) / z else (x * y) / z + 1

/-- Checked `floor(x * y / z)`: rejects `z = 0` and any product above `U128_MAX`,
    exactly like `x.checked_mul(y)` followed by a division in Rust. -/
def mulDivFloor (x y z : Nat) : Except VaultError Nat :=
  if z = 0 then .error .badConfig
  else if x * y > U128_MAX then .error .overflow
  else .ok (mulDivFloorNat x y z)

/-- Checked `ceil(x * y / z)` with the same two rejections. -/
def mulDivCeil (x y z : Nat) : Except VaultError Nat :=
  if z = 0 then .error .badConfig
  else if x * y > U128_MAX then .error .overflow
  else .ok (mulDivCeilNat x y z)

/-- Naive mint capacity: rounds the backing already owed DOWN. Intentionally flawed. -/
def mintableCapacityNaive (assets supply navFloor unitScale : Nat) : Except VaultError Nat :=
  match mulDivFloor supply navFloor unitScale with
  | .error e => .error e
  | .ok required => mulDivFloor (assets - required) unitScale navFloor

/-- Sound mint capacity: rounds the backing already owed UP.
    `assets - required` is `Nat` subtraction, which stops at zero; the Rust
    counterpart is `assets.saturating_sub(required)`. -/
def mintableCapacitySound (assets supply navFloor unitScale : Nat) : Except VaultError Nat :=
  match mulDivCeil supply navFloor unitScale with
  | .error e => .error e
  | .ok required => mulDivFloor (assets - required) unitScale navFloor

/-- Vault state. `navFloor / unitScale` is the minimum backing per token atom. -/
structure VaultState where
  assets       : Nat
  navFloor     : Nat
  unitScale    : Nat
  totalSupply  : Nat
  aliceBalance : Nat
  bobBalance   : Nat
  paused       : Bool
  deriving Repr, DecidableEq

inductive User where
  | alice
  | bob
  deriving Repr, DecidableEq

inductive Action where
  | fund     (amount : Nat)                  -- add reserve assets
  | mint     (who : User) (amount : Nat)     -- issue tokens, limited by capacity
  | redeem   (who : User) (amount : Nat)     -- burn tokens, pay out assets at the floor
  | transfer (fromUser : User) (amount : Nat)
  | pause
  | unpause
  deriving Repr, DecidableEq

/-- One state transition, parameterised by the capacity function so the flawed
    and the sound vault share every other line. -/
def stepWith (capacity : Nat → Nat → Nat → Nat → Except VaultError Nat)
    (s : VaultState) (act : Action) : Except VaultError VaultState :=
  match act with
  | .pause   => .ok { s with paused := true }
  | .unpause => .ok { s with paused := false }
  | .fund amt =>
    if s.paused then .error .paused
    else if amt = 0 then .error .zeroAmount
    else if s.assets + amt > U128_MAX then .error .overflow
    else .ok { s with assets := s.assets + amt }
  | .mint who amt =>
    if s.paused then .error .paused
    else if amt = 0 then .error .zeroAmount
    else match capacity s.assets s.totalSupply s.navFloor s.unitScale with
      | .error e => .error e
      | .ok cap =>
        if amt > cap then .error .exceedsCapacity
        else if s.totalSupply + amt > U128_MAX then .error .overflow
        else match who with
          | .alice => .ok { s with totalSupply := s.totalSupply + amt,
                                   aliceBalance := s.aliceBalance + amt }
          | .bob   => .ok { s with totalSupply := s.totalSupply + amt,
                                   bobBalance := s.bobBalance + amt }
  | .redeem who amt =>
    if s.paused then .error .paused
    else if amt = 0 then .error .zeroAmount
    else if (match who with | .alice => s.aliceBalance | .bob => s.bobBalance) < amt then
      .error .insufficientBalance
    else match mulDivFloor amt s.navFloor s.unitScale with
      | .error e => .error e
      | .ok payout =>
        if payout > s.assets then .error .insufficientAssets
        else match who with
          | .alice => .ok { s with assets := s.assets - payout,
                                   totalSupply := s.totalSupply - amt,
                                   aliceBalance := s.aliceBalance - amt }
          | .bob   => .ok { s with assets := s.assets - payout,
                                   totalSupply := s.totalSupply - amt,
                                   bobBalance := s.bobBalance - amt }
  | .transfer fromUser amt =>
    if s.paused then .error .paused
    else if amt = 0 then .error .zeroAmount
    else match fromUser with
      | .alice =>
        if s.aliceBalance < amt then .error .insufficientBalance
        else .ok { s with aliceBalance := s.aliceBalance - amt,
                          bobBalance := s.bobBalance + amt }
      | .bob =>
        if s.bobBalance < amt then .error .insufficientBalance
        else .ok { s with bobBalance := s.bobBalance - amt,
                          aliceBalance := s.aliceBalance + amt }

/-- The real vault: mints are limited by `mintableCapacitySound`. -/
def step : VaultState → Action → Except VaultError VaultState :=
  stepWith mintableCapacitySound

/-- The flawed vault, kept only so the bug can be exhibited on the state machine. -/
def stepNaive : VaultState → Action → Except VaultError VaultState :=
  stepWith mintableCapacityNaive

/-- Apply one action the way a block does: a rejected action leaves the state
    untouched and records its error as a receipt. -/
def applyAction (s : VaultState) (act : Action) : VaultState × Option VaultError :=
  match step s act with
  | .ok s'    => (s', none)
  | .error e  => (s, some e)

/-- Execute a block of actions in order, continuing past rejected ones.
    Returns the final state and one receipt per action. `Main.lean` runs this
    function, and `Proofs.lean` proves the invariant for this function. -/
def execBlock (s : VaultState) : List Action → VaultState × List (Option VaultError)
  | [] => (s, [])
  | act :: rest =>
    let r := applyAction s act
    let out := execBlock r.1 rest
    (out.1, r.2 :: out.2)

end TinyVault
