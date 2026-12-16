# Architecture

```mermaid
flowchart LR
 A[Synthetic bins] --> B[POST /inheritance/simulate]
 B --> C[One toy child]
 D[Phased synthetic intervals] --> E[POST /inheritance/segments]
 E --> F[Validate both copies of autosomes 1 through 22]
 F --> G[Physical span fractions]
```
Starter uses equal-width toy bins, independent switching with a fixed per-boundary probability, one chromosome and two phased haplotypes per parent. Not a biological calibration or individual prediction. Real work requires recombination maps, phase and reference uncertainty, chromosome-specific inheritance and validated methods. Never infer identity, health or parentage from this toy model.

Genetic maps, Monte Carlo simulation and chromosome visualization remain planned.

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

## DNA-02 phased segments

The new route accepts one synthetic diploid genome. Maternal and paternal
origin are supplied assumptions. The server performs no phasing, ancestry
calling, liftover or recombination. Keeping this representation separate
avoids assigning fabricated genomic positions to the original bins.

The offline chromosome table uses the **Chromosome lengths** section of
the Genome Reference Consortium records for
[GRCh37](https://www.ncbi.nlm.nih.gov/grc/human/data?asm=GRCh37)
and [GRCh38](https://www.ncbi.nlm.nih.gov/grc/human/data?asm=GRCh38),
checked 2026-12-15. Primary autosomes span 2,881,033,286 and 2,875,001,522 bp
per copy respectively, including estimated assembly gaps. Sex chromosomes,
mitochondrial DNA, alternate loci and unplaced sequences are excluded.

PhasedGenome.parse stores immutable Segment records in memory for the request.
Each phase is sorted by chromosome and start. A cursor per chromosome begins
at zero, must equal every next start and must finish at the reference length.
This detects gaps, overlaps and missing chromosomes independently on each
copy. Sorting takes O(n log n) time and validation uses O(n) memory.
No database schema or retention changes are required.

Each interval adds end minus start base pairs to its exact label. Divide
by the total span of one copy for phase fractions or both for combined
fractions. Confidence is metadata. The denominator includes any explicitly
unknown span and assembly gaps. These synthetic counts do not measure
callable sequence, genetic distance or calibrated individual ancestry.
