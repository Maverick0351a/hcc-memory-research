# Holomorphic Chain Computing (HCC) – Memory System v0.1

This repository is a scaffold for experimenting with **Holomorphic Chain Computing (HCC)** as a
chain-based memory / associative computation system.

The current focus is **purely software**:

- Represent **chains** as reusable primitives in a state space.
- Represent **memories** as **specific combinations of chains**.
- Use an **energy-based dynamical system** to perform recall / pattern completion.
- Prepare the abstractions so they can later plug into a physical backend
  (e.g. RF / EM analog hardware).

## Layout

- `agent.md` – Context + instructions for code assistants (e.g. GitHub Copilot).
- `docs/` – Concept and math documentation.
  - `HCC_overview.md` – Project goals, roadmap, and conceptual framing.
  - `mathematics.md` – More technical description of the current math.
- `src/hcc/`
  - `__init__.py` – Package init.
  - `memory_system.py` – Core HCC memory system class (v0.1).
- `examples/demo_memory.py` – Minimal demo: store patterns, corrupt, and recall.
- `requirements.txt` – Python dependencies (minimal for now).
- `.vscode/` – Basic VS Code configuration for running examples.

## Getting started

1. Create and activate a virtual environment (optional but recommended).
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the demo script:

   ```bash
   python -m examples.demo_memory
   ```

4. Start modifying `src/hcc/memory_system.py` and `docs/mathematics.md` as the
   theory and experiments evolve.

This repo is designed to be **incrementally upgraded** into richer HCC models and,
later, connected to physical field-based computing hardware.
