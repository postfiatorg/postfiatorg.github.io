# Reproducible Evidence Bundle: Computational Hardness Erosion in Bitcoin's Core Cryptographic Primitives (January 2027)

This directory contains the self-contained simulation code, verification tests, generated data tables, and Lean 4 formalizations backing the January 2, 2027 Post Fiat Research post:
https://postfiat.org/blog/bitcoin-cryptographic-hardness-erosion-2027/

## Reproducing the Simulation (Python 3 + NumPy)

```bash
cd simulation
python3 run_simulation.py
python3 test_model.py
```

Outputs are written to `simulation/outputs/` (`summary.json`, `cdfs_by_year.csv`, `sensitivity_table.csv`, and SVG figures).

## Checking the Lean 4 Formalizations (Lean v4.20.0)

```bash
cd lean
lake build
```

Builds all four modules in `lean/CryptoHardness/` (`SubexponentialBounds.lean`, `HashMarginReductions.lean`, `QuantumResourceBounds.lean`, `StochasticBounds.lean`) with 44 theorems, 0 `sorry`, and 0 custom axioms.
