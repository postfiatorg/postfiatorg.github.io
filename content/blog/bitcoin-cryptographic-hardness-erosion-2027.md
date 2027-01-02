---
title: "Computational Hardness Erosion in Bitcoin's Core Cryptographic Primitives: A January 2027 Analysis"
date: 2027-01-02T00:00:00Z
draft: false
math: true
summary: "Polymarket prices a 2027 quantum break of Bitcoin at 10–15%, across a roughly 160× to 1,100× physical-qubit gap against public error-corrected hardware. Beyond 2030, historical scaling data leave wide uncertainty—smooth trends stay near 10% by 2040, while prior-sensitivity bands span 31%–75%."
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

## Abstract

Polymarket prices a quantum break of Bitcoin during 2027 at 10–15%. Comparing current Shor resource estimates against the largest public error-corrected demonstration (~560 physical qubits) reveals a physical-qubit gap of roughly 160× to 1,100×, depending on architectural efficiency, gate error, and treating public demonstrations as supply. Even under aggressive smooth scaling with zero stalls or lag, justifying a 15% probability in 2027 requires 27× to 350× more starting hardware than publicly demonstrated. Our within-model 2027 probability sits below 0.1%, though risks outside public hardware—such as undisclosed state breakthroughs or model misspecification—remain unmodeled.

Beyond 2030, historical hardware data cannot pin down break probabilities. Pooling all nine published error-correction milestones across three vendors leaves nearly an 8× uncertainty range in 2040 supply from statistical sampling error alone, before any architectural uncertainty. Smooth trend extrapolation stays near 10% for exposed `secp256k1` keys by 2040, whereas our 200-world prior-sensitivity band spans 31%–75% by 2040—a spread governed by judgmental priors that 2027–2030 hardware milestones will narrow.

Generic quantum attacks on `SHA-256` and 160-bit `HASH160` remain non-viable through 2045 under multi-million-year or \(10^8\times\) clock-rate barriers. Exposed `secp256k1` public keys (~4M+ BTC on-chain) are Bitcoin's dominant cryptographic risk, and active holders can eliminate offline key exposure today—without a consensus change—by moving exposed coins to unspent hash-committed outputs.

---

## 1. The 2027 Verdict: Hardware Gap and Boundary Check

A quantum break of Bitcoin during 2027 is implausible on public hardware. This section establishes that conclusion in two ways: a static comparison of required versus demonstrated qubits, and a backward inversion asking what starting hardware a 15% market price would require.

This analysis evaluates when Bitcoin's two core primitives—the `secp256k1` elliptic-curve discrete logarithm and 64-round `SHA-256`—could face practical compromise. No prediction-market price enters parameter calibration. Table 1 defines the six technical terms used throughout.

### Table 1: Key Terms

| Term | Plain-language meaning |
| --- | --- |
| **Below-threshold QEC** | Quantum error correction where physical gate error \(p\) sits below code threshold \(p_{\text{th}}\), so larger code distance \(d\) exponentially suppresses logical errors. |
| **Magic-state cultivation** | A compact fault-tolerant technique (used in Google's March 2026 resource estimate) that prepares high-fidelity non-Clifford states with far fewer physical qubits than standard distillation factories. |
| **Yoked memory** | Secondary error checks wrapped across idle logical qubits, reducing the code distance needed for idle data. |
| **qLDPC codes** | Quantum low-density parity-check codes encoding multiple logical qubits per block, cutting physical overhead roughly 2×–5× relative to 2D surface codes at the cost of non-local connectivity. |
| **Semi-free-start (SFS) collision** | A reduced-round hash collision where the attacker chooses an arbitrary shared starting chaining value instead of NIST's fixed initial value (Std-IV); strictly weaker than a Std-IV break. |
| **Common Random Numbers (CRN)** | Reusing identical random draws across paired simulation runs so differences reflect parameter changes rather than Monte Carlo sampling noise. |

### 1.1 Contract Scope and the Point-in-Time 2027 Gap

**What the contract requires.** Polymarket's `"Will a quantum computer break Bitcoin by [Date]?"` markets traded near 10–15% for December 31, 2027 as of January 2, 2027. Resolution to YES requires six conditions by 11:59 PM ET on the deadline: a real mainnet Bitcoin address whose public key is already revealed on-chain; standard `secp256k1` ECDSA cryptography; reasonable evidence that the demonstrator does not control the address; key derivation via a quantum algorithm providing computational advantage (such as Shor's algorithm); proof of validity via a signed mainnet transaction or credible independent reproduction; and broad acceptance by the cryptographic community. Classical breaks, side-channel leaks, wallet bugs, and theoretical papers do not resolve YES.

**The static gap.** January 2027 Shor resource estimates require roughly **160× to 1,100×** more physical qubits than the largest public error-corrected demonstration. This check uses no growth or discontinuity priors and rests on three explicit assumptions.

1. **Architectural efficiency.** An unoptimized, uniform-distance 2D surface code must satisfy
   $$0.1\,(p / p_{\text{th}})^{(d+1)/2} \le 0.1 / (2 Q T), \qquad p_{\text{th}} = 0.01.$$
   Google Quantum AI, Stanford, and the Ethereum Foundation (March 2026, `arXiv:2603.28846`) estimate Shor's algorithm at \(Q = 1{,}200\) logical qubits, \(T = 9\times 10^7\) Toffolis, and physical gate error \(p = 10^{-3}\). That yields code distance \(d = 23\) and about 1.65M physical qubits (including 30% magic-state factory overhead). Applying an efficiency factor \(\eta_{\text{arch}} = 0.28\)—representing magic-state cultivation and yoked memory—reproduces Google's footprint at roughly **460,000 physical qubits**. Adding immediate 2×–5× qLDPC compression lowers it to roughly **90,000–230,000 physical qubits**.

