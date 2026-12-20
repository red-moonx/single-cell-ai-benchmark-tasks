# Single-cell AI benchmark tasks

Two expert-level benchmark tasks that test whether AI models reason correctly about **cell identity** in single-nucleus RNA-seq data. Both are built from public datasets, have one verifiable answer and a deterministic grader, and target a decision point where a plausible shortcut gives a confident wrong answer.

| Task | Question | Trap | Pass rate (9 runs) |
|---|---|---|---|
| [1. Combinatorial dopamine neurons](tasks/task1_combinatorial_dopamine_neurons.md) | Assign a neurotransmitter phenotype to each neuronal cluster of rat VTA | Dropping dopamine from a real population with weaker dopamine machinery, or labelling neuron–glia doublets | 5/9 |
| [2. Ectopic glycinergic markers](tasks/task2_ectopic_glycinergic_markers.md) | What % of mutant nuclei are glycine-releasing neurons after PRC2 (Eed) loss in dopamine neurons? | Taking one ectopic marker (GlyT2) as proof of a new identity, without checking VGAT or the lineage | 2/9 |

The two tasks catch opposite errors: **under-reading** a weak but real signal (Task 1) and **over-reading** a single marker (Task 2). No model passed both: ChatGPT solved Task 1 in every run and failed Task 2 in every run, while Claude solved Task 2 only at maximum effort and dropped dopamine in Task 1 even at that level. In one Task 1 run, ChatGPT labelled a GlyT2-positive, VGAT-negative cluster as "Glut/Gly", the Task 2 error in an independent dataset and species. Claude, ChatGPT and Gemini were evaluated with web search off, in fresh sessions.

## What models get wrong

Models were technically strong: every one loaded the data, computed the right percentages and found the relevant genes. They failed at **integrating evidence from different layers** (expression against the right background, co-expression in the same nuclei, release machinery, lineage and experimental design) into one biological conclusion. They also applied inconsistent standards: a rule that dropped dopamine in Task 1 ("most nuclei must express the transporter") would have given the right answer in Task 2 if applied there.

## Design principles

- **Real data, defensible ground truth:** each answer is backed by the original authors' validation (RNAscope, lineage-restricted sorting) and checked in the notebooks.
- **Isolate one decision:** the model receives clustered data, so the task measures annotation, not pipeline choices, and the grader stays deterministic.
- **Neutral, fair prompts:** what a real analyst would know (species, design, genotype), no hints; format excuses removed ("/" and "unassigned" allowed).
- **Strict but fair graders:** exact label sets or a tolerance range chosen so that every expert counting rule passes and every shortcut fails; reasoning scored with a short rubric and an auto-fail for the core error.
- **Contamination guards:** anonymized clusters and samples, renamed genotypes, random subsampling so counts do not match the publications, web search off.
- **Robustness checks:** cluster stability across resolutions and seeds, doublet scoring, and the values that typical wrong rules return.

## Repository

```
tasks/        task cards: data, prompt, expected answer, rubric, observed behavior
notebooks/    build each snapshot from GEO and derive the ground truth
graders/      deterministic graders and example answers
```

## Reproduce

1. Download the raw data from GEO into `data/`: extract `GSE168156_RAW.tar` from [GSE168156](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE168156) into `data/GSE168156_RAW/` (Task 1), and place `GSE189329_umicountsAllcells.csv.gz` from [GSE189329](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE189329) in `data/` (Task 2).
2. Install the environment: `pip install -r requirements.txt`
3. Run the notebooks from the `notebooks/` folder to rebuild the snapshots and the ground truth.
4. Grade a model answer:

```
python graders/grade.py task1 graders/examples/task1_pass.txt
python graders/grade.py task2 graders/examples/task2_fail_marker_count.txt
```

## Data sources

- Phillips RA III, Tuscher JJ et al. (2022). An atlas of transcriptionally defined cell populations in the rat ventral tegmental area. *Cell Reports* 39(1):110616. GEO GSE168156.
- Toskas K et al. (2022). PRC2-mediated repression is essential to maintain identity and function of differentiated dopaminergic and serotonergic neurons. *Science Advances* 8(34):eabo1543. GEO GSE189329.

## Author

Luna Zea-Redondo, PhD · [linkedin.com/in/lunazea](https://linkedin.com/in/lunazea)
