---
title: "Computational Hardness Erosion in Bitcoin's Core Cryptographic Primitives: A January 2027 Analysis"
date: 2027-01-02T00:00:00Z
draft: false
math: true
summary: "A quantum break of Bitcoin during 2027 is implausible on public hardware (<0.1% within model, across a 160×–1,100× physical-qubit gap), while December 2026 frontier-AI disclosures and NIST's deprecation of prime-field curves below 384 bits after December 31, 2027 prevent treating classical risk as negligible."
author: "Post Fiat"
categories:
  - Post Fiat Research
tags:
  - Post Fiat
  - Research
  - Bitcoin
  - Post-Quantum
  - Cryptography
  - ECDLP
  - SHA-256
---

**Date:** January 2, 2027  
**Empirical Cutoff:** December 31, 2026  
**Companion Artifacts:** [Reproducible Python simulation, Lean 4 proofs, and source table](https://github.com/postfiatorg/postfiatorg.github.io/tree/main/static/evidence/bitcoin-cryptographic-hardness-erosion-2027)

---

## Executive Summary

Written for Bitcoin protocol engineers, institutional custody teams, and security analysts, this paper evaluates when `secp256k1` signatures and `SHA-256` hashes could face practical key recovery or collision breaks as of January 2, 2027. Because quantum hardware scaling, withheld-detail classical disclosures, and hash cryptanalysis rest on very different evidence grades, Table 1 separates all three channels across 2027, 2030, and 2040 alongside the operational action each triggers.

### Table 1: Decision Summary by Cryptographic Channel and Horizon (as of January 2, 2027)

| Channel | End-2027 | End-2030 | End-2040 | Evidence grade | Triggered action |
| --- | ---: | ---: | ---: | --- | --- |
| **Quantum `secp256k1` (Shor)** | <0.1% | 0%–0.4% | 2%–25% continuous; 31%–75% breakthrough | High for 2027 (160×–1,100× qubit gap); low for 2040 (prior-driven) | Begin post-quantum signature standardization (3–7 yr lead time); track 2028–2029 QEC milestones. |
| **Classical `secp256k1` (Dec 2026 AI disclosures)** | 1%–6% | 7%–25% | 10%–30% | Low (details withheld; 0-for-4 curve base rate = 10%–17%, uplifted to 30% for NIST <384-bit cutoff) | Move active exposed cold storage (incl. Taproot key-path) to unspent hash-committed outputs now; treat NIST's Dec 31, 2027 cutoff as an active engineering trigger. |
| **Combined `secp256k1` static-key** | 1%–6% | 7%–25% | 12%–48% continuous; 38%–82% breakthrough | Mixed (classical dominates 2027–2030; quantum dominates 2040) | Scope consensus upgrades to signatures first; monitor whether NIST's cutoff pressures P-384/P-521. |
| **`SHA-256` & `HASH160` (classical & quantum)** | \(\le 0.2\%\) | \(\le 0.6\%\) | \(\le 2\%\) (exogenous); ~0% quantum | High for quantum (multi-million-yr / \(10^8\times\) clock walls); medium for classical (26 Std-IV rounds unbroken) | Keep Proof-of-Work out of emergency scope; retire legacy 160-bit `P2SH` multi-party scripts in favor of 256-bit `P2WSH` or Tapscript. |

*Note: A "break" means operational private-key recovery capability (\(\le 2^{80}\) classical ops, or a fault-tolerant quantum run under 30 days for static keys / 10 minutes for mempool spends). Capability is distinct from public demonstration (the Polymarket contract bar) and mainnet theft. Removing direct on-chain exposure does not protect keys leaked off-chain via shared `xpub` descriptors or multisig coordinators.*

---

## 1. The 2027 Quantum Verdict: Hardware Gap and Market Inversion

A quantum break of Bitcoin during 2027 is implausible on public hardware. We establish this verdict in two ways: a static comparison of required versus demonstrated qubits, and a backward inversion testing what starting hardware Polymarket's 2027 pricing would require. No prediction-market price enters parameter calibration.

### 1.1 Market Scope and the Static 2027 Hardware Gap (160× to 1,100×)

**What the market benchmark prices.** Polymarket's "Will a quantum computer break Bitcoin by [Date]?" contract for December 31, 2027 traded near 8%–10% in early January 2027, with a 120-day range of 8%–16%. Sibling markets pricing a preemptive Bitcoin post-quantum upgrade by end-2027 rose to 52%–60%+ after the December NSA and NIST advisories. Resolving the break contract to YES requires six conditions by 11:59 PM ET on December 31, 2027: a real mainnet address with an already-revealed public key; standard `secp256k1` ECDSA; evidence the demonstrator does not control the address; key derivation via a quantum algorithm providing computational advantage (such as Shor's algorithm); proof via a signed mainnet transaction or independent reproduction; and broad acceptance by cryptographers. Purely classical breaks, side-channel leaks, wallet bugs, and theoretical papers do not resolve YES. The contract therefore prices only the quantum channel.

**The static gap.** January 2027 Shor resource estimates require roughly 160× to 1,100× more physical qubits than the largest public error-corrected array. This check uses no growth or discontinuity priors and rests on three explicit assumptions:

1. **Architectural efficiency.** A uniform-distance 2D surface code operating below threshold (\(p < p_{\text{th}} = 0.01\), where larger code distance \(d\) exponentially suppresses logical errors) must satisfy
   $$0.1\,(p / p_{\text{th}})^{(d+1)/2} \le 0.1 / (2 Q T).$$
   Google Quantum AI, Stanford, and the Ethereum Foundation (March 2026, `arXiv:2603.28846`) estimate Shor's algorithm at \(Q = 1{,}200\) logical qubits, \(T = 9\times 10^7\) Toffolis, and gate error \(p = 10^{-3}\). That yields code distance \(d = 23\) and ~1.65M physical qubits, including 30% magic-state factory overhead. Applying an efficiency factor \(\eta_{\text{arch}} = 0.28\)—reflecting magic-state cultivation and yoked memory—reproduces Google's ~460,000-qubit estimate. Adding immediate 2×–5× quantum LDPC (qLDPC) compression lowers it to roughly 90,000–230,000 physical qubits.

2. **Circuit and physical gate error.** The open-verified `ECDSA.Fail` benchmark (Long et al., September 2026, `arXiv:2609.09582`) reduces reversible `secp256k1` point addition to 1,151 logical qubits and ~1.30M average Toffolis. Across roughly 35 windowed Shor additions, this gives \(T_0 \approx 4.5\times 10^7\) full-circuit Toffolis:
   - Google anchor (\(Q = 1{,}200\), \(T = 9\times 10^7\), \(p = 10^{-3}\), \(d = 23\)): ~460,000 physical qubits.
   - `ECDSA.Fail` at \(p = 10^{-3}\) (\(Q = 1{,}151\), \(T = 4.5\times 10^7\), \(d = 23\)): ~443,000 physical qubits.
   - `ECDSA.Fail` at our conservative January 2027 baseline (\(p_0 = 1.5\times 10^{-3}\), \(d = 27\)): ~610,000 physical qubits.
   Section 3's forward simulations use the third convention; Google's anchor serves solely to calibrate \(\eta_{\text{arch}}\).