2. **Circuit and physical gate error.** The open-verified `ECDSA.Fail` benchmark (Long et al., July–September 2026, `arXiv:2609.09582`) narrows reversible `secp256k1` point addition to 1,151 logical qubits and 1.30M average Toffolis. Across roughly 35 windowed Shor additions, this gives \(T_0 \approx 4.5\times 10^7\) full-circuit Toffolis:
   - Google anchor (\(Q = 1{,}200\), \(T = 9\times 10^7\), \(p = 10^{-3}\), \(d = 23\)): ~460,000 physical qubits.
   - `ECDSA.Fail` at \(p = 10^{-3}\) (\(Q = 1{,}151\), \(T = 4.5\times 10^7\), \(d = 23\)): ~443,000 physical qubits.
   - `ECDSA.Fail` at our conservative January 2027 baseline (\(p_0 = 1.5\times 10^{-3}\), \(d = 27\)): **~610,000 physical qubits**.
   All forward simulations in Section 3 use the third convention; Google's anchor serves solely to calibrate \(\eta_{\text{arch}}\).

3. **Supply proxy.** Dividing each footprint by ~560 physical qubits—QuEra's neutral-atom qLDPC demonstration, the largest public QEC-validated array—makes the static ratio as favorable to a 2027 break as public hardware allows. (Section 3's forward simulator instead starts at median \(N_0 = 300\) qubits, representing typical demonstrated hardware across the three vendors—105, 137, and 560 qubits have geometric mean 200, plus modest headroom.) Against 560 qubits, the January 2027 gap is **~160× to ~400×** with immediate qLDPC (90k–230k qubits), **~800×** at \(p = 10^{-3}\) (443k–460k qubits), and **~1,100×** at our conservative baseline (610k qubits). Public vendor roadmaps likewise fall short until the early 2030s: IBM's 2029 *Starling* targets ~200 logical qubits, roughly 6× below Shor's width.

### 1.2 Backward Inversion of a 15% 2027 Price

Justifying a 15% break probability in 2027 requires starting hardware 27× to 350× beyond QuEra's demonstration. Table 2 derives this by inverting our smooth-growth simulator (with stalls, integration lag, and hardware jumps turned off) across 25,000 paths per setting. Each cell reports the January 2027 median starting supply \(N_0\) needed for a ~15% quantum break by December 31, 2027 across lognormal uncertainty spreads \(\sigma \in \{0.25, 0.50, 1.00\}\).

Even at \(\sigma = 1.00\)—where the 95th percentile sits about 27× above the 5th—baseline cultivated surface codes require a starting median of **101,000 qubits** (~180× QuEra). Even the most aggressive regime (instant January 2027 qLDPC, \(p_0 = 10^{-3}\), and 1-year doubling) still requires **15,000 qubits** (~27× QuEra).

### Table 2: Starting January 2027 Median \(N_0\) Required for a ~15% End-2027 Quantum Break (25,000 Paths Each)

| Smooth-growth regime (zero stall, lag, or jumps) | \(\sigma = 0.25\) | \(\sigma = 0.50\) | \(\sigma = 1.00\) | Realized qubits at break (vs. realized requirement) |
| --- | ---: | ---: | ---: | ---: |
| Q1: baseline cultivated SC (\(p_0 = 1.5\times 10^{-3}\), \(T_{\text{double}} = 1.85\) yr, no 2027 qLDPC) | ~198,000 (~350×) | ~163,000 (~290×) | ~101,000 (~180×) | 413k–547k qubits (req. 369k–464k) |
| Q2: aggressive (\(p_0 = 10^{-3}\), \(T_{\text{double}} = 1.0\) yr, instant Jan 2027 qLDPC) | ~27,000 (~49×) | ~23,000 (~42×) | ~15,000 (~27×) | 79k–108k qubits (req. 68k–85k) |

*Note: Ratios divide required median \(N_0\) by QuEra's ~560q demonstration. Realized Q1 requirements (369k–464k) sit below the 610k static baseline because breaking trajectories draw lower initial gate error and gain one year of 2027 error decay.*

### 1.3 Non-Quantum Walls, Model Misspecification, and Market Frictions

- **Non-quantum channels** do not qualify under Polymarket's quantum-only rules and face comparable 12-month walls anyway. Under Kiltz's unrefereed December 2026 classical \(L[1/2, 2]\) preprint (\(c = 2.0\)), cost is 87.5 bits even at zero polynomial overhead, making \(2^{80}\) feasibility impossible without a smaller constant; reaching 15% classically in 2027 requires proof survival (\(p_{\text{valid}} = 0.35\)), cutting \(c\) to 1.45–1.65, and collapsing overhead \(\beta_0\) from ~50 bits to under 20 bits within 12 months. For `SHA-256`, crossing the 26 unbroken standard-IV rounds with 15% probability under a constant-rate Poisson process requires \(\lambda \ge 20.8\) rounds/yr—about 76× the 2013–2024 plateau (0.27 r/yr) and 6× even the 2024–2026 jump pace (~3.5 r/yr).
- **Model-misspecification caveat.** Our <0.1% 2027 probability is strictly a *within-model* figure conditioned on public hardware demonstrations and known Shor circuits. When a model disagrees with a live prediction market by more than 100×, unmodeled risks—such as an undisclosed state hardware program orders of magnitude ahead of public arrays, an unanticipated non-Shor quantum shortcut, or an abrupt algorithmic collapse—prevent treating total real-world 2027 probability as literally zero.
- **Market frictions.** Without order-book data we cannot prove why YES shares trade near 10–15¢ across this gap, though longshot bias, resolution-wording ambiguity, and capital lock-up (buying NO at 85–90¢ yields ~11–18% gross annual return against unhedged tail and platform risk) are obvious candidates.

---

## 2. Primary-Source Benchmarks, Hardware Data, and Exact Bounds

Table 3 compiles the cryptanalytic and quantum resource benchmarks through December 31, 2026. Several 2026 entries are open-verified or unrefereed claims that readers cannot verify in peer-reviewed journals; Section 3 isolates all post-2024 results in a "Pre-2025 Peer-Reviewed Only" counterfactual.

### Table 3: Primary-Source Cryptanalytic and Quantum Resource Benchmarks

