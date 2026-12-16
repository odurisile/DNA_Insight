# Codex project instructions — DNA Insight — Genetic Inheritance Simulator

Read README.md and docs/ARCHITECTURE.md before changing code. Work on one roadmap issue at a time. Preserve existing behavior, write tests, run the relevant checks, and report actual results. Never invent performance numbers or claim integrations are complete. Keep all fixtures synthetic or licensed. No secrets, credentials, or real personal data in commits.

## Suggested specialist roles
- Computational genetics specialist: follow [the DNA Insight profile](agents/computational-genetics.md) for model review and evidence requirements.
- AI/data engineer: simulation and reference data.
- Frontend developer: chromosome painting and uncertainty plots.
- Testing specialist: reproducibility, conservation and edge cases.

Use the installed Agency Agents specialists where available (https://github.com/msitarzewski/agency-agents); role names here describe responsibilities, not guaranteed agent IDs. The project must also work with a single Codex agent.

## First prompt
Read the repository. Implement the first unchecked issue in docs/ROADMAP.md, with its acceptance criteria. Do not start later issues until tests pass. Explain changes and any unverified checks.

## Existing application
Keep the Flask entry point in backend/app.py and the Next.js client in frontend.
Use the root requirements.txt for development and run python -m pytest -q from
the repository root. Keep simulator tests independent of uploaded genomes,
external services and database contents.
