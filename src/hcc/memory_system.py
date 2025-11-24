import numpy as np
from typing import List, Dict, Optional, Tuple

class HCCMemorySystem:
    """Holomorphic Chain Computing (HCC) Memory System v0.1.

    This class implements a small, chain-based associative memory:

    - The state `z` lives in R^n and represents the current pattern / content.
    - There are K fixed chain prototypes `C_k` in R^n.
    - A memory is encoded as a sparse combination of chains (a vector `w` in R^K).
    - Given `w`, the system relaxes `z` by gradient descent on an energy functional.
    - Given a noisy cue in `z`, we encode to `w`, match to stored memories,
      and reconstruct by relaxation.

    This is a purely numerical prototype; later versions can swap in physical
    or simulated backends for the energy and dynamics.
    """

    def __init__(
        self,
        n_dim: int = 16,
        n_chains: int = 32,
        delta: float = 0.5,
        alpha: float = 1.0,
        encode_sigma: float = 0.5,
        sparsity_k: int = 5,
        rng: Optional[np.random.Generator] = None,
    ) -> None:
        """Initialize the HCC memory system.

        Args:
            n_dim: Dimensionality of the state space z ∈ R^n.
            n_chains: Number of chain prototypes C_k.
            delta: Huber transition scale for the chain potential.
            alpha: Weight of the state regularization term.
            encode_sigma: Width of the encoder's Gaussian tuning.
            sparsity_k: Target number of active chains per code (approximate).
            rng: Optional NumPy random generator for reproducibility.
        """
        self.n_dim = n_dim
        self.n_chains = n_chains
        self.delta = delta
        self.alpha = alpha
        self.encode_sigma = encode_sigma
        self.sparsity_k = max(1, min(sparsity_k, n_chains))

        self.rng = rng if rng is not None else np.random.default_rng()
        self.chains = self._init_chains()
        self.memories: List[Dict[str, np.ndarray]] = []

    # ------------------------------------------------------------------
    # Chain initialization
    # ------------------------------------------------------------------
    def _init_chains(self) -> np.ndarray:
        """Initialize chain prototypes C_k.

        Returns:
            Array of shape (n_chains, n_dim) with normalized chain vectors.
        """
        C = self.rng.normal(size=(self.n_chains, self.n_dim))
        norms = np.linalg.norm(C, axis=1, keepdims=True) + 1e-8
        C = C / norms
        return C

    # ------------------------------------------------------------------
    # Energy and gradients
    # ------------------------------------------------------------------
    def energy(self, z: np.ndarray, w: np.ndarray) -> float:
        """Compute the energy E(z; w).

        Args:
            z: State vector of shape (n_dim,).
            w: Chain activation vector of shape (n_chains,).

        Returns:
            Scalar energy value.
        """
        # State regularization term
        E_state = 0.5 * self.alpha * float(np.dot(z, z))

        # Chain term (Huber-like potential)
        E_chains = 0.0
        for k in range(self.n_chains):
            wk = w[k]
            if wk == 0.0:
                continue
            diff = z - self.chains[k]
            d = float(np.linalg.norm(diff))
            if d < self.delta:
                phi = 0.5 * d * d
            else:
                phi = self.delta * (d - 0.5 * self.delta)
            E_chains += wk * phi

        return E_state + E_chains

    def grad_z(self, z: np.ndarray, w: np.ndarray, eps: float = 1e-4) -> np.ndarray:
        """Finite-difference gradient of E with respect to z.

        This is intentionally simple and explicit for v0.1.

        Args:
            z: State vector of shape (n_dim,).
            w: Chain activation vector of shape (n_chains,).
            eps: Small perturbation size for finite differences.

        Returns:
            Gradient vector ∂E/∂z of shape (n_dim,).
        """
        g = np.zeros_like(z)
        E0 = self.energy(z, w)
        for i in range(self.n_dim):
            zp = z.copy()
            zp[i] += eps
            g[i] = (self.energy(zp, w) - E0) / eps
        return g

    # ------------------------------------------------------------------
    # Dynamics (state relaxation)
    # ------------------------------------------------------------------
    def step_dynamics(
        self,
        z: np.ndarray,
        zdot: np.ndarray,
        w: np.ndarray,
        dt: float = 0.05,
        damping: float = 0.9,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Apply one inertial gradient descent step.

        Args:
            z: Current state vector.
            zdot: Current velocity vector (same shape as z).
            w: Chain activation vector.
            dt: Time step.
            damping: Velocity damping factor in [0, 1).

        Returns:
            Updated (z, zdot).
        """
        grad = self.grad_z(z, w)
        zddot = -grad
        zdot = damping * zdot + dt * zddot
        z = z + dt * zdot
        return z, zdot

    def relax(
        self,
        w: np.ndarray,
        z_init: Optional[np.ndarray] = None,
        steps: int = 200,
        dt: float = 0.05,
        damping: float = 0.9,
    ) -> np.ndarray:
        """Relax the state under a fixed chain activation pattern w.

        Args:
            w: Chain activation vector of shape (n_chains,).
            z_init: Optional initial state. If None, uses weighted sum of chains.
            steps: Number of iterations.
            dt: Time step.
            damping: Velocity damping factor.

        Returns:
            Final relaxed state vector z.
        """
        if z_init is None:
            z = np.dot(w, self.chains)
        else:
            z = z_init.astype(float).copy()

        zdot = np.zeros_like(z)
        for _ in range(steps):
            z, zdot = self.step_dynamics(z, zdot, w, dt=dt, damping=damping)
        return z

    # ------------------------------------------------------------------
    # Encoding and memory operations
    # ------------------------------------------------------------------
    def encode(self, z_obs: np.ndarray) -> np.ndarray:
        """Encode an observed pattern into a sparse chain activation vector.

        Args:
            z_obs: Observed pattern z ∈ R^n.

        Returns:
            Chain activation vector w of shape (n_chains,).
        """
        z_obs = z_obs.astype(float).reshape(-1)
        # Distances to chains
        diffs = self.chains - z_obs[None, :]
        dists = np.linalg.norm(diffs, axis=1)
        # Gaussian tuning
        sims = np.exp(-dists**2 / (2.0 * self.encode_sigma**2))

        # Enforce sparsity: keep top-k
        idx = np.argsort(-sims)  # descending
        mask = np.zeros_like(sims)
        mask[idx[: self.sparsity_k]] = 1.0
        sims = sims * mask

        if sims.sum() < 1e-8:
            # Fallback: activate the nearest chain
            mask = np.zeros_like(sims)
            mask[idx[0]] = 1.0
            sims = mask

        w = sims / (sims.sum() + 1e-8)
        return w

    def store_memory(self, z_obs: np.ndarray, refine_steps: int = 100) -> int:
        """Store a new memory pattern.

        Args:
            z_obs: Observed pattern in state space.
            refine_steps: Number of relaxation steps to refine the attractor.

        Returns:
            Integer ID of the stored memory.
        """
        w = self.encode(z_obs)
        z_refined = self.relax(w, z_init=z_obs, steps=refine_steps)
        mem = {"w": w, "z": z_refined}
        self.memories.append(mem)
        return len(self.memories) - 1

    def recall_by_id(self, mem_id: int, steps: int = 200) -> np.ndarray:
        """Recall a stored memory by its ID.

        Args:
            mem_id: Index into the stored memories list.
            steps: Number of relaxation steps.

        Returns:
            Recalled state vector z.
        """
        mem = self.memories[mem_id]
        w = mem["w"]
        z_recalled = self.relax(w, z_init=None, steps=steps)
        return z_recalled

    def recall_by_cue(
        self,
        z_cue: np.ndarray,
        steps: int = 200,
    ) -> Tuple[np.ndarray, int, float]:
        """Recall the closest stored memory given a noisy cue.

        Args:
            z_cue: Noisy or partial pattern in state space.
            steps: Number of relaxation steps for reconstruction.

        Returns:
            Tuple of (recalled_z, best_id, similarity_score).
        """
        if not self.memories:
            raise ValueError("No memories stored yet.")

        z_cue = z_cue.astype(float).reshape(-1)
        w_cue = self.encode(z_cue)

        # Find best matching memory in chain space
        best_id = -1
        best_sim = -1.0
        w_cue_norm = float(np.linalg.norm(w_cue)) + 1e-8

        for i, mem in enumerate(self.memories):
            w_m = mem["w"]
            denom = w_cue_norm * (float(np.linalg.norm(w_m)) + 1e-8)
            sim = float(np.dot(w_cue, w_m) / denom)
            if sim > best_sim:
                best_sim = sim
                best_id = i

        w_best = self.memories[best_id]["w"]
        z_recalled = self.relax(w_best, z_init=z_cue, steps=steps)
        return z_recalled, best_id, best_sim