3. **Supply proxy.** Dividing these footprints by ~560 physical qubits—QuEra's neutral-atom qLDPC array, the largest public QEC-validated demonstration—tilts the 2027 gap deliberately in favor of a near-term break. Against 560 qubits, the January 2027 gap is ~160× to ~400× with immediate qLDPC (90k–230k), ~800× at \(p = 10^{-3}\) (443k–460k), and ~1,100× at our conservative baseline (610k). Public vendor roadmaps likewise fall short until the early 2030s: IBM's 2029 *Starling* targets ~200 logical qubits, roughly 6× below Shor's width. By contrast, Section 3's multi-decade simulator starts at median \(N_0 = 300\) qubits—just above the 200-qubit geometric mean of Google's 105q, Quantinuum's 137q, and QuEra's 560q—so long-range scaling is not anchored to one outlier.

### 1.2 Backward Inversion of Polymarket's 8%–16% Trading Range

Table 2 inverts our smooth-growth simulator (stalls, integration lag, and hardware jumps disabled; 25,000 paths per setting) to find the starting January 2027 median supply \(N_0\) required for an 8%, 10%, or 15% quantum break in 2027—spanning Polymarket's 8%–16% 120-day range. Even at the 8% quote, cultivated surface codes require 129,000 starting qubits (~230× QuEra), and an aggressive regime with instant qLDPC, \(p_0 = 10^{-3}\), and 1-year doubling still requires 18,000 qubits (~32× QuEra).

### Table 2: Starting January 2027 Median \(N_0\) Required for 8%–15% End-2027 Quantum Break Odds

| Smooth-growth regime (zero stall, lag, or jumps) | 8% target (\(\sigma = 0.50\)) | 15% target (\(\sigma = 0.50\)) | 15% range (\(\sigma = 1.00\) to \(0.25\)) |
| --- | ---: | ---: | ---: |
| Q1: baseline cultivated SC (\(p_0 = 1.5\times 10^{-3}\), \(T_{\text{double}} = 1.85\) yr) | ~129k (~230×) | ~163k (~290×) | ~101k–198k (~180×–350×) |
| Q2: aggressive (\(p_0 = 10^{-3}\), \(T_{\text{double}} = 1.0\) yr, instant qLDPC) | ~18k (~32×) | ~23k (~42×) | ~15k–27k (~27×–49×) |

*Note: Ratios divide starting median \(N_0\) by QuEra's ~560q array. A 10% target (\(\sigma = 0.50\)) requires ~140k (~250×) under Q1 and ~20k (~35×) under Q2; breaking paths reach 413k–547k qubits (Q1) and 79k–108k (Q2) after 2027 gate-error decay.*

**Scope caveats.** Our <0.1% 2027 quantum probability includes a modest covert-headstart tail (0.1%–1.0% chance of a 10×–40× hardware lead); larger undisclosed state breakthroughs or non-Shor quantum shortcuts sit outside the model. On `SHA-256`, crossing the 26 unbroken standard-IV rounds with 15% probability in 2027 under a constant-rate Poisson process requires \(\lambda \ge 20.8\) rounds/yr—roughly 76× the 2013–2024 plateau (0.27 r/yr) and 6× the 2024–2026 pace (~3.5 r/yr). Without order-book data we cannot prove why quantum-only YES shares trade at 8%–16%, though longshot bias, traders conflating December's classical AI warnings with quantum contracts, and modest ~9–18% gross annual NO yields against platform and tail risk are plausible explanations.

---

## 2. Hardware Data, Hash Bounds, and Classical `secp256k1` Analysis

Appendix B compiles the full 14-entry primary-source benchmark register through December 31, 2026, noting verification status for each 2026 preprint and advisory.

### 2.1 QEC Hardware Data, Statistical Uncertainty, and Vendor Roadmaps

Raw noisy processors have passed 1,000 qubits—IBM Condor (1,121), Atom Computing (1,180), and neutral-atom traps up to 6,100 atoms—but none sustains universal below-threshold fault-tolerant gates across the full array. Table 3 compiles the nine published QEC-tested processor milestones across three modalities and computes exact ordinary-least-squares (OLS) 95% confidence intervals on each doubling time.

### Table 3: Published QEC-Tested Processor Sizes and Exact OLS Doubling-Time Uncertainty

| Platform | Published QEC-tested processor / array milestones | Fitted doubling time (95% CI) | Implied 2040 supply from 300q |
| --- | --- | ---: | ---: |
| Superconducting (Google, 3 pts, df = 1) | Sycamore 21q (2021.5); Sycamore 49q \(d = 5\) (2023.1); Willow 105q \(d = 7\) (2024.9) | 1.47 yr (0.81–8.18 yr) | 900 – 21.5M qubits |
| Trapped-ion QCCD (Quantinuum, 4 pts, df = 2) | H2-1 32q (2023.4); 56q (2024.4); Helios 98q / 48L (2025.8); 137q \(d = 7\) color code (2026.8) | 1.64 yr (1.24–2.40 yr) | 12.8k – 427k qubits |
| Neutral atoms (Harvard / QuEra, 2 pts, df = 0) | 280q / 48L (2023.9); ~560q / 96L qLDPC (2026.2) | 2.30 yr (no finite CI) | — |
| **Pooled fixed-effects (9 pts, df = 5)** | **Common log-slope across all three vendor intercepts** | **1.65 yr (1.39–2.03 yr)** | **25.5k – 199k qubits (7.8×)** |

*Note: Counts reflect the total physical array of each QEC-tested processor (Google's 105q Willow ran its \(d = 7\) surface code on 97 physical qubits; Quantinuum and QuEra encoded logical blocks across subsets or full arrays). Pooling across surface, color, and qLDPC codes adds architectural uncertainty beyond the 7.8× OLS interval.*

Historical data constrain 2040 weakly: pooling all nine milestones leaves nearly an 8× supply spread from sampling error alone, before accounting for code heterogeneity, discrete jumps, or stalls.

**Vendor roadmaps and slip dates.** Public schedules project faster logical scaling than smooth historical doubling: Quantinuum targets hundreds of logical qubits in *Apollo* (2029–2030); QuEra targets 256 logical qubits at \(10^{-6}\) error in *Libra* (2028) and 1,000+ in 2029 (five orders of magnitude above the \(\sim 10^{-11}\) error required for \(\sim 10^8\) Shor Toffolis); Google's Milestone 6 targets 1M physical / 1,000 logical qubits by decade's end.

IBM provides a checkable yardstick: *Starling* targets ~200 logical qubits (~100M gates, qLDPC) in 2029, and *Blue Jay* targets ~2,000 logical qubits (~1B gates) in 2033+. Log-linear interpolation between mid-year anchors (2029.5 to 2033.5) crosses Shor's 1,151 logical qubits at 2032.5 (\(L = 5.54\) yr from January 2027; start-of-year 2029.0–2033.0 anchors give 2032.0), assuming non-Clifford fidelity reaches \(\lesssim 10^{-10}\). Applying empirical slip multipliers (1.0×–1.2× for Quantinuum *Helios*; 1.5×–2.5× for PsiQuantum and Google's 2021 1M-qubit target) plus 1.5–3 years for fidelity and integration maps delivery onto operational windows: 1.0× on-time crosses at 2032.5 (operational 2034–2036); 1.5× slip crosses at 2035.3 (2037–2038); 2.0× slip crosses at 2038.1 (2040–2041); and 2.5× slip crosses at 2040.9 (2042–2044).

### 2.2 `SHA-256` and `HASH160` Security Margins

