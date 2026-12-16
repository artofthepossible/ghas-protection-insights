# GHAS Protection Insights

A portable, SQLite-backed Streamlit dashboard for GitHub Secret Protection telemetry and executive reporting. Supports multiple organization names and isolated simulated/live views.

## Quick start

### Local Python
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py --server.address=127.0.0.1
```
Visit http://localhost:8501, select **Simulation**, then **Generate simulation**.

### Docker
```bash
cp .env.example .env
docker compose up --build
```
Visit http://localhost:8501.

## Configuration
Set `GITHUB_ENTERPRISE` and comma-separated `GITHUB_ORGS` in `.env` or environment variables. For live mode, set `GH_TOKEN` for Docker or authenticate `gh auth login` locally. Tokens require appropriate organization audit log permissions. The enterprise name labels the data; membership is not independently verified.

## What is measured?
- **Simulation:** synthetic blocked/bypassed secret outcomes and prevention percentages; never real GitHub metrics.
- **Live GitHub audit:** bypass audit *events* for organizations with access. An event is not necessarily one unique secret. Blocked counts and prevention effectiveness are deliberately displayed as N/A.
- Raw secrets are not persisted. Events are idempotently stored in `data/security.db`.

## Caveats and next steps
This is a demo, not a production SIEM. No user login, encrypted data-at-rest, SIEM forwarding, complete alert inventory, delegated bypass API, automated polling, or authoritative blocked-secret metrics. Verify audit action names, event fields, token permissions, and pagination against your enterprise; apply retention and access controls before handling production metadata.
