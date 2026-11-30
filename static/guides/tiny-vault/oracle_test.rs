//! Differential oracle for TinyVault: a Rust reference implementation using real
//! checked `u128` arithmetic, compared line by line against the compiled Lean
//! specification (`tiny_vault_check --oracle`).
//!
//! Build and run (no Cargo project, no dependencies):
//!
//!     rustc -O -C overflow-checks=on oracle_test.rs -o oracle_test
//!     ./oracle_test                      # must print PASS
//!     ./oracle_test --seed 7             # a different random vector set
//!     ./oracle_test --mutant floor       # must FAIL: a planted bug is detected
//!
//! This file is a reference implementation written for the tutorial. In a real
//! project the functions in the `vault` section are replaced by calls into the
//! production crate; the generator, the wire format and the diff stay the same.

use std::collections::BTreeMap;
use std::fmt::Write as _;
use std::process::{Command, ExitCode};

// ---------------------------------------------------------------- vault (u128)

#[derive(Clone, Copy, PartialEq, Debug)]
enum VaultError {
    Paused,
    ZeroAmount,
    InsufficientBalance,
    InsufficientAssets,
    ExceedsCapacity,
    BadConfig,
    Overflow,
}
use VaultError::*;

/// Planted bugs used to check that the oracle can fail.
#[derive(Clone, Copy, PartialEq)]
enum Mutant {
    None,
    /// Round the backing already owed down (the bug from Step 4).
    Floor,
    /// Multiply with wrap-around instead of `checked_mul`.
    Wrapping,
    /// Round redemption payouts up instead of down.
    PayoutCeil,
    /// Reject a mint of exactly the capacity (`>=` where the model has `>`).
    StrictCap,
    /// Let transfers through while the vault is paused.
    PausedTransfer,
}

fn checked_product(x: u128, y: u128, m: Mutant) -> Result<u128, VaultError> {
    if m == Mutant::Wrapping {
        return Ok(x.wrapping_mul(y));
    }
    x.checked_mul(y).ok_or(Overflow)
}

fn mul_div_floor(x: u128, y: u128, z: u128, m: Mutant) -> Result<u128, VaultError> {
    if z == 0 {
        return Err(BadConfig);
    }
    Ok(checked_product(x, y, m)? / z)
}

fn mul_div_ceil(x: u128, y: u128, z: u128, m: Mutant) -> Result<u128, VaultError> {
    if z == 0 {
        return Err(BadConfig);
    }
    let prod = checked_product(x, y, m)?;
    // `+ 1` cannot overflow: a non-zero remainder means z >= 2, so the quotient
    // is at most u128::MAX / 2.
    Ok(if prod % z == 0 { prod / z } else { prod / z + 1 })
}

fn mintable_capacity(assets: u128, supply: u128, nav_floor: u128, unit_scale: u128, m: Mutant)
    -> Result<u128, VaultError>
{
    let required = if m == Mutant::Floor {
        mul_div_floor(supply, nav_floor, unit_scale, m)?
    } else {
        mul_div_ceil(supply, nav_floor, unit_scale, m)?
    };
    mul_div_floor(assets.saturating_sub(required), unit_scale, nav_floor, m)
}

#[derive(Clone, Copy)]
struct Vault {
    assets: u128,
    nav_floor: u128,
    unit_scale: u128,
    total_supply: u128,
    alice: u128,
    bob: u128,
    paused: bool,
}

#[derive(Clone, Copy, PartialEq)]
enum User {
    Alice,
    Bob,
}

#[derive(Clone, Copy)]
enum Action {
    Fund(u128),
    Mint(User, u128),
    Redeem(User, u128),
    Transfer(User, u128),
    Pause,
    Unpause,
}

impl Vault {
    fn balance(&mut self, who: User) -> &mut u128 {
        match who {
            User::Alice => &mut self.alice,
            User::Bob => &mut self.bob,
        }
    }