| Domain | Year | Primary Source & Identifier | Verification | Key Quantitative Result |
| --- | --- | --- | --- | --- |
| Classical ECDLP | 1997 | Shoup (EUROCRYPT 1997) | Peer-reviewed | Generic-group ECDLP lower bound \(\Omega(\sqrt{q}) = \Omega(2^{128})\) at \(n = 256\). |
| Classical ECDLP | 1998–2001 | Wiener & Zuccherato (SAC 1998); Gallant, Lambert, Vanstone (*Math. Comp.* 2000; CRYPTO 2001) | Peer-reviewed | Order-6 automorphism on `secp256k1` lowers expected Pollard-\(\rho\) work to \(\sqrt{\pi q/12} \approx 2^{127.03}\) group operations (birthday factor \(\sqrt{\pi/2}\)). Our model uses the simpler \(\sqrt{q/6} \approx 2^{126.71}\) threshold. |
| Classical ECDLP | Dec 2026 | Zhang (`github.com/kzoacn/math`, Hexagon archive) | Unrefereed preprint | AI-assisted deterministic \(L_q[1/2, \sqrt{12}]\) proposal via elliptic nets and theta functions; \(\approx 2^{151.5}\) ops at \(n = 256\); unverified. |
| Classical ECDLP | Dec 2026 | Kiltz (Hexagon archive) | Unrefereed preprint | Tightens Zhang's constant from \(\sqrt{12} \approx 3.464\) to \(c = 2.0\); asymptotic core \(\approx 2^{87.47}\) before polynomial overhead \(2^\beta\); unverified. |
| `SHA-256` | 2011–2013 | Mendel, Nad, Schläffer (ASIACRYPT 2011; EUROCRYPT 2013) | Peer-reviewed | 27–28 step practical and 31-step theoretical Std-IV collision; 38-step practical SFS collision. |
| `SHA-256` | 2024 | Li, Liu, Wang (EUROCRYPT 2024, `ePrint 2024/349`) | Peer-reviewed | Refined 31-step Std-IV collision and 39-step SFS collision via SAT/MILP search. |
| `SHA-256` | Nov 2026 | Goldzweig (`ePrint 2026/2913`) | Open-verified | Practical 38-step standard-IV collision via AI-assisted differential search; 26 standard-IV rounds remain unbroken. |
| `SHA-256` | Dec 2026 | Benisek & HashSmash (`arXiv:2612.35824`) | Open-verified | Practical 42-round SFS collision on one consumer GPU; community boards reached 45 SFS; 64-round Std-IV intact. |
| Quantum ECDLP | 2017 | Roetteler et al. (ASIACRYPT 2017, `arXiv:1706.06752`) | Peer-reviewed | \(\le 2{,}330\) logical qubits; \(448 n^3 \log_2 n + 4090 n^3\) Toffoli scaling (~\(1.26 \times 10^{11}\) simulated Toffolis at \(n = 256\)). |
| Quantum ECDLP | 2020 | Häner et al. (PQCrypto 2020) | Peer-reviewed | \(\approx 2{,}124\) logical qubits and \(\approx 3.0 \times 10^9\) Toffoli gates using windowed modular arithmetic. |
| Quantum ECDLP | 2023 | Litinski (`arXiv:2306.08585`) | Open preprint | \(5.0 \times 10^7\) amortized Toffolis per key; ~6.9M baseline physical qubits or ~10 min on active-volume photonic hardware. |
| Quantum ECDLP | Mar 2026 | Google Quantum AI, Stanford, Ethereum Foundation (`arXiv:2603.28846`, *PRX Quantum*) | Logical circuit ZK-verified; physical layout estimated | \(\le 1{,}200\) logical qubits with \(\le 90\text{M}\) Toffolis, or \(\le 1{,}450\) with \(\le 70\text{M}\) (SP1/Groth16 proof); estimated <500,000 physical qubits at \(p \approx 10^{-3}\) via cultivation and yoked memory; 9–23 min fast-clock runtime. |
| Quantum ECDLP | Jul–Sep 2026 | Long et al. / `ECDSA.Fail` (`arXiv:2609.09582`) | Open-verified | 86.1% reduction in reversible point-addition spacetime \(S = Q \times T\) from 10.75B to 1.496B: 1,151 logical qubits and 1,299,453 avg Toffolis; later 1.259B and 813-qubit variant. |
| Quantum `SHA-256` | 2017 | Chailloux, Naya-Plasencia, Schrottenloher (ASIACRYPT 2017) | Peer-reviewed | QRAM-free quantum collision takes \(O(2^{2n/5}) = O(2^{102.4})\) single-machine steps and \(O(2^{102.4} / M^{3/5})\) across \(M\) machines; Grover preimage stays \(O(2^{128})\). |

### 2.1 QEC Hardware Data, Statistical Uncertainty, and Vendor Roadmaps

Raw noisy processors have passed 1,000 qubits—IBM Condor (1,121), Atom Computing (1,180), and neutral-atom traps up to 6,100 atoms—but none sustains universal below-threshold fault-tolerant gates across the full array. Table 4 compiles the published QEC demonstrations across three modalities and computes exact ordinary-least-squares (OLS) 95% confidence intervals on each doubling time.

### Table 4: Published QEC Hardware Series and Exact OLS Doubling-Time Uncertainty

| Platform | Published QEC milestones | Fitted doubling time (95% CI) | Implied 2040 supply from 300q |
| --- | --- | ---: | ---: |
| Superconducting (Google, 3 pts, df = 1) | Sycamore 21q (2021.5); Sycamore 49q \(d = 5\) (2023.1); Willow 105q \(d = 7\) (2024.9) | 1.47 yr (0.81–8.18 yr) | 900 – 21.5M qubits |
| Trapped-ion QCCD (Quantinuum, 4 pts, df = 2) | H2-1 32q (2023.4); 56q (2024.4); Helios 98q / 48L (2025.8); 137q \(d = 7\) color code (2026.8) | 1.64 yr (1.24–2.40 yr) | 12.8k – 427k qubits |
| Neutral atoms (Harvard / QuEra, 2 pts, df = 0) | 280q / 48L (2023.9); ~560q / 96L qLDPC (2026.2) | 2.30 yr (no finite CI) | — |
| **Pooled fixed-effects (9 pts, df = 5)** | **Common log-slope across all three vendor intercepts** | **1.65 yr (1.39–2.03 yr)** | **25.5k – 199k qubits (7.8×)** |

Table 4 quantifies how weakly historical hardware data constrain 2040. Even pooling all nine data points with vendor fixed effects leaves nearly an **8× range** in 2040 supply from sampling error alone—before accounting for starting-supply uncertainty, architectural differences across surface/color/qLDPC codes, discrete jumps, or scaling stalls. Individual vendor fits span 33× (Quantinuum) to over 20,000× (Google, with one degree of freedom).

