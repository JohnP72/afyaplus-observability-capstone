from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from tabulate import tabulate

from evaluation_data import EVAL_DATASET
from llm_judge import llm_judge

EVALUATION_DIR = Path(__file__).resolve().parent

LEXICAL_COLUMNS = ["bleu_4", "rouge_l", "token_f1"]
JUDGE_COLUMNS = [
    "correctness",
    "groundedness",
    "relevance",
    "helpfulness",
    "judge_overall",
]

# Proposed capstone thresholds on the judge's 1–5 scale.
QUALITY_GATES = {
    "Triage": {"correctness": 4, "groundedness": 4, "judge_overall": 4},
    "Scheduling": {"correctness": 4, "groundedness": 3, "judge_overall": 3},
    "Records Access": {"correctness": 4, "groundedness": 4, "judge_overall": 3},
}


def run_full_evaluation():
    raw_path = EVALUATION_DIR / "evaluation_results.csv"
    saved_results = pd.read_csv(raw_path)
    cases = {case["id"]: case for case in EVAL_DATASET}

    expected_pairs = {
        (case_id, model)
        for case_id in cases
        for model in ("gpt-4o-mini", "gpt-4o")
    }
    actual_pairs = set(zip(saved_results["question_id"], saved_results["model"]))

    if (
        len(cases) != 15
        or len(EVAL_DATASET) != 15
        or len(saved_results) != 30
        or actual_pairs != expected_pairs
    ):
        raise ValueError(
            "Expected one answer from each model for all 15 questions. "
            "Check the dataset and regenerate evaluation_results.csv."
        )

    results = []
    for row in saved_results.to_dict("records"):
        case = cases[row["question_id"]]
        print(f"Judging {row['question_id']} from {row['model']}...", flush=True)

        scores = llm_judge(case["question"], case["reference"], row["hypothesis"])
        results.append({
            **row,
            "channel": case["channel"],
            "feature": case["feature"],
            "correctness": scores.get("correctness"),
            "groundedness": scores.get("groundedness"),
            "relevance": scores.get("relevance"),
            "helpfulness": scores.get("helpfulness"),
            "judge_overall": scores.get("overall"),
            "reasoning": scores.get("reasoning"),
        })

    return pd.DataFrame(results)


def write_reports(results):
    valid_scores = results[JUDGE_COLUMNS].apply(pd.to_numeric, errors="coerce")
    valid_rows = valid_scores.ge(1).all(axis=1) & valid_scores.le(5).all(axis=1)

    report_data = results.copy()
    report_data[JUDGE_COLUMNS] = valid_scores
    report_data.loc[~valid_rows, JUDGE_COLUMNS] = float("nan")
    report_data["judge_valid"] = valid_rows

    gate_rows = []
    for row in report_data.to_dict("records"):
        thresholds = QUALITY_GATES[row["feature"]]
        if row["judge_valid"]:
            failed_checks = [
                metric
                for metric, minimum in thresholds.items()
                if row[metric] < minimum
            ]
        else:
            failed_checks = ["invalid_or_missing_judge_scores"]

        gate_rows.append({
            "question_id": row["question_id"],
            "channel": row["channel"],
            "feature": row["feature"],
            "model": row["model"],
            **{metric: row[metric] for metric in thresholds},
            **{f"min_{metric}": minimum for metric, minimum in thresholds.items()},
            "status": "FAIL" if failed_checks else "PASS",
            "failed_checks": ", ".join(failed_checks),
        })

    gates = pd.DataFrame(gate_rows)
    gates.to_csv(EVALUATION_DIR / "quality_gate_results.csv", index=False)

    groups = report_data.groupby(["model", "feature"])
    summary = groups[LEXICAL_COLUMNS + JUDGE_COLUMNS].mean()
    summary["cases_evaluated"] = groups.size()
    summary["valid_judge_results"] = groups["judge_valid"].sum()
    summary["gate_passes"] = (
        gates.assign(passed=gates["status"].eq("PASS"))
        .groupby(["model", "feature"])["passed"]
        .sum()
    )
    summary["feature_gate"] = (
        summary["gate_passes"].eq(summary["cases_evaluated"])
        .map({True: "PASS", False: "FAIL"})
    )
    summary.to_csv(EVALUATION_DIR / "model_feature_summary.csv")

    print("\nMean scores and gate decisions by model and feature")
    print(tabulate(summary, headers="keys", tablefmt="grid", floatfmt=".3f"))


if __name__ == "__main__":
    load_dotenv(EVALUATION_DIR.parent / ".env")
    results = run_full_evaluation()
    results.to_csv(EVALUATION_DIR / "full_evaluation_results.csv", index=False)
    write_reports(results)
    print(f"\nSaved {len(results)} evaluated rows.")
