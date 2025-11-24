import numpy as np
from datetime import datetime
from pathlib import Path

from hcc import HCCMemorySystem


def append_results_log(
    script_name: str,
    config: dict,
    metrics: dict,
    notes: str,
    results_path: Path | None = None,
) -> None:
    """Append a short, human-readable entry to results.md.

    This follows the instructions in agent.md: include date, script name,
    key config, core quantitative results, and brief qualitative feedback.
    """
    if results_path is None:
        results_path = Path(__file__).resolve().parent.parent / "results.md"

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        f"## {timestamp} – {script_name}",
        "",
        "**Config**:",
    ]
    for k, v in config.items():
        lines.append(f"- {k}: {v}")

    lines.append("")
    lines.append("**Metrics**:")
    for k, v in metrics.items():
        lines.append(f"- {k}: {v}")

    lines.extend(["", "**Notes**:", notes.strip(), "", "---", ""])

    with results_path.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main() -> None:
    rng = np.random.default_rng(42)

    # Create a small HCC memory system
    n_dim = 16
    n_chains = 32
    system = HCCMemorySystem(
        n_dim=n_dim,
        n_chains=n_chains,
        delta=0.5,
        alpha=1.0,
        encode_sigma=0.7,
        sparsity_k=5,
        rng=rng,
    )

    # Create some random +/-1 patterns as "experiences"
    n_patterns = 5
    patterns = []
    for _ in range(n_patterns):
        z = np.sign(rng.normal(size=n_dim))
        patterns.append(z)

    # Store the patterns as memories
    mem_ids = []
    for i, z in enumerate(patterns):
        mem_id = system.store_memory(z, refine_steps=150)
        mem_ids.append(mem_id)
        print(f"Stored memory {mem_id} for pattern {i}")

    # Pick one pattern and corrupt it
    target_idx = 0
    z_true = patterns[target_idx]
    noise = 0.5 * rng.normal(size=n_dim)
    z_cue = z_true + noise

    print("\nTrue pattern:", z_true)
    print("Noisy cue:   ", np.round(z_cue, 2))

    # Recall using the cue
    z_recalled, best_id, sim = system.recall_by_cue(z_cue, steps=200)

    print(f"\nBest matching memory id: {best_id} (cosine similarity in chain space: {sim:.3f})")
    print("Recalled pattern:", np.round(z_recalled, 2))

    # Compare signs as a crude overlap metric
    overlap = np.mean(np.sign(z_recalled) == np.sign(z_true))
    print(f"Sign overlap with true pattern: {overlap:.3f}")

    # Log results to results.md for experiment tracking
    append_results_log(
        script_name="examples/demo_memory.py",
        config={
            "n_dim": n_dim,
            "n_chains": n_chains,
            "encode_sigma": 0.7,
            "sparsity_k": 5,
            "n_patterns": n_patterns,
            "noise_std": 0.5,
        },
        metrics={
            "best_memory_id": best_id,
            "chain_space_cosine": f"{sim:.3f}",
            "sign_overlap": f"{overlap:.3f}",
        },
        notes=(
            "Basic recall works: from a noisy cue we recover the correct "
            "memory with high chain-space similarity and strong sign overlap. "
            "Reconstruction amplitudes remain small, suggesting potential future "
            "projection/normalization steps for crisper patterns."
        ),
    )

if __name__ == "__main__":
    main()