**Vendor logical-qubit roadmaps and deterministic slip dates.** Public vendor schedules project faster logical-qubit scaling than past demonstrations. Quantinuum targets hundreds of logical qubits in *Apollo* (2029–2030); QuEra targets 256 logical qubits at \(10^{-6}\) error in *Libra* (2028) and 1,000+ in 2029 (five orders of magnitude above the \(\sim 10^{-11}\) logical error needed for \(\sim 10^8\) Shor Toffolis); Google's Milestone 6 targets 1M physical / 1,000 logical qubits by decade's end, with Milestones 3–5 ahead.

IBM's roadmap gives a checkable logical-qubit yardstick: *Starling* targets ~200 logical qubits (~100M gates, qLDPC) in 2029, and *Blue Jay* targets ~2,000 logical qubits (~1B gates) in 2033+. Log-linear interpolation crosses Shor's 1,151 logical qubits at **2032.5** (\(L = 5.54\) years from January 2027), assuming fault-tolerant non-Clifford fidelity reaches \(\lesssim 10^{-10}\). Applying empirical roadmap slip multipliers—from near-schedule (~1.0×–1.2× for Quantinuum *Helios*) to roughly 1.5×–2.5× overruns (PsiQuantum's shift from ~2025 to 2027–2029; Google's 2021 1M-qubit-by-2029 target)—maps delivery directly onto calendar windows (adding 1.5–3 years for non-Clifford fidelity and operational integration):
- **1.0× (on-time):** logical crossover **2032.5** → operational window **2034–2036**.
- **1.5× slip:** logical crossover **2035.3** → operational window **2037–2038**.
- **2.0× slip:** logical crossover **2038.1** → operational window **2040–2041**.
- **2.5× slip:** logical crossover **2040.9** → operational window **2042–2044**.

### 2.2 Exact Bounds for Classical ECDLP, `SHA-256`, and `HASH160`

**Classical ECDLP.** No verified classical attack on `secp256k1` beats Pollard \(\rho\) with the order-6 automorphism at \(\sqrt{\pi q/12} \approx 2^{127.03}\) expected group operations. Across 41 years since Koblitz and Miller (1985), earlier prime-field algebraic proposals failed: Silverman's 1998 *xedni calculus* suffers exponential height blowup during point lifting (Jacobson et al., *J. Cryptology* 2000), and Semaev's 2004 summation polynomials hit exponential Gröbner-basis complexity.

Even if the December 2026 \(L[1/2]\) preprints survive audit, at \(n = 256\) each unit of \(c\) contributes \(\sqrt{\ln(2^{256})\ln\ln(2^{256})}/\ln 2 \approx 43.73\) bits: Zhang's \(c = \sqrt{12}\) exceeds \(2^{151}\) operations, and Kiltz's \(c = 2.0\) sits between \(2^{87}\) and \(2^{88}\) before polynomial overhead. Reaching \(2^{80}\) requires \(\beta + 43.73 c \le 80\), demanding \(c < 1.83\) at \(\beta = 0\) and \(c < 1.03\) at \(\beta = 35\) (Figure 1). Under a black-box Jeffreys \(\text{Beta}(0.5, 0.5)\) prior, 41 failure-free years give a 1.2%/yr posterior mean (4.5%/yr 95% upper bound)—roughly 6× above our structural classical surprise hazard of 0.2%/yr.

![Figure 1: Classical ECDLP Generic Pollard-rho vs. L[1/2, c] Across Bit-Lengths](/blog/bitcoin-hardness-2027-ecdlp-cost-vs-bits.svg)

**Classical `SHA-256`.** After Goldzweig's 38-step collision (`ePrint 2026/2913`), 26 of 64 standard-IV rounds remain unbroken, where the \(\sigma_0, \sigma_1\) message schedule compounds nonlinear carry constraints (Figure 2). Because past Merkle–Damgård collapses (MD5, SHA-1) arrived as sudden structural breaks rather than steady round-by-round climbs, we do not extrapolate full-round collision odds from reduced-round progress. Under a black-box Jeffreys prior, 25 failure-free years give a 1.9%/yr posterior mean (7.3%/yr 95% upper bound)—roughly 48× above our reference exogenous preimage line (0.04%/yr), because black-box survival ignores 26 unbroken rounds and zero practical preimages across MD5, SHA-1, and SHA-2.

![Figure 2: SHA-256 Empirical Reduced-Round Collision Record (2008-2026)](/blog/bitcoin-hardness-2027-sha256-margins.svg)

**Quantum `SHA-256` and `HASH160`.** Generic quantum hash attacks fail even under an intentionally extreme speed assumption. The first three bounds below assume \(10^7\) logical oracle calls per second per machine—a physics-generous upper bound six to seven orders of magnitude faster than the fault-tolerant surface-code rate derived in the mining bound:

- **`SHA-256` Grover preimage (256-bit, \(O(2^{128})\)):** Across \(10^6\) parallel machines, \(\frac{\pi}{4} 2^{128} / (\sqrt{10^6}\cdot 10^7)\) seconds takes about \(8.5 \times 10^{20}\) years.
- **`HASH160` Grover preimage (160-bit `RIPEMD-160(SHA-256(pk))`, \(O(2^{80})\)):** Protects unspent `P2PKH` and `P2WPKH` outputs. Across \(10^6\) parallel machines, \(\frac{\pi}{4} 2^{80} / (\sqrt{10^6}\cdot 10^7)\) seconds still takes about **3.0 million years**. (`P2WSH` and `P2TR` script commitments use full 256-bit `SHA-256`.)
- **QRAM-free CNS collision search on `SHA-256`:** Takes \(2.1 \times 10^{16}\) years on one machine, \(5.3 \times 10^{12}\) years across \(10^6\) machines under \(M^{3/5}\) parallel scaling, and \(2.1 \times 10^{10}\) years even under idealized linear speedup.
- **Grover mining:** Matching \(6\times 10^{23}\) double-`SHA-256` hashes per 600-second block (~1,000 EH/s) requires \(\frac{\pi}{4}\sqrt{6\times 10^{23}} \approx 6.08\times 10^{11}\) sequential logical oracle calls per block, demanding a **1.01 GHz** logical clock. By contrast, a reversible double-`SHA-256` oracle requires roughly \(5\times 10^4\text{–}10^5\) sequential Toffoli layers; at surface-code distance \(d \approx 20\) and a \(1\ \mu\text{s}\) cycle (\(20\ \mu\text{s}\) per logical layer), one oracle call takes roughly 1–2 seconds (**0.5–1 Hz**, or at most ~10 Hz even with a 10× depth reduction)—a clock deficit of at least **\(10^8\times\)**.

