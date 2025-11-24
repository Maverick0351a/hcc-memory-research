# Agent Instructions – Holomorphic Chain Computing (HCC) Project

This file gives **code assistants** (e.g. GitHub Copilot, ChatGPT, Cursor) context on
what this repository is about and how to extend it.

## Project Intent

- This repo is an experimental playground for **Holomorphic Chain Computing (HCC)**.
- HCC is a programming model where:
  - We have a state `z` in some space (currently `ℝ^n`).
  - We have a set of **chains** `C_k` (prototypes / features / constraints).
  - A **memory** or **concept** is **not** a single chain, but a **specific combination**
    of chain activations `w_k`.
  - Dynamics are defined by an **energy functional** `E(z; w, θ)`, and the system
    "thinks" or "recalls" by relaxing downhill in this energy landscape.

- The long-term direction is to **attach this abstraction to physical hardware**:
  RF / EM manifolds, oscillator networks, etc. For now, everything is simulated.

## Coding Style & Constraints

- Language: **Python 3.10+**.
- Dependencies: keep them **minimal**. For core code, prefer NumPy and the standard library.
  Heavy ML / scientific stacks (PyTorch, JAX, etc.) should only be introduced with a clear reason.
- Focus on:
  - Clear, well-documented functions and classes.
  - Short, readable methods.
  - Explicit shapes and types in docstrings / comments.
- Avoid over-engineering abstractions until they are clearly needed.

## Core Concepts to Respect

1. **State `z`**
   - Represents the current "content" (pattern, field, feature vector).
   - For v0.1, `z` lives in `ℝ^n`. Later versions may use `ℂ^n` (amplitude + phase).

2. **Chains `C_k`**
   - Fixed (or slowly learned) prototypes in state space.
   - Each chain is a direction / pattern / attractor, not a whole memory.
   - Chains form a **vocabulary**.

3. **Chain Activations `w`**
   - A memory is encoded as a **sparse, specific pattern** over chains:
     `w ∈ ℝ^K`, with only a few non-zero entries.
   - Different memories reuse the same chains, but with different combinations.

4. **Energy Functional `E(z; w)`**
   - v0.1 uses a simple energy:
     - State regularization: `~ ||z||^2`.
     - Chain attraction: chains pull `z` towards their prototypes.
   - Future versions will add:
     - More sophisticated potentials.
     - Joint energy over `w` and `z` for fully dynamical encoding.

5. **Dynamics (Relaxation / Recall)**
   - Implemented as (possibly inertial) gradient descent on `E`.
   - Given fixed `w`, the system finds a stable `z` (attractor).
   - Given a cue in `z`, we encode to `w`, match a stored memory, and then relax.

## Direction & Roadmap (for AI assistants)

When generating code or suggestions, prioritize:

1. **Improving the HCC core**
   - Better energy models.
   - More robust encoders / decoders.
   - Multiple memory modules or layers.

2. **Experiment scripts**
   - Notebooks or scripts under `examples/` that:
     - Visualize energy,
     - Compare recall quality,
     - Explore sensitivity to noise and sparsity.
   - **After every demo or simulation run, append a short entry to** `results.md` **including**:
     - Date and script/notebook name,
     - Key configuration (dimensions, chains, hyperparameters),
     - Core quantitative results (e.g. overlaps, errors, energies),
     - 2–5 sentences of qualitative feedback and next-step ideas.

3. **Mathematical clarity**
   - Keep `docs/mathematics.md` roughly in sync with the implementation.
   - When making substantial conceptual changes, add or update derivations there.

4. **Future backends**
   - Structure APIs so that `z` and `E(z; w)` could later be backed by an
     external simulator or physical device (e.g. EM field solver, custom hardware).
   - For now, that just means separating "model description" from "numerical integrator"
     where practical.

## Things To Avoid

- Do **not** assume this is a generic deep learning project. It is explicitly about
  **energy-based dynamical systems and chain-based encoding**.
- Do not hard-wire in any particular hardware assumptions (RF, quantum, etc.).
  Keep backends pluggable.
- Avoid silently introducing heavy external dependencies unless requested in code comments.

If in doubt, prefer **small, well-commented experiments** over large frameworks.
