import csv
import logging
import os
from collections import defaultdict
from pathlib import Path

from fastapi import FastAPI, Query, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

from cost.cost_model import calculate_cost

ROOT = Path(__file__).resolve().parents[1]
logger = logging.getLogger(__name__)
app = FastAPI(title="AfyaPlus Executive Observability Dashboard")

EXCEPTIONS = Counter(
    "afyaplus_dashboard_exceptions_total",
    "Exceptions observed by the dashboard since startup",
    ["component"],
)
COMPONENTS = ("quality", "drift", "budget", "http")
for component in COMPONENTS:
    EXCEPTIONS.labels(component=component)


def read_csv(relative_path):
    with (ROOT / relative_path).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_quality():
    routing = {
        row["feature"]: row
        for row in read_csv("cost/routing_savings_30_days.csv")
    }
    rows = read_csv("evaluation/model_feature_summary.csv")
    if not rows:
        raise ValueError("The model feature summary is empty.")

    for row in rows:
        policy = routing[row["feature"]]
        row["simulated_canary_share_pct"] = {"gpt-4o-mini": 75, "gpt-4o": 25}[
            row["model"]
        ]
        row["routing_status"] = policy["routing_status"]
        row["recommended_model"] = policy["selected_model"] or None
    return rows


def load_drift():
    rows = read_csv("drift/drift_trend.csv")
    latest = max(rows, key=lambda row: int(row["month"].split("_")[-1]))
    return {
        "month": latest["month"],
        "requests": int(latest["requests"]),
        "signals": [
            {
                "metric": label,
                "mean": float(latest[f"mean_{column}"]),
                "drifted": latest[f"drift_{column}"].lower() == "true",
            }
            for column, label in (
                ("rouge_l", "ROUGE-L"),
                ("latency_ms", "Latency (ms)"),
                ("input_token_length", "Input length (tokens)"),
            )
        ],
    }


def load_budget(day):
    spend_by_day = defaultdict(float)
    for row in read_csv("cost/traffic_30_days.csv"):
        spend_by_day[int(row["day"])] += calculate_cost(
            row["model"], int(row["input_tokens"]), int(row["output_tokens"])
        )
    if set(spend_by_day) != set(range(1, 31)):
        raise ValueError("The budget view requires all 30 simulated days.")

    return {
        "day": day,
        "daily_spend_usd": round(spend_by_day[day], 8),
        "daily_cap_usd": float(os.getenv("AFYAPLUS_DAILY_CAP_USD", "1.00")),
        "monthly_spend_usd": round(sum(spend_by_day[d] for d in range(1, day + 1)), 8),
        "monthly_cap_usd": float(os.getenv("AFYAPLUS_MONTHLY_CAP_USD", "20.00")),
    }


@app.middleware("http")
async def count_request_exceptions(request, call_next):
    try:
        return await call_next(request)
    except Exception:
        EXCEPTIONS.labels(component="http").inc()
        raise


@app.get("/api/dashboard")
def dashboard_data(day: int = Query(default=30, ge=1, le=30)):
    data = {}
    checks = {"dashboard": "UP"}

    for component, load in (
        ("quality", load_quality),
        ("drift", load_drift),
        ("budget", lambda: load_budget(day)),
    ):
        try:
            data[component] = load()
            checks[component] = "UP"
        except (OSError, csv.Error, ValueError, KeyError):
            logger.exception("Could not load dashboard component %s", component)
            EXCEPTIONS.labels(component=component).inc()
            data[component] = None
            checks[component] = "DOWN"

    exception_counts = {
        sample.labels["component"]: int(sample.value)
        for metric in EXCEPTIONS.collect()
        for sample in metric.samples
        if sample.name.endswith("_total")
    }
    data["health"] = {
        "status": "DOWN" if "DOWN" in checks.values() else "UP",
        "checks": checks,
        "exception_counts": exception_counts,
    }
    return data


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(
        content=generate_latest(),
        headers={"Content-Type": CONTENT_TYPE_LATEST},
    )


@app.get("/", include_in_schema=False)
def home():
    return Response(
        (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8"),
        media_type="text/html",
    )