We therefore model generic quantum hash attacks as zero through 2045 for convenience, rather than claiming a literal probability of zero.

---

## 3. Beyond 2030: How the Simulator Works, Crossovers, and Observables

To explore post-2030 timelines, we build a quarterly supply-versus-demand simulator (full equations in Appendix A). Each trajectory runs from January 2027 to January 2046 and tracks two quantities:

- **Demand:** the physical qubits required to execute Shor's algorithm on `secp256k1` (\(Q_0 = 1{,}151\), \(T_0 = 4.5 \times 10^7\), \(p_0 = 1.5 \times 10^{-3}\)). Demand falls over time as gate error improves, circuits compress toward arithmetic floors, and code efficiency improves (via Google's published magic-state cultivation factor and a probabilistic switch to qLDPC codes from 2028).
- **Supply:** available below-threshold physical qubits, starting from median \(N_0 = 300\) and doubling exponentially with noise, augmented by occasional 3×–8× discrete hardware jumps and bounded by a scaling-stall probability that caps arrays at 1,000–30,000 qubits. An operational break occurs after supply crosses demand, plus a 0.5–2.5 year integration lag.

We evaluate this simulator in two ways. First, a **reference scenario** (25,000 simulated paths) fixes the priors at central values calibrated to Google's March 2026 layout (62% static-key risk by 2040). Second, a **200-world prior-sensitivity ensemble** (200 outer parameter draws × 1,000 paths each = 200,000 trajectories) varies all ten scenario-level priors simultaneously to show how wide the outcome range remains across plausible beliefs.

### 3.1 Pocket-Calculator Checks: Why Smooth Scaling Stays Low Before 2040

Before reading the Monte Carlo outputs, a pocket calculator reproduces the underlying crossover physics at median parameters (\(N_0 = 300\), \(T_{\text{double}} = 1.85\) yr, gate-error decay \(\delta = 0.18\)/yr, circuit compression \(\nu = 0.20\)/yr, 30% factory overhead, 1.5 yr lag):

- **Frozen unoptimized 2D surface code (\(d = 27\)):** Demand is \(1.30 \times 2 \times 27^2 \times 1{,}151 \approx 2.18\text{M}\) physical qubits. Smooth doubling crosses at \(2027 + 1.85 \log_2(2.18\text{M}/300) \approx 2050.7\), or **2052** after the 1.5-year lag.
- **Year 2035 (\(t = 8\)):** Smooth supply reaches \(300 \cdot 2^{8/1.85} \approx 6{,}000\) qubits. Gate error improves to \(p = 3.55\times 10^{-4}\) (\(d = 15\)) and circuits compress to \(Q \approx 819, T \approx 20.3\text{M}\), requiring ~479k unoptimized, ~134k cultivated (\(\times 0.28\)), or ~38k with 3.5× qLDPC—still 6× to 80× above median supply.
- **Year 2040 (\(t = 13\)):** Smooth supply reaches ~39,100 qubits, while \(p = 1.44\times 10^{-4}\) (\(d = 11\)) and \(Q \approx 766, T \approx 16.3\text{M}\) cut demand to ~241k unoptimized, ~67k cultivated, and **~19k** cultivated + 3.5× qLDPC. Smooth supply therefore crosses cultivated + qLDPC just before 2040 (43% by end-2040 after lag and 20% stall) and cultivated-only near 2042 (25% by 2040, 61% by 2045).

### 3.2 Prior-Sensitivity Bands vs. Anchored Baselines

Table 5 places our 200-world prior-sensitivity band alongside the stripped baselines, our labeled illustrative reference point (62% by 2040), and the post-2024 quarantine counterfactual.

### Table 5: Static-Key `secp256k1` Break Probability by End of Year

| Scenario | 2027 | 2035 | 2040 | 2045 | Basis |
| --- | ---: | ---: | ---: | ---: | --- |
| **200-world prior-sensitivity band (10th–90th)** | **<0.1%** | **2%–34%** | **31%–75%** | **60%–86%** | **Joint prior sensitivity** |
| Frozen technology (doubling only; unoptimized 2D SC) | <0.1% | <0.1% | 2% | 14% | Anchored (Table 4 fits) |
| Trend-extrapolated (+ error decay, circuit compression) | <0.1% | 0.1% | 10% | 43% | Trend-informed judgment |
| Trend + published cultivation (no qLDPC or jumps) | <0.1% | 0.7% | 25% | 61% | Published unreproduced layout |
| Reference scenario (illustrative point) | <0.1% | 15% | 62% | 81% | Mostly judgmental priors |
| Pre-2025 Peer-Reviewed Only counterfactual | <0.1% | 3% | 39% | 71% | Strips all post-2024 claims |

*Note: Mempool (<10 min) risk across the 200-world ensemble spans 1%–18% (2035), 16%–44% (2040), and 34%–51% (2045) at baseline clock weight \(w_{\text{fast}} = 0.60\). Classical `secp256k1` (\(\le 2^{80}\)) stays within 0.2%–1.1% by 2045, and exogenous `SHA-256` preimage stays within 0.2%–2.7%. End-2030 stays \(\le 0.4\%\) at the ensemble 90th percentile.*

The 62% reference is an illustrative point inside a wide prior-driven band. Smooth demonstration scaling stays at 2%–10% by 2040 (25% with cultivation). Reaching the higher decade-scale figures reported in expert surveys—such as the Global Risk Institute's 28%–49% over 10 years and 51%–70% over 15 years (our 2036 and 2041 ensemble bands span 4%–45% and 38%–78%)—requires discrete architectural breakthroughs (qLDPC and hardware jumps) or near-schedule vendor roadmaps (Section 2.1). By 2045, the ensemble band (60%–86%) largely restates \(1 - p_{\text{stall}}\).

![Figure 3: End-of-Year Cumulative Probability Distributions (2027-2045)](/blog/bitcoin-hardness-2027-ecdlp-cdfs.svg)

### 3.3 Five Decisive Drivers, Control Checks, and 2027–2030 Observables

