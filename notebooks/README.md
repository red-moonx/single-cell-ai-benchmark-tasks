# Notebooks

| Notebook | What it does |
|---|---|
| `task1_analysis.ipynb` | Rebuilds the rat VTA dataset from GEO GSE168156, clusters neurons, maps clusters to Phillips et al., checks doublets and cluster stability, builds the anonymized snapshot (`vta_neurons_sub70.h5ad`) and derives the ground truth. An appendix keeps an earlier task design (Gch1 / dopamine synthesis capacity) for reference. |
| `task2_analysis.ipynb` | Loads GEO GSE189329 counts, clusters, builds the anonymized snapshot (`toskas_snapshot_sub.h5ad`), derives the ground truth (GlyT2 vs VGAT vs dopaminergic machinery), checks doublets and computes the values returned by typical wrong approaches. |

Raw data go in `data/` (not tracked by git); see the main README.

The notebooks are stored without outputs. The key results (cluster statistics, ground truth and the values returned by typical wrong approaches) are reported in the task cards in `tasks/`.
