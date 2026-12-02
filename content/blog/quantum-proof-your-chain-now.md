---
title: "Quantum Proof Your Chain NOW"
date: 2026-12-02T00:00:00Z
draft: false
summary: "On 30 November Anthropic published a quantum attack, found by an AI model, on the mathematics under the new post-quantum standards. On 2 December the NSA told national security systems to move to post-quantum cryptography immediately. Neither breaks a signature today. Here is what both mean for any blockchain, how to audit your own repository, and what to build first."
author: "Post Fiat"
categories:
  - Engineering
tags:
  - Post-Quantum Cryptography
  - ML-DSA
  - SLH-DSA
  - CNSA 2.0
  - Security
  - Consensus
---

Two things happened in three days. Neither one breaks a signature today. Together they change what a blockchain has to build to be ready for quantum computers, and that building is slow. "Now" in the title is about lead time. It is an instruction to start, not a warning that anything has fallen.

This is a guide for any chain team. It covers what was published, what the NSA advised, why a chain is slow to fix, what to search for in your own repository, and what to build first.

A note on evidence. We build a chain that signs with ML-DSA, and we ran this audit on our own repository this week. Where the post gives a measured number, it is from that one implementation, and it is marked. Everything else is from the published sources linked in the text.

## What Anthropic published

On 30 November 2026 Anthropic released [four papers on lattice cryptography](https://github.com/anthropics/formal-math/tree/main/lattices) with machine-checked statements in Lean: 132 main statements and 190 further ones. The repository says: "The results were discovered by an internal research Claude model. The formalization was written by AI models."

Paper 1 is the one that matters to anyone who signs transactions. Its title is "Galactic quasi-polynomial quantum algorithms for integral and module lattices". One of its theorems, as stated in Lean, says a single quantum program solves search Module-LWE for every fixed rank and all large degrees in time

```
2 ^ (c * rank ^ 8 * n.log2 ^ 2)
```

Module-LWE is the problem under ML-KEM, and one of the two problems under ML-DSA. These are the standards chosen to replace RSA and elliptic curves. The attacks known before took exponential or close to exponential time in the degree `n`. This one takes quasi-polynomial time. That is a different class.

It is also, today, useless as a weapon. The repository says: "The results are asymptotic, and the algorithms are not practical for the parameter sets of ML-KEM and ML-DSA." The [Cryptography Incident Review Group](https://cirg.org/statements/1/), which received the results on 16 November, agrees with the paper's own word for it, "galactic", and puts its cost for the smallest standard parameter sets far above 2^1000 quantum operations. The standards fix the degree at 256 and raise the rank to gain security, and the rank enters the exponent to the eighth power.

Three more points from the same assessment:

- No improvement was found in classical attacks on mainstream lattice systems.
- No quantum improvement was found against unstructured lattices, and papers 2 to 4 strengthen their foundations.
- The group expects the attack "will be improved in the near future".

Nobody can forge an ML-DSA signature with this. What changed is the shape of the risk. The structure that makes ML-DSA and ML-KEM small and fast now has a proven asymptotic weakness, the first attack of its kind exists, and it was found and formalized by AI models.

## What the NSA said

On 2 December the [NSA advised](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) the owners, operators and vendors of National Security Systems "to immediately accelerate the transition to post-quantum cryptography". The release says frontier AI companies have disclosed discoveries that affect cryptography in use today. It names no company and no algorithm, so reading it as a response to the Anthropic papers is our inference from the dates. It tells owners and operators to "prioritize implementation of Commercial National Security Algorithm Suite 2.0" and tells organizations to "ensure systems support cryptographic agility".

CNSA 2.0 is specific. From the NSA's questions and answers on it, version 2.2 of October 2026:

| Purpose | CNSA 2.0 |
| --- | --- |
| Signatures | ML-DSA-87 |
| Key establishment | ML-KEM-1024 |
| Hashing | SHA-384 or SHA-512 |
| Symmetric encryption | AES-256 |
| Firmware and software signing | LMS or XMSS |

The suite is required in new acquisitions from 1 January 2027. That date was set long before the paper.

The review group's advice points the same way. It recommends that adopters "choose the highest security level each application can support", use "hybrids that combine schemes based on different mathematical foundations", and design "agile systems so that individual schemes can be replaced quickly".

None of this binds a blockchain. It is the clearest public statement of what a careful operator is now expected to run.

## Two threats, and why the clock is the chain's own

**The old threat: elliptic curves.** Bitcoin and Ethereum accounts sign with secp256k1. Solana signs with Ed25519. Ethereum's validators sign with BLS12-381. A large quantum computer running Shor's algorithm breaks all three outright. Nothing published this week changes when such a machine will exist.

**The new threat: the replacement is less settled than it looked.** The plan for most chains was to wait and then move to the lattice standards. That family now has a proven asymptotic weakness and a review group that expects the attack to improve. Moving to one new scheme and stopping is no longer a complete plan. A chain needs the strongest parameters, a second scheme from a different family, and a way to swap schemes without a fork.

Neither threat comes with a date. The clock is the chain's own, because a chain changes slowly:

- **The record is permanent and public.** Every public key that has signed a transaction stays on the ledger. On the day a signature scheme falls, every account whose key is on the ledger is open at once. No patch reaches the past.
- **Encrypted data is already published.** The NSA warns that adversaries collect encrypted traffic now to decrypt it later. On a chain nobody has to collect anything: shielded notes, encrypted memos and private transfers are handed to every node, for good.
- **The formats that must change are the hardest to change.** Address and transaction formats are fixed early and changed only by fork. An address that does not name its signature scheme cannot be moved to another scheme cleanly. A 20-byte address gives 80 bits against a quantum preimage search, and collisions cost less than that.
- **Migration is counted in holders, not servers.** Every key holder has to act, including the dormant ones. On a chain with millions of accounts that is years of work after the code is ready.

So the case for starting now does not rest on a quantum computer arriving soon. It rests on the work being long and on the design target having moved. One result does not prove that attacks will keep coming faster. It does show that a model can now find and formalize one, and a design that assumes its scheme will never need replacing is betting against that.

## What to search for in your own repository

Search the whole repository, not the signing module. In our own audit most of the findings were outside it. These are the places to look and terms that find them. The terms are from Rust and Solidity code bases; use your own language's names. Search for them as whole words, and read the structures that carry keys and signatures, because a bare length such as 32 or 64 will match everything.

The repository is not the whole exposure. Deployed contracts that call `ecrecover`, permit signatures and multisignature wallets cannot be patched by a node release. Hardware wallets, key management services, custodians and exchanges each have to support the new scheme before their users can move. List them in the same inventory.

| Where | Search for | What you are likely to find |
| --- | --- | --- |
| Account signatures | `secp256k1`, `ecdsa`, `ed25519`, `schnorr`, `ecrecover` | The scheme itself, plus key and signature lengths written as numbers: 32, 33, 64, 65 |
| Consensus votes | `bls`, `bls12_381`, `aggregate`, `threshold` | Aggregated signatures. No post-quantum standard aggregates, so every vote is carried whole |
| Addresses | the address derivation function, `ripemd160`, `keccak`, `[u8; 20]` | A 20-byte hash of the key that does not name the scheme |
| Size limits | maximum transaction, key, signature and block sizes | Caps that a post-quantum key or signature does not fit |
| Bridges and light clients | `groth16`, `bn254`, `alt_bn128`, `pairing`, the other chain's signature scheme | Proofs and signatures the other chain can check, all on curves |
| Zero-knowledge proofs | `halo2`, `plonk`, `kzg`, `pallas`, `vesta`, `bls12` | Proof systems whose soundness rests on curves: forgeable later |
| Private transfers | `x25519`, `ecdh`, `diffie`, note encryption | Ciphertexts on chain that can be read later |
| Node-to-node transport | `noise`, `tls`, `rustls`, `x25519`, `libp2p` | Classical key exchange, or no encryption at all |
| Wallets | `bip32`, `slip10`, `derive_child`, extended public keys | Non-hardened key derivation, which needs curve arithmetic and has no post-quantum equivalent. The seed phrase itself is hash-based and survives |
| The edges | enclave attestation, release signing, identity keys, `rsa`, `p256`, `p384` | Older cryptography nobody listed, because it is not "the chain" |
| Wire formats | the serializer of a signature and of a vote: `signature_hex`, `public_key_hex`, `to_hex`, `base64` | Text encodings and repeated public keys that double the bytes |

The last row is not a cryptographic fault, and it decides what you can afford. Post-quantum signatures are large:

| Scheme | Family | Public key | Signature |
| --- | --- | ---: | ---: |
| Ed25519 | curve | 32 | 64 |
| ML-DSA-65 | lattice | 1,952 | 3,309 |
| ML-DSA-87 | lattice | 2,592 | 4,627 |
| SLH-DSA-256s | hash | 64 | 29,792 |

Sizes are in bytes, from FIPS 204 and FIPS 205. A chain that writes signatures as hexadecimal text, or repeats a validator's public key in every vote, pays those sizes twice or more. On our chain a validator vote measured 11.6 KB around a 3.3 KB signature, for exactly those two reasons. By arithmetic on the published sizes, a vote written in binary with the key looked up from the validator list is smaller with the strongest lattice scheme than today's vote is with the weaker one. That is one chain. Check your own.

## What to build, in order

The order follows two rules. Formats come before schemes, because a scheme added to a rigid format has to be migrated twice. Among schemes, encryption comes before signatures, because a published ciphertext cannot be recalled and a signature scheme can be retired.

1. **Take the inventory.** Use the table above. Mark each item as one of three kinds: broken by a quantum computer, sound but below the highest level, or a format that blocks a change. They need different work.
2. **Make the formats agile.** The address names its signature scheme and is 32 bytes, which keeps 128 bits against a quantum preimage search. Every transaction, vote and ciphertext names its scheme. The chain holds a list of allowed schemes that governance can extend.
3. **Build the exit, and build two of them.** A planned retirement is easy: holders sign a move to a new key with the old one. An emergency is different, because once a scheme is broken a move signed with it can be forged. The answer has to be in place beforehand: each account commits, when it is created, to the hash of a fallback key from a different family. When a scheme is retired in a hurry, only that key can move the account.
4. **Stop publishing what can be read later.** Ciphertexts on chain are the one loss that cannot be repaired, and this is where this week's result bites hardest. ML-KEM-1024 is the standard, and it is a structured lattice, the family the paper weakens. For data that will sit in public for good, a more conservative choice exists today. FrodoKEM is built on unstructured lattices, which the paper left untouched and whose foundations it strengthened. Classic McEliece is code-based. Germany's BSI recommends both, and both pay for their caution with much larger keys or ciphertexts. NIST's own backup to ML-KEM, the code-based HQC, is still being standardized. Pairing any of these with a classical curve protects against a flaw in the new scheme. It is no defence against a quantum computer, because the curve falls to the same machine.
5. **Adopt a post-quantum signature at the highest level.** For a chain on curves this is the large step: new keys for every account. For ML-DSA the highest set is 87. Neither 65 nor 87 is threatened by the published attack. What 87 buys is margin inside the same family if the attack improves, and it is what both the review group and CNSA 2.0 point to. By the published sizes it costs 37% more bytes for a key and signature than 65. On our chain it took 1.57 times as long to check.
6. **Add a second family.** A higher parameter set is not a hedge against the family. Hash-based signatures are, and SLH-DSA is a finished standard. Its signatures run from about 8 KB at the lowest level to about 30 KB at the highest, so it suits accounts that sign rarely and hold the most: treasuries, issuers, governance keys. LMS and XMSS are smaller, and they break if a key ever signs twice from the same state, which is a poor fit for accounts. For consensus, where a second signature on every vote costs too much, a cheaper hedge is for validators to sign a checkpoint with a hash-based scheme once per epoch.
7. **Shrink the formats as you go.** Binary encodings, and keys looked up and not repeated, can pay for the larger signatures.
8. **Plan for the proofs.** Proof systems built on pairings and curves can be forged by the same machine that breaks signatures. Hash-based proof systems are not broken by Shor's algorithm and need only larger hashes. Where a bridge depends on what another chain can verify, write down the dependency and who has to move first.
9. **Decide what happens to accounts that never move.** There are three honest options: set a date after which old-scheme keys can no longer spend, let holders prove ownership later by revealing the seed behind the key, which a hash protects, or leave the accounts exposed. It is a governance decision, and it is better made years early than in the week a scheme falls.

Item 1 needs no change to the chain. Items 2 and 3 change the address and account formats and need a fork or a new chain. Items 4 to 8 are consensus or protocol upgrades once the formats allow them. Item 9 is a decision, not code.

## What it costs, honestly

- **Bytes.** The signatures in the table are 52 to 465 times the size of an Ed25519 signature. Blocks, votes and fees all move.
- **Aggregation.** Chains that compress thousands of validator signatures into one lose that. There is no standard post-quantum replacement.
- **Hybrids.** The review group recommends combining schemes from different families. For validator votes that is expensive: a lattice signature plus a hash-based one at the highest level is more than seven times the bytes, and published benchmarks put that hash-based signature near a second to produce. Most chains will run one scheme on every vote, hedge with periodic hash-based checkpoints or not at all, give accounts the choice of a second family, and should say plainly which of their surfaces rest on one family.
- **Compliance is not security.** CNSA 2.0 lists SHA-384 and not SHA-3, and ML-DSA and not SLH-DSA. Nothing is wrong with SHA-3 or SLH-DSA. Decide whether you are meeting a list or reducing a risk, and say which.

## The limits of what is claimed here

- The Anthropic attack does not threaten any deployed parameter set, and this post does not say it does.
- Nothing here says when a large quantum computer will exist.
- The NSA advice is addressed to United States National Security Systems. It binds no blockchain.
- The measured figures come from one implementation on one machine: our own chain, a test network that signs with ML-DSA. Its audit and specification are public as [postfiatl1v2 #480](https://github.com/postfiatorg/postfiatl1v2/pull/480). Nothing proposed there is live yet.
- Quotations from the NSA release were taken from an archived copy of the page dated 2 December 2026.
