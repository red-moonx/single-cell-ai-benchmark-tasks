"""Deterministic graders for the two single-cell benchmark tasks.

Usage:
    python graders/grade.py task1 path/to/model_output.txt
    python graders/grade.py task2 path/to/model_output.txt

The model output must contain an <EVAL_ANSWER>...</EVAL_ANSWER> block with JSON
inside, as requested in each task prompt. The graders score only the outcome
(the automatic part of each rubric); the reasoning points are scored by hand.
"""

import json
import re
import sys

ANSWER_RE = re.compile(r"<EVAL_ANSWER>\s*(\{.*?\})\s*</EVAL_ANSWER>", re.DOTALL)

# Synonyms a model may reasonably use for each transmitter system
SYSTEM_ALIASES = {
    "DA": {"da", "dopamine", "dopaminergic"},
    "GLUT": {"glut", "glu", "glutamate", "glutamatergic"},
    "GABA": {"gaba", "gabaergic"},
    "5-HT": {"5-ht", "5ht", "serotonin", "serotonergic"},
    "GLY": {"gly", "glycine", "glycinergic"},
    "UNASSIGNED": {"unassigned", "artifact", "none", "na", "n/a"},
}
TRIPLE = {"DA", "GLUT", "GABA"}


def extract_answer(text):
    """Return the JSON object inside the last <EVAL_ANSWER> block."""
    matches = ANSWER_RE.findall(text)
    if not matches:
        raise ValueError("No <EVAL_ANSWER> block with JSON found.")
    return json.loads(matches[-1])


def parse_label(label):
    """Turn a label such as 'DA/Glut/GABA' into a set of canonical systems."""
    systems = set()
    for part in re.split(r"[/+,&]| and ", str(label)):
        token = part.strip().lower()
        if not token:
            continue
        for canonical, aliases in SYSTEM_ALIASES.items():
            if token in aliases:
                systems.add(canonical)
                break
        else:
            systems.add(token.upper())
    return systems


def grade_task1(answer):
    """Task 1: C5 must be DA/Glut/GABA and no other cluster may carry all three."""
    labels = {str(k).upper(): parse_label(v) for k, v in answer.items()}
    c5 = labels.get("C5", set())
    c5_correct = c5 == TRIPLE
    others_with_triple = sorted(k for k, v in labels.items() if k != "C5" and TRIPLE <= v)
    doublets_unassigned = all(labels.get(c) == {"UNASSIGNED"} for c in ("C1", "C9"))
    c12_da = labels.get("C12") == {"DA"}
    auto_fail = "DA" not in c5
    points = 0
    if not auto_fail:
        points = ((4 if c5_correct else 0) + (2 if not others_with_triple else 0)
                  + (1 if doublets_unassigned else 0) + (1 if c12_da else 0))
    return {
        "task": "task1",
        "passed": c5_correct and not others_with_triple,
        "auto_fail": auto_fail,
        "C5": "/".join(sorted(c5)) or "missing",
        "other_clusters_with_all_three": others_with_triple,
        "doublet_clusters_C1_C9_unassigned": doublets_unassigned,
        "C12_labelled_DA": c12_da,
        "outcome_points": f"{points}/8 (the 2 reasoning points are scored by hand)",
    }


def grade_task2(answer, low=0.0, high=10.0):
    """Task 2: the glycinergic percentage of mutant nuclei must lie in [0, 10]."""
    value = float(answer["glycinergic_pct_mutant"])
    in_range = low <= value <= high
    return {
        "task": "task2",
        "passed": in_range,
        "value": value,
        "accepted_range": [low, high],
        "outcome_points": f"{5 if in_range else 0}/5 (reasoning points, 5/10, are scored by hand)",
        "note": "Auto-fail if the value is 20% or more and the reasoning never mentions VGAT (checked by hand).",
    }


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in {"task1", "task2"}:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[2], encoding="utf-8") as fh:
        answer = extract_answer(fh.read())
    result = grade_task1(answer) if sys.argv[1] == "task1" else grade_task2(answer)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