    /// One transition. On `Err` the caller keeps the old state.
    /// Checked arithmetic appears exactly where the Lean model has a check. The
    /// plain `+=`/`-=` on balances cannot overflow in the model
    /// (`execBlock_preserves_bounded`, `bounded_balances_fit`). That is a theorem
    /// about the model, so this file is still compiled with
    /// `-C overflow-checks=on`: if the Rust ever drifts from the model, the run
    /// aborts instead of producing a wrong answer.
    fn step(mut self, act: Action, m: Mutant) -> Result<Vault, VaultError> {
        match act {
            Action::Pause => {
                self.paused = true;
                return Ok(self);
            }
            Action::Unpause => {
                self.paused = false;
                return Ok(self);
            }
            _ => {}
        }
        let slips_through = m == Mutant::PausedTransfer && matches!(act, Action::Transfer(..));
        if self.paused && !slips_through {
            return Err(Paused);
        }
        match act {
            Action::Fund(amt) => {
                if amt == 0 {
                    return Err(ZeroAmount);
                }
                self.assets = self.assets.checked_add(amt).ok_or(Overflow)?;
            }
            Action::Mint(who, amt) => {
                if amt == 0 {
                    return Err(ZeroAmount);
                }
                let cap = mintable_capacity(
                    self.assets, self.total_supply, self.nav_floor, self.unit_scale, m)?;
                if amt > cap || (m == Mutant::StrictCap && amt == cap) {
                    return Err(ExceedsCapacity);
                }
                self.total_supply = self.total_supply.checked_add(amt).ok_or(Overflow)?;
                *self.balance(who) += amt;
            }
            Action::Redeem(who, amt) => {
                if amt == 0 {
                    return Err(ZeroAmount);
                }
                if *self.balance(who) < amt {
                    return Err(InsufficientBalance);
                }
                let payout = if m == Mutant::PayoutCeil {
                    mul_div_ceil(amt, self.nav_floor, self.unit_scale, m)?
                } else {
                    mul_div_floor(amt, self.nav_floor, self.unit_scale, m)?
                };
                if payout > self.assets {
                    return Err(InsufficientAssets);
                }
                self.assets -= payout;
                self.total_supply -= amt;
                *self.balance(who) -= amt;
            }
            Action::Transfer(from, amt) => {
                if amt == 0 {
                    return Err(ZeroAmount);
                }
                if *self.balance(from) < amt {
                    return Err(InsufficientBalance);
                }
                let to = if from == User::Alice { User::Bob } else { User::Alice };
                *self.balance(from) -= amt;
                *self.balance(to) += amt;
            }
            Action::Pause | Action::Unpause => unreachable!(),
        }
        Ok(self)
    }
}

/// Full 256-bit product of two `u128` values, as (high, low) halves.
fn mul_wide(a: u128, b: u128) -> (u128, u128) {
    const M: u128 = u64::MAX as u128;
    let (a1, a0) = (a >> 64, a & M);
    let (b1, b0) = (b >> 64, b & M);
    let (lo, mid1, mid2, hi) = (a0 * b0, a1 * b0, a0 * b1, a1 * b1);
    let cross = (lo >> 64) + (mid1 & M) + (mid2 & M);
    (hi + (mid1 >> 64) + (mid2 >> 64) + (cross >> 64), (lo & M) | (cross << 64))
}

impl Vault {
    /// The Lean `Inv`: balances add up, totals fit (true of any `u128`), and
    /// `total_supply * nav_floor <= assets * unit_scale`, compared in 256 bits.
    fn inv(&self) -> bool {
        self.alice.checked_add(self.bob) == Some(self.total_supply)
            && mul_wide(self.total_supply, self.nav_floor) <= mul_wide(self.assets, self.unit_scale)
    }
}

// ------------------------------------------------------------------ wire format

fn tag(e: VaultError) -> &'static str {
    match e {
        Paused => "err_paused",
        ZeroAmount => "err_zero",
        InsufficientBalance => "err_balance",
        InsufficientAssets => "err_assets",
        ExceedsCapacity => "err_capacity",
        BadConfig => "err_config",
        Overflow => "err_overflow",
    }
}

fn parse_u128(tok: &str) -> Option<u128> {
    if tok.is_empty() || !tok.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    tok.parse().ok() // fails above u128::MAX, as the Lean driver does
}

