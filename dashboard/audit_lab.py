from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from cfgi.audit_lab import build_lab

ROOT = Path(__file__).resolve().parents[1]

st.set_page_config(page_title="CFGI IT GRC Audit Lab", page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")

st.markdown(
    """
    <style>
    .stApp { background: #0b1220; }
    [data-testid="stSidebar"] { background: #101a2e; }
    .lab-badge { border: 1px solid #38bdf8; color: #7dd3fc; padding: 0.35rem 0.7rem; border-radius: 999px; display: inline-block; font-size: 0.8rem; }
    .finding { background: #1b263b; border-left: 4px solid #f59e0b; padding: 0.75rem; border-radius: 0.25rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data
def load_lab(seed: int):
    return build_lab(seed)

seed = st.sidebar.number_input("Reproducible seed", min_value=1, value=2027, step=1)
lab = load_lab(int(seed))

st.title("CFGI IT GRC Audit Lab")
st.markdown('<span class="lab-badge">SYNTHETIC • EDUCATIONAL • NO LIVE ACCESS</span>', unsafe_allow_html=True)
st.caption("Controls • Risk Treatment • Access Reviews • Continuity • Evidence | Scenario date: 2027-01-31")

st.warning("All records, findings, evidence, and results are synthetic. External tools are shown as simulated integrations; no scans were run against networks, identities, SIEM, ERP, or production.")

kpis = lab["kpis"]
risks = lab["risks"]

st.sidebar.markdown("### Execution")
st.sidebar.code("seed=2027\nmode=SYNTHETIC\naccess=AUTHORIZED_LAB_ONLY")
st.sidebar.markdown("### Tool status")
st.sidebar.dataframe(lab["tools"][["tool", "execution_status"]], hide_index=True, use_container_width=True)

summary_cols = st.columns(5)
summary_cols[0].metric("Risks", len(risks))
summary_cols[1].metric("High / Critical", int(risks["risk_rating"].isin(["HIGH", "CRITICAL"]).sum()))
summary_cols[2].metric("Controls PASS", f"{int((lab['grc']['status'] == 'PASS').sum())}/{len(lab['grc'])}")
summary_cols[3].metric("Design adequate", f"{int((lab['control_assessments']['design_adequacy'] == 'ADEQUATE').sum())}/{len(lab['control_assessments'])}")
summary_cols[4].metric("Continuity tests PASS", f"{int((lab['continuity_tests']['restore_test_status'] == 'PASS').sum())}/{len(lab['continuity_tests'])}")


def chart_risk_heatmap():
    fig = go.Figure(data=go.Heatmap(
        z=[[int(((risks["likelihood"] == likelihood) & (risks["impact"] == impact)).sum()) for impact in range(1, 6)] for likelihood in range(1, 6)],
        x=["Impact 1", "Impact 2", "Impact 3", "Impact 4", "Impact 5"],
        y=["Likelihood 1", "Likelihood 2", "Likelihood 3", "Likelihood 4", "Likelihood 5"],
        colorscale=[[0, "#102a43"], [0.45, "#f59e0b"], [1, "#ef4444"]],
        colorbar_title="Risks",
        text=[[int(((risks["likelihood"] == likelihood) & (risks["impact"] == impact)).sum()) for impact in range(1, 6)] for likelihood in range(1, 6)],
        texttemplate="%{text}",
    ))
    fig.update_layout(height=420, margin={"l": 20, "r": 20, "t": 40, "b": 20}, title="Synthetic inherent risk heatmap")
    return fig


tabs = st.tabs(["Executive GRC", "Identity & Access", "Fraud", "Network", "Infrastructure & DR", "IT GRC & AI", "Third Parties", "Incidents", "Evidence", "Terminal"])

with tabs[0]:
    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("Risk posture")
        st.plotly_chart(chart_risk_heatmap(), use_container_width=True)
    with right:
        st.subheader("KPI / KRI snapshot")
        st.dataframe(kpis, hide_index=True, use_container_width=True)
    st.subheader("Prioritized remediation register")
    st.dataframe(risks.sort_values(["inherent_score", "risk_rating"], ascending=False), hide_index=True, use_container_width=True)
    st.subheader("Accountable remediation actions")
    st.dataframe(lab["remediation_actions"].sort_values(["action_priority", "target_date"]), hide_index=True, use_container_width=True)
    st.info("ServiceNow GRC is represented by synthetic ticket IDs in the remediation register. No external ticket was created.")

with tabs[1]:
    frame = lab["identity"]
    a, b, c, d = st.columns(4)
    a.metric("Users", len(frame))
    b.metric("MFA coverage", f"{frame.mfa_enabled.mean() * 100:.1f}%")
    c.metric("Privileged users", int(frame.privileged.sum()))
    d.metric("Overdue reviews", int((frame.access_review_status == "OVERDUE").sum()))
    st.plotly_chart(px.histogram(frame, x="department", color="finding", title="Identity findings by department"), use_container_width=True)
    st.dataframe(frame[frame.finding != "None"], hide_index=True, use_container_width=True)
    st.subheader("Access recertification register")
    st.dataframe(lab["access_reviews"], hide_index=True, use_container_width=True)
    st.caption("Simulated export of Active Directory, MFA, VPN, and privileged access reviews. Does not represent a real tenant.")

with tabs[2]:
    frame = lab["fraud"]
    a, b, c = st.columns(3)
    a.metric("Transactions", len(frame))
    b.metric("Duplicate candidates", int(frame.duplicate_invoice.sum()))
    c.metric("Behavior anomalies", int(frame.behavior_anomaly.sum()))
    st.plotly_chart(px.scatter(frame, x="event_time", y="amount", color="suspicion_reason", hover_data=["invoice_no", "vendor_id", "employee_id"], title="Synthetic transaction anomaly review"), use_container_width=True)
    st.dataframe(frame[frame.suspicion_reason != "None"].sort_values("amount", ascending=False), hide_index=True, use_container_width=True)
    st.code("SELECT invoice_no, vendor_id, amount, COUNT(*)\nFROM fraud_transactions\nGROUP BY 1, 2, 3\nHAVING COUNT(*) > 1;", language="sql")

with tabs[3]:
    frame = lab["network"]
    a, b, c = st.columns(3)
    a.metric("Assets", len(frame))
    b.metric("Critical vulnerabilities", int((frame.vulnerability_severity == "CRITICAL").sum()))
    c.metric("Segmentation gaps", int((~frame.segmentation_ok).sum()))
    st.plotly_chart(px.sunburst(frame, path=["zone", "vulnerability_severity"], title="Synthetic network exposure by zone"), use_container_width=True)
    st.dataframe(frame[(frame.vulnerability_severity.isin(["CRITICAL", "HIGH"])) | (~frame.segmentation_ok)], hide_index=True, use_container_width=True)
    st.code("nmap -sV --top-ports 1000 --script vuln <AUTHORIZED_ASSET_RANGE>\nnessus --policy 'enterprise-baseline' <AUTHORIZED_ASSET_RANGE>", language="bash")
    st.caption("Illustrative commands. Nmap and Nessus were not run against a real network.")

with tabs[4]:
    frame = lab["infrastructure"]
    a, b, c, d = st.columns(4)
    a.metric("Systems", len(frame))
    b.metric("Backup <24h", f"{(frame.backup_age_hours < 24).mean() * 100:.1f}%")
    c.metric("Encryption gaps", int((~frame.encryption_at_rest).sum()))
    d.metric("Logging gaps", int((~frame.central_logging).sum()))
    st.plotly_chart(px.scatter(frame, x="patch_age_days", y="backup_age_hours", color="environment", symbol="system_type", hover_name="system_id", title="Patch and backup posture"), use_container_width=True)
    st.dataframe(frame[(frame.patch_age_days > 30) | (frame.backup_age_hours > 24) | (~frame.central_logging) | (~frame.api_authentication)], hide_index=True, use_container_width=True)
    st.subheader("Continuity and recovery exercises")
    st.dataframe(lab["continuity_tests"], hide_index=True, use_container_width=True)

with tabs[5]:
    left, right = st.columns(2)
    with left:
        st.subheader("AI governance inventory")
        st.dataframe(lab["ai_governance"], hide_index=True, use_container_width=True)
    with right:
        st.subheader("Control matrix")
        st.dataframe(lab["grc"], hide_index=True, use_container_width=True)
    st.subheader("Design and operating-effectiveness tests")
    st.dataframe(lab["control_assessments"], hide_index=True, use_container_width=True)
    st.metric("Shadow AI cases", int(lab["ai_governance"].shadow_ai.sum()))
    st.info("The review covers Shadow AI, autonomous agents, data classification, human oversight, and logging. Use cases are generated for the exercise.")

with tabs[6]:
    frame = lab["vendors"]
    a, b, c = st.columns(3)
    a.metric("Vendors", len(frame))
    b.metric("External access", int(frame.external_access.sum()))
    c.metric("Overdue reviews", int((frame.last_review_days > 365).sum()))
    st.plotly_chart(px.bar(frame.groupby("criticality", as_index=False).size(), x="criticality", y="size", color="criticality", title="Synthetic third-party criticality"), use_container_width=True)
    st.dataframe(frame[frame.finding != "None"], hide_index=True, use_container_width=True)

with tabs[7]:
    frame = lab["incidents"]
    st.subheader("Correlated incident timeline")
    st.plotly_chart(px.scatter(frame, x="event_time", y="incident_id", color="severity", symbol="source", hover_data=["event", "entity_id", "log_source", "correlation_confidence"], title="Synthetic SIEM / application event correlation"), use_container_width=True)
    st.dataframe(frame, hide_index=True, use_container_width=True)
    st.code("// Microsoft Sentinel KQL example\nSecurityEvent\n| where TimeGenerated between (datetime(2027-01-13) .. datetime(2027-01-14))\n| summarize events=count(), entities=dcount(Account) by bin(TimeGenerated, 5m), Computer\n\n# Splunk SPL example\nindex=synthetic sourcetype=auth OR sourcetype=network\n| transaction correlation_id maxspan=30m", language="text")
    st.caption("KQL and SPL are reproducible examples using synthetic fixtures; Sentinel and Splunk were not queried.")

with tabs[8]:
    st.subheader("Evidence register")
    st.dataframe(lab["evidence"], hide_index=True, use_container_width=True)
    st.subheader("Available artifacts")
    report_dir = ROOT / "reports" / "audit_lab"
    if report_dir.exists():
        for path in sorted(report_dir.glob("*.md")):
            st.download_button(f"Download {path.name}", path.read_bytes(), file_name=path.name, mime="text/markdown", key=path.name)
        for path in sorted((report_dir / "assets").glob("*.png")):
            st.image(str(path), caption=f"Synthetic technical artifact: {path.name}", use_container_width=True)
    else:
        st.info("Run `python scripts/generate_audit_lab.py` to materialize reports and images.")

with tabs[9]:
    st.subheader("Reproducible audit terminal")
    st.caption("Simulated lab terminal. Each command can be run locally with synthetic data.")
    st.code("$ python scripts/generate_audit_lab.py\naudit_lab_seed=2027 artifacts=15\nstatus=EXECUTED data_classification=SYNTHETIC\n\n$ python -m pytest -W error -q\n20 passed\n\n$ psql $DATABASE_URL -f sql/verify_security_baseline.sql\nverification=REQUIRES_AUTHORIZED_POSTGRES_INSTANCE\n\n$ nmap / nessus / wireshark / sentinel / splunk\nstatus=SIMULATED_NO_LIVE_ACCESS", language="text")
    st.markdown("**Boundary:** The lab does not initiate network connections, scan assets, or use external credentials.")

st.divider()
st.caption("CFGI Enterprise Audit Lab • Synthetic educational environment • Findings are indicators for human review, not automated guilt determinations.")