Table 6 maps each decisive unknown onto single-factor perturbations around the reference scenario (CRN, 25,000 paths each) and names the 2027–2030 observable that will narrow the band.

### Table 6: Five Decisive Simulator Drivers and 2027–2030 Observables (vs. Reference: 15% in 2035, 62% in 2040)

| Driver | Alternative setting tested | End-2035 | End-2040 | Observable (2027–2030) that pins it down |
| --- | --- | ---: | ---: | --- |
| **1. Starting supply (\(N_0\))** | High initial supply (2,000q vs. 300q) | 42% | 78% | Multi-vendor QEC arrays reaching \(\ge 100\) logical qubits at \(d \ge 11\) before 2029. |
| **2. Hardware jumps (\(h_{\text{jump}}\))** | Zero jumps & zero covert (0/yr vs. 0.08/yr) | 3% | 43% | Modular interconnects or >3× below-threshold array jumps by 2029. |
| **3. Code efficiency (cultiv. & qLDPC)** | Unoptimized 2D SC (no cultiv./qLDPC) vs. early qLDPC (\(h = 0.30\)) | 3% / 21% | 32% / 70% | Independent open reproduction of Google's <500k layout; below-\(10^{-6}\) logical qLDPC demos. |
| **4. Scaling stalls (\(p_{\text{stall}}\)) & lag** | High 40% stall vs. zero stall & zero lag | 11% / 38% | 48% / 87% | Cryogenic, crosstalk, and real-time decoding yield above 1,000 below-threshold qubits. |
| **5. Doubling pace (\(T_{\text{double}}\))** | Slow (2.60 yr) vs. fast (1.35 yr) | 7% / 29% | 44% / 75% | On-time vs. slipped delivery of IBM *Starling* (2029), QuEra *Libra* (2028), and Quantinuum *Apollo* (2029–2030). |

*Note: Row 4's stall toggle shifts 2045 from 65% to 99%. Other 2040 sensitivities (Figure 4): frozen gate error (\(\delta = 0\)) gives 40%, frozen circuit compression (\(\nu = 0\)) gives 55%, removing cultivation alone gives 44%, and removing qLDPC alone gives 49%. Across the 200 ensemble worlds, Spearman rank correlations show \(N_0\) (+0.62) and \(h_{\text{jump}}\) (+0.53) dominate 2035 (classical \(p_{\text{valid}}\) has \(|\rho| < 0.05\)), while \(p_{\text{stall}}\) (−0.66) dominates 2045.*

Two focused control checks complete the sensitivity picture:

- **Post-2024 quarantine:** Stripping all post-2024 claims (`Pre-2025 Peer-Reviewed Only`, Table 5) drops 2040 from 62% to 39% (3% in 2035, 71% in 2045). Varying classical \(L[1/2]\) validity from 0% to 25% moves 2040 by less than one percentage point, showing that Shor compilation and surface-code cultivation—not unrefereed classical preprints—account for the 23-point shift within the model. A verified classical break would matter only if an audit establishes \(\beta + 43.73 c \le 80\) (e.g., \(c < 1.03\) at \(\beta = 35\)).
- **Fast- vs. slow-clock platform mix (\(w_{\text{fast}}\)):** Mempool risk tracks whether fast superconducting (~1 \(\mu\)s cycle) or slower ion/neutral-atom (~0.5 ms cycle) hardware scales first. Sweeping \(w_{\text{fast}}\) leaves 2040 static-key risk fixed at 62% while moving 10-minute mempool risk nearly linearly: 12% at \(w_{\text{fast}} = 20\%\) (ratio 0.19), 24% at 40% (0.38), 36% at 60% (0.57), and 50% at 85% (0.81).

![Figure 4: Sensitivity Analysis: End-of-2040 secp256k1 Break Probability](/blog/bitcoin-hardness-2027-sensitivity-2040.svg)

---

## 4. Bitcoin Exposure Tiers and Practical Operational Implications

Exposed `secp256k1` public keys are Bitcoin's dominant cryptographic risk, and active holders can eliminate offline key exposure today without any consensus change.

### 4.1 Exposure Tiers and On-Chain Scale

- **Tier 1 — Exposed-pubkey UTXOs (`P2PK`, reused `P2PKH`/`P2WPKH`, Taproot `P2TR` key-path):** Exposed offline to static-key ECDLP (within-model risk <0.1% in 2027; 31%–75% by 2040 across our prior-sensitivity ensemble, or mid-2030s if IBM *Blue Jay* ships near schedule). Empirical on-chain audits by Deloitte (2020) measured over 4 million BTC (~25% of supply at the time) in exposed-key addresses, including roughly 1.7–1.8M BTC in legacy `P2PK` outputs (many dormant or lost from 2009–2010 coinbases). More recent analysis by Chaincode Labs (Milton & Shikhelman, 2025) places quantum-vulnerable supply broadly at 20%–50% of circulating BTC (~4M–10M BTC depending on definitions, incorporating institutional address reuse and Taproot key-path outputs).
- **Tier 2 — Single-use hash-committed UTXOs (`P2PKH`, `P2WPKH`):** Shielded offline by 160-bit `HASH160` (~3.0 million years under aggressive Grover assumptions) until spend time. Vulnerability exists only during the 10-minute broadcast window, where conditional break risk tracks \(w_{\text{fast}}\) (0.19× to 0.81× of static-key risk across \(w_{\text{fast}} \in [0.20, 0.85]\)).
- **Tier 3 — `SHA-256` commitments and Proof-of-Work:** Single `SHA-256` script commitments (`P2WSH`, `Tapscript`) and `SHA-256d` transaction IDs, Merkle trees, and Proof-of-Work. Standard-IV collisions threaten script-commitment binding and transaction or Merkle uniqueness, warranting eventual hash hardening for multi-party scripts rather than emergency Proof-of-Work replacement.

### 4.2 Dormant Coins, Migration Costs, and Concrete Actions

Two operational constraints matter beyond individual custody:

- **The dormant `P2PK` governance dilemma:** Active holders can move to unspent hash-committed outputs today, but lost or dormant legacy coins cannot migrate voluntarily. They remain permanently exposed unless the protocol eventually decides whether to freeze or restrict unmigrated legacy outputs—a governance question this analysis flags without prescribing an outcome.
- **Migration costs:** Post-quantum signatures (such as NIST ML-DSA and SLH-DSA) are roughly 10×–100× larger than 64-byte Schnorr signatures. Upgrading imposes block-space congestion, elevated fees, and multi-year UTXO consolidation lead times.