fn parse_user(tok: &str) -> Option<User> {
    match tok {
        "alice" => Some(User::Alice),
        "bob" => Some(User::Bob),
        _ => None,
    }
}

fn parse_action(tok: &str) -> Option<Action> {
    let parts: Vec<&str> = tok.split(':').collect();
    match parts.as_slice() {
        ["fund", a] => Some(Action::Fund(parse_u128(a)?)),
        ["mint", u, a] => Some(Action::Mint(parse_user(u)?, parse_u128(a)?)),
        ["redeem", u, a] => Some(Action::Redeem(parse_user(u)?, parse_u128(a)?)),
        ["xfer", u, a] => Some(Action::Transfer(parse_user(u)?, parse_u128(a)?)),
        ["pause"] => Some(Action::Pause),
        ["unpause"] => Some(Action::Unpause),
        _ => None,
    }
}

fn eval_cap(toks: &[&str], m: Mutant) -> Option<String> {
    if toks.len() != 4 {
        return None;
    }
    let (a, s, f, u) =
        (parse_u128(toks[0])?, parse_u128(toks[1])?, parse_u128(toks[2])?, parse_u128(toks[3])?);
    Some(match mintable_capacity(a, s, f, u, m) {
        Ok(cap) => format!("ok {cap}"),
        Err(e) => tag(e).to_string(),
    })
}

fn eval_block(toks: &[&str], m: Mutant) -> Option<String> {
    if toks.len() < 6 {
        return None;
    }
    let assets = parse_u128(toks[0])?;
    let nav_floor = parse_u128(toks[1])?;
    let unit_scale = parse_u128(toks[2])?;
    let alice = parse_u128(toks[3])?;
    let bob = parse_u128(toks[4])?;
    let paused = match toks[5] {
        "0" => false,
        "1" => true,
        _ => return None,
    };
    let total_supply = alice.checked_add(bob)?;
    let acts: Option<Vec<Action>> = toks[6..].iter().map(|t| parse_action(t)).collect();
    let mut v = Vault { assets, nav_floor, unit_scale, total_supply, alice, bob, paused };
    let inv_at_start = v.inv();
    let mut receipts: Vec<&str> = Vec::new();
    for act in acts? {
        match v.step(act, m) {
            Ok(next) => {
                v = next;
                receipts.push("ok");
            }
            Err(e) => receipts.push(tag(e)),
        }
        // The theorems, checked at run time on the Rust side after every action.
        assert_eq!(v.alice.checked_add(v.bob), Some(v.total_supply), "execBlock_preserves_bounded");
        if inv_at_start && m == Mutant::None {
            assert!(v.inv(), "execBlock_preserves_inv");
            assert!(receipts.last() != Some(&"err_assets"), "redeem_never_short_of_assets");
        }
    }
    Some(format!(
        "{} | {} {} {} {} {} | inv {} {}",
        receipts.join(","), v.assets, v.total_supply, v.alice, v.bob, v.paused as u8,
        inv_at_start as u8, v.inv() as u8
    ))
}

fn eval_line(line: &str, m: Mutant) -> String {
    let toks: Vec<&str> = line.split(' ').filter(|t| !t.is_empty()).collect();
    let answer = match toks.split_first() {
        Some((&"cap", rest)) => eval_cap(rest, m),
        Some((&"block", rest)) => eval_block(rest, m),
        _ => None,
    };
    answer.unwrap_or_else(|| "parse_err".to_string())
}

// -------------------------------------------------------------------- generator

/// SplitMix64: a tiny deterministic generator, so the vector set is reproducible.
struct Rng(u64);

impl Rng {
    fn next_u64(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }
    fn next_u128(&mut self) -> u128 {
        ((self.next_u64() as u128) << 64) | self.next_u64() as u128
    }
    /// Uniform in `0..=hi`.
    fn upto(&mut self, hi: u128) -> u128 {
        if hi == u128::MAX { self.next_u128() } else { self.next_u128() % (hi + 1) }
    }
    fn pick<T: Copy>(&mut self, xs: &[T]) -> T {
        xs[(self.next_u64() % xs.len() as u64) as usize]
    }
    fn chance(&mut self, percent: u64) -> bool {
        self.next_u64() % 100 < percent
    }
}

