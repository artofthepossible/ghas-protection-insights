import os
import pandas as pd
import streamlit as st
from core import connect
from inventory import alerts, schema

st.title("Secret exposure inventory")
st.caption("Live alert snapshot; separate from prevention metrics and audit events.")
enterprise = st.text_input("Enterprise", os.getenv("GITHUB_ENTERPRISE", "demo-enterprise"))
org = st.text_input("Organization", os.getenv("GITHUB_ORGS", "demo-org").split(",")[0])
if st.button("Refresh live alerts"):
    try:
        st.success(f"Retrieved {alerts(enterprise, org)} alerts.")
    except Exception:
        st.error("Collection failed. Verify organization and secret scanning read permissions.")
with connect() as db:
    schema(db)
    df = pd.read_sql_query("SELECT * FROM alerts WHERE enterprise=? AND org=?", db,
                           params=(enterprise, org))
if df.empty:
    st.info("No stored alerts. Refresh to retrieve a live snapshot; absence is not proof of zero exposures.")
else:
    a,b,c = st.columns(3)
    a.metric("Open alerts", int(df.state.eq("open").sum()))
    b.metric("Open, active validity", int((df.state.eq("open") & df.validity.eq("active")).sum()))
    c.metric("Alerts with bypass", int(df.bypassed.eq(1).sum()))
    st.dataframe(df)
    st.download_button("Export alert metadata", df.to_json(orient="records"), "alerts.json", "application/json")
