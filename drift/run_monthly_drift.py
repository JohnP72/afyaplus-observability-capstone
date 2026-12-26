import json
from pathlib import Path

import pandas as pd
from evidently.metrics import ColumnDriftMetric
from evidently.report import Report

DRIFT_DIR = Path(__file__).resolve().parent
DATA_DIR = DRIFT_DIR / "data"
REPORT_DIR = DRIFT_DIR / "reports"

COLUMNS = ["rouge_l", "latency_ms", "input_token_length"]
MONTHS = ["month_01", "month_02", "month_03"]
P_VALUE_THRESHOLD = 0.05


def main():
    REPORT_DIR.mkdir(exist_ok=True)
    baseline = pd.read_csv(DATA_DIR / "baseline.csv")
    trend_rows = []
    alerts = []
    first_drift = {}

    for month in MONTHS:
        current = pd.read_csv(DATA_DIR / f"{month}.csv")
        report = Report(metrics=[
            ColumnDriftMetric(
                column_name=column,
                stattest="ks",
                stattest_threshold=P_VALUE_THRESHOLD,
            )
            for column in COLUMNS
        ])
        report.run(reference_data=baseline, current_data=current)

        trend_row = {"month": month, "requests": len(current)}
        for column in COLUMNS:
            trend_row[f"mean_{column}"] = current[column].mean()

        for metric in report.as_dict()["metrics"]:
            result = metric["result"]
            column = result["column_name"]
            detected = bool(result["drift_detected"])
            trend_row[f"drift_{column}"] = detected

            if detected:
                first_month = first_drift.setdefault(column, month)
                alerts.append({
                    "month": month,
                    "column": column,
                    "p_value": float(result["drift_score"]),
                    "threshold": P_VALUE_THRESHOLD,
                    "first_drift_month": first_month,
                    "is_first_detection": month == first_month,
                })

        report.save_html(str(REPORT_DIR / f"{month}_drift.html"))
        trend_rows.append(trend_row)
        print(f"Saved drift/reports/{month}_drift.html")

    trend = pd.DataFrame(trend_rows).round(4)
    trend.to_csv(DRIFT_DIR / "drift_trend.csv", index=False)

    with (DRIFT_DIR / "drift_alerts.jsonl").open("w", encoding="utf-8") as file:
        for alert in alerts:
            file.write(json.dumps(alert) + "\n")

    print("\nMonthly drift trend")
    print(trend.to_string(index=False))

    for column, month in first_drift.items():
        print(f"First detected shift for {column}: {month}")


if __name__ == "__main__":
    main()
