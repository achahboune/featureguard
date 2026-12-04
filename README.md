# continuous flag testing

FeatureGuard is an open‑source tool that provides **continuous flag testing** for your deployments. It runs flag and A/B tests on every change, monitors key metrics, and sends real‑time alerts when a regression is detected, helping DevOps and QA teams maintain reliable releases.

## Problem

Deploying new feature flags or running A/B experiments often relies on manual checks or ad‑hoc scripts. Without continuous verification, regressions in important metrics can slip into production, causing degraded user experience, longer incident response times, and reduced confidence in deployment pipelines.

## Solution

FeatureGuard automates continuous flag testing. It monitors defined feature flags, executes A/B tests on each deployment, compares live metrics against the thresholds you set, and instantly alerts you when a regression exceeds those limits. The tool integrates with your CI/CD pipelines and provides a simple API for health checks and test history.

## Who is it for

- DevOps developers who need reliable deployment validation.
- QA engineers looking for automated, repeatable flag testing.
- Teams practicing continuous integration and continuous delivery (CI/CD) who want metric regression alerts built into their pipelines.

## Features

- **Continuous flag testing** – Runs tests on every code push or container start.
- **A/B test orchestration** – Defines control and variant groups for each feature flag.
- **Metric regression alerts** – Configurable thresholds generate real‑time notifications via logs.
- **CI/CD integration** – Works out‑of‑the‑box with Docker or Python‑based pipelines.
- **Simple API** – `/health` for status checks, `/run-test` to execute a test, and `/history/{flag_name}` to retrieve past results.
- **YAML‑based configuration** – Define flags, variants, and thresholds without changing code.

## Use cases

1. **Feature rollout validation** – Before exposing a new flag to production, run an A/B test in staging and verify that metrics stay within acceptable limits.
2. **Canary monitoring** – During a canary deployment, continuously compare key performance indicators between the canary and the stable version, alerting on any degradation.
3. **Regression detection after hotfixes** – After a quick bug fix, re‑evaluate active flags to ensure no side effects on existing metrics.
4. **QA automation** – Invoke FeatureGuard in QA pipelines to automatically validate that new flags meet predefined success criteria.

## Installation and configuration

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run locally with hot‑reload (development)
uvicorn app:app --reload
```

For Docker users:

```bash
docker build -t featureguard .
docker run -p 8000:8000 featureguard
```

Place your flag definitions in a YAML file (e.g., `flags.yaml`) at the project root. The file should list each flag, its control and variant identifiers, the metric to monitor, and the acceptable regression threshold.

## Usage examples

```bash
# Health check
curl http://localhost:8000/health
# => {"status":"ok"}

# Run a test (POST JSON payload)
curl -X POST http://localhost:8000/run-test \
  -H "Content-Type: application/json" \
  -d '{
        "flag_name": "new_ui",
        "variants": ["control", "variant"],
        "metric": "conversion_rate",
        "thresholds": {"control": 1.0, "variant": 1.05}
      }'

# Retrieve test history for a flag
curl http://localhost:8000/history/new_ui
```

Add or modify flags in `flags.yaml` and restart the service to apply changes.

## Limitations

- Only numeric threshold comparisons are supported; advanced statistical analysis is not included.
- Alerts are emitted via standard logging; external notification integrations must be added manually.
- The demo endpoints are illustrative; production monitoring should rely on the API and your own alerting stack.