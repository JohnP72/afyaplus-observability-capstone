# AfyaPlus Executive Observability Dashboard

An engineering capstone that evaluates two models across 15 clinical and workflow cases, detects drift across three simulated months, projects 30-day token spend, and presents the results in a FastAPI dashboard.

## Deliverables

| Path | Contents |
| --- | --- |
| `evaluation/` | Dataset, evaluation and judge runners, raw lexical scores, [full evaluation results](evaluation/full_evaluation_results.csv), model-feature summary and quality gates |
| `drift/` | Traffic simulator, Evidently report runner, [trend table](drift/drift_trend.csv), [alert log](drift/drift_alerts.jsonl), and interactive reports for [Month 1](drift/reports/month_01_drift.html), [Month 2](drift/reports/month_02_drift.html) and [Month 3](drift/reports/month_03_drift.html) |
| `cost/` | Simulated request volumes, cost model, [spend projections](cost/cost_projection_30_days.csv), [prompt comparison](cost/cost_per_request_comparison.csv) and [routing analysis](cost/routing_savings_30_days.csv) |
| `dashboard/` | FastAPI app, browser dashboard, [launch and scrape instructions](dashboard/README.md) |
| [`executive_summary.pdf`](executive_summary.pdf) | One-page decision memo for the CTO and Medical Director |

Download the Evidently HTML files and open them in a browser to use their interactive views.

## Environment setup

Run from the repository root in WSL or Linux.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

python3.11 -m venv .venv-drift311
.venv-drift311/bin/python -m pip install -r requirements-drift.txt
```

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | Set in a local `.env` file at the repository root for live evaluation and judging. The repository includes saved results so reviewers can open the dashboard without a key. |
| `AFYAPLUS_DAILY_CAP_USD` | Positive dashboard daily budget cap. Defaults to `1.00`. |
| `AFYAPLUS_MONTHLY_CAP_USD` | Positive dashboard monthly budget cap. Defaults to `20.00`. |

Set budget overrides in the shell before starting Uvicorn. Keep `.env` local.

## Run commands

### Launch the dashboard with the saved results

```bash
.venv/bin/python -m uvicorn dashboard.app:app --host 127.0.0.1 --port 8050
```

Open <http://127.0.0.1:8050/>. The Prometheus endpoint is <http://127.0.0.1:8050/metrics>. See [dashboard launch instructions](dashboard/README.md) for the scrape configuration.

### Regenerate evaluation results

These commands make paid API calls. Run in this order so the judge can read the raw evaluation CSV.

```bash
(
  cd evaluation
  ../.venv/bin/python run_evaluation.py
  ../.venv/bin/python run_full_evaluation.py
)
```

### Regenerate drift and cost outputs

```bash
.venv-drift311/bin/python drift/simulate_monthly_traffic.py
.venv-drift311/bin/python drift/run_monthly_drift.py

.venv/bin/python cost/simulate_traffic.py
.venv/bin/python cost/run_cost_analysis.py
.venv/bin/python cost/run_routing_analysis.py
```

The cost projection uses 36,000 simulated requests with a 75% GPT-4o-mini and 25% GPT-4o split and the Week 3 lesson rates. Human review costs require measured review time and labour rates. The quality gates reflect the capstone test cases and support the recommendations in the executive memo.
