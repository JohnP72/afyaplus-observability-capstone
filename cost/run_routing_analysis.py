import pandas as pd

from cost_model import MODEL_PRICING, calculate_cost
from run_cost_analysis import COST_DIR


def main():
    traffic = pd.read_csv(COST_DIR / "traffic_30_days.csv")
    gates = pd.read_csv(
        COST_DIR.parent / "evaluation" / "model_feature_summary.csv"
    )
    passing_gates = gates.loc[gates["feature_gate"].eq("PASS")]
    rows = []

    for feature, requests in traffic.groupby("feature"):
        canary_spend = sum(
            calculate_cost(
                model,
                int(group["input_tokens"].sum()),
                int(group["output_tokens"].sum()),
            )
            for model, group in requests.groupby("model")
        )

        eligible_models = passing_gates.loc[
            passing_gates["feature"].eq(feature), "model"
        ].unique()
        input_tokens = int(requests["input_tokens"].sum())
        output_tokens = int(requests["output_tokens"].sum())
        eligible_costs = {
            model: calculate_cost(model, input_tokens, output_tokens)
            for model in eligible_models
            if model in MODEL_PRICING
        }

        selected_model = min(eligible_costs, key=eligible_costs.get, default=None)
        routed_spend = eligible_costs.get(selected_model)
        rows.append({
            "feature": feature,
            "requests": len(requests),
            "canary_cost_usd": canary_spend,
            "eligible_models": ", ".join(sorted(eligible_costs)),
            "selected_model": selected_model,
            "routing_status": "MODEL_SELECTED" if selected_model else "FALLBACK_REQUIRED",
            "routed_cost_usd": routed_spend,
            "savings_usd": None if routed_spend is None else canary_spend - routed_spend,
        })

    report = pd.DataFrame(rows)
    report.to_csv(COST_DIR / "routing_savings_30_days.csv", index=False)

    columns = [
        "feature", "requests", "routing_status",
        "canary_cost_usd", "routed_cost_usd", "savings_usd",
    ]
    print(report[columns].to_string(
        index=False, na_rep="N/A", float_format=lambda value: f"{value:.4f}"
    ))
    print(f"\nCanary total: ${report['canary_cost_usd'].sum():.4f}")
    print("Saved cost/routing_savings_30_days.csv")


if __name__ == "__main__":
    main()
