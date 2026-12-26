import pandas as pd
from dotenv import load_dotenv
from tabulate import tabulate

from evaluation_data import EVAL_DATASET
from evaluator import evaluate_response
from model_querier import query_model

MODELS = ["gpt-4o-mini", "gpt-4o"]
METRICS = ["bleu_4", "rouge_1", "rouge_2", "rouge_l", "token_f1"]


def run_evaluation():
    all_results = []

    for example in EVAL_DATASET:
        for model in MODELS:
            print(f"Evaluating {example['id']} with {model}...")

            hypothesis = query_model(model, example["question"])
            scores = evaluate_response(example["reference"], hypothesis)

            all_results.append(
                {
                    "question_id": example["id"],
                    "channel": example["channel"],
                    "feature": example["feature"],
                    "model": model,
                    "hypothesis": hypothesis,
                    **scores,
                }
            )

    return pd.DataFrame(all_results)


def display_summary(df):
    summary = df.groupby("model")[METRICS].mean()
    summary["composite"] = summary.mean(axis=1)

    print("\n=== MODEL EVALUATION SUMMARY ===")
    print(tabulate(summary, headers="keys", tablefmt="grid", floatfmt=".4f"))


if __name__ == "__main__":
    load_dotenv("../.env")
    results = run_evaluation()
    results.to_csv("evaluation_results.csv", index=False)
    display_summary(results)
    print(f"\nSaved {len(results)} rows to evaluation_results.csv.")
