# Reproducible calculations: municipal electric-mobility assessment (2024)

**Manuscript ID:** 11012  
**Journal:** IEEE Latin America Transactions  
**Title:** Comparative Assessment of Electric Mobility Potential in Urban and Intermediate Regions of Colombia and Mexico

## Scope and reproducibility

This repository is a curated computational supplement prepared from the authors' working spreadsheet `Matriz_trazabilidad_electromovilidad_v31_escenarios_evidencia_debil(2).xlsx`, checked against the revised manuscript (v23). It **reproduces the quantitative tables and sensitivity calculations**, not the original collection or independent historical verification of every documentary source.

The cross-sectional cut-off is **December 31, 2024**, and the observational unit is the **central municipality**, not the wider metropolitan area. The six municipalities are Pasto, Bucaramanga, Medellín, Guadalajara, León, and Querétaro. Four *ordinal* dimensions are assessed: public policies (PP), public charging infrastructure (CI), public-sector participation (SP), and private-sector participation (PR).

**Distinguish these three data layers:**

1. `strict_rating` is the documented, technically adjudicated V29 classification (15 values in {1,2,3}; 9 **ND** = not determinable). These are the ratings reported in manuscript Table III.
2. `forced_hypothesis` fills the nine ND cells **only for illustrative sensitivity analysis**. These entries are **not verified municipal scores**.
3. `five_cell_stress_hypothesis` changes five of those imputed values from 2 to 1 (T07, T31, T04, T10 and T34). Again, these are **hypotheses**, not evidence of absence.

No statistically validated, complete six-city readiness ranking is derived from these data. The exploratory six-city averages under forced completion must **never** be described as empirical readiness rankings.

## Files

| Path | Contents |
| --- | --- |
| `data/municipal_ratings_2024.csv` | All 24 records, strict ratings, exploratory alternatives, confidence labels, public URLs where available, and evidence caveats. |
| `data/independent_assessor_ratings.csv` | Original assessor A/B codings for all 24 records from V26 DOS EVAL. |
| `data/weight_scenarios.csv` | Four illustrative weighting vectors; these were not inferred by AHP, an expert survey, or calibration. |
| `data/workbook_reference_sensitivity.csv` | The 48 cached sensitivity results from V31 SENSIBILIDAD, used solely for numerical cross-checks. |
| `municipal_assessment_2024.xlsx` | Curated, reader-friendly workbook based on those CSV files. |
| `scripts/reproduce_results.py` | Standalone Python program recalculating the main results. |
| `results/*.csv` | Outputs regenerated and validated by the script. |
| `results/verification_summary.txt` | Human-readable verification summary. |

## Reproduction (Python standard library only)

Install **Python 3.9 or newer**. No external packages or internet connection are required.

From the repository root, run:

```bash
python scripts/reproduce_results.py
```

This regenerates every file in `results/` and verifies the calculated outputs against both the revised manuscript and the workbook's saved sensitivity values. The script stops with an error if a required integrity check fails.

## Quantitative definitions

**Coverage:** Count all 24 strict municipality–dimension records. Exactly 15 have numeric categories; nine are ND. Only Medellín and León have four numeric categories each.

**Inter-rater agreement:** Only assessor pairs that are jointly numerical are considered (n=15; 14 exact agreements). The remaining nine pairs contain at least one ND and are not assigned an ordinal fourth category. The linear weight for categories i and j in {1,2,3} is `1 - abs(i-j)/2` (agreement weights). Weighted Cohen's kappa is `(Po-Pe)/(1-Pe)`, where `Po` is the observed weighted agreement and `Pe` is the marginal-independence expected weighted agreement. The script reproduces κ ≈ 0.776119 (rounded in the article to 0.776). This is agreement on the restricted subset, **not** reliability over all 24 records.

**Pairwise ordinal concordance:** For each dimension, assign 1 when city A has a higher *ordered category* than city B, 0.5 on equality, and 0 otherwise. Take the weighted sum across the four dimensions. No arithmetic distances between ordinal levels are assumed. In the strict matrix, only the complete Medellín–León pair is evaluated.

**Exploratory sensitivity:** The forced and five-cell stress matrices are compared pairwise for every ordered city pair under all four weight vectors. The mean concordance for a city is the average of its five directed pairwise comparisons. These are exploratory **conditional scores only**; they do not fill evidence gaps or establish a six-city ranking. Manuscript Table V reports the **equal-weight** results; the full four-weight results are provided as a computational supplement.

## Expected manuscript results

- **Table III:** 24 records; 15 numeric / 9 ND; only Medellín and León complete.
- **Assessor agreement:** 14/15 = 93.3%; linear weighted κ = 0.776 (rounded).
- **Table IV, Medellín relative to León:** 0.625 (Equal), 0.675 (Institution-oriented), 0.600 (Infrastructure-oriented), 0.575 (Market-oriented).
- **Table V, equal weights, forced → stress:** Pasto 0.550→0.375; Bucaramanga 0.400→0.525; Medellín 0.675→0.800; Guadalajara 0.550→0.225; León 0.550→0.675; Querétaro 0.275→0.400.

## Provenance and limitations

- Extracted from the supplied V31 workbook and cross-checked against the revised manuscript (v23). The underlying 64-sheet working workbook is intentionally **not redistributed**; it contains historical drafts, internal decisions, and preliminary ratings.
- `public_source_url` reproduces links from the authors' workbook **without independently verifying their present availability**. Blank URLs mean the curated V31 sheet refers to earlier source-audit worksheets rather than giving a direct link; they are not proof that no evidence exists.
- The supplied working spreadsheet labels some strict adjudications as subject to final author ratification; authors must verify all source attributions and approvals before public release.
- Late-published retrospective records can describe 2024 events but should not be misrepresented as documents published in 2024. Neither the weighting scenarios nor the filled ND values are measured policy effects, power-grid simulations, emissions calculations, or a predictive model.
- **No software license is included.** The authors should approve their preferred license and review public disclosure before publishing the repository.

## Contact / citation

For correspondence, refer to **IEEE LATAMT manuscript 11012** and the manuscript's corresponding author. Once the article has a definitive publication reference and DOI, add them here.
