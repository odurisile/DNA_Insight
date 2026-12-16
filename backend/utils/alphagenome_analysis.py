"""On-demand AlphaGenome AVI scoring for one user-selected variant.

This module deliberately keeps the request stateless: it accepts a variant
string, sends that query to AlphaGenome, and returns only the score evidence.
It does not accept or store a raw genotype file.
"""

import math
import os


FEATURE_LABELS = {
    "MERGED_SPLICING": "Splicing",
    "MAX_ABS_RNA_SEQ": "RNA-seq",
    "MAX_ABS_ATAC": "ATAC-seq",
    "MAX_ABS_DNASE": "DNASE-seq",
    "MAX_ABS_CHIP_TF": "ChIP transcription factor binding",
    "MAX_ABS_CHIP_HISTONE": "ChIP histone modification",
    "MAX_ABS_CAGE": "CAGE transcription",
    "MAX_ABS_PROCAP": "PRO-cap transcription",
    "MAX_ABS_POLYADENYLATION": "Polyadenylation",
    "MAX_ABS_CONTACT_MAPS": "3D genome contacts",
    "ALPHAMISSENSE": "AlphaMissense protein impact",
    "CACTUS_241_WAY": "Cactus evolutionary conservation",
    "PROTEIN_TERMINATION": "Protein termination",
    "START_LOST": "Start lost",
    "STOP_LOST": "Stop lost",
    "PHASTCONS_470_WAY": "PhastCons evolutionary conservation",
    "IS_INSERTION": "Insertion",
    "IS_DELETION": "Deletion",
}

FEATURE_SCORERS = {
    "MERGED_SPLICING": ("SPLICE_SITES", "SPLICE_SITE_USAGE", "SPLICE_JUNCTIONS"),
    "MAX_ABS_RNA_SEQ": ("RNA_SEQ",),
    "MAX_ABS_ATAC": ("ATAC",),
    "MAX_ABS_DNASE": ("DNASE",),
    "MAX_ABS_CHIP_TF": ("CHIP_TF",),
    "MAX_ABS_CHIP_HISTONE": ("CHIP_HISTONE",),
    "MAX_ABS_CAGE": ("CAGE",),
    "MAX_ABS_PROCAP": ("PROCAP",),
    "MAX_ABS_POLYADENYLATION": ("POLYADENYLATION",),
    "MAX_ABS_CONTACT_MAPS": ("CONTACT_MAPS",),
}


def _matrix_values(matrix):
    value = matrix.X
    if hasattr(value, "toarray"):
        value = value.toarray()
    try:
        import numpy as np

        return np.asarray(value, dtype=float)
    except (TypeError, ValueError):
        return None


def _top_track_context(client, variant_obj, feature_key):
    scorer_names = FEATURE_SCORERS.get(feature_key, ())
    if not scorer_names:
        return None

    scores = client.query_variant(variant_obj, requested_scorers=list(scorer_names))
    candidates = []
    for scorer_name in scorer_names:
        matrix = scores.get(scorer_name)
        values = _matrix_values(matrix) if matrix is not None else None
        if values is None or not values.size:
            continue

        flat_idx = int(abs(values).argmax())
        row_idx, track_idx = divmod(flat_idx, values.shape[1]) if values.ndim > 1 else (0, flat_idx)
        track_idx = min(track_idx, max(0, len(matrix.var) - 1))
        track = matrix.var.iloc[track_idx] if len(matrix.var) > track_idx else {}
        obs = matrix.obs.iloc[min(row_idx, len(matrix.obs) - 1)] if len(matrix.obs) else {}
        candidates.append({
            "scorer": scorer_name,
            "biosample": str(track.get("biosample_name", "") or ""),
            "track": str(track.get("name", scorer_name) or scorer_name),
            "ontology_curie": str(track.get("ontology_curie", "") or ""),
            "gene": str(obs.get("gene_name", "") or ""),
            "effect_score": float(values.reshape(-1)[flat_idx]),
        })

    if not candidates:
        return None
    return max(candidates, key=lambda item: abs(item["effect_score"]))


def score_variant(variant_text):
    api_key = os.environ.get("ALPHAGENOME_API_KEY")
    if not api_key:
        raise RuntimeError("AlphaGenome is not configured. Add ALPHAGENOME_API_KEY to the project .env and restart the backend.")

    try:
        from alphagenome.atlas import atlas
        from alphagenome.data import genome
    except ImportError as exc:
        raise RuntimeError("The AlphaGenome SDK is not installed. Install the backend requirements and restart the backend.") from exc

    normalized = variant_text if variant_text.lower().startswith("chr") else f"chr{variant_text}"
    variant = genome.Variant.from_str(normalized)
    client = atlas.create(api_key)
    scores = client.query_variant(
        variant,
        requested_scorers=["AVI_SCORE", "AVI_SCORE_FEATURE_IMPORTANCE"],
    )

    avi = scores.get("AVI_SCORE")
    avi_values = _matrix_values(avi) if avi is not None else None
    if avi_values is None or not avi_values.size:
        raise RuntimeError("AlphaGenome returned no AVI score for this variant.")

    feature_matrix = scores.get("AVI_SCORE_FEATURE_IMPORTANCE")
    importance_values = _matrix_values(feature_matrix) if feature_matrix is not None else None
    feature_scores = []
    if importance_values is not None and importance_values.size:
        names = list(feature_matrix.var["name"]) if "name" in feature_matrix.var.columns else list(feature_matrix.var_names)
        for index, value in enumerate(importance_values.reshape(-1)):
            key = str(names[index]) if index < len(names) else f"feature_{index + 1}"
            feature_scores.append({
                "key": key,
                "label": FEATURE_LABELS.get(key, key),
                "importance": float(value),
            })
        feature_scores.sort(key=lambda item: abs(item["importance"]), reverse=True)

    cdf = None
    if avi is not None and "quantiles" in avi.layers:
        quantiles = avi.layers["quantiles"]
        if hasattr(quantiles, "toarray"):
            quantiles = quantiles.toarray()
        cdf = float(quantiles.reshape(-1)[0])
    tail_quantile = max(1e-7, 1.0 - cdf) if cdf is not None else None
    phred = -10.0 * math.log10(tail_quantile) if tail_quantile is not None else None

    top_feature = feature_scores[0] if feature_scores else None
    context = _top_track_context(client, variant, top_feature["key"]) if top_feature else None
    return {
        "variant": normalized,
        "genome_build": "GRCh38 / GENCODE v46",
        "avi_raw": float(avi_values.reshape(-1)[0]),
        "avi_phred": phred,
        "avi_tail_quantile": tail_quantile,
        "top_percentile": tail_quantile * 100.0 if tail_quantile is not None else None,
        "top_feature": top_feature,
        "feature_scores": feature_scores,
        "context": context,
        "interpretation": "Research prediction of molecular or functional effects only; not a clinical interpretation.",
    }
