# DNA Insight — Genetic Inheritance Simulator

Add-on for the existing DNA Insight repository, not a replacement. Simulate inheritance of synthetic phased ancestry segments and eventually visualize uncertainty.

Independent portfolio project; not affiliated with or endorsed by the company that inspired it.

## Starter stack
Python / Flask integration; planned NumPy/SciPy, msprime, Plotly, existing JavaScript/SQL application; optional Beagle/RFMix only after validated inputs.

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python -m inheritance.demo
```
Copy `inheritance/` and `tests/test_inheritance.py` into your existing repo after reviewing import paths. See docs/INTEGRATION.md for a Flask blueprint.

## What is implemented
Seeded toy gamete/child simulation and demo; Flask blueprint example. No real genotype parser, biological accuracy, calibrated confidence intervals or changes to your existing repo.

## Next steps
See `docs/ROADMAP.md`, `docs/ARCHITECTURE.md`, and `AGENTS.md`.
