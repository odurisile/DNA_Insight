"use client";

import { useState } from "react";
import {
  Alert,
  Button,
  Card,
  CardContent,
  Chip,
  Divider,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { scoreAlphaGenomeVariant } from "@/lib/api";

function atlasUrl(variant) {
  const url = new URL("https://deepmind.google.com/science/alphagenome/atlas");
  url.searchParams.set("q", variant);
  url.searchParams.set("m", "variant");
  url.searchParams.set("lItems", "avi,section:RNA_SEQ,section:DNASE,section:CHIP_TF");
  return url.toString();
}

export default function AlphaGenomeVariantPanel({ title = "Explore a variant with AlphaGenome" }) {
  const [variant, setVariant] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function onSubmit(event) {
    event.preventDefault();
    if (!variant.trim()) return;

    setLoading(true);
    setError("");
    setResult(null);
    try {
      setResult(await scoreAlphaGenomeVariant(variant.trim()));
    } catch (err) {
      setError(err.message || "AlphaGenome scoring failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Card variant="outlined" sx={{ mb: 3 }}>
      <CardContent>
        <Stack spacing={2}>
          <div>
            <Typography variant="h6" gutterBottom>{title}</Typography>
            <Typography variant="body2" color="text.secondary">
              Enter a variant relevant to these results to see predicted molecular-effect evidence and open its Atlas view.
            </Typography>
          </div>

          <Stack component="form" direction={{ xs: "column", sm: "row" }} spacing={1.5} onSubmit={onSubmit} alignItems={{ sm: "flex-start" }}>
            <TextField
              label="Variant (1-based coordinates)"
              placeholder="chr9:128225994:G>A"
              value={variant}
              onChange={(event) => setVariant(event.target.value)}
              helperText="Use GRCh38/hg38, 1-based chr:position:ref>alt format. rsIDs or genotype calls alone are not enough."
              size="small"
              fullWidth
            />
            <Button type="submit" variant="contained" disabled={!variant.trim() || loading} sx={{ whiteSpace: "nowrap", minHeight: 40 }}>
              {loading ? "Scoring…" : "Analyze variant"}
            </Button>
          </Stack>

          <Alert severity="info">
            Only the variant entered here is sent to AlphaGenome for scoring. The app does not save the query or result. Predictions are research information, not a clinical interpretation.
          </Alert>
          {error && <Alert severity="error">{error}</Alert>}

          {result && (
            <Card variant="outlined">
              <CardContent>
                <Stack spacing={1.5}>
                  <Stack direction="row" justifyContent="space-between" alignItems="center" flexWrap="wrap" gap={1}>
                    <Typography variant="subtitle1" fontWeight={700}>{result.variant}</Typography>
                    <Chip label={result.genome_build} size="small" />
                  </Stack>
                  <Divider />
                  <Stack direction="row" spacing={4} flexWrap="wrap" useFlexGap>
                    <div>
                      <Typography variant="caption" color="text.secondary">AVI Phred</Typography>
                      <Typography variant="h6">{result.avi_phred == null ? "Unavailable" : result.avi_phred.toFixed(2)}</Typography>
                    </div>
                    <div>
                      <Typography variant="caption" color="text.secondary">Top predicted feature</Typography>
                      <Typography variant="h6">{result.top_feature?.label || "No feature returned"}</Typography>
                    </div>
                    <div>
                      <Typography variant="caption" color="text.secondary">Top percentile</Typography>
                      <Typography variant="h6">{result.top_percentile == null ? "Unavailable" : `${result.top_percentile.toFixed(3)}%`}</Typography>
                    </div>
                  </Stack>

                  <Typography variant="subtitle2">Predicted molecular-effect evidence</Typography>
                  {result.context ? (
                    <Stack spacing={0.5}>
                      <Typography variant="body2"><strong>Track:</strong> {result.context.track}</Typography>
                      <Typography variant="body2"><strong>Tissue or biosample:</strong> {result.context.biosample || "Not specified"}</Typography>
                      {result.context.gene && <Typography variant="body2"><strong>Associated gene:</strong> {result.context.gene}</Typography>}
                      <Typography variant="body2"><strong>Track effect score:</strong> {result.context.effect_score > 0 ? "+" : ""}{result.context.effect_score.toFixed(4)}</Typography>
                    </Stack>
                  ) : (
                    <Typography variant="body2" color="text.secondary">
                      No tissue-specific assay track context was returned for the leading attribution.
                    </Typography>
                  )}

                  {result.feature_scores?.length > 0 && (
                    <Stack spacing={0.5}>
                      <Typography variant="subtitle2">Feature attributions</Typography>
                      {result.feature_scores.slice(0, 6).map((feature) => (
                        <Stack key={feature.key} direction="row" justifyContent="space-between" gap={2}>
                          <Typography variant="body2">{feature.label}</Typography>
                          <Typography variant="body2" fontWeight={700}>{feature.importance > 0 ? "+" : ""}{feature.importance.toFixed(4)}</Typography>
                        </Stack>
                      ))}
                    </Stack>
                  )}

                  <Button component="a" href={atlasUrl(result.variant)} target="_blank" rel="noopener noreferrer" variant="outlined" sx={{ alignSelf: "flex-start" }}>
                    View variant in AlphaGenome Atlas
                  </Button>
                  <Alert severity="warning">A high model score does not establish disease causation, clinical significance, or an individual health outcome.</Alert>
                </Stack>
              </CardContent>
            </Card>
          )}
        </Stack>
      </CardContent>
    </Card>
  );
}
