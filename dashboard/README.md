# AfyaPlus Executive Observability Dashboard

From the repository root, install the dashboard dependencies in your Python environment and start the service.

```bash
python -m pip install fastapi uvicorn prometheus-client
python -m uvicorn dashboard.app:app --host 127.0.0.1 --port 8050
```

Open http://127.0.0.1:8050/. The page refreshes every 15 seconds. Use the simulated day selector to inspect daily and month-to-date spend.

The dashboard reads the Phase 1 evaluation summary, Phase 2 drift trend, and Phase 3 traffic and routing CSVs. Run those phases first if their outputs are missing. System Health checks the dashboard and its data sources. Exception counters cover the current server process.

The demo caps are USD 1.00 daily and USD 20.00 monthly. To override them, set `AFYAPLUS_DAILY_CAP_USD` and `AFYAPLUS_MONTHLY_CAP_USD` to positive amounts in the launch terminal before starting Uvicorn.

Prometheus metrics are available at http://127.0.0.1:8050/metrics. For Prometheus running in the same WSL environment, add this job under `scrape_configs`.

```yaml
- job_name: afyaplus_dashboard
  metrics_path: /metrics
  static_configs:
    - targets: ["127.0.0.1:8050"]
```
