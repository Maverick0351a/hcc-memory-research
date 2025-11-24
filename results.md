# HCC Memory System – Experiment Results

This file collects results and commentary from running demos and simulations.

## 2025-11-23 – `examples/demo_memory.py`

- **Config**: `n_dim=16`, `n_chains=32`, `encode_sigma=0.7`, `sparsity_k=5`.
- **Task**: Store 5 random ±1 patterns, corrupt one with Gaussian noise, recall via `recall_by_cue`.
- **Observed output** (single run):
  - Best matching memory id: `0`.
  - Cosine similarity in chain space: ~`0.824`.
  - Sign overlap between recalled pattern and true pattern: ~`0.875`.

### Feedback / Interpretation

- **Basic recall works**: Even with continuous-valued reconstruction (not forced back to ±1), the sign overlap of ~0.875 indicates that most bits of the true pattern are recovered correctly from a noisy cue.
- **Energy landscape seems reasonable**: The system converges to a pattern close to the stored attractor for the correct memory id.
- **Limitations**:
  - Reconstruction lives near the origin with small amplitudes; we are effectively measuring information via **signs**, not magnitudes.
  - Finite-difference gradients will not scale well to larger `n_dim` or more complex energies.

### Direction Taken / Next Steps

- For this run, we kept the default v0.1 dynamics and focused on validating that **encode → store → recall_by_cue** produces a sensible attractor.
- Potential next directions:
  - Add an explicit **projection to ±1** (or another normalization) after relaxation when measuring overlap.
  - Replace finite-difference `grad_z` with an **analytic gradient** to improve speed and stability.
  - Run sweeps over `encode_sigma`, `sparsity_k`, and noise level to map recall quality vs. noise.
## 2025-11-23 17:09:31 – examples/demo_memory.py

**Config**:
- n_dim: 16
- n_chains: 32
- encode_sigma: 0.7
- sparsity_k: 5
- n_patterns: 5
- noise_std: 0.5

**Metrics**:
- best_memory_id: 0
- chain_space_cosine: 0.824
- sign_overlap: 0.875

**Notes**:
Basic recall works: from a noisy cue we recover the correct memory with high chain-space similarity and strong sign overlap. Reconstruction amplitudes remain small, suggesting potential future projection/normalization steps for crisper patterns.

---
