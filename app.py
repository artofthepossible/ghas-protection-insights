"""Streamlit executive dashboard for GitHub Secret Protection."""
import os
import time

import pandas as pd
import plotly.express as px
import streamlit as st

from core import connect, simulate, collect

st.set_page_config(page_title="GHAS Protection Insights", page_icon="🛡️", layout="wide")
st.title("🛡️ GHAS Protection Insights")
st.caption("Executive security intelligence | GitHub Secret Protection")

enterprise = st.sidebar.text_input(
    "Enterprise", os.getenv("GITHUB_ENTERPRISE", "demo-enterprise")
).strip()
org_value = st.sidebar.text_input(
    "Organizations (comma-separated)", os.getenv("GITHUB_ORGS", "demo-org")
)
orgs = list(dict.fromkeys(v.strip() for v in org_value.split(",") if v.strip()))
source_label = st.sidebar.radio("Data source", ["Simulation", "Live GitHub audit"])
source = "simulation" if source_label == "Simulation" else "audit"
days = st.sidebar.selectbox("Reporting period", [7, 30, 90], index=1)

if not enterprise or not orgs:
    st.warning("Enter an enterprise and at least one organization.")
    st.stop()

if st.sidebar.button("Generate simulation", disabled=source != "simulation"):
    for org in orgs:
        simulate(enterprise, org)
    st.sidebar.success("Synthetic events generated.")

if st.sidebar.button("Collect bypass events", disabled=source != "audit"):
    try:
        imported = sum(collect(enterprise, org) for org in orgs)
        st.sidebar.success(f"Imported {imported} new audit events.")
    except Exception as exc:
        st.sidebar.error(
            "GitHub collection failed. Check gh authentication, org audit-log "
            "permissions, and the configured organization names."
        )

with connect() as db:
    data = pd.read_sql_query(
        """SELECT * FROM events
           WHERE enterprise=? AND source=? AND ts>=?""",
        db,
        params=(enterprise, source, int(time.time() * 1000) - days * 86400000),
    )

data = data[data["org"].isin(orgs)]
repo_options = sorted(data["repo"].dropna().unique().tolist())
selected_repos = st.sidebar.multiselect("Repositories", repo_options)
if selected_repos:
    data = data[data["repo"].isin(selected_repos)]

if data.empty:
    st.info("No events for the current scope. Generate simulation or collect live bypass events.")
    st.stop()

if source == "simulation":
    st.warning("SIMULATION — synthetic data only; not measured GitHub outcomes.")
else:
    st.info(
        "LIVE AUDIT — bypass event counts only. GitHub's successfully blocked "
        "secret count and prevention rate are not available from this collector."
    )

blocked = int((data["kind"] == "blocked").sum())
bypassed = int((data["kind"] == "bypass").sum())
total = blocked + bypassed
kpis = [
    ("Secrets intercepted", f"{total:,}" if source == "simulation" else "N/A"),
    ("Secrets blocked", f"{blocked:,}" if source == "simulation" else "N/A"),
    ("Bypass audit events", f"{bypassed:,}"),
    ("Prevention rate",
     f"{100 * blocked / total:.1f}%" if source == "simulation" and total else "N/A"),
]
for column, (label, value) in zip(st.columns(4), kpis):
    column.metric(label, value)

data["date"] = pd.to_datetime(data["ts"], unit="ms", utc=True).dt.date
trend = data.groupby(["date", "kind"]).size().reset_index(name="count")
st.plotly_chart(
    px.bar(trend, x="date", y="count", color="kind", title="Secret protection activity"),
    use_container_width=True,
)
bypass_data = data[data["kind"] == "bypass"]
left, right = st.columns(2)
with left:
    by_repo = bypass_data.groupby("repo").size().reset_index(name="count")
    st.plotly_chart(
        px.bar(by_repo, x="repo", y="count", title="Bypass activity by repository"),
        use_container_width=True,
    )
with right:
    reasons = (
        bypass_data.fillna({"reason": "unknown"})
        .groupby("reason").size().reset_index(name="count")
    )
    st.plotly_chart(
        px.pie(reasons, names="reason", values="count", title="Bypass reasons"),
        use_container_width=True,
    )

st.subheader("Security event explorer")
st.dataframe(data, use_container_width=True)
st.download_button("Export CSV", data.to_csv(index=False), "ghas-events.csv", "text/csv")
st.download_button(
    "Export JSON", data.drop(columns="date").to_json(orient="records"),
    "ghas-events.json", "application/json",
)
