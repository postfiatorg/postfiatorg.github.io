---
title: "We tested Hinoki against our own proof. Here is what we decided."
date: 2026-12-29T00:00:00Z
draft: false
summary: "Hinoki is a new proof system for quantum-safe private payments. We ran our own payment statement on it and measured both engines. We stay on our proof for now, and we make the engine exchangeable."
author: "Post Fiat"
categories:
  - Post Fiat Research
tags:
  - Post Fiat
  - Research
  - L1
  - Privacy
  - Post-Quantum
  - Zero-Knowledge Proofs
  - Hinoki
  - Zcash
---

*Measurements of 29 December 2026.*

Post Fiat is building private payments designed to withstand quantum computers. A payment hides the amount and the recipient. A short mathematical proof travels with it and convinces every validator that no money was created and nothing was spent twice. The proof system is the engine.

This week a new engine appeared. [Hinoki](https://github.com/zakura-core/common/tree/fb67dc0adf2dbacfe7546725e9f571ac368ff1dc/crates/hinoki) is a proof system built only from hash functions, which is what makes it a candidate against quantum computers. It comes from the zakura-core project and is proposed as part of the effort to make the shielded payments of Zcash quantum-safe. It rests on two recent papers: [BitZ](https://eprint.iacr.org/2026/2141) by Bloemen, Garreta, Kostrzewa, Londhe, Soukhanov and Wu, and [BEEP](https://eprint.iacr.org/2026/2930) by Bloemen and Garreta.

The short version: on one processor core, Hinoki makes a proof about 47 times faster than we do (8 times on 16 threads), and we check one about 8 times faster than Hinoki. We are staying on our own proof for PFSH04, our next version, and we are changing its design so the engine can be exchanged later without moving a single note. Hinoki is the named candidate, on the condition stated below.

## Two engines, one payment

Our system is documented in the open. [PFSH03](https://github.com/postfiatorg/postfiatl1v2/blob/main/docs/quantum/private-payments.md) is the version that exists as code. Its proof uses the arithmetic of [Binius](https://eprint.iacr.org/2023/1784) by Diamond and Posen, which works directly on bits and therefore suits hash functions, with a commitment scheme of our own design. [PFSH04](https://github.com/postfiatorg/postfiatl1v2/blob/main/docs/specs/pq-private-payments-v4-pfsh04.md) is its successor. It is a published design and is not built yet, so every measured figure for our proof comes from PFSH03, which has the same proof layout. The private-payment pool is not open yet.

For Hinoki we first reproduced the authors' own payment benchmark at a pinned revision. Their published proof size of 68.1 kB came out at 68.1 to 68.2 kB with us. Then we wrote the statement that a PFSH04 proof has to establish in the form Hinoki accepts: our note commitments, our tree of notes, our checks against double spending and our hash function with 384-bit outputs. Our statement is smaller than the authors' payment, which also checks a signature inside the proof, a deeper tree and the curve arithmetic of Zcash's keys, so our proof on Hinoki is smaller than theirs. The prototype accepts valid test statements and refuses invalid ones. It covers the proof alone, with no envelope or ledger around it, and ran Hinoki in its default build.

So the table compares a payment with two inputs and two outputs on two engines, on one shared AMD EPYC 7B13 server. Times and proof sizes are medians of 20 runs (3 and 12 runs in WebAssembly).

| Measure | Our built proof (PFSH03) | PFSH04 statement on Hinoki (prototype) |
|---|---:|---:|
| Proof size | 134,800 bytes | 57,000 bytes |
| Making a proof, 16 threads | 2.4 s | 0.29 s |
| Making a proof, 1 thread | 23.5 s | 0.5 s |
| Making a proof in WebAssembly (Wasmtime, 1 thread) | 110 s | 14.1 s |
| Checking a proof, 1 core | 17.5 ms | 133 ms |
| Refusing a proof damaged near its end, slowest case, 1 core | 13 ms | 140 ms |
| Whole payment | 149,000 bytes | 60,900 bytes (projected) |
| Payments in a block of 2,000,000 bytes | 13 | 32 (projected) |
| Checking that block, 1 core | 273 ms | 4,470 ms |
| Checking that block, 4 cores | 73 ms | 1,134 ms |
| Checking that block, 16 cores | 38 ms | 392 ms |

A payment is more than its proof. In PFSH03 it also carries two encrypted notes, two public keys, two signatures and framing, 14,242 bytes in all. PFSH04 replaces the keys and signatures of an ordinary payment with a check inside the proof, which brings the payment to at most 141,732 bytes and the block to 14 payments. For Hinoki we added that PFSH04 envelope of 3,864 bytes to the measured proof, a projection. The block rows compare 13 complete payments of ours, signatures included, with 32 bare Hinoki proofs.

## What the numbers say

**Hinoki is far faster at making proofs.** The size settings of our prover cannot close the gap. In a profiled run on one thread, three quarters of our time went into encoding and hashing one very large table of data, and the steps those settings do not touch took 5.3 seconds by themselves. On one WebAssembly thread the order holds, at 110 seconds for ours and 14 for Hinoki. That run used Wasmtime on the server, not a browser, with no test of several threads.

**Our proof is far cheaper to check.** A validator checks one of ours in 17.5 ms and throws out one damaged near its end in 13 ms. Hinoki needs 133 ms and 140 ms. The second figure matters as much as the first, because a refused payment pays no fee and the validator carries the cost. PFSH04 plans limits per network peer and a list of known bad payments against such traffic. With Hinoki each bad proof that gets through costs ten times more.

**The block, not the single proof, is the right unit.** A block of 2,000,000 bytes, our default size, holds thirteen of our payments, and one core checks them in 273 ms. The limit of our system is size, not checking. The same block would hold 32 Hinoki payments, and checking their proofs takes 4.5 seconds on one core, 1.1 on four and 0.39 on sixteen.

![A full block: 13 payments with our proof, 32 with the Hinoki prototype. Checking it on one processor core takes 0.27 and 4.5 seconds.](/blog/hinoki-block.svg)

The 32 is a projection, and its time covers the proofs alone.

Our draft [block budget](https://github.com/postfiatorg/postfiatl1v2/blob/main/docs/specs/pq-proof-block-quota-v1.md) plans 750 ms for this work. It starts at four payments per block, asks that a block can be checked on one core, and keeps a limit of 50 ms for a single proof. Hinoki misses the 50 ms, and in 750 ms one core checks 5 of its proofs. Four cores check 21, by our computation from the measured block, against the 13 or 14 that our proof fits by size. So Hinoki moves the limit from bytes to processors. It needs a budget written for four cores and more memory, 170 MiB for the verifier against 8 MiB.

## Part of the size gap is a choice

The two engines are tuned differently. Hinoki sets a target of 128 bits for each round of its protocol and uses 256-bit hashes and a 128-bit field, the number system of its arithmetic. Our proof uses 384 bits for both and makes more spot checks, to leave room against an attacker with a quantum computer. So part of the gap in size comes from the engine and part from our wider hashes, wider field and extra checks. We are keeping them.

One distinction decides how much such room matters. A proof has two jobs. It must be sound, so that nobody can forge one, and that only has to hold while validators accept it. An exchangeable engine can be replaced when a weakness shows there. It must also be private, revealing nothing about the payment, and that has to hold for as long as the proof lies on the public chain. A later exchange does not cure old proofs. Privacy is therefore the part we will not take on trust from any engine, our own included.

Neither system has a completed independent security review. Both have a published core and a layer of masking for privacy that each team wrote itself. In Hinoki that masking is part of every proof, and its authors list its analysis as open. Our PFSH04 specification demands a written, externally reviewed proof of its own engine before it may carry value.

## The decision

**We stay on our proof for PFSH04.** Speed and size are not the reason. Hinoki is under active development, with 38 changes to its code on the day we measured it. Its authors call it experimental and give a security target per round, with no level yet for the protocol as a whole. A rule that every validator enforces needs a frozen proof format and a reviewed analysis. Neither engine has the review yet. Ours has the format, and it is already part of our validator software.

**We make the engine exchangeable.** The PFSH04 statement ran on Hinoki with no change to note commitments, tree, double-spend checks or hashes. PFSH04 will therefore fix that statement as the interface and treat the proof behind it as a versioned part. An exchange is then a new proof format from a given block onward, and no user has to move a note.

**We keep our own encryption in every case.** Our notes are encrypted for the recipient with ML-KEM-1024, a standard designed to resist quantum computers, whichever engine proves the payment.

**We name the condition.** We move the proof to Hinoki when its authors publish a tagged release that they no longer call experimental, together with a written analysis of its soundness and its privacy, reviewed outside their team, that states a security level of at least 128 bits against classical attack for the whole protocol and its position against quantum attack. Our specification sets the same bar for our own engine, with further gates for an independent second verifier and a prover that leaks nothing through timing. On that day we rerun these measurements on the release and set the block budget from them.

## Credit where it is due

Hinoki impresses. A proof for a private payment in half a second on one core, from hashes alone, is a result we want our users to have. The papers and the code are public, and the Zcash community has begun [formal verification](https://github.com/zcash/pqzcash) around it. We want to move from proof constructions of our own onto published, reviewed work, so a fully analysed Hinoki is the kind of engine we want to run.