Without prescribing a soft-fork activation date, three actions follow directly:

1. **Eliminate offline exposure today with no consensus change:** Migrate active legacy `P2PK`, reused addresses, and exposed key-path cold storage to unspent, single-use hash-committed outputs (`P2WPKH` or non-reused script commitments).
2. **Tie a 3–7 year protocol lead time to 2028–2029 milestones:** Standardizing post-quantum signature BIPs, activating a soft fork, and rotating institutional custody typically takes 3–7 years. On-time delivery of IBM *Starling* (2029) and independent reproduction of Google's <500k layout keep a 2034–2036 window live (requiring protocol consensus by 2029–2030); multi-year roadmap slips or the absence of >3× hardware jumps push crossover past 2040.
3. **Scope consensus upgrades to signatures first:** Separate post-quantum signature readiness (Tiers 1–2) from Proof-of-Work hash changes (Tier 3) to avoid bundling unnecessary consensus risk.

---

## Appendix A: Simulator Specification and Prior Provenance

**Simulation grid and coupling.** Our simulator steps quarterly (\(t_k = 0.25 k\) yr from 2027.0 to 2046.0; end-of-year \(Y\) tests \(T \le Y + 1.0\)) with Common Random Numbers across four independent channel streams (`SeedSequence(seed).spawn(4)`), and a shared latent factor \(Z_{\text{AI}} \sim \text{LogNormal}(0, 0.25)\) lightly coupling classical optimization and quantum circuit compression.

- **Classical `secp256k1`:** With probability \(p_{\text{valid}}\), \(T_{\text{sub}} = 2027.0 + \text{Exp}(0.75)/\sqrt{Z_{\text{AI}}}\); otherwise exogenous arrival follows quarterly hazard \(0.002 Z_{\text{AI}}/\text{yr}\). Parameters \(c_0 \sim U[1.85, 2.20]\), \(c_{\min} \sim \min(U[1.00, 1.55], c_0)\), \(\beta_0 \sim \text{LogNormal}(\ln 50, 0.35)\) (consistent with the \(2^{35}\text{–}2^{65}\) polynomial and linear-algebra overhead of concrete Number Field Sieve implementations), \(\beta_{\min} \sim \min(U[22, 42], \beta_0)\), and \(\mu = \operatorname{clip}(\mathcal{N}(0.14, 0.06)\sqrt{Z_{\text{AI}}}, 0, 0.80)\) evolve for \(\tau = \max(0, y - T_{\text{sub}})\) via \(W(\tau) = \beta(\tau) + \alpha_{256} c(\tau)\) with \(\alpha_{256} = \sqrt{\ln(2^{256})\ln\ln(2^{256})}/\ln 2 \approx 43.73\). Operational feasibility triggers at \(W \le 80\) (GLV threshold \(\approx 126.71\)). Companion rational threshold brackets (\(c^* \in (2.92, 2.93)\) at \(2^{128}\), \(c_{80}^* \in (1.82, 1.83)\) at \(2^{80}\)) and the finite SFS/Std-IV separation are mechanically checked in `lean/`.
- **Quantum `secp256k1` demand:** Logical resources compress from \((Q_0 = 1{,}151, T_0 = 4.5\times 10^7)\) toward arithmetic floors (\(Q_{\min} \sim \min(U[650, 820], Q_0)\), \(T_{\min} \sim \min(U[8\text{M}, 20\text{M}], T_0)\)) at rate \(\nu \sim U[0.12, 0.28]\sqrt{Z_{\text{AI}}}/\text{yr}\)—modeling diminishing-returns closure rather than extrapolating the early 2017–2026 log-slope (−0.83/yr). Gate error decays from \(p(0) \sim \operatorname{clip}(\text{LogNormal}(\ln 1.5\times 10^{-3}, 0.25), 2\times 10^{-4}, 6\times 10^{-3})\) at \(\delta \sim U[0.12, 0.24]/\text{yr}\) with floor \(10^{-5}\). Odd surface-code distance \(d(t) = \max(7, 2\lceil (d_{\text{cont}} - 1)/2\rceil + 1)\) solves \(d_{\text{cont}} = 2\ln(2 Q T)/\ln(\max(1.2, 0.01/p)) - 1\). Physical demand is \(N_{\text{req}}(t) = \eta_{\text{arch}}\,\gamma_{\text{fac}}\,2 d(t)^2 Q(t) / K_{\text{qLDPC}}^{\mathbf{1}_{y \ge T_{\text{qLDPC}}}}\), with factory overhead \(\gamma_{\text{fac}} \sim U[1.15, 1.45]\), qLDPC arrival \(T_{\text{qLDPC}} = 2028.0 + \text{Exp}(1/h_{\text{qLDPC}})\), and compression \(K_{\text{qLDPC}} \sim U[2, 5]\). The `Pre-2025 Peer-Reviewed Only` counterfactual overrides \((Q_0 = 2{,}124, T_0 = 3.0\times 10^9, \eta_{\text{arch}} = 1.0, p_{\text{valid}} = 0)\).
- **Quantum `secp256k1` supply, wall time, and lag:** Initial supply \(N_{\text{raw}}(0) \sim \text{LogNormal}(\ln N_0, 0.50)\) (multiplied by \(\text{LogUniform}(10, 40)\) with covert probability \(p_{\text{covert}}\)) evolves quarterly via \(\ln N_{\text{raw}}(t + \Delta t) = \ln N_{\text{raw}}(t) + (\ln 2 / D)\Delta t + 0.20\sqrt{\Delta t}\,\varepsilon_k + J_k\), where \(D \sim \operatorname{clip}(\text{LogNormal}(\ln T_{\text{double}}, 0.30), 0.50, 6.0)\) yr and \(J_k\) sums \(\text{Poisson}(h_{\text{jump}}\Delta t)\) jumps of \(\ln U[3, 8]\). With probability \(p_{\text{stall}}\), available supply caps at \(N_{\text{cap}} \sim \text{LogUniform}(1{,}000, 30{,}000)\). Syndrome cycles draw \(\text{LogNormal}(\ln 10^{-6}, 0.35)\) s with probability \(w_{\text{fast}}\) or \(\text{LogNormal}(\ln 5\times 10^{-4}, 0.45)\) s with probability \(1 - w_{\text{fast}}\). Because each fault-tolerant Toffoli on a surface code takes roughly \(d\) syndrome cycles, assuming 4× spatial pipelining across parallel factories gives wall time \(t_{\text{wall}} = T d t_{\text{round}} / 4\) (omitting iterative \(d\) inside the spacetime volume, qLDPC decoding-latency penalties, and cycle-time/supply correlation). Crossover requires \(N_{\text{avail}} \ge N_{\text{req}}\) (\(t_{\text{wall}} \le 30\) d) for static keys and \(N_{\text{avail}} \ge 1.25 N_{\text{req}}\) (\(t_{\text{wall}} < 600\) s) for mempool, followed by operational integration lag \(\Delta_{\text{op}} \sim U[\bar{\Delta}_{\text{op}} - h, \bar{\Delta}_{\text{op}} + h]\) (\(h = 0.50\) reference, \(0.25\) ensemble; scaled by 0.25 for covert headstarts).