Following Goldzweig's 38-step standard-IV collision (`ePrint 2026/2913`) and Benisek et al.'s 42-round semi-free-start (SFS) collision (`arXiv:2612.35824`, where the attacker chooses the starting chaining value—strictly weaker than a standard-IV break), 26 of 64 standard-IV rounds remain unbroken (Figure 1). Extending differential paths past ~38 steps hits steep combinatorial resistance from the message-expansion recursion \(W_t = \sigma_1(W_{t-2}) + W_{t-7} + \sigma_0(W_{t-15}) + W_{t-16}\), which couples 16 consecutive words through modular-addition carry chains. In Bitcoin, hash roles split cleanly: unspent `P2PKH`/`P2WPKH` outputs rely on 160-bit `HASH160` *preimage* resistance, legacy `P2SH` multi-party scripts rely on 160-bit `HASH160` *collision* resistance, `P2WSH` and Tapscript use 256-bit `SHA-256` collisions, and Proof-of-Work relies on `SHA-256d` partial-preimage resistance. Because past Merkle–Damgård collapses (MD5, SHA-1) arrived as abrupt structural breaks, we do not extrapolate full-round odds from reduced-round progress, and treat black-box Jeffreys survival rates (1.9%/yr over 25 years of `SHA-256`; 1.2%/yr over 41 years of ECC) strictly as structure-blind sanity checks rather than forecast drivers.

![Figure 1: SHA-256 Empirical Reduced-Round Collision Record (2008-2026)](/blog/bitcoin-hardness-2027-sha256-margins.svg)

Generic quantum hash attacks fail even under an extreme oracle rate of \(10^7\) logical calls per second per machine—six to seven orders of magnitude faster than a realistic surface-code clock:
- **`SHA-256` Grover preimage (\(O(2^{128})\)):** Across \(10^6\) parallel machines, \(\frac{\pi}{4} 2^{128} / (\sqrt{10^6}\cdot 10^7)\) seconds takes ~\(8.5 \times 10^{20}\) years.
- **`HASH160` Grover preimage (\(O(2^{80})\)):** Protects unspent `P2PKH` and `P2WPKH` outputs against unilateral theft; \(10^6\) machines at \(10^7\) Hz still require ~3 million years.
- **`HASH160` collision (classical \(O(2^{80})\) vs. QRAM-free CNS \(O(2^{64})\)):** Relevant only to multi-party `P2SH` script equivocation, not stealing an honest unspent `P2PKH`/`P2WPKH` output. Classically, a 160-bit birthday collision requires \(O(2^{80})\) evaluations—a raw hash count comparable to ~15–20 minutes of Bitcoin's ~1,000 EH/s (\(\approx 2^{70}\) H/s) network, though `SHA-256d` mining ASICs cannot compute `RIPEMD-160` and distinguished-point memory overhead makes practical equivocation nontrivial. This classical \(2^{80}\) bound is the real reason `P2WSH` and Tapscript upgraded to 256-bit `SHA-256` and matters far more than quantum collision search: QRAM-free CNS (\(O(2^{2n/5}) = O(2^{64})\)) at \(10^7\) Hz takes ~58,000 years on one machine and ~15 years across \(10^6\) machines under \(M^{3/5}\) scaling, or ~15 million years at a realistic 10 Hz surface-code ceiling.
- **`SHA-256` QRAM-free CNS collision (\(O(2^{102.4})\)):** Takes ~\(2.1 \times 10^{16}\) years on one machine, ~\(5.3 \times 10^{12}\) years across \(10^6\) machines under \(M^{3/5}\) scaling, and ~\(2.1 \times 10^{10}\) years even under idealized linear speedup.
- **Grover mining:** Matching \(6\times 10^{23}\) double-`SHA-256` hashes per 600-second block (~1,000 EH/s) requires \(\frac{\pi}{4}\sqrt{6\times 10^{23}} \approx 6.08\times 10^{11}\) sequential logical calls per block, or a 1.01 GHz logical clock. A reversible double-`SHA-256` oracle takes roughly \(5\times 10^4\text{–}10^5\) sequential Toffoli layers; at distance \(d \approx 20\) and a \(1\ \mu\text{s}\) cycle (\(20\ \mu\text{s}\) per layer), one call takes 1–2 seconds (0.5–1 Hz, or at most ~10 Hz with a 10× depth cut)—a clock deficit of at least \(10^8\times\).

We therefore treat generic quantum hash attacks as zero through 2045 as a modeling simplification, not a literal impossibility claim.

### 2.3 Classical `secp256k1`: Public Preprints, Reference Class, and December 2026 Disclosures

**Public academic preprints.** No verified public classical attack beats Pollard \(\rho\) with `secp256k1`'s order-6 automorphism at \(\sqrt{\pi q/12} \approx 2^{127.0}\) expected group operations. Earlier prime-field proposals failed: Silverman's 1998 *xedni calculus* suffers exponential height blowup (Jacobson et al., 2000), and Semaev's 2004 summation polynomials hit exponential Gröbner-basis complexity.

In December 2026, unrefereed AI-assisted preprints by Zhang (\(L_q[1/2, \sqrt{12}]\)) and Kiltz (December 16, \(L[1/2, 2]\) via 4-dimensional abelian varieties) revived subexponential proposals. At \(n = 256\), each unit of \(c\) contributes \(\sqrt{\ln(2^{256})\ln\ln(2^{256})}/\ln 2 \approx 43.73\) bits: Zhang's pure core exceeds \(2^{151}\) operations, and Kiltz's pure core sits near \(2^{87.5}\) before overhead (Figure 2). That raw number requires heavy qualification: Kiltz's construction carries galactic hidden constants—open-cover sizes exceeding \(2^{2267}\) and massive projective lift degrees—and his own abstract explicitly states the attack is impractical for `secp256k1` and NIST P-256. Even after late-December follow-ups (including Cypher Stack's complex-multiplication and level-2 theta reductions), independent reviews concluded that no concrete full-attack estimate beats Pollard \(\rho\) on 256-bit curves. Reaching \(2^{80}\) requires \(\beta + 43.73 c \le 80\) (\(c < 1.83\) at \(\beta = 0\); \(c < 1.03\) at \(\beta = 35\)).

![Figure 2: Classical ECDLP Generic Pollard-rho vs. L[1/2, c] Across Bit-Lengths](/blog/bitcoin-hardness-2027-ecdlp-cost-vs-bits.svg)

**December 2–30, 2026 frontier-AI disclosures.** Although public preprints remain impractical, four coordinated December 2026 actions prevent treating classical ECDLP risk as negligible (full URLs and identifiers in References 18, 19, 23, and 24):
- **December 2, 2026:** Following private briefings from frontier AI labs, ONCD, NSA, and CISA issued a joint statement and NSA Advisory `PP-26-4956` urging accelerated post-quantum transitions while noting no immediate widespread exploitation threat, backed jointly by nine major technology firms.
- **December 5, 2026:** Anthropic and OpenAI published their *Joint Statement from Anthropic and OpenAI on Recent Advances in Cryptography*, confirming that unreleased frontier models independently found pre-existing mathematical weaknesses in conventional public-key internet cryptography (Anthropic in October, OpenAI in November). Both labs withheld technical details, confirmed NIST post-quantum standards (FIPS 203/204/205) are unaffected, tightened safeguards, and accelerated internal post-quantum migrations to the first half of 2027.
- **December 7, 2026:** *The New York Times* (Volz & Savage, "A.I. May Threaten Vital Tool for Digital Security, N.S.A. Fears") reported that the flaw involves classical (non-quantum) Elliptic Curve Cryptography—initially targeting a subset or weaker form of ECC—and that the NSA asked top AI labs to pause uncoordinated cryptography research.
- **December 30, 2026:** ODNI, ONCD, NSA, CISA, and NIST issued the *USG Follow-Up Joint Statement on Post-Quantum Cryptography* alongside revised NIST CSRC *Cryptographic Algorithm Transition Timelines* (superseding SP 800-131A and NIST IR 8547). Agencies flagged DSA, deprecated Diffie-Hellman groups (IKE 22–24), and pairing-based ECC for immediate mitigation, and targeted "Cryptography based on Prime Field Elliptic Curves other than P-384 or P-521 (such as ECDH P-256, ECDSA P-256, or Ed25519)." NIST deprecated sub-384-bit prime-field curves immediately—disallowing new use after December 31, 2027, roughly eight years earlier than prior schedules—while keeping P-384, P-521, and RSA approved as interim options through December 31, 2028.

