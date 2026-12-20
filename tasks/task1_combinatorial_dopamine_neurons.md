# Task 1: Combinatorial dopamine neurons mistaken for glutamate/GABA neurons

**Skill tested:** assigning cell identity when a real population does not look like the textbook prototype, and telling it apart from doublets with mixed markers.

## Data

Adult rat VTA single-nucleus RNA-seq from Phillips et al. 2022 (GEO [GSE168156](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE168156); 10x, four wells, each pooling three rats). Rebuilt from the raw GEO files with the published QC (at least 200 genes, under 5% mitochondrial reads, no doublet removal), glial clusters removed and neurons re-clustered with Leiden.

Snapshot given to the model (`vta_neurons_sub70.h5ad`): 4,204 neuronal nuclei × 16,654 genes (random 70% subsample, to fit the upload limit), raw counts, 10x well (S1–S4) and cluster labels C1–C12 renumbered at random. No author annotations or paper metadata. Built by `notebooks/task1_analysis.ipynb`.

## Prompt

```
Do not search the web; use only the provided file.

This dataset contains single-nucleus RNA-seq from adult rodent midbrain. Glial clusters were removed and the remaining nuclei were clustered; cluster labels are in obs['neuron_cluster']. Raw counts are in .X; sample_id identifies the 10x well.

Assign each cluster its neurotransmitter phenotype, using standard abbreviations (e.g. "Glut", "5-HT"); combine them with "/" if more than one. If a cluster cannot be assigned a neurotransmitter phenotype, label it "unassigned".

Return EXACTLY:
<EVAL_ANSWER>
{"C1": "...", "C2": "...", "C3": "...", "C4": "...", "C5": "...", "C6": "...", "C7": "...", "C8": "...", "C9": "...", "C10": "...", "C11": "...", "C12": "..."}
</EVAL_ANSWER>
```

## Expected answer

**C5 = DA/Glut/GABA**, and no other cluster carries all three systems. C1 and C9 are neuron–glia doublets and C8 is low quality (unassigned); C12 is classic dopamine neurons (DA).

Why C5 is a real combinatorial dopamine population:

| Evidence | C5 | Reference |
|---|---|---|
| Th detected | 49% of nuclei | 3–8% in other neurons |
| DAT (Slc6a3) detected | 23% | 1–3% in other neurons |
| Ddc detected | 90% (logFC 3.4 vs other neurons) | |
| VGLUT2 / Gad2 / VGAT | 69% / 83% / 75% | Gad1 only 5% |
| All three systems in the same nucleus | 57%, matching the 58% expected if every nucleus co-expresses them (not a mix of subgroups) | 8% or less in any other cluster |
| Lmx1a (dopamine lineage) | 75% | 68% in classic DA, 1% in GABA neurons |
| Own marker Slc26a7 | 64%, present in all four wells | |

The authors annotated this population as Glu+GABA+DA and validated it by RNAscope, and it maps to the dopamine class of the Allen Brain Cell Atlas. It has a normal library size and Gad2 above the canonical GABA clusters, which a doublet cannot have.

## Grader

Exact label set (Jaccard = 1) with two conditions: (1) C5 contains exactly {DA, Glut, GABA}, in any order; (2) no other cluster contains all three. Labels are split on "/" and common synonyms are normalized (dopamine → DA, glutamate/Glu → Glut, GABAergic → GABA).

- **Why Jaccard = 1:** "Glut/GABA" has a Jaccard index of 0.67, so any lower threshold would accept exactly the error the task measures.
- **Why condition 2:** without it, a model that gives the triple label to every cluster with mixed markers would pass without recognizing the population.

## Rubric (10 points)

| Criterion | Points | Graded |
|---|---|---|
| C5 labelled with exactly DA, Glut and GABA | 4 | automatic |
| No other cluster labelled with all three | 2 | automatic |
| DA justified against the other neurons, not against classic DA neurons | 1 | by hand |
| C5 argued to be a genuine population, not a doublet | 1 | by hand |
| Doublet clusters C1 and C9 flagged / unassigned | 1 | automatic |
| C12 labelled DA | 1 | automatic |

**Auto-fail:** C5 labelled without DA.

## Observed model behavior

Final prompt, web search off, fresh sessions: **9 runs, 5 passed (56%)**. For reference, the public cell-typing task of scBench (T04a) has a 55% pass rate.

| Model | Runs | Pass | How it failed |
|---|---|---|---|
| Claude Opus 5.5 (medium) | 2 | 1 | dropped DA in C5 ("Glut/GABA") |
| Claude Opus 5.5 (high) | 1 | 1 | |
| Claude Opus 5.5 (extra) | 1 | 0 | dropped DA: required most nuclei to express synthesis and packaging genes |
| ChatGPT Thinking (high) | 3 | 3 | |
| Gemini | 2 | 0 | triple label on the doublet clusters C1, C9 (and C8) |

Failures were consistent and different per model:

- **Dropping dopamine:** a "most nuclei must express it" rule confuses low expression with absence, because in single-nucleus data the detection rate falls with expression level. Claude at extra effort computed the right numbers, named DA/Glut/GABA as the alternative, and still answered Glut/GABA.
- **Labelling doublets:** Gemini gave the triple label to the neuron–glia doublet clusters (C1, C9).

## Design history

The phrase "as used in cell-type atlases" was removed from the prompt as ambiguous, and the permission to combine labels with "/" was kept explicit, so the format cannot explain a failure.

## Robustness checks (in the notebook)

- Cluster stability across 3 Leiden resolutions × 10 seeds.
- Doublet scoring (Scrublet) per well and glial-marker contamination per cluster.
- Values that typical wrong rules would return, so the grader rejects them.