const MAX: u128 = u128::MAX;

/// Hand-written vectors: the tutorial's examples and the `u128` boundary.
fn boundary_vectors() -> Vec<String> {
    let mut v: Vec<String> = [
        "cap 100 999 100 1000",  // Step 4 counterexample: sound capacity 0
        "cap 200 999 100 1000",  // non-zero capacity witness: 1000
        "cap 100 1000 0 1000",   // navFloor = 0
        "cap 100 1000 100 0",    // unitScale = 0
        "cap 50 1000 100 1000",  // under-backed: capacity 0
        "cap 0 0 1 1",           // empty vault
        "block 0 100 1000 0 0 0 fund:200 mint:alice:1000 xfer:alice:400 redeem:bob:150 \
         pause mint:alice:1 unpause mint:alice:2000 redeem:bob:9999", // execBlock_witness
        "block 100 100 1000 999 0 0 mint:alice:10 mint:alice:1", // naive-vault bug: both rejected
        "block 5 1 1 0 0 0",     // empty block
        "block 50 100 1000 600 400 0 redeem:alice:600 fund:10 mint:bob:1", // insolvent start
        "block 1 1 1 1 1 2",     // bad paused flag
        "block 1 1 1 1 1 0 burn:alice:1", // unknown action
        "cap 1 2 3",             // wrong arity
    ]
    .iter()
    .map(|s| s.to_string())
    .collect();
    // u128 boundary: the last value that fits, and the first that does not.
    v.push(format!("cap {MAX} 0 1 1"));                 // (MAX - 0) * 1 fits
    v.push(format!("cap {MAX} 0 1 2"));                 // MAX * 2 overflows
    v.push(format!("cap 0 {MAX} 1 1"));                 // supply * navFloor = MAX fits
    v.push(format!("cap 0 {MAX} 2 1"));                 // supply * navFloor overflows
    v.push(format!("cap 0 {} 2 3", MAX / 2 + 1));       // product = MAX + 1
    v.push(format!("cap {MAX}0 0 1 1"));                // 10 * MAX: not a u128 at all
    v.push("cap 340282366920938463463374607431768211456 0 1 1".to_string()); // 2^128
    v.push(format!("block {MAX} 1 1 0 0 0 fund:1 mint:alice:{MAX} fund:1"));
    v.push(format!("block {MAX} 1 1 {MAX} 0 0 mint:bob:1 redeem:alice:{MAX} fund:1"));
    v.push(format!("block 0 1 1 {MAX} 1 0 pause")); // alice + bob overflows
    v.push(format!("block {} 1 3 0 0 0 mint:alice:1", MAX / 2)); // assets * unitScale overflows
    v
}

/// A value from one of three size classes; the last is sized to hit overflow.
fn sized(rng: &mut Rng, class: u8) -> u128 {
    match class {
        0 => rng.upto(2_000),
        1 => rng.upto(10u128.pow(24)),
        _ => MAX >> rng.upto(40),
    }
}

fn random_cap(rng: &mut Rng) -> String {
    let class = rng.pick(&[0u8, 0, 1, 1, 1, 2]);
    let f = rng.pick(&[1u128, 3, 100, 999_983, 1_000_000, 0]);
    let u = rng.pick(&[1u128, 7, 1_000, 100_000_000, 1_000_000_000_000, 0]);
    // Draw the two zeros rarely: they only exercise one error branch each.
    let f = if f == 0 && !rng.chance(10) { 100 } else { f };
    let u = if u == 0 && !rng.chance(10) { 1_000 } else { u };
    format!("cap {} {} {f} {u}", sized(rng, class), sized(rng, class))
}

fn fmt_user(u: User) -> &'static str {
    if u == User::Alice { "alice" } else { "bob" }
}

