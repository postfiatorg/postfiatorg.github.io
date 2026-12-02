---
title: "Quantum Proof Your Chain NOW"
date: 2026-12-02T00:00:00Z
draft: false
summary: "On 30 November Anthropic published a quantum attack, found by an AI model, on the mathematics under the new post-quantum standards. On 2 December the NSA told national security systems to move to post-quantum cryptography immediately. Neither breaks a signature today. Here is what both mean for a blockchain, what an audit of our own repository found, and eight things every chain team should start now."
author: "Post Fiat"
categories:
  - Engineering
tags:
  - Post Fiat
  - Post-Quantum Cryptography
  - ML-DSA
  - SLH-DSA
  - CNSA 2.0
  - Security
  - Consensus
---

Two things happened in three days. Neither one breaks a signature today. Together they change what a chain has to build to be ready, and the building takes longer than most teams have allowed. "Now" in the title is about that lead time. It is an instruction to start, not a warning that anything has fallen.

On 30 November 2026 Anthropic published [four papers on lattice cryptography](https://github.com/anthropics/formal-math/tree/main/lattices). They were found by an AI model and checked in Lean. The first is a quantum attack on the mathematics under ML-KEM and ML-DSA, the standards the world chose to replace RSA and elliptic curves.

On 2 December the [NSA advised](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) the owners, operators and vendors of National Security Systems "to immediately accelerate the transition to post-quantum cryptography".

Post Fiat's Layer 1 is a test network that has signed with a post-quantum scheme since its first block, so we expected a short audit. It was not short. We checked the repository against both events and found eleven things to change. Two are decided, the first code is under review, and nothing described here is live yet. This post gives the facts, the audit, and a list any chain team can use.

## What Anthropic published

The repository holds four papers and their machine-checked statements: 132 main statements and 190 further ones. Its own description: "The results were discovered by an internal research Claude model. The formalization was written by AI models."

Paper 1 is the one that matters to anyone who signs transactions. Its title is "Galactic quasi-polynomial quantum algorithms for integral and module lattices". One of its theorems, as stated in Lean, says a single quantum program solves search Module-LWE for every fixed rank and all large degrees in time

```
2 ^ (c * rank ^ 8 * n.log2 ^ 2)
```

Module-LWE is the problem ML-KEM and ML-DSA rest on. The attacks known before took exponential or close to exponential time in the degree `n`. This one takes quasi-polynomial time. That is a different class.

It is also, today, useless as a weapon. The repository says so: "The results are asymptotic, and the algorithms are not practical for the parameter sets of ML-KEM and ML-DSA." The [Cryptography Incident Review Group](https://cirg.org/statements/1/), which received the results on 16 November, calls the scale of the attack "galactic". Its assessment puts the cost for the smallest standard parameter sets far above 2^1000 quantum operations. The standards fix the degree at 256 and raise the rank to gain security, and the attack's cost grows with the eighth power of the rank in the exponent.

Three more facts from the same assessment:

- No improvement was found in classical attacks on mainstream lattice systems.
- No quantum improvement was found against unstructured lattices, and papers 2 to 4 strengthen their foundations.
- The group expects the attack "will be improved in the near future".

Nobody can forge an ML-DSA signature with this. What changed is the shape of the risk. The structure that makes ML-DSA small and fast now has a proven asymptotic weakness, the first attack of its kind exists, and it was found by a machine.

## What the NSA said

The release names no company and no algorithm. It says frontier AI companies have responsibly disclosed discoveries that affect cryptography in use today. It tells owners and operators to "prioritize implementation of Commercial National Security Algorithm Suite 2.0" and tells organizations to "ensure systems support cryptographic agility".

CNSA 2.0 is specific. From the NSA's own questions and answers, version 2.2 of October 2026:

| Purpose | CNSA 2.0 |
| --- | --- |
| Signatures | ML-DSA-87 |
| Key establishment | ML-KEM-1024 |
| Hashing | SHA-384 or SHA-512 |
| Symmetric encryption | AES-256 |
| Firmware and software signing | LMS or XMSS |
| New acquisitions | Required from 1 January 2027 |

Read against the Anthropic result, the advice is consistent. The review group recommends that adopters "choose the highest security level each application can support", use "hybrids that combine schemes based on different mathematical foundations", and design "agile systems so that individual schemes can be replaced quickly". The NSA's level for signatures is the highest one.

## Two different threats, one deadline

These are separate risks and they call for separate work.

**The old threat: elliptic curves.** Bitcoin and Ethereum sign with secp256k1. Solana signs with Ed25519. A large quantum computer running Shor's algorithm breaks both outright. Nothing published this week changes when such a machine will exist. What it changes is the next point.

**The new threat: the replacement is less settled than it looked.** The plan for most chains was to wait and then move to the lattice standards. The lattice family now has a proven asymptotic weakness and a review group that expects the attack to improve. Moving to one new scheme and stopping there is no longer a complete plan. A chain needs the strongest parameters, a second scheme from a different family, and a way to swap schemes without a fork.

**The deadline is the chain's own.** The dates are these. The results reached the review group on 16 November and were published on 30 November. The NSA's advice followed two days later. The CNSA 2.0 date of 1 January 2027 was set long before and is not a response to the paper. None of those dates binds a blockchain. What binds a chain is how slowly it can change:

- **The record is permanent and public.** Every public key that has signed a transaction stays on the ledger. On the day a signature scheme falls, every account whose key is on the ledger is open at once. No patch reaches the past.
- **Encrypted data is already published.** The NSA warns that adversaries collect encrypted traffic now to decrypt it later. On a chain nobody has to collect anything: shielded notes, encrypted memos and private transfers are handed to every node. Whatever is encrypted with elliptic curves today is readable on the day a large quantum computer exists.
- **The formats that must change are the hardest to change.** Address and transaction formats are fixed in the first block. An address that does not name its signature scheme cannot be moved to another scheme without a fork. By the usual estimate a quantum search halves the bits of a hash, so a 20-byte address gives 80, whatever the signature behind it claims.
- **Migration is counted in holders, not servers.** Every key holder has to act, including the dormant ones. On a chain with millions of accounts that is years of work after the code is ready.

So the argument for starting now does not rest on a quantum computer arriving soon. It rests on the work being long, the design target having just moved, and the discovery of attacks having changed speed: a model found this one and wrote its proofs.

## What the audit of our own repository found

We ran the audit on `postfiatorg/postfiatl1v2` and wrote it up as a [specification](https://github.com/postfiatorg/postfiatl1v2/pull/480). A second reader checked every claim in it against the code and found 22 errors, which were corrected before it merged. The table lists the eleven findings that change the chain itself. The specification also lists older cryptography at the edges of the system, such as enclave attestation and identity keys. Everything here is public in the repository.

The last column says what kind of finding each one is. "Level" means the scheme is sound and sits below the level CNSA 2.0 names. "Compliance" means nothing is wrong with it and CNSA 2.0 lists something else. "Exposure" means a large quantum computer breaks it. "Design" and "Size" are faults of our own formats.

| # | Finding | Where | Kind |
| --- | --- | --- | --- |
| 1 | The chain accepts one scheme, ML-DSA-65, category 3. CNSA 2.0 names ML-DSA-87, category 5, and the review group advises the highest level. | `execute_transfer_checked`, `crates/execution/src/entrypoints.rs` | Level |
| 2 | The assumption runs deep: 693 tracked files name ML-DSA-65, and no file outside the vendored library named ML-DSA-87. | repository-wide | Design |
| 3 | There is no second signature family. Every signature on the chain rests on structured lattices. | `crates/crypto_provider` | Design |
| 4 | The transaction size limits do not fit an ML-DSA-87 key or signature: 4,096 and 8,192 hex characters against 5,184 and 9,254 needed. | `crates/types/src/core_chain.rs` | Design |
| 5 | The address is a hash of the key alone. It does not name the scheme. | `address_from_public_key` | Design |
| 6 | The address is 20 bytes. | same | Level |
| 7 | The chain's hash is SHA3-384. CNSA 2.0 lists SHA-384 and SHA-512, and does not approve SHA-3 as a general-purpose hash. | `hash_bytes` | Compliance |
| 8 | The link between validators is plain TCP with signed messages and no encryption. The encrypted link under review uses ML-KEM-768, below ML-KEM-1024. | `crates/node/src/transport_protocol.rs`, #370 | Design, Level |
| 9 | The Orchard shielded pool uses elliptic curves twice. Notes are encrypted with a curve key agreement, so they can be read later. Its Halo2 proofs are over the Pallas and Vesta curves, so they can be forged later. | `crates/privacy_orchard` | Exposure |
| 10 | Every SP1 proof is wrapped in Groth16 over BN254 so that Ethereum and Solana can check it. A break there means a forged proof is accepted on those chains. | `crates/execution/src/nav_sp1_verifier.rs` | Exposure |
| 11 | A validator vote is 11.6 KB when its signature is 3.3 KB. The signature and the public key are both written as hexadecimal text, and the key is repeated in every vote. | `crates/types/src/consensus_v2_types.rs` | Size |

Finding 11 is not a cryptographic fault. It decides whether the fix for finding 1 is affordable. ML-DSA-87 makes a key and signature 37% larger: 5,261 bytes become 7,219. In today's vote format that lands on every vote of every validator in every block. Written in binary, with the key looked up from the validator registry, an ML-DSA-87 vote is about half the size of an ML-DSA-65 vote today. The compact format pays for the stronger scheme with bytes to spare.

We measured the cost of checking as well. On our build machine an ML-DSA-65 signature verifies in 167 microseconds and an ML-DSA-87 signature in 262: 1.57 times.

## What we decided, and what is built

**Decided on 2 December:**

1. The default signature scheme on the new chain is ML-DSA-87. The default path meets CNSA 2.0 for signatures.
2. The second scheme is SLH-DSA, for accounts. It is hash-based (FIPS 205) and shares no mathematics with lattices. It is for accounts that sign rarely, such as a treasury or an issuer. The parameter set proposed is the 256-bit small-signature one, SLH-DSA-256s: a 29,792-byte signature, and close to a second to sign. For a treasury that is a fair price for a second foundation.

**Built and under review:**

- A [signature scheme registry](https://github.com/postfiatorg/postfiatl1v2/pull/481): one place that knows each scheme's name, sizes and whether it is in CNSA 2.0, with ML-DSA-87 implemented and tested against the NIST vectors, and a set of allowed schemes that a chain fixes in its first block. On today's chain the set is ML-DSA-65 alone, and 336 existing execution tests pass unchanged.
- An inventory of every remaining place in the code that hard-codes a scheme or a size.

**Proposed, not yet decided or built:**

| Finding | Proposal |
| --- | --- |
| 4, 5, 6 | The scheme named inside a 32-byte address, and size limits that follow the allowed schemes. |
| 7 | SHA-384 as the chain's hash, if we choose to meet CNSA 2.0 there as well. It buys compliance, not security. |
| 8 | An encrypted validator link with ML-KEM-1024. |
| 9 | Post-quantum private payments, which use hash-based proofs with ML-KEM-1024 and AES-256, in place of the elliptic-curve pool. |
| 10 | No fix yet. The wrapper exists because Ethereum and Solana verify that proof system cheaply. It stays until those chains can verify something else. |
| 11 | A compact vote format. |
| All | A governed way for an account or a validator to move from one scheme to another without moving funds. |

**Where this plan falls short of the advice.** There are three gaps, and we would rather name them than have a reader find them.

- **Signatures are not hybrid.** The review group recommends two schemes from different families on the same signature. Under our plan an account picks one scheme, and validators sign with ML-DSA-87 alone. The reason is size and speed. Counting signatures only, a vote signed with both schemes is 34,419 bytes against 4,627, more than seven times larger, on every vote in every block, and SLH-DSA-256s takes close to a second to sign. So consensus still rests on one family. Whether validators get a hash-based path is the largest open decision we have.
- **Encryption has one foundation too.** ML-KEM is a structured-lattice scheme, the same family as ML-DSA. The validator link and private payments would rest on ML-KEM-1024 alone. Our message protocol already pairs ML-KEM with a classical curve, which stays secure while either half holds. Doing the same for the link and for private payments is not yet proposed.
- **The exit is the least advanced piece.** The set of allowed schemes is fixed in the first block, and the governed way to move between them is a proposal.

**Why ours happens at a reset.** The address and transaction changes need a new first block. Our network is a test chain that is due to be reset, so we are taking all of them at once. A chain that cannot reset needs the governed migration path first. We are building that path so this is the last time we need a reset for cryptography.

## Eight things to start on your chain now

Items 1 and 6 need no consensus change and can start this week. Items 2, 3 and 7 are consensus or protocol upgrades. Items 4 and 5 change the address and need a fork or a new chain. Item 8 is what lets the next change happen as an upgrade. It does not solve dormant accounts: a holder who never acts keeps the old scheme, and each chain has to decide what happens to those accounts when a scheme is retired.

1. **Take the inventory.** Search the whole repository, not the signing module. Ours turned up older cryptography in bridge verifiers, proof wrappers, transport, enclave attestation and identity keys.
2. **Choose the highest parameter set.** For ML-DSA that is 87. Against ML-DSA-65 it costs 37% more bytes and 1.57 times the checking time. A chain still on elliptic curves should go straight to it. Measure both on your own chain.
3. **Add a second family.** A second lattice scheme is not a second family. Hash-based signatures are, and SLH-DSA is a finished standard. Sign with both where size allows, and offer the choice where it does not. We offer the choice.
4. **Put the scheme in the address.** If the address does not commit to the scheme, a key of one scheme can be presented as another, and you cannot retire a scheme cleanly.
5. **Size the address for a quantum search.** A quantum preimage search halves the bits: twenty bytes give 80, thirty-two give 128.
6. **Make room before you grow.** Find where your formats waste bytes. Text encodings and repeated keys are common, and removing them is often worth more than the stronger scheme costs.
7. **Fix transport and privacy, not only signatures.** Encrypted data is the part being collected today. Key exchange should be ML-KEM-1024, and anything shielded with elliptic curves has a shelf life.
8. **Build the exit before you need it.** A tested, governed way to retire a scheme and move every account is the difference between an upgrade and a fork.

## The limits of what is claimed here

- The Anthropic attack does not threaten any deployed parameter set, and this post does not say it does.
- The NSA advice is addressed to United States National Security Systems. It binds no blockchain. Meeting its level is our choice.
- SLH-DSA is a NIST standard and is not part of CNSA 2.0. An account that chooses it is outside CNSA 2.0 by choice.
- Nothing in this post is live. ML-DSA-87 is implemented and tested and is not active on any Post Fiat network. SLH-DSA is specified and not yet built. Findings 4 to 11 are proposals.
- Nothing here says when a large quantum computer will exist.
- The verification times are from one machine. The byte figures are computed from the published key and signature sizes.
- Our implementation passes the NIST test vectors. It holds no formal validation certificate.