**Deriving a reference-class prior range for classical `secp256k1` spillover.** Two lines of structural evidence bound the transfer probability \(p_{\text{transfer}}\) that the withheld discovery generalizes to practical (\(\le 2^{80}\)) `secp256k1` key recovery:
1. *Historical outside view (0-for-4 transfers → 10%–17%).* Over four decades of elliptic-curve cryptanalysis, four major polynomial or subexponential breaks hit weaker curve classes: MOV/Frey–Rück on small-embedding-degree curves (1993–1994), Smart/Satoh–Araki/Semaev on anomalous curves (1998–1999), GHS/Joux–Vitse small-characteristic extension-field attacks (2000–2014), and Kim–Barbulescu Tower NFS on pairing-friendly target groups (2016). Zero of the four transferred to generic prime-field curves. Under standard small-sample rules of succession, 0-for-4 implies a transfer prior of **10%** (Jeffreys \(\frac{0+0.5}{4+1}\)) to **16.7%** (Laplace \(\frac{0+1}{4+2}\)).
2. *NIST's <384-bit inside-view uplift (up to 30%).* Because a universal curve-order break would not leave P-384 and P-521 approved for an extra year—while a flaw limited strictly to pairings or NIST's P-256 prime would not require deprecating Ed25519 eight years early—NIST's cutoff either reflects precautionary margin tightening or a bit-length-sensitive advance. Under \(L[1/2, c]\) scaling, each unit of \(c\) adds 43.73 bits at \(n = 256\) versus 55.62 bits at \(n = 384\), creating a \(2^{18}\times\) to \(2^{24}\times\) gap at \(c \in [1.5, 2.0]\). Bitcoin's `secp256k1` sits inside the deprecated <384-bit class and has extra structure (\(j\)-invariant \(0\), order-6 endomorphism). We therefore add an explicit inside-view uplift to **30%** to capture the Ed25519 deprecation signal.

Pairing \(p_{\text{transfer}} \in \{10\%, 16.7\%, 30\%\}\) with a rising-hazard \(\text{Gamma}(2, \theta = \tau/2)\) maturation curve encoding zero immediate Day-1 public exploitation,
$$F_{\text{cl}}(t) = p_{\text{transfer}}\Bigl[1 - \Bigl(1 + \frac{t}{\theta}\Bigr)e^{-t/\theta}\Bigr], \qquad t = (Y + 1) - 2027,$$
at mean maturation \(\tau = 3.5, 3.0, 2.5\) yr yields the headline classical ranges in Tables 1 and 4: **1%–6%** in 2027 (midpoint 2%), **7%–25%** by 2030 (midpoint 12%), and **10%–30%** by 2035–2040 (midpoint 17%). Because technical details are withheld, this range remains a transparent low-evidence prior—not an empirical measurement—and readers who assign higher direct spillover can scale \(p_{\text{transfer}}\) linearly.

---

## 3. Post-2027 Quantum Scenarios and Decisive 2027–2030 Observables