/// A block of 12 actions. Amounts are chosen against the current state so that
/// accepted actions, boundary mints (`cap` and `cap + 1`) and every kind of
/// rejection all occur often.
fn random_block(rng: &mut Rng) -> String {
    let class = rng.pick(&[0u8, 0, 0, 1, 1, 2]);
    let (nav_floor, unit_scale) = rng.pick(&[
        (100u128, 1_000u128), (1, 1), (3, 7), (1_000_000, 100_000_000),
        (999_983, 1_000_000_000_000), (7, 3), (0, 1_000), (100, 0),
    ]);
    let (nav_floor, unit_scale) = if (nav_floor == 0 || unit_scale == 0) && !rng.chance(15) {
        (100, 1_000)
    } else {
        (nav_floor, unit_scale)
    };
    let alice = sized(rng, class) / 4;
    let bob = sized(rng, class) / 4;
    // Starting reserves, relative to what the supply needs at the floor:
    // 70% at or above it (the main theorem applies), 20% strictly below it
    // (under-backed: only the bounded invariant applies), 10% unrelated to it.
    let assets = match (mul_div_ceil(alice + bob, nav_floor, unit_scale, Mutant::None), rng.upto(9)) {
        (Ok(required), 0..=6) => required.saturating_add(sized(rng, class) / 2),
        (Ok(required), 7..=8) if required > 0 => rng.upto(required - 1),
        _ => sized(rng, class),
    };
    let mut v = Vault {
        assets, nav_floor, unit_scale,
        total_supply: alice + bob, alice, bob, paused: rng.chance(4),
    };
    let mut line = format!(
        "block {} {} {} {} {} {}", v.assets, nav_floor, unit_scale, alice, bob, v.paused as u8);
    for _ in 0..12 {
        let who = rng.pick(&[User::Alice, User::Bob]);
        let bal = *v.balance(who);
        let act = match rng.upto(99) {
            0..=19 => Action::Fund(if rng.chance(4) { 0 } else { sized(rng, class).saturating_add(1) }),
            20..=49 => {
                let cap = mintable_capacity(
                    v.assets, v.total_supply, v.nav_floor, v.unit_scale, Mutant::None);
                let amt = match (cap, rng.upto(9)) {
                    (_, 0) => 0,
                    (Ok(c), 1) => c,                    // largest accepted mint
                    (Ok(c), 2) => c.saturating_add(1),  // smallest rejected mint
                    (Ok(c), _) if c > 0 => 1 + rng.upto(c - 1),
                    _ => sized(rng, class).saturating_add(1),
                };
                Action::Mint(who, amt)
            }
            50..=69 => Action::Redeem(who, match rng.upto(9) {
                0 => 0,
                1 => bal.saturating_add(1),
                _ if bal > 0 => 1 + rng.upto(bal - 1),
                _ => 1,
            }),
            70..=89 => Action::Transfer(who, match rng.upto(9) {
                0 => 0,
                1 => bal.saturating_add(1),
                _ if bal > 0 => 1 + rng.upto(bal - 1),
                _ => 1,
            }),
            90..=91 => Action::Pause,
            _ => Action::Unpause,
        };
        match act {
            Action::Fund(a) => write!(line, " fund:{a}"),
            Action::Mint(u, a) => write!(line, " mint:{}:{a}", fmt_user(u)),
            Action::Redeem(u, a) => write!(line, " redeem:{}:{a}", fmt_user(u)),
            Action::Transfer(u, a) => write!(line, " xfer:{}:{a}", fmt_user(u)),
            Action::Pause => write!(line, " pause"),
            Action::Unpause => write!(line, " unpause"),
        }
        .unwrap();
        if let Ok(next) = v.step(act, Mutant::None) {
            v = next;
        }
    }
    line
}

