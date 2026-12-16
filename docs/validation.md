# Validation and SIEM handoff

Run Docker Compose locally, generate simulation, and check that the executive dashboard shows prevention metrics only for synthetic data. Select live audit and collect with an authorized GitHub CLI credential. Open Exposure Inventory and refresh with secret scanning read access. Verify counts against GitHub for the same organization and scope. Audit events are not unique secrets.

Export JSON or CSV for import into the target SIEM. Keep synthetic data in a separate test index. Alert snapshots must not be summed across imports. Direct SIEM forwarding, delegated bypass collection, and authoritative blocked-secret metrics remain future work. Do not upload raw credentials or production metadata to a demo SIEM.

CI builds the container and probes Streamlit health; this is not a browser UI or live enterprise API test.