To project post-2027 quantum timelines from public benchmarks, we run a quarterly supply-versus-demand simulator from January 2027 to January 2046 (equations, priors, and secondary statistics in Appendix A). Each trajectory tracks Shor physical demand (\(Q_0 = 1{,}151\), \(T_0 = 4.5\times 10^7\), \(p_0 = 1.5\times 10^{-3}\), falling via gate-error decay, bounded circuit compression, Google's cultivation factor, and probabilistic qLDPC adoption from 2028) against below-threshold supply (\(N_0 = 300\), noisy doubling, 3×–8× hardware jumps, a small covert-headstart tail, and a scaling-stall cap), plus a 0.5–2.5 year integration lag.

### 3.1 Pocket-Calculator Checks: Why Smooth Scaling Stays Low Before 2040

At median parameters (\(N_0 = 300\), \(T_{\text{double}} = 1.85\) yr, gate-error decay \(\delta = 0.18\)/yr, circuit compression \(\nu = 0.20\)/yr, 30% factory overhead, 1.5 yr lag), a pocket calculator reproduces the crossover physics:
- **Frozen unoptimized 2D surface code (\(d = 27\)):** Demand is \(1.30 \times 2 \times 27^2 \times 1{,}151 \approx 2.18\text{M}\) qubits. Smooth doubling crosses at \(2027 + 1.85 \log_2(2.18\text{M}/300) \approx 2050.7\), or 2052 after lag.
- **Year 2035 (\(t = 8\)):** Smooth supply reaches \(300 \cdot 2^{8/1.85} \approx 6{,}000\) qubits. Gate error improves to \(p = 3.55\times 10^{-4}\) (\(d = 15\)) and circuits compress to \(Q \approx 819, T \approx 20.3\text{M}\), requiring ~479k unoptimized, ~134k cultivated (\(\times 0.28\)), or ~38k with 3.5× qLDPC—still 6× to 80× above smooth supply.
- **Year 2040 (\(t = 13\)):** Smooth supply reaches ~39,100 qubits, while \(p = 1.44\times 10^{-4}\) (\(d = 11\)) and \(Q \approx 766, T \approx 16.3\text{M}\) cut demand to ~241k unoptimized, ~67k cultivated, and ~19k cultivated + 3.5× qLDPC. Smooth supply therefore crosses cultivated + qLDPC just before 2040 and cultivated-only near 2042.

### 3.2 Two Quantum Regimes and Combined `secp256k1` Risk (2027–2045)

Because nine historical QEC milestones cannot distinguish smooth hardware extrapolation from architectural discontinuities—and smooth median supply (~39k qubits by 2040) trails vendor roadmaps unless discrete jumps occur—Table 4 reports two conditional quantum regimes with no single central forecast, alongside the classical range from Section 2.3 and their competing-risks combinations \(1 - (1 - P_{\text{q}})(1 - F_{\text{cl}})\):

- **Continuous Regime (2%–25% quantum by 2040):** Spanning frozen technology (2%), smooth gate-error and circuit-compression trends (10%), and trend plus Google's unreproduced cultivation layout with zero qLDPC or hardware jumps (25%). None exceeds 1% by 2035.
- **Breakthrough Regime (31%–75% quantum by 2040; 200 outer parameter worlds × 1,000 paths):** Varies all ten scenario-level priors simultaneously, including qLDPC adoption and 3×–8× hardware jumps. Importantly, 31% is not a data floor: the ensemble keeps hardware jumps active (\(h_{\text{jump}} \ge 0.02\)/yr) and centers outer \(N_0\) at ~400q.

### Table 4: Quantum, Classical-Prior, and Combined `secp256k1` Static-Key Risk by End of Year

| Channel / Regime | 2027 | 2030 | 2035 | 2040 | 2045 | Basis |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| *Quantum-only: Continuous Regime (no jumps or qLDPC)* | | | | | | |
| Frozen technology (unoptimized 2D SC) | <0.1% | <0.1% | <0.1% | 2% | 14% | Anchored (Table 3 fits) |
| Trend-extrapolated (+ error decay, compression) | <0.1% | <0.1% | 0.1% | 10% | 43% | Trend-informed judgment |
| Trend + published cultivation (no qLDPC/jumps) | <0.1% | <0.1% | 0.7% | 25% | 61% | Published unreproduced layout |
| *Quantum-only: Breakthrough Regime (200-world ensemble)* | | | | | | |
| **200-world prior-sensitivity band (10th–90th)** | **<0.1%** | **0%–0.4%** | **2%–34%** | **31%–75%** | **60%–86%** | **Joint prior sensitivity** |
| *Classical `secp256k1` (Sec. 2.3: 10%–30% transfer) & combined total* | | | | | | |
| Classical `secp256k1` prior band (\(\text{Gamma}(2)\)) | 1%–6% | 7%–25% | 10%–30% | 10%–30% | 10%–30% | 0-for-4 base rate + NIST uplift |
| **Combined: Continuous quantum + classical** | **1%–6%** | **7%–25%** | **10%–30%** | **12%–48%** | **23%–73%** | **Competing risks** |
| **Combined: Breakthrough quantum + classical** | **1%–6%** | **7%–25%** | **11%–53%** | **38%–82%** | **64%–90%** | **Competing risks** |

*Note: Combined rows apply competing risks \(1 - (1 - P_{\text{q}})(1 - F_{\text{cl}})\) using exact Continuous bounds (1.8%–25.4% in 2040; 14.0%–61.1% in 2045), Breakthrough bounds (30.6%–74.4%; 60.2%–85.4%), and classical bounds (10.0%–30.0%). Reaching expert-survey figures like the Global Risk Institute's 28%–49% over 10 years and 51%–70% over 15 years (our Breakthrough 2036 and 2041 bands span 4%–45% and 38%–78%) requires Breakthrough discontinuities or near-schedule vendor roadmaps. By 2045, the Breakthrough quantum band largely restates \(1 - p_{\text{stall}}\).*

![Figure 3: End-of-Year Cumulative Probability Distributions (2027-2045)](/blog/bitcoin-hardness-2027-ecdlp-cdfs.svg)

### 3.3 Five Decisive Quantum Drivers, Control Checks, and 2027–2030 Observables

To compare single-factor sensitivity magnitudes on one fixed baseline, Table 5 perturbs individual parameters around a central calibration point inside the Breakthrough Regime (25,000 Common Random Numbers paths each; baseline 15% in 2035, 62% in 2040, 81% in 2045—used solely for local sensitivity comparison). Secondary toggles and ensemble rank correlations appear in Appendix A.

### Table 5: Five Decisive Quantum Drivers and 2027–2030 Observables (Local Perturbations Around 15% / 62% Benchmark)

| Driver | Alternative setting tested | End-2035 | End-2040 | Observable (2027–2030) that pins it down |
| --- | --- | ---: | ---: | --- |
| **1. Starting supply (\(N_0\))** | High initial supply (2,000q vs. 300q) | 42% | 78% | Multi-vendor QEC arrays reaching \(\ge 100\) logical qubits at \(d \ge 11\) before 2029. |
| **2. Hardware jumps (\(h_{\text{jump}}\))** | Zero jumps & zero covert (0/yr vs. 0.08/yr) | 3% | 43% | Modular interconnects or >3× below-threshold array jumps by 2029. |
| **3. Code efficiency (cultiv. & qLDPC)** | Unoptimized 2D SC vs. early qLDPC (\(h = 0.30\)) | 3% / 21% | 32% / 70% | Independent reproduction of Google's <500k layout; below-\(10^{-6}\) logical qLDPC demos. |
| **4. Scaling stalls (\(p_{\text{stall}}\)) & lag** | High 40% stall vs. zero stall & zero lag | 11% / 38% | 48% / 87% | Cryogenic, crosstalk, and real-time decoding yield above 1,000 below-threshold qubits. |
| **5. Doubling pace (\(T_{\text{double}}\))** | Slow (2.60 yr) vs. fast (1.35 yr) | 7% / 29% | 44% / 75% | On-time vs. slipped delivery of QuEra *Libra* (2028), IBM *Starling* (2029), Quantinuum *Apollo* (2029–2030). |

Two control checks tighten attribution:
- **Pre-2025 circuit baseline (keeping Breakthrough priors):** Replacing post-2024 Shor circuits and cultivation with Häner et al.'s peer-reviewed 2020 circuit (\(Q_0 = 2{,}124, T_0 = 3.0\times 10^9, \eta_{\text{arch}} = 1.0\)) while keeping Breakthrough jump, qLDPC, and compression priors drops the 62% perturbation point to 39% (3% in 2035, 71% in 2045). Varying public Zhang/Kiltz validity from 0% to 25% moves 2040 by less than one percentage point, confirming Shor compilation and cultivation drive that 23-point shift.
- **Fast- vs. slow-clock platform mix (\(w_{\text{fast}}\)):** Mempool (<10 min) risk tracks whether fast superconducting (~1 \(\mu\)s cycle) or slower ion/neutral-atom (~0.5 ms cycle) hardware scales first. Sweeping \(w_{\text{fast}}\) leaves 2040 static-key risk fixed at 62% while moving mempool risk nearly linearly: 12% at \(w_{\text{fast}} = 20\%\) (ratio 0.19), 24% at 40% (0.38), 36% at 60% (0.57), and 50% at 85% (0.81).

![Figure 4: Sensitivity Analysis: End-of-2040 secp256k1 Break Probability](/blog/bitcoin-hardness-2027-sensitivity-2040.svg)

---

## 4. Bitcoin Exposure Tiers and Practical Operational Actions

Exposed `secp256k1` public keys dominate Bitcoin's cryptographic risk under both quantum and classical channels, and active holders can remove direct on-chain offline exposure today without a consensus change.

### 4.1 UTXO Exposure Tiers

- **Tier 1 — Exposed-pubkey UTXOs (`P2PK`, reused `P2PKH`/`P2WPKH`, Taproot `P2TR` key-path):** Taproot outputs commit directly to a tweaked `secp256k1` public key by default, placing unspent key-path outputs alongside legacy `P2PK` and reused addresses in the offline-exposed tier. Public on-chain estimates are dated or definition-sensitive: Deloitte (2020) measured over 4M BTC (~25% of supply then), including ~1.7–1.8M BTC in legacy `P2PK` outputs, while Chaincode Labs (Milton & Shikhelman, 2025) estimates quantum-vulnerable supply broadly at 20%–50% of circulating BTC (~4M–10M BTC, incorporating institutional reuse and Taproot key-path outputs).
- **Tier 2 — Single-use hash-committed UTXOs (`P2PKH`, `P2WPKH`):** Shielded on-chain by 160-bit `HASH160` (~3 million years against Grover preimage even at \(10^7\) Hz) until spend time. On-chain vulnerability exists only during the 10-minute broadcast window, where quantum risk tracks \(w_{\text{fast}}\) (0.19×–0.81× of static-key risk) and a fast classical key-recovery attack would also threaten broadcast spends.
- **Tier 3 — Hash commitments and Proof-of-Work:** Single `SHA-256` commitments in `P2WSH` and Tapscript trees, plus `SHA-256d` transaction IDs, Merkle trees, and Proof-of-Work. Standard-IV collisions threaten multi-party script binding (`P2SH` 160-bit `HASH160` is the weakest legacy commitment, already facing a classical \(O(2^{80})\) birthday bound; `P2WSH` and Tapscript use 256-bit `SHA-256`), warranting eventual migration off legacy `P2SH` rather than emergency Proof-of-Work replacement.

### 4.2 Protocol Constraints and Concrete Actions

Two system constraints extend beyond individual custody: lost or dormant legacy `P2PK` coins cannot migrate voluntarily (raising a governance question over whether unmigrated legacy outputs should ever be frozen, flagged here without prescribing an outcome), and post-quantum signatures (such as NIST ML-DSA and SLH-DSA, unaffected by the December 2026 disclosures) are 10×–100× larger than 64-byte Schnorr signatures, imposing block-space congestion, elevated fees, and multi-year consolidation lead times.

Without prescribing a soft-fork activation date, three actions follow directly:
1. **Remove direct on-chain offline exposure today with no consensus change:** Migrate active legacy `P2PK`, reused addresses, and exposed Taproot `P2TR` key-path cold storage to unspent, single-use hash-committed outputs (`P2WPKH` or `P2WSH` with unrevealed keys). Sweeping an already-exposed Tier 1 key reveals no new on-chain information and removes permanent on-chain exposure once confirmed, though it cannot protect keys leaked off-chain via shared `xpub` descriptors, watch-only coordinators, multisig cosigners, or Lightning channels. Conversely, spending an unspent Tier 2 output briefly reveals its public key in the mempool during confirmation, so holders should avoid unnecessary churning once fast key-recovery threats emerge.
2. **Treat NIST's December 31, 2027 deprecation as an active engineering trigger while tracking 2028–2029 hardware milestones:** Standardizing post-quantum signature BIPs, activating a soft fork, and rotating institutional custody typically takes 3–7 years. Monitoring whether NIST's December 2027 cutoff brings technical disclosures or early pressure on P-384/P-521 will test whether classical timelines must compress further, while 2028–2029 QEC milestones separate the Continuous and Breakthrough quantum regimes.
3. **Scope consensus upgrades to signatures first:** Separate post-quantum signature readiness (Tiers 1–2) from Proof-of-Work hash changes (Tier 3) to avoid bundling unnecessary consensus risk.

---

## Appendix A: Simulator Equations, Prior Provenance, and Secondary Sensitivities

**Simulation grid and reproducibility boundary.** The simulator steps quarterly (\(t_k = 0.25 k\) yr from 2027.0 to 2046.0; end-of-year \(Y\) tests \(T \le Y + 1.0\)) with deterministic seed `20270102`, Common Random Numbers across four independent streams (`SeedSequence(20270102).spawn(4)`), and a shared latent factor \(Z_{\text{AI}} \sim \text{LogNormal}(0, 0.25)\) lightly coupling public classical optimization and quantum circuit compression. All analytical bounds (Section 1.1 static gaps, Section 2.1 OLS intervals and IBM crossover, Section 2.2 hash bounds, Section 2.3 \(L[1/2]\) gaps and \(\text{Gamma}(2)\) formulas, and Section 3.1 pocket-calculator checks) reproduce by hand from this text; Monte Carlo outputs (Tables 2, 4, 5 and Figures 1–4) require executing `simulation/run_simulation.py` in `crypto-hardness-erosion`.

- **Public-academic classical channel (simulator baseline):** Models whether public \(L[1/2]\) preprints survive audit (\(p_{\text{valid}}\)) and descend below \(2^{80}\) ops from an idealized NFS-scale prior \(\beta_0 \sim \text{LogNormal}(\ln 50, 0.35)\) (already generous relative to Kiltz's \(> 2^{2267}\) open covers). With probability \(p_{\text{valid}}\), \(T_{\text{sub}} = 2027.0 + \text{Exp}(0.75)/\sqrt{Z_{\text{AI}}}\); otherwise exogenous arrival follows quarterly hazard \(0.002 Z_{\text{AI}}/\text{yr}\). Parameters \(c_0 \sim U[1.85, 2.20]\), \(c_{\min} \sim \min(U[1.00, 1.55], c_0)\), \(\beta_{\min} \sim \min(U[22, 42], \beta_0)\), and \(\mu = \operatorname{clip}(\mathcal{N}(0.14, 0.06)\sqrt{Z_{\text{AI}}}, 0, 0.80)\) evolve via \(W(\tau) = \beta(\tau) + 43.73\,c(\tau)\), triggering at \(W \le 80\) (GLV threshold \(\approx 126.7\)). Across the 200-world ensemble, this public-preprint channel stays within 0.2%–1.1% by 2045 (exogenous `SHA-256` preimage stays within 0.2%–2.7%).
- **Quantum demand:** Logical resources compress from \((Q_0 = 1{,}151, T_0 = 4.5\times 10^7)\) toward arithmetic floors (\(Q_{\min} \sim \min(U[650, 820], Q_0)\), \(T_{\min} \sim \min(U[8\text{M}, 20\text{M}], T_0)\)) at rate \(\nu \sim U[0.12, 0.28]\sqrt{Z_{\text{AI}}}/\text{yr}\) (diminishing returns rather than extrapolating the early 2017–2026 slope of −0.83/yr). Gate error decays from \(p(0) \sim \operatorname{clip}(\text{LogNormal}(\ln 1.5\times 10^{-3}, 0.25), 2\times 10^{-4}, 6\times 10^{-3})\) at \(\delta \sim U[0.12, 0.24]/\text{yr}\) with floor \(10^{-5}\). Odd surface-code distance \(d(t) = \max(7, 2\lceil (d_{\text{cont}} - 1)/2\rceil + 1)\) solves \(d_{\text{cont}} = 2\ln(2 Q T)/\ln(\max(1.2, 0.01/p)) - 1\). Physical demand is \(N_{\text{req}}(t) = \eta_{\text{arch}}\,\gamma_{\text{fac}}\,2 d(t)^2 Q(t) / K_{\text{qLDPC}}^{\mathbf{1}_{y \ge T_{\text{qLDPC}}}}\), with factory overhead \(\gamma_{\text{fac}} \sim U[1.15, 1.45]\), qLDPC arrival \(T_{\text{qLDPC}} = 2028.0 + \text{Exp}(1/h_{\text{qLDPC}})\), and compression \(K_{\text{qLDPC}} \sim U[2, 5]\).
- **Quantum supply, wall time, and lag:** Initial supply \(N_{\text{raw}}(0) \sim \text{LogNormal}(\ln N_0, 0.50)\) (multiplied by \(\text{LogUniform}(10, 40)\) with covert probability \(p_{\text{covert}}\)) evolves quarterly via \(\ln N_{\text{raw}}(t + \Delta t) = \ln N_{\text{raw}}(t) + (\ln 2 / D)\Delta t + 0.20\sqrt{\Delta t}\,\varepsilon_k + J_k\), where \(D \sim \operatorname{clip}(\text{LogNormal}(\ln T_{\text{double}}, 0.30), 0.50, 6.0)\) yr and \(J_k\) sums \(\text{Poisson}(h_{\text{jump}}\Delta t)\) jumps of \(\ln U[3, 8]\). With probability \(p_{\text{stall}}\), available supply caps at \(N_{\text{cap}} \sim \text{LogUniform}(1{,}000, 30{,}000)\). Syndrome cycles draw \(\text{LogNormal}(\ln 10^{-6}, 0.35)\) s with probability \(w_{\text{fast}}\) or \(\text{LogNormal}(\ln 5\times 10^{-4}, 0.45)\) s with probability \(1 - w_{\text{fast}}\). Assuming 4× spatial pipelining gives \(t_{\text{wall}} = T d t_{\text{round}} / 4\) (omitting iterative \(d\) inside spacetime volume, qLDPC decoding latency, and cycle-time/supply correlation). Crossover requires \(N_{\text{avail}} \ge N_{\text{req}}\) (\(t_{\text{wall}} \le 30\) d) for static keys and \(N_{\text{avail}} \ge 1.25 N_{\text{req}}\) (\(t_{\text{wall}} < 600\) s) for mempool, followed by lag \(\Delta_{\text{op}} \sim U[\bar{\Delta}_{\text{op}} - h, \bar{\Delta}_{\text{op}} + h]\) (\(h = 0.50\) benchmark, \(0.25\) ensemble; scaled by 0.25 for covert headstarts).
- **Secondary sensitivities (Figure 4 & ensemble):** Around the 62% 2040 perturbation point, freezing gate error (\(\delta = 0\)) gives 40%, freezing circuit compression (\(\nu = 0\)) gives 55%, removing cultivation alone gives 44%, removing qLDPC alone gives 49%, and toggling Table 5's stall parameter shifts 2045 from 65% to 99%. Across the 200 ensemble worlds, Spearman rank correlations show \(N_0\) (+0.62) and \(h_{\text{jump}}\) (+0.53) dominate 2035 (\(|\rho| < 0.05\) for public \(p_{\text{valid}}\)), while \(p_{\text{stall}}\) (−0.66) dominates 2045. Ensemble quantum mempool risk (<10 min, \(w_{\text{fast}} = 0.60\)) spans 1%–18% (2035), 16%–44% (2040), and 34%–51% (2045).

### Table A1: Primary Scenario-Level Priors

| Parameter | Outer ensemble / path role | Perturbation point | Basis | Status |
| --- | --- | --- | --- | --- |
| Initial QEC qubits \(N_0\) | Outer: \(\text{LogUniform}(105, 1{,}500)\), geom. mean ~400 | 300 (\(\sigma = 0.50\)) | Google Willow 105q, Quantinuum 137q, QuEra ~560q, plus upper tail | Anchored; upper tail judgmental |
| Doubling time \(T_{\text{double}}\) | Outer: \(\text{LogUniform}(1.35, 2.55)\) yr, geom. mean 1.85 | 1.85 yr (\(\sigma = 0.30\)) | Table 3 OLS fits (mean 1.80 yr; pooled 1.65 yr) | Anchored (2–4 pts/vendor) |
| Efficiency \(\eta_{\text{arch}}\) | Outer: \(\text{LogUniform}(0.24, 1.00)\), geom. mean 0.49 | \(U[0.24, 0.32]\), median 0.28 | Google's ~460k vs. naive 2D ~1.65M | Published unreproduced layout |
| Jump hazard \(h_{\text{jump}}\) | Outer: \(U(0.02, 0.15)\)/yr, 3×–8× step | 0.08/yr, 3×–8× step | Modular interconnects or unlocking raw arrays | Judgmental |
| Covert headstart \(p_{\text{covert}}\) | Outer: \(U(0.001, 0.010)\), 10×–40× ahead | 0.004, 10×–40× ahead | Undisclosed state hardware programs | Judgmental |
| Stall probability \(p_{\text{stall}}\) | Outer: \(U(0.10, 0.35)\), cap 1k–30k | 0.20, cap 1k–30k | Cryogenic, crosstalk, or decoding ceilings | Judgmental |
| Integration lag \(\bar{\Delta}_{\text{op}}\) | Outer: \(U(0.50, 2.50)\) yr | 1.50 yr (\(\pm 0.50\)) | Full-chip connectivity and real-time decoding | Judgmental |
| qLDPC hazard (from 2028) | Outer: \(U(0.00, 0.30)\)/yr, 2–5× cut | 0.12/yr, 2–5× cut | Pure 2D surface code to rapid qLDPC | Judgmental |
| Public \(L[1/2]\) validity \(p_{\text{valid}}\) | Outer: \(U(0.00, 0.10)\) | 0.05 | Historical failure of unrefereed ECDLP claims | Judgmental, base-rate informed |
| Classical spillover \(p_{\text{transfer}}\) | 10% (Jeffreys 0/4) / 16.7% (Laplace 0/4) / 30% (NIST uplift) | \(\text{Gamma}(2)\), \(\tau = 3.5 / 3.0 / 2.5\) yr | 0-for-4 weaker-curve record + Dec 30 <384-bit cutoff | Reference-class anchored; uplift judgmental |
| Exogenous `SHA-256` preimage | Outer: \(\text{LogUniform}(0.0001, 0.0020)\)/yr | 0.0004/yr | Illustrative black-swan line, kept separate | Judgmental |
| Gate-error decay \(\delta\) | Inner path: \(U[0.12, 0.24]\)/yr | same | Recent fidelity progress, unanchored over decades | Trend-informed judgment |
| Circuit compression \(\nu\) | Inner path: \(U[0.12, 0.28]\)/yr toward floors | same | Bounded closure above floors (2017–2026 slope −0.83/yr) | Trend-informed judgment |
| Fast-clock platform share \(w_{\text{fast}}\) | Fixed 0.60 in ensemble; swept 0.20–0.85 | 0.60 | Superconducting/photonic vs. ion/neutral-atom mix | Judgmental |

---

## Appendix B: Primary-Source Benchmark Register

### Table B1: Cryptanalytic, Quantum Resource, and Policy Benchmarks Through December 31, 2026

| Domain | Year | Primary Source & Identifier | Verification | Key Quantitative Result |
| --- | --- | --- | --- | --- |
| Classical ECDLP | 1997 | Shoup (EUROCRYPT 1997) | Peer-reviewed | Generic-group lower bound \(\Omega(\sqrt{q}) = \Omega(2^{128})\) at \(n = 256\). |
| Classical ECDLP | 1998–2001 | Wiener & Zuccherato (SAC 1998); Gallant, Lambert, Vanstone (*Math. Comp.* 2000; CRYPTO 2001) | Peer-reviewed | Order-6 automorphism on `secp256k1` lowers expected Pollard \(\rho\) to \(\sqrt{\pi q/12} \approx 2^{127.0}\) ops (model uses \(\sqrt{q/6} \approx 2^{126.7}\)). |
| Classical ECDLP (AI policy) | Dec 2–30, 2026 | ONCD/NSA/CISA (Dec 2, NSA `PP-26-4956`); Anthropic & OpenAI (Dec 5); Volz & Savage, *NYT* (Dec 7); ODNI/ONCD/NSA/CISA/NIST (Dec 30, CSRC timelines) | Official advisories & press reporting (details withheld) | Frontier models independently found classical weaknesses affecting ECC; labs pulled PQC migration to H1 2027; NIST deprecated prime-field curves <384 bits (P-256, Ed25519) immediately, disallowing new use after Dec 31, 2027. |
| Classical ECDLP (academic) | Dec 2026 | Zhang (`github.com/kzoacn/math`); Kiltz (Dec 16, Hexagon archive) | Unrefereed preprints | \(L_q[1/2, \sqrt{12}]\) (~\(2^{151.5}\) core) and \(L[1/2, 2]\) (~\(2^{87.5}\) core); Kiltz's raw open covers exceed \(2^{2267}\) and his abstract calls the attack impractical on `secp256k1` and P-256. |
| `SHA-256` | 2011–2013 | Mendel, Nad, Schläffer (ASIACRYPT 2011; EUROCRYPT 2013) | Peer-reviewed | 27–28 step practical / 31-step theoretical Std-IV collision; 38-step practical SFS collision. |
| `SHA-256` | 2024 | Li, Liu, Wang (EUROCRYPT 2024, `ePrint 2024/349`) | Peer-reviewed | Refined 31-step Std-IV collision and 39-step SFS collision via SAT/MILP search. |
| `SHA-256` | Nov 2026 | Goldzweig (`ePrint 2026/2913`) | Open-verified | Practical 38-step Std-IV collision via AI-assisted differential search; 26 Std-IV rounds unbroken. |
| `SHA-256` | Dec 2026 | Benisek & HashSmash (`arXiv:2612.35824`) | Open-verified | Practical 42-round SFS collision on one consumer GPU (community reached 45 SFS); 64-round Std-IV intact. |
| Quantum ECDLP | 2017 | Roetteler et al. (ASIACRYPT 2017, `arXiv:1706.06752`) | Peer-reviewed | \(\le 2{,}330\) logical qubits; ~\(1.26 \times 10^{11}\) simulated Toffolis at \(n = 256\). |
| Quantum ECDLP | 2020 | Häner et al. (PQCrypto 2020) | Peer-reviewed | \(\approx 2{,}124\) logical qubits and \(\approx 3.0 \times 10^9\) Toffoli gates using windowed modular arithmetic. |
| Quantum ECDLP | 2023 | Litinski (`arXiv:2306.08585`) | Open preprint | \(5.0 \times 10^7\) amortized Toffolis per key; ~6.9M physical qubits or ~10 min active-volume photonic. |
| Quantum ECDLP | Mar 2026 | Google Quantum AI, Stanford, Ethereum Foundation (`arXiv:2603.28846`, *PRX Quantum*) | Logical circuit ZK-verified; physical layout estimated | \(\le 1{,}200\) logical qubits with \(\le 90\text{M}\) Toffolis, or \(\le 1{,}450\) with \(\le 70\text{M}\); estimated <500,000 physical qubits at \(p \approx 10^{-3}\) via cultivation and yoked memory; 9–23 min fast-clock runtime. |
| Quantum ECDLP | Jul–Sep 2026 | Long et al. / `ECDSA.Fail` (`arXiv:2609.09582`) | Open-verified | 86.1% reduction in reversible point-addition spacetime \(S = Q \times T\) from 10.75B to 1.496B: 1,151 logical qubits and ~1.30M avg Toffolis; later 1.259B and 813-qubit variant. |
| Quantum `SHA-256` | 2017 | Chailloux, Naya-Plasencia, Schrottenloher (ASIACRYPT 2017) | Peer-reviewed | QRAM-free quantum collision takes \(O(2^{2n/5}) = O(2^{102.4})\) single-machine steps (\(O(2^{102.4} / M^{3/5})\) across \(M\) machines); Grover preimage stays \(O(2^{128})\). |

---

## References

1. Shoup, V. (1997). Lower bounds for discrete logarithms and related problems. *EUROCRYPT 1997*, LNCS 1233, 256–266.
2. Wiener, M. J., & Zuccherato, R. J. (1998). Faster attacks on elliptic curve cryptosystems. *SAC 1998*, LNCS 1556, 190–200.
3. Gallant, R. P., Lambert, R. J., & Vanstone, S. A. (2000, 2001). Improving the parallelized Pollard lambda search on anomalous binary curves (*Math. Comp.*, 69(232), 1699–1705); Faster point multiplication on elliptic curves with efficient endomorphisms (*CRYPTO 2001*, LNCS 2139, 190–200).
4. Jacobson, M. J., Koblitz, N., Silverman, J. H., Stein, A., & Teske, E. (2000). Analysis of the xedni calculus attack. *Journal of Cryptology*, 13(4), 399–422.
5. Semaev, I. (2004). Summation polynomials and the discrete logarithm problem on elliptic curves. `ePrint 2004/031`.
6. Mendel, F., Nad, T., & Schläffer, M. (2011, 2013). Finding SHA-2 characteristics (*ASIACRYPT 2011*); Improving local collisions: New attacks on reduced SHA-256 (*EUROCRYPT 2013*).
7. Chailloux, A., Naya-Plasencia, M., & Schrottenloher, A. (2017). An efficient quantum collision search algorithm and implications on symmetric cryptography. *ASIACRYPT 2017*, LNCS 10625, 211–240.
8. Roetteler, M., Naehrig, M., Svore, K. M., & Lauter, K. (2017). Quantum resource estimates for computing elliptic curve discrete logarithms. *ASIACRYPT 2017*, `arXiv:1706.06752`.
9. Barmes, M., et al. (2020). *Quantum computers and the Bitcoin blockchain*. Deloitte Risk Advisory.
10. Häner, T., Jaques, S., Naehrig, M., Roetteler, M., & Soeken, M. (2020). Improved quantum circuits for elliptic curve discrete logarithms. *PQCrypto 2020*, LNCS 12100, 425–444.
11. Litinski, D. (2023). How to compute a 256-bit elliptic curve private key with only 50 million Toffoli gates. `arXiv:2306.08585`.
12. Li, Y., Liu, F., & Wang, G. (2024). New records in collision attacks on SHA-2. *EUROCRYPT 2024*, `ePrint 2024/349`.
13. Milton, A., & Shikhelman, C. (2025). *Bitcoin and Quantum Computing*. Chaincode Labs.
14. Mosca, M., & Piani, M. *Quantum Threat Timeline Report*. Global Risk Institute.
15. Google Quantum AI, Stanford, & Ethereum Foundation (Mar 2026). Securing elliptic curve cryptocurrencies against quantum vulnerabilities: Resource estimates and mitigations. `arXiv:2603.28846` (*PRX Quantum*).
16. Long, J., et al. (Sep 2026). ECDSA.Fail: Open autoresearch for optimizing elliptic-curve point addition in Shor's algorithm. `arXiv:2609.09582`.
17. Goldzweig, O. (Nov 2026). A collision for 38-step SHA-256. `ePrint 2026/2913`.
18. ONCD, NSA, & CISA (Dec 2, 2026). *Joint Statement from ONCD, NSA, and CISA on Recent Advances in Cryptographic and Cybersecurity Capabilities* (`nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4034237/`), accompanied by NSA Cybersecurity Advisory `PP-26-4956` and a nine-company Joint Industry Statement.
19. Anthropic & OpenAI (Dec 5, 2026). *Joint Statement from Anthropic and OpenAI on Recent Advances in Cryptography* (`anthropic.com/news/joint-statement-from-anthropic-and-openai-on-recent-advances-in-cryptography`; `openai.com/index/joint-statement-from-anthropic-and-openai-on-recent-advances-in-cryptography`).
20. Zhang, K. (Dec 2026). Elliptic curve discrete logarithms in \(L[1/2]\) time. Unrefereed preprint (`github.com/kzoacn/math`, Hexagon archive).
21. Kiltz, E. (Dec 16, 2026). Elliptic curve discrete logarithms in \(L[1/2, 2]\) time. Unrefereed preprint (Hexagon archive).
22. Benisek, J., & HashSmash Research Collective (Dec 2026). A semi-free-start collision for 42-round SHA-256. `arXiv:2612.35824` (`Layr-Labs/hash-smash-pareto`).
23. Volz, D., & Savage, C. (Dec 7, 2026). A.I. May Threaten Vital Tool for Digital Security, N.S.A. Fears. *The New York Times*.
24. ODNI, ONCD, NSA, CISA, & NIST (Dec 30, 2026). *USG Follow-Up Joint Statement on Post-Quantum Cryptography* (`nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4687735/usg-follow-up-joint-statement-on-post-quantum-cryptography/`) and NIST CSRC *Cryptographic Algorithm Transition Timelines* (`csrc.nist.gov/projects/cryptographic-algorithm-transition-timelines`, superseding SP 800-131A and NIST IR 8547).