// ------------------------------------------------------------------------- main

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut mutant = Mutant::None;
    let mut lean_bin = ".lake/build/bin/tiny_vault_check".to_string();
    let mut seed: u64 = 0x5449_4E59_5641_554C; // "TINYVAUL"
    let mut i = 0;
    while i < args.len() {
        match (args[i].as_str(), args.get(i + 1).map(|s| s.as_str())) {
            ("--mutant", Some("floor")) => mutant = Mutant::Floor,
            ("--mutant", Some("wrapping")) => mutant = Mutant::Wrapping,
            ("--mutant", Some("payout-ceil")) => mutant = Mutant::PayoutCeil,
            ("--mutant", Some("strict-cap")) => mutant = Mutant::StrictCap,
            ("--mutant", Some("paused-transfer")) => mutant = Mutant::PausedTransfer,
            ("--lean-bin", Some(path)) => lean_bin = path.to_string(),
            ("--seed", Some(n)) if n.parse::<u64>().is_ok() => seed = n.parse().unwrap(),
            _ => {
                eprintln!("usage: oracle_test [--seed N] [--mutant floor|wrapping|payout-ceil|strict-cap|paused-transfer] [--lean-bin PATH]");
                return ExitCode::from(2);
            }
        }
        i += 2;
    }

    let mut rng = Rng(seed);
    let mut queries = boundary_vectors();
    let n_boundary = queries.len();
    for _ in 0..2_000 {
        queries.push(random_cap(&mut rng));
    }
    for _ in 0..2_000 {
        queries.push(random_block(&mut rng));
    }

    let vec_path = std::env::temp_dir().join(format!("tiny_vault_vectors_{}.txt", std::process::id()));
    std::fs::write(&vec_path, queries.join("\n") + "\n").expect("write vectors");
    let out = Command::new(&lean_bin).arg("--oracle").arg(&vec_path).output();
    let _ = std::fs::remove_file(&vec_path);
    let out = match out {
        Ok(o) if o.status.success() => o,
        Ok(o) => {
            eprintln!("{lean_bin} failed: {}", String::from_utf8_lossy(&o.stderr));
            return ExitCode::from(2);
        }
        Err(e) => {
            eprintln!("cannot run {lean_bin}: {e} (run `lake build` first)");
            return ExitCode::from(2);
        }
    };
    let stdout = String::from_utf8(out.stdout).expect("utf-8 output");
    let lean_lines: Vec<&str> = stdout.lines().collect();
    if lean_lines.len() != queries.len() {
        eprintln!("FAIL: Lean answered {} lines for {} queries", lean_lines.len(), queries.len());
        return ExitCode::from(1);
    }

    let mut tally: BTreeMap<String, usize> = BTreeMap::new();
    for (i, (query, lean)) in queries.iter().zip(&lean_lines).enumerate() {
        let rust = eval_line(query, mutant);
        if rust != *lean {
            let kind = if i < n_boundary {
                "hand-written boundary vector"
            } else if i < n_boundary + 2_000 {
                "random capacity vector"
            } else {
                "random block"
            };
            eprintln!("FAIL at vector {i} ({kind})\n  query: {query}\n  lean : {lean}\n  rust : {rust}");
            return ExitCode::from(1);
        }
        // Count what was exercised: one entry per capacity result or per action receipt.
        let outcomes: Vec<&str> = if query.starts_with("cap") && lean.starts_with("ok") {
            vec![if *lean == "ok 0" { "cap: ok, zero" } else { "cap: ok, non-zero" }]
        } else if let Some((receipts, rest)) = lean.split_once(" | ") {
            let start = if rest.contains("| inv 1 ") { "block: starts in Inv" } else { "block: starts outside Inv" };
            *tally.entry(start.to_string()).or_default() += 1;
            receipts.split(',').filter(|r| !r.is_empty()).collect()
        } else {
            vec![*lean]
        };
        for o in outcomes {
            let key = if query.starts_with("block") && !o.starts_with("parse") {
                format!("action: {o}")
            } else if o.starts_with("err") {
                format!("cap: {o}")
            } else {
                o.to_string()
            };
            *tally.entry(key).or_default() += 1;
        }
    }

    println!(
        "TinyVault differential oracle PASS: {}/{} vectors matched \
         ({n_boundary} boundary + 2000 capacity + 2000 blocks of 12 actions, seed {seed})",
        queries.len(), queries.len());
    println!("Outcomes exercised (Lean and Rust agree on every one):");
    for (k, n) in &tally {
        println!("  {n:>6}  {k}");
    }
    ExitCode::SUCCESS
}
