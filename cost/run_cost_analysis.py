from pathlib import Path

import pandas as pd

from cost_model import MODEL_PRICING, calculate_cost

COST_DIR = Path(__file__).resolve().parent

# Simulated prompt lengths as percentages of the baseline input tokens.
PROMPT_CONFIGS = {"compact": 75, "baseline": 100, "expanded": 125}


def summarize_spend(traffic, columns, breakdown):
    summary = traffic.groupby(columns, as_index=False).agg(
        requests=("day", "size"),
        input_tokens=("input_tokens", "sum"),
        output_tokens=("output_tokens", "sum"),
        projected_cost_usd=("request_cost_usd", "sum"),
    )
    summary.insert(0, "breakdown", breakdown)
    return summary


def compare_prompts(traffic):
    rows = []
    for configuration, percent in PROMPT_CONFIGS.items():
        # Round to the nearest whole token, with a one-token minimum.
        input_tokens = ((traffic["input_tokens"] * percent + 50) // 100).clip(lower=1)
        for model in MODEL_PRICING:
            total_cost = calculate_cost(
                model, int(input_tokens.sum()), int(traffic["output_tokens"].sum())
            )
            rows.append({
                "prompt_configuration": configuration,
                "model": model,
                "requests_priced": len(traffic),
                "mean_input_tokens": input_tokens.mean(),
                "mean_output_tokens": traffic["output_tokens"].mean(),
                "cost_per_request_usd": total_cost / len(traffic),
            })
    return pd.DataFrame(rows)


def main():
    traffic = pd.read_csv(COST_DIR / "traffic_30_days.csv")
    traffic["request_cost_usd"] = [
        calculate_cost(row.model, row.input_tokens, row.output_tokens)
        for row in traffic.itertuples(index=False)
    ]

    projection = pd.concat([
        summarize_spend(traffic, ["model"], "by_model"),
        summarize_spend(traffic, ["feature"], "by_feature"),
        summarize_spend(traffic, ["model", "feature"], "by_model_and_feature"),
    ], ignore_index=True)

    comparison = compare_prompts(traffic)
    projection.to_csv(COST_DIR / "cost_projection_30_days.csv", index=False)
    comparison.to_csv(COST_DIR / "cost_per_request_comparison.csv", index=False)

    print(f"Projected 30-day canary spend: ${traffic['request_cost_usd'].sum():.4f}")
    print("\nAverage USD cost per request")
    print(comparison.pivot(
        index="prompt_configuration",
        columns="model",
        values="cost_per_request_usd",
    ).to_string(float_format=lambda value: f"{value:.8f}"))


if __name__ == "__main__":
    main()
