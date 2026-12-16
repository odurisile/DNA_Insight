"use client";

import { Link, Stack, Tooltip, Typography } from "@mui/material";

const GENE_DETAILS = {
  HERC2: "Regulates pigmentation partly by controlling OCA2 expression; variants near HERC2 strongly influence eye color.",
  OCA2: "Encodes a melanosomal protein involved in melanin production and variation in eye, skin, and hair color.",
  MC1R: "Controls melanocyte pigment signaling; variants are associated with red hair and differences in skin pigmentation.",
  SLC24A5: "Encodes a melanosomal ion exchanger with a major role in human skin pigmentation.",
  SLC45A2: "Helps regulate melanosome function and contributes to skin, hair, and eye pigmentation.",
  APOE: "Encodes a lipid-transport protein; common variants influence cholesterol handling and Alzheimer disease risk.",
  ABO: "Encodes a glycosyltransferase that determines the A, B, AB, or O blood group.",
  RHD: "Encodes the RhD red-cell antigen used to classify blood as Rh positive or Rh negative.",
  HFE: "Helps regulate iron absorption; some variants are associated with hereditary hemochromatosis.",
  LCT: "Encodes lactase, the enzyme that digests lactose.",
};

// GRCh38 gene records used by Atlas' locus deep links.
const ATLAS_GENE_LOCI = {
  HERC2: { id: "ENSG00000128731", interval: "chr15:28111039-28322179" },
  OCA2: { id: "ENSG00000104044", interval: "chr15:27754859-28099664" },
  SLC24A5: { id: "ENSG00000188467", interval: "chr15:48120990-48142698" },
  SLC45A2: { id: "ENSG00000164175", interval: "chr5:33943530-33986124" },
  TYR: { id: "ENSG00000077498", interval: "chr11:89177875-89295759" },
  MC1R: { id: "ENSG00000258839", interval: "chr16:89912119-89920977" },
  IRF4: { id: "ENSG00000137265", interval: "chr6:391739-411443" },
  APOE: { id: "ENSG00000130203", interval: "chr19:44903787-44909396" },
  LCT: { id: "ENSG00000115850", interval: "chr2:135787850-135837184" },
  CYP1A2: { id: "ENSG00000140505", interval: "chr15:74748795-74756607" },
  MTHFR: { id: "ENSG00000177000", interval: "chr1:11785723-11806455" },
  ACTN3: { id: "ENSG00000248746", interval: "chr11:66546395-66563334" },
  AGT: { id: "ENSG00000135744", interval: "chr1:230690776-230745576" },
  CHRNA5: { id: "ENSG00000169684", interval: "chr15:78565484-78596443" },
  ALDH2: { id: "ENSG00000111275", interval: "chr12:111766887-111817532" },
  "HLA-DQB1": { id: "ENSG00000179344", interval: "chr6:32640622-32668383" },
  "HLA-DQA1": { id: "ENSG00000196735", interval: "chr6:32628179-32659533" },
  HFE: { id: "ENSG00000010704", interval: "chr6:26087226-26098343" },
  GLI3: { id: "ENSG00000106571", interval: "chr7:41929597-42264265" },
  EDAR: { id: "ENSG00000135960", interval: "chr2:108894471-108989372" },
  GC: { id: "ENSG00000145321", interval: "chr4:71713531-71805527" },
  DHCR7: { id: "ENSG00000172893", interval: "chr11:71428193-71452868" },
  CYP2R1: { id: "ENSG00000186104", interval: "chr11:14877349-14892262" },
  PPARGC1A: { id: "ENSG00000109819", interval: "chr4:23755041-23904089" },
  PPARA: { id: "ENSG00000186951", interval: "chr22:46149924-46243755" },
  ABO: { id: "ENSG00000175164", interval: "chr9:133233278-133276024" },
  RHD: { id: "ENSG00000187010", interval: "chr1:25272393-25330445" },
  RGS16: { id: "ENSG00000143333", interval: "chr1:182598623-182604394" },
  PER3: { id: "ENSG00000049246", interval: "chr1:7784183-7845181" },
  ASB1: { id: "ENSG00000065802", interval: "chr2:238426742-238452250" },
  COMT: { id: "ENSG00000093010", interval: "chr22:19941371-19969975" },
  OPRM1: { id: "ENSG00000112038", interval: "chr6:154010496-154246867" },
  SCN9A: { id: "ENSG00000169432", interval: "chr2:166195185-166376001" },
  TAS2R38: { id: "ENSG00000257138", interval: "chr7:141972631-141973773" },
};

function splitGenes(gene) {
  return String(gene || "").split("/").map((value) => value.trim()).filter(Boolean);
}

function atlasGeneUrl(symbol) {
  const url = new URL("https://deepmind.google.com/science/alphagenome/atlas");
  const locus = ATLAS_GENE_LOCI[symbol];
  if (locus) {
    url.searchParams.set("q", locus.id);
    url.searchParams.set("m", "locus");
    url.searchParams.set("i", locus.interval);
    url.searchParams.set("lItems", "avi,section:RNA_SEQ,section:DNASE,section:DNASE:REF_SCORES");
    url.searchParams.set("f", `GENE_NAME:${symbol}`);
  } else {
    // Keep a usable search link for genes without curated GRCh38 locus data.
    url.searchParams.set("q", symbol);
    url.searchParams.set("m", "entity");
  }
  return url.toString();
}

export default function GeneInfoTooltip({ gene, snps = [], children }) {
  const genes = splitGenes(gene);
  const uniqueSnps = [...new Set(snps.filter(Boolean))];
  const title = (
    <Stack spacing={0.75} sx={{ maxWidth: 360, p: 0.5 }}>
      {genes.map((symbol) => (
        <div key={symbol}>
          <Link
            href={`https://www.ncbi.nlm.nih.gov/gene/?term=${encodeURIComponent(`${symbol}[sym] AND human[orgn]`)}`}
            target="_blank"
            rel="noopener noreferrer"
            color="inherit"
            fontWeight={700}
          >
            {symbol}
          </Link>
          <Typography variant="caption" display="block">
            <Link
              href={atlasGeneUrl(symbol)}
              target="_blank"
              rel="noopener noreferrer"
              color="inherit"
              onClick={(event) => event.stopPropagation()}
            >
              Analyze in AlphaGenome Atlas ↗
            </Link>
          </Typography>
          <Typography variant="caption" display="block">
            {GENE_DETAILS[symbol] || "A gene represented in this report's supported variant panel."}
          </Typography>
        </div>
      ))}
      {uniqueSnps.length > 0 && (
        <div>
          <Typography variant="caption" fontWeight={700}>SNPs</Typography>
          <Stack direction="row" gap={1} flexWrap="wrap">
            {uniqueSnps.map((rsid) => (
              <Link
                key={rsid}
                href={`https://www.ncbi.nlm.nih.gov/snp/${encodeURIComponent(rsid)}`}
                target="_blank"
                rel="noopener noreferrer"
                color="inherit"
                onClick={(event) => event.stopPropagation()}
              >
                {rsid}
              </Link>
            ))}
          </Stack>
        </div>
      )}
    </Stack>
  );

  return (
    <Tooltip title={title} arrow interactive enterTouchDelay={0} leaveDelay={250}>
      <span style={{ cursor: "help", textDecoration: "underline dotted", textUnderlineOffset: 3 }}>
        {children || gene}
      </span>
    </Tooltip>
  );
}
