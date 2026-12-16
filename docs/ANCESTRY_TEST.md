# Height ancestry test investigation

The existing [height test](../backend/tests/test_height_ancestry_inference.py)
expects EUR to exceed AFR for two synthetic GG calls. The test, its
[fixture](../backend/tests/fixtures/height_aims_small.csv) and the
[likelihood implementation](../backend/utils/height_pipeline/ancestry.py)
are unchanged from commit `3cf4c7df`, before DNA-01. This code path does
not use the inheritance simulator.

## Why the comparison fails

`_genotype_likelihood` treats each panel frequency p as the frequency of
`allele1`. G is `allele2` at both sites. The GG likelihood is therefore
(1 − p)² at each site. Combining both sites gives AFR a weight of
0.95² × 0.90² = 0.731025 and EUR a weight of 0.05² × 0.02² = 0.000001.
Normalization across the five fixture labels preserves this ordering.

Direct calls to `infer_global_ancestry` using the fixture and `min_snps=1`
returned status `ok` with two markers in both cases.

| rs1426654 | rs16891982 | AFR weight | EUR weight |
|---|---|---:|---:|
| GG | GG | 0.99911026 | 0.00000137 |
| AA | CC | 0.00000925 | 0.32085195 |

These are normalized synthetic fixture weights with no calibration for
individual ancestry. Reproduce the failing assertion from the repository
root with `python -m pytest -q backend/tests/test_height_ancestry_inference.py`.

## Separate follow-up

Document which allele the panel frequencies describe. Under the current
`allele1` convention, check both rows above as opposite-direction test
cases. Verify the source panel convention before changing any production
calculation. DNA-02 leaves the existing test and estimator unchanged.
