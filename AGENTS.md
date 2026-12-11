# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex and others) working in this repository.

## Project

Predict which customers should a call-center call for greater assertiveness in a sale

See [README.md](README.md) for the overview, setup and usage.

## Layout and commands

- `src/callcenter/`: tested code (cleaning, preprocessing, models, evaluation). Notebook 3 imports it.
- `notebooks/`: run 1 → 2 → 3 in order; notebook 2 reads notebook 1's output and writes to `data/processed/`.
- Install: `pip install --require-hashes -r requirements.txt && pip install --no-deps -e .`
- Tests: `pytest`. Model comparison: `python -m callcenter.train`.
- `duracao` is target leakage (known only after the call): never use it as a model feature.