### Table A1: Primary Scenario-Level Priors (Auxiliary Inner-Path Distributions Above)

| Parameter | Outer ensemble / path role | Reference scenario | Basis | Status |
| --- | --- | --- | --- | --- |
| Initial QEC qubits \(N_0\) | Outer: \(\text{LogUniform}(105, 1{,}500)\), geom. mean ~400 | 300 (\(\sigma = 0.50\)) | Willow 105q, Helios 137q, QuEra ~560q, plus upper tail | Anchored; upper tail judgmental |
| Doubling time \(T_{\text{double}}\) | Outer: \(\text{LogUniform}(1.35, 2.55)\) yr, geom. mean 1.85 | 1.85 yr (\(\sigma = 0.30\)) | Table 4 OLS fits (mean 1.80 yr; pooled 1.65 yr) | Anchored (2–4 pts/vendor) |
| Efficiency \(\eta_{\text{arch}}\) | Outer: \(\text{LogUniform}(0.24, 1.00)\), geom. mean 0.49 | \(U[0.24, 0.32]\), median 0.28 | Google's ~460k vs. naive 2D ~1.65M | Published unreproduced layout |
| Jump hazard \(h_{\text{jump}}\) | Outer: \(U(0.02, 0.15)\)/yr, 3×–8× step | 0.08/yr, 3×–8× step | Modular interconnects or unlocking raw arrays | Judgmental |
| Covert headstart \(p_{\text{covert}}\) | Outer: \(U(0.001, 0.010)\), 10×–40× ahead | 0.004, 10×–40× ahead | Undisclosed state hardware programs | Judgmental |
| Stall probability \(p_{\text{stall}}\) | Outer: \(U(0.10, 0.35)\), cap 1k–30k | 0.20, cap 1k–30k | Cryogenic, crosstalk, or decoding ceilings | Judgmental |
| Integration lag \(\bar{\Delta}_{\text{op}}\) | Outer: \(U(0.50, 2.50)\) yr | 1.50 yr (\(\pm 0.50\)) | Full-chip connectivity and real-time decoding | Judgmental |
| qLDPC hazard (from 2028) | Outer: \(U(0.00, 0.30)\)/yr, 2–5× cut | 0.12/yr, 2–5× cut | Pure 2D surface code to rapid qLDPC | Judgmental |
| Classical \(L[1/2]\) validity \(p_{\text{valid}}\) | Outer: \(U(0.00, 0.10)\) | 0.05 | Historical failure of unrefereed ECDLP claims | Judgmental, base-rate informed |
| Exogenous `SHA-256` preimage | Outer: \(\text{LogUniform}(0.0001, 0.0020)\)/yr | 0.0004/yr | Illustrative black-swan line, kept separate | Judgmental |
| Gate-error decay \(\delta\) | Inner path: \(U[0.12, 0.24]\)/yr | same | Recent fidelity progress, unanchored over decades | Trend-informed judgment |
| Circuit compression \(\nu\) | Inner path: \(U[0.12, 0.28]\)/yr toward floors | same | Bounded closure above floors (2017–2026 slope −0.83/yr) | Trend-informed judgment |
| Fast-clock platform share \(w_{\text{fast}}\) | Fixed 0.60 in ensemble; swept 0.20–0.85 | 0.60 | Superconducting/photonic vs. ion/neutral-atom mix | Judgmental |

---

## References

1. Shoup, V. (1997). Lower bounds for discrete logarithms and related problems. *EUROCRYPT 1997*, LNCS 1233, 256–266.
2. Wiener, M. J., & Zuccherato, R. J. (1998). Faster attacks on elliptic curve cryptosystems. *SAC 1998*, LNCS 1556, 190–200.
3. Gallant, R. P., Lambert, R. J., & Vanstone, S. A. (2000). Improving the parallelized Pollard lambda search on anomalous binary curves. *Mathematics of Computation*, 69(232), 1699–1705; and Faster point multiplication on elliptic curves with efficient endomorphisms, *CRYPTO 2001*, LNCS 2139, 190–200.
4. Jacobson, M. J., Koblitz, N., Silverman, J. H., Stein, A., & Teske, E. (2000). Analysis of the xedni calculus attack. *Journal of Cryptology*, 13(4), 399–422.
5. Semaev, I. (2004). Summation polynomials and the discrete logarithm problem on elliptic curves. *IACR ePrint 2004/031*.
6. Mendel, F., Nad, T., & Schläffer, M. (2011, 2013). Finding SHA-2 characteristics: Searching through a minefield of contradictions (*ASIACRYPT 2011*); Improving local collisions: New attacks on reduced SHA-256 (*EUROCRYPT 2013*).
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
18. Benisek, J., & HashSmash Research Collective (Dec 2026). A semi-free-start collision for 42-round SHA-256. `arXiv:2612.35824` (`Layr-Labs/hash-smash-pareto`).
19. Zhang, K. (Dec 2026). Elliptic curve discrete logarithms in \(L[1/2]\) time. Unrefereed preprint (`github.com/kzoacn/math`, Hexagon archive).
20. Kiltz, E. (Dec 2026). Elliptic curve discrete logarithms in \(L[1/2, 2]\) time. Unrefereed preprint (Hexagon archive).
