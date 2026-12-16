# Architecture

```mermaid
flowchart LR
 A[Synthetic phased parents] --> B[Recombination simulator]
 B --> C[Monte Carlo children]
 C --> D[Ancestry summaries]
 D --> E[Flask API / existing UI]
```
Starter uses equal-width toy bins, independent switching with a fixed per-boundary probability, one chromosome and two phased haplotypes per parent. Not a biological calibration or individual prediction. Real work requires recombination maps, phase and reference uncertainty, chromosome-specific inheritance and validated methods. Never infer identity, health or parentage from this toy model.

All components beyond the starter implementation are planned, not deployed.

## DNA-01 integration decision

The existing backend creates one Flask app in backend/app.py. Register the
blueprint there and keep the package under backend so the existing launch
command resolves it alongside utils. Root pytest configuration mirrors that
import path. The route shares the configured CORS origins.

The simulator uses request-local random state and returns JSON directly.
It neither writes uploads nor queries SQLite gwas_snps or DuckDB nih_data.
No migration or external scoring service is required. The Next.js parent
upload flow continues to use /upload_parents. The simulator has no UI yet.
See [the API contract](INTEGRATION.md).
