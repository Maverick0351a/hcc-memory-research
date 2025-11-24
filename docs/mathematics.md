# HCC Memory System – Mathematics (v0.1)

This document tracks the core mathematical definitions used in the initial
Holomorphic Chain Computing (HCC) memory prototype.

## 1. State, Chains, and Chain Activations

- State:
  - \( z \in \mathbb{R}^n \)
  - Represents the current "content" of the system: a pattern, a feature vector,
    or a (flattened) field configuration.

- Chains:
  - We define \( K \) chains \( C_k \in \mathbb{R}^n \), for \( k = 1, \dots, K \).
  - Each chain is a prototype / feature / partial attractor in state space.
  - In v0.1, chains are initialized randomly and normalized.

- Chain activations:
  - A chain activation vector is \( w \in \mathbb{R}^K \).
  - A **memory** is not a single chain, but a **specific sparse pattern** \( w^{(m)} \)
    over chains, where only a subset of entries are significantly non-zero.

## 2. Encoding: From State to Chain Space

Given an observed pattern \( z_{\text{obs}} \in \mathbb{R}^n \), we define an encoder
that maps it to a chain activation pattern \( w \in \mathbb{R}^K \):

1. Compute distances:
   \[
   d_k = \| z_{\text{obs}} - C_k \|_2
   \]
2. Convert to similarities:
   \[
   s_k = \exp\!\left( -\frac{d_k^2}{2 \sigma^2} \right)
   \]
   for some scale \(\sigma > 0\).
3. Enforce sparsity by keeping only the top-\(s\) entries and zeroing the rest.
4. Normalize the remaining entries so that \(\sum_k w_k = 1\).

This yields a **sparse, specific combination of chains** corresponding to the
observed pattern.

## 3. Energy Functional

For a fixed chain activation pattern \( w \), we define an energy over the state
\( z \) as:

\[
E(z; w) = \frac{\alpha}{2} \| z \|_2^2
          + \sum_{k=1}^K w_k \, \phi(\|z - C_k\|_2),
\]

where \(\alpha > 0\) and \(\phi\) is a Huber-like potential:

\[
\phi(d) =
\begin{cases}
  \frac{1}{2} d^2, & d < \delta, \\[4pt]
  \delta \left( d - \frac{\delta}{2} \right), & d \ge \delta,
\end{cases}
\]

with \(\delta > 0\).

- The term \(\frac{\alpha}{2} \|z\|_2^2\) keeps the state bounded.
- The chain term encourages \(z\) to be close to the active chains \(C_k\),
  with robustness provided by the Huber transition.

In v0.1, we do **not** yet include an explicit energy over \(w\); we treat \(w\)
as a parameter during state relaxation and rely on nearest-neighbor matching in
chain space for recall. Future versions will add a joint energy over \((z, w)\).

## 4. Dynamics (State Relaxation)

We define gradient-based dynamics for the state \(z\), holding \(w\) fixed:

- First-order gradient descent:
  \[
  \dot{z} = - \nabla_z E(z; w).
  \]

- v0.1 uses a simple second-order (inertial) discretization:

  \[
  \ddot{z} = -\nabla_z E(z; w),
  \]

  with discrete updates
  \[
  \dot{z} \leftarrow \gamma \dot{z} + \Delta t \, \ddot{z}, \quad
  z \leftarrow z + \Delta t \, \dot{z},
  \]
  where \(0 < \gamma < 1\) is a damping factor and \(\Delta t > 0\) is a time step.

In the initial code, \(\nabla_z E\) is approximated by finite differences for clarity.

## 5. Memory Storage

Given an observation \(z_{\text{obs}}\):

1. Encode to chain space:
   \[
   w^{(m)} = \text{encode}(z_{\text{obs}}).
   \]
2. Optionally refine the attractor state by relaxing \(z\) under fixed \(w^{(m)}\):
   \[
   z^{(m)} = \text{Relax}(z_{\text{init}} = z_{\text{obs}}, w^{(m)}).
   \]
3. Store the pair \((w^{(m)}, z^{(m)})\) as a memory in a dictionary \(\mathcal{M}\).

The same set of chains \(C_k\) is reused across all memories; each memory corresponds
to a different sparse pattern \(w^{(m)}\).

## 6. Memory Recall

### 6.1 Direct Recall by ID

Given a stored memory index \(m\):

1. Retrieve its chain code \(w^{(m)}\).
2. Initialize \(z\) (e.g. as the weighted sum \(\sum_k w^{(m)}_k C_k\) or zeros).
3. Relax \(z\) under fixed \(w^{(m)}\) using the dynamics defined above.
4. The final state is the recalled pattern \(z^{(m)}_{\text{recalled}}\).

### 6.2 Recall from a Noisy Cue

Given a noisy or partial cue \(z_{\text{cue}}\):

1. Encode it to chain space:
   \[
   w_{\text{cue}} = \text{encode}(z_{\text{cue}}).
   \]
2. Compare \(w_{\text{cue}}\) to each stored memory code \(w^{(m)}\) (e.g., using
   cosine similarity) and select the best match:
   \[
   m^* = \arg\max_m \text{sim}(w_{\text{cue}}, w^{(m)}).
   \]
3. Use \(w^{(m^*)}\) as the activation pattern and relax \(z\) (starting from
   \(z_{\text{cue}}\) or a neutral state) under fixed \(w^{(m^*)}\).
4. The resulting state is the recalled pattern corresponding to the best matching
   chain combination.

## 7. Future Mathematical Extensions

Planned extensions include:

- **Joint energy over \((z, w)\)**:
  - Introduce an explicit energy term \(E_{\text{mem}}(w)\) that pulls \(w\)
    toward stored codes, turning recall into dynamical evolution in both spaces.

- **Complex-valued states**:
  - Move from \(z \in \mathbb{R}^n\) to \(z \in \mathbb{C}^n\) to naturally
    represent amplitude and phase (relevant for EM / oscillator systems).

- **Holomorphic structure**:
  - Explore energy functionals and flows compatible with complex-analytic or
    Kähler-like geometry, to stabilize and structure dynamics in complex state spaces.

- **Topology / geometry of chain space**:
  - Analyze the distribution of chain anchors \(C_k\) and memory codes \(w^{(m)}\)
    using spectral and topological tools to understand capacity, interference,
    and generalization properties.
