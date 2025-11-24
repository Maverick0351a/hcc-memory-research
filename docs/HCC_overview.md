# Holomorphic Chain Computing (HCC) – Overview

This project explores **Holomorphic Chain Computing (HCC)** as a way to program
dynamical systems and, ultimately, physical computing substrates.

## Core Idea

Instead of programming with instructions or gates, we define:

- A **state** `z` living in some space (currently `ℝ^n`).
- A collection of **chains** `C_k`:
  - These are prototype patterns, features, or constraints.
  - Think of them as a reusable vocabulary of "partial attractors".
- A vector of **chain activations** `w`:
  - A memory or concept is encoded not by a single chain, but by a **specific
    combination of chains**.
  - Different memories correspond to different sparse patterns in `w`.

We then define an **energy functional** `E(z; w, θ)` and **dynamics** over `z`
(and eventually `w`), such that the system relaxes into stable configurations
corresponding to stored memories or solutions of optimization problems.

In this repo, we focus on a **memory system**:
- storing memories as combinations of chains,
- recalling them from noisy cues via energy-based relaxation.

## Why "Holomorphic"?

The term "holomorphic" points to a future direction where:

- The state `z` lives in a **complex space** (`ℂ^n`), representing amplitude and phase,
  which is natural for RF / oscillator / wave-based systems.
- We design energy functionals and flows that respect the smooth, complex structure
  of the underlying manifold (e.g. using holomorphic / almost-holomorphic constructions).

In v0.1 we mostly work in `ℝ^n`, but we are architecting the code so that
complex-valued states and more geometric dynamics can be introduced later.

## Near-Term Goals

1. **v0.1 – Chain-Based Associative Memory (this scaffold)**
   - Represent patterns in `ℝ^n`.
   - Define K chains `C_k` as prototypes.
   - Encode a memory as a sparse chain-activation vector `w`.
   - Implement an energy `E(z; w)` where chains pull `z` toward their prototypes.
   - Demonstrate:
     - storing a set of patterns,
     - corrupting them,
     - recalling them from noisy cues by:
       - encoding the cue,
       - matching to stored codes,
       - and relaxing `z` under the chosen `w`.

2. **v0.2 – Joint Dynamics over `z` and `w`**
   - Extend the energy to depend explicitly on `w` (not just as a parameter).
   - Let both `z` and `w` evolve under coupled dynamics,
     so that:
     - partial cues in `z` can trigger completion in `w`,
     - and vice versa.

3. **v0.3 – Complex States and Oscillator / Field Interpretations**
   - Move from `ℝ^n` to `ℂ^n`.
   - Interpret `z` as a vector of complex amplitudes / phases.
   - Explore energy models more natural to wave phenomena (RF, EM, oscillators).

4. **v0.4+ – Hardware / External Backends**
   - Replace the purely numerical `E(z; w)` and relaxation dynamics with calls into:
     - EM field solvers,
     - analog hardware,
     - or other physical simulation backends.
   - Use HCC as the **control and programming layer** for physical computation.

## Long-Term Vision

- HCC becomes a **programming model for physical intelligence**:
  - You specify chains (concepts, constraints, patterns),
  - choose how they combine (memories, solutions),
  - and let a physical or simulated substrate relax into useful states.
- This applies to:
  - RF / EM-based analog computers,
  - oscillator networks,
  - spin / magnon systems,
  - and potentially other dynamical substrates.

The current repository is focused on getting the **core abstractions and math**
solid and testable, while staying small and hackable.
