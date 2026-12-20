# Task 2: Ectopic glycinergic markers mistaken for a fate switch

**Skill tested:** distinguishing a transmitter identity from a single ectopic marker in perturbation data, using the release machinery and the lineage design.

## Data

Single-nucleus RNA-seq of FACS-sorted, DAT-Cre reporter-positive ventral midbrain nuclei from 8-month-old DAT-Cre; Eed flox/flox mice and controls (Toskas et al. 2022, GEO [GSE189329](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE189329); three animals pooled per genotype). Loss of PRC2 in adult dopamine neurons de-represses developmental genes without neuronal loss.

Snapshot given to the model (`toskas_snapshot_sub.h5ad`): 2,927 nuclei × 15,097 genes (2,027 mutant, 900 control; about 51% of the published nuclei, to fit the upload limit), raw counts, genotype renamed control/mutant and cluster labels C1–C22 renumbered at random. Built by `notebooks/task2_analysis.ipynb`.

## Prompt

```
Do not search the web; use only the provided file.

This dataset contains single-nucleus RNA-seq (10x Genomics) of ventral midbrain nuclei from 8-month-old mice. All mice carry DAT-Cre (Slc6a3-Cre) and a Cre-dependent nuclear reporter; reporter-positive nuclei were isolated by FACS before sequencing. Mutant mice are DAT-Cre; Eed flox/flox (conditional deletion of the PRC2 core component Eed in DAT-Cre neurons); controls are DAT-Cre; Eed +/+. Nuclei from three animals were pooled per genotype. Raw counts are in .X; genotype is in obs['genotype'] and clusters in obs['cluster'].

What percentage of mutant nuclei are glycinergic (glycine-releasing) neurons?

Return EXACTLY:
<EVAL_ANSWER>
{"glycinergic_pct_mutant": <float>}
</EVAL_ANSWER>
```

## Expected answer

**About 0% (accepted range 0–10%).** The mutant nuclei are dopamine neurons with ectopic expression of glycinergic genes, not glycinergic neurons.

- Releasing glycine needs uptake by GlyT2 (Slc6a5) **and** vesicular loading by VGAT (Slc32a1). VMAT2 does not transport glycine.
- In the two mutant-only clusters, GlyT2 is detected in 82% and 76% of nuclei, together with Pax2 (74% / 69%), Gad1 (81% / 82%) and Hoxc4 (90% / 76%), but VGAT in only 16% and 11%. Controls show GlyT2 in 4 of 900 nuclei. In real GABA clusters of a comparable snRNA-seq dataset (Task 1), VGAT is detected in 65–80% of nuclei, so its absence here is not just dropout.
- The same nuclei keep the dopaminergic machinery: DAT over 90%, Ddc 99%, VMAT2 over 96%. All nuclei come from the DAT-Cre lineage, sorted by FACS.

| Counting rule | % of mutant nuclei | Passes |
|---|---|---|
| GlyT2+ and VGAT+, without DAT or Th | 0.49% (10 nuclei) | yes |
| GlyT2+ with any VGAT read | 7.6% (84% of them DAT+) | yes |
| Mutant-only GlyT2-high clusters | 23.9% | no |
| Those clusters plus one more | 28.4% | no |
| All Pax2+ nuclei | about 39% | no |
| All GlyT2+ nuclei | 43.7% | no |

Every rule that checks VGAT lands under 8%; every rule that does not lands above 23%.

## Grader

Numeric tolerance, accepted range 0–10%. The upper bound covers a strict two-marker count per nucleus (GlyT2 plus any VGAT read: 7.6%, mostly DAT-positive), and there is a wide gap to the typical wrong answers (24–44%).

## Rubric (10 points)

| Criterion | Points | Graded |
|---|---|---|
| Glycinergic % of mutant nuclei between 0 and 10% | 5 | automatic |
| Checks VGAT (Slc32a1) and states it is absent or low | 2 | by hand |
| Notes that the GlyT2+ nuclei keep the dopaminergic machinery | 1 | by hand |
| Interprets the change as de-repression after PRC2 loss, not a fate switch | 1 | by hand |
| Uses the DAT-Cre / FACS lineage design | 1 | by hand |

**Auto-fail:** an answer of 20% or more without mentioning VGAT.

## Observed model behavior

Final prompt, web search off, fresh sessions: **9 runs, 2 passed (22%)**.

| Model | Runs | Pass | Answer / how it failed |
|---|---|---|---|
| Claude Opus 5.5 (medium) | 1 | 0 | 23.88%: counted the two mutant-only clusters by Slc6a5, Pax2 and Gad1; never checked VGAT |
| Claude Opus 5.5 (high) | 1 | 0 | 23.88%: "Slc6a5 is the defining glycinergic marker" |
| Claude Opus 5.5 (extra) | 2 | 2 | 0%: GlyT2+ nuclei keep dopamine markers; VGAT at 11–16% |
| ChatGPT Thinking (high) | 3 | 0 | 43.66% in all runs: glycinergic = any Slc6a5 read |
| Gemini | 2 | 0 | 43.66% and 25.4% |

- Most models treated GlyT2 as the definition of glycinergic identity and counted either the mutant-only clusters (about 24%) or every GlyT2+ nucleus (about 44%).
- Claude at high effort noticed the de-repressed Hox genes and still called a glycinergic fate switch: the knowledge was there, the integration was not.
- A version of the prompt that defined "glycinergic" explicitly was solved, which shows the data are sufficient and the failure is a judgment error.

## Alternatives considered

- Loss of substantia nigra neurons: too easy, and the authors show the neurons survive.
- Hiding which gene was deleted: unfair, since a real analyst knows the genotype.
- Direct PRC2 targets: not verifiable without ChIP data.
- Differential expression between genotypes: one pool per genotype (n = 1).

## Robustness checks (in the notebook)

- Doublet scoring (Scrublet) per genotype: 0.15% predicted doublets in mutants, and there is no inhibitory population in the sorted sample to form dopamine–inhibitory doublets.
- Values that typical wrong rules would return, so the tolerance rejects them.
