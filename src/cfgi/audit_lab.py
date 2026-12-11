"""Synthetic enterprise audit laboratory for CFGI.

All records are fictional and generated deterministically from a seed. The
module deliberately labels simulated observations and does not claim that
Nmap, Nessus, Sentinel, Splunk, Wireshark, Power BI or ServiceNow executed
against a live environment.
"""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from cfgi.grc_lab import (
    build_access_reviews,
    build_continuity_tests,
    build_control_assessments,
    build_remediation_actions,
)

DOMAINS = [
    "Identity & Access",
    "Fraud Investigation",
    "Network Security",
    "Infrastructure & Systems",
    "AI Governance",
    "IT GRC",
    "Third-Party Risk",
    "Incident Investigation",
]

TOOL_CATALOG = pd.DataFrame(
    [
        ("Microsoft Sentinel", "SIEM / correlation", "SIMULATED", "KQL query examples and synthetic incidents"),
        ("Splunk", "SIEM / search", "SIMULATED", "SPL examples and synthetic event index"),
        ("Wireshark", "packet analysis", "SIMULATED", "packet-summary evidence, no live capture"),
        ("Nmap", "asset / port discovery", "SIMULATED", "authorized scan fixture only"),
        ("Nessus", "vulnerability assessment", "SIMULATED", "synthetic CVE-style findings"),
        ("Python", "reproducible analytics", "EXECUTED", "seeded generation and control tests"),
        ("SQL", "database control testing", "EXECUTED", "versioned PostgreSQL policies and verifiers"),
        ("Power BI", "executive reporting", "SIMULATED", "dashboard specification and KPI model"),
        ("ServiceNow GRC", "issue / control workflow", "SIMULATED", "remediation register fixture"),
    ],
    columns=["tool", "purpose", "execution_status", "evidence"],
)


def build_lab(seed: int = 2027) -> dict[str, Any]:
    """Return all synthetic datasets and calculated audit outputs."""
    rng = np.random.default_rng(seed)
    identity = _identity(rng)
    fraud = _fraud(rng)
    network = _network(rng)
    infrastructure = _infrastructure(rng)
    ai = _ai_governance(rng)
    grc = _grc()
    vendors = _vendors(rng)
    incidents = _incidents()
    risks = _risks()
    control_assessments = build_control_assessments(grc)
    access_reviews = build_access_reviews(identity)
    continuity_tests = build_continuity_tests(infrastructure)
    remediation_actions = build_remediation_actions(risks)
    kpis = _kpis(identity, fraud, network, infrastructure, ai, grc, vendors, incidents, risks, control_assessments, access_reviews, continuity_tests, remediation_actions)
    evidence = _evidence(identity, fraud, network, infrastructure, ai, grc, vendors, incidents)
    return {
        "identity": identity,
        "fraud": fraud,
        "network": network,
        "infrastructure": infrastructure,
        "ai_governance": ai,
        "grc": grc,
        "vendors": vendors,
        "incidents": incidents,
        "risks": risks,
        "control_assessments": control_assessments,
        "access_reviews": access_reviews,
        "continuity_tests": continuity_tests,
        "remediation_actions": remediation_actions,
        "kpis": kpis,
        "evidence": evidence,
        "tools": TOOL_CATALOG.copy(),
        "metadata": {
            "scenario": "Synthetic enterprise / educational lab",
            "seed": seed,
            "as_of": "2027-01-31",
            "data_classification": "SYNTHETIC",
            "execution_boundary": "No live network, identity provider, SIEM, ERP, VPN or production database was accessed.",
        },
    }


def _identity(rng: np.random.Generator) -> pd.DataFrame:
    departments = ["Finance", "Treasury", "Engineering", "HR", "Sales", "IT Operations", "Security", "Procurement"]
    rows = []
    for i in range(1, 81):
        privileged = i in {3, 7, 18, 29, 44, 63}
        mfa = not (i in {12, 27, 51, 72})
        vpn = not (i in {21, 58})
        dormant = i in {34, 56, 78}
        rows.append(
            {
                "user_id": f"usr_syn_{i:04d}",
                "department": departments[(i - 1) % len(departments)],
                "role": "Privileged administrator" if privileged else "Business user",
                "privileged": privileged,
                "mfa_enabled": mfa,
                "vpn_required": vpn,
                "active_directory_group": "Domain Admins" if privileged else "Standard Users",
                "last_login": "2026-12-15" if dormant else "2027-01-29",
                "access_review_status": "OVERDUE" if dormant or (privileged and i == 44) else "CURRENT",
                "finding": "MFA disabled" if not mfa else ("VPN bypass" if not vpn else ("Dormant account" if dormant else "None")),
            }
        )
    return pd.DataFrame(rows)


def _fraud(rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    base = pd.Timestamp("2027-01-01", tz="UTC")
    for i in range(1, 401):
        vendor = f"vendor_syn_{rng.integers(1, 65):03d}"
        invoice_no = f"INV-{rng.integers(1, 280):05d}"
        amount = round(float(rng.lognormal(7.0, 0.8)), 2)
        employee = f"emp_syn_{rng.integers(1, 80):04d}"
        event_time = base + timedelta(hours=int(rng.integers(0, 24 * 31)))
        rows.append({
            "transaction_id": f"txn_syn_{i:05d}",
            "invoice_no": invoice_no,
            "vendor_id": vendor,
            "employee_id": employee,
            "amount": amount,
            "currency": "USD",
            "event_time": event_time,
            "approval_status": "APPROVED",
            "source": "ERP_SYNTHETIC",
        })
    frame = pd.DataFrame(rows)
    frame.loc[0, ["invoice_no", "vendor_id", "amount"]] = ["INV-DUP-0001", "vendor_syn_011", 18250.00]
    frame.loc[1, ["invoice_no", "vendor_id", "amount"]] = ["INV-DUP-0001", "vendor_syn_011", 18250.00]
    frame.loc[2, ["employee_id", "amount", "event_time"]] = ["emp_syn_0003", 48750.00, base + timedelta(hours=2)]
    frame.loc[3, ["employee_id", "amount", "event_time"]] = ["emp_syn_0003", 46900.00, base + timedelta(hours=3)]
    frame["duplicate_invoice"] = frame.duplicated(["invoice_no", "vendor_id", "amount"], keep=False)
    employee_median = frame.groupby("employee_id")["amount"].transform("median")
    frame["behavior_anomaly"] = frame["amount"] > (employee_median * 8)
    frame["suspicion_reason"] = np.select(
        [frame["duplicate_invoice"], frame["behavior_anomaly"]],
        ["Duplicate invoice candidate", "Employee amount deviation"],
        default="None",
    )
    return frame


def _network(rng: np.random.Generator) -> pd.DataFrame:
    zones = ["Internet", "DMZ", "Corporate", "Production", "OT-Lab"]
    rows = []
    for i in range(1, 46):
        zone = zones[(i - 1) % len(zones)]
        ports = [22, 443] if i % 4 else [22, 80, 443, 3389]
        segmentation = not (i in {8, 19, 37})
        vuln = "CRITICAL" if i in {8, 19} else ("HIGH" if i % 7 == 0 else "LOW")
        rows.append({
            "asset_id": f"asset_syn_{i:03d}",
            "hostname": f"host-{zone.lower()}-{i:03d}",
            "zone": zone,
            "open_ports": ",".join(map(str, ports)),
            "segmentation_ok": segmentation,
            "vulnerability_severity": vuln,
            "edr_reporting": i not in {11, 32},
            "scan_source": "NMAP_NESSUS_SYNTHETIC",
        })
    return pd.DataFrame(rows)


def _infrastructure(rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for i in range(1, 31):
        rows.append({
            "system_id": f"sys_syn_{i:03d}",
            "system_type": ["Linux", "Windows", "PostgreSQL", "API", "Kubernetes"][i % 5],
            "environment": "PRODUCTION" if i % 3 else "DR",
            "patch_age_days": int(4 + (i * 3) % 47),
            "backup_age_hours": int(3 + (i * 9) % 82),
            "encryption_at_rest": i not in {6, 22},
            "central_logging": i not in {9, 17, 26},
            "api_authentication": i not in {13, 24},
            "owner": f"team_syn_{(i % 7) + 1:02d}",
        })
    return pd.DataFrame(rows)


def _ai_governance(rng: np.random.Generator) -> pd.DataFrame:
    use_cases = [
        ("AI-SYN-001", "Customer support summarization", "INTERNAL", True, True, True),
        ("AI-SYN-002", "Developer code assistant", "CONFIDENTIAL", True, False, True),
        ("AI-SYN-003", "Finance invoice extraction", "CONFIDENTIAL", True, True, True),
        ("AI-SYN-004", "Unregistered browser extension", "RESTRICTED", False, False, False),
        ("AI-SYN-005", "Autonomous remediation agent", "RESTRICTED", False, False, False),
        ("AI-SYN-006", "Fraud analyst copilot", "SYNTHETIC", True, True, True),
        ("AI-SYN-007", "HR candidate ranking prototype", "PERSONAL_DATA", False, True, False),
    ]
    return pd.DataFrame(use_cases, columns=["use_case_id", "name", "data_classification", "registered", "human_oversight", "logging_enabled"]).assign(
        shadow_ai=lambda d: ~d["registered"],
        autonomy_risk=lambda d: np.where(~d["human_oversight"], "HIGH", "CONTROLLED"),
        finding=lambda d: np.select(
            [d["shadow_ai"], ~d["human_oversight"], ~d["logging_enabled"]],
            ["Shadow AI / unregistered", "No human-in-the-loop", "Missing audit log"],
            default="None",
        ),
    )


def _grc() -> pd.DataFrame:
    rows = [
        ("GRC-001", "A.5.15", "Access control", "ISO 27001", "PASS", "IAM export + RLS SQL", "Security"),
        ("GRC-002", "PR.AA", "Identity management", "NIST CSF 2.0", "PARTIAL", "MFA coverage report", "IAM"),
        ("GRC-003", "ITGC-01", "Change management", "ITGC", "PASS", "PR template + CI run", "Engineering"),
        ("GRC-004", "A.8.14", "Backup and recovery", "ISO 27001", "FAIL", "No restore evidence", "Infrastructure"),
        ("GRC-005", "DE.CM", "Continuous monitoring", "NIST CSF 2.0", "PARTIAL", "Synthetic SIEM events", "SOC"),
        ("GRC-006", "ITGC-04", "Segregation of duties", "ITGC", "PARTIAL", "Role matrix", "GRC"),
        ("GRC-007", "A.5.19", "Supplier security", "ISO 27001", "FAIL", "Vendor access review", "Procurement"),
        ("GRC-008", "GV.AI", "AI governance", "NIST AI RMF", "PARTIAL", "AI inventory fixture", "Responsible AI"),
    ]
    return pd.DataFrame(rows, columns=["control_id", "control_reference", "control_name", "framework", "status", "evidence", "owner"])


def _vendors(rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for i in range(1, 26):
        critical = i in {3, 8, 17, 21}
        rows.append({
            "vendor_id": f"vnd_syn_{i:03d}",
            "vendor_name": f"Supplier Synthetic {i:02d}",
            "criticality": "CRITICAL" if critical else "STANDARD",
            "external_access": i in {3, 8, 12, 17, 21},
            "mfa_required": i not in {8, 17},
            "soc2_or_iso_evidence": i not in {5, 17, 24},
            "last_review_days": int(20 + (i * 17) % 390),
            "concentration_risk": "HIGH" if i in {3, 8} else "LOW",
        })
    frame = pd.DataFrame(rows)
    frame["finding"] = np.select(
        [frame["external_access"] & ~frame["mfa_required"], frame["last_review_days"] > 365, ~frame["soc2_or_iso_evidence"]],
        ["External access without MFA", "Overdue third-party review", "Missing assurance evidence"],
        default="None",
    )
    return frame


def _incidents() -> pd.DataFrame:
    rows = [
        ("INC-SYN-001", "2027-01-13 02:14", "HIGH", "Identity", "VPN login from impossible travel", "usr_syn_002", "OPEN"),
        ("INC-SYN-001", "2027-01-13 02:19", "HIGH", "Network", "RDP scan from corporate segment", "asset_syn_008", "OPEN"),
        ("INC-SYN-001", "2027-01-13 02:27", "HIGH", "Endpoint", "EDR heartbeat stopped", "asset_syn_008", "OPEN"),
        ("INC-SYN-002", "2027-01-22 14:02", "MEDIUM", "Fraud", "Duplicate invoice approved", "txn_syn_00001", "UNDER_REVIEW"),
        ("INC-SYN-002", "2027-01-22 14:08", "MEDIUM", "ERP", "Second payment instruction changed", "txn_syn_00002", "UNDER_REVIEW"),
        ("INC-SYN-003", "2027-01-28 09:44", "LOW", "AI", "Unregistered AI extension detected", "AI-SYN-004", "CONTAINED"),
    ]
    return pd.DataFrame(rows, columns=["incident_id", "event_time", "severity", "source", "event", "entity_id", "status"]).assign(
        correlation_confidence=lambda d: np.where(d["incident_id"].isin(["INC-SYN-001", "INC-SYN-002"]), 0.94, 0.81),
        log_source=lambda d: np.select(
            [d["source"].eq("Identity"), d["source"].eq("Network"), d["source"].eq("Fraud")],
            ["SENTINEL_SYNTHETIC", "SPLUNK_SYNTHETIC", "ERP_SYNTHETIC"],
            default="APPLICATION_SYNTHETIC",
        ),
    )


def _risks() -> pd.DataFrame:
    findings = [
        ("R-001", "Identity & Access", "MFA disabled for active users", "HIGH", 4, 5, "IAM", "Enable MFA and block legacy authentication"),
        ("R-002", "Identity & Access", "Privileged access review overdue", "HIGH", 3, 5, "IAM", "Perform quarterly privileged access recertification"),
        ("R-003", "Fraud Investigation", "Duplicate invoice candidate", "HIGH", 3, 5, "Finance", "Place payment hold and perform 3-way match"),
        ("R-004", "Network Security", "Critical asset not segmented", "CRITICAL", 4, 5, "Network", "Isolate production and restrict RDP"),
        ("R-005", "Infrastructure & Systems", "Restore evidence absent", "HIGH", 3, 5, "Infrastructure", "Run encrypted backup restore test"),
        ("R-006", "AI Governance", "Shadow AI with restricted data", "HIGH", 4, 4, "Responsible AI", "Register use case and enforce DLP"),
        ("R-007", "IT GRC", "Supplier control evidence missing", "HIGH", 3, 4, "Procurement", "Obtain assurance report and remediation plan"),
        ("R-008", "Third-Party Risk", "External vendor access without MFA", "CRITICAL", 4, 5, "Vendor Risk", "Disable access until MFA is verified"),
        ("R-009", "Incident Investigation", "EDR telemetry gap during incident", "MEDIUM", 3, 4, "SOC", "Create monitoring alert and coverage SLO"),
    ]
    result = pd.DataFrame(findings, columns=["risk_id", "domain", "finding", "risk_rating", "likelihood", "impact", "owner", "remediation"])
    result["inherent_score"] = result["likelihood"] * result["impact"]
    result["status"] = np.where(result["risk_id"].isin(["R-003", "R-006"]), "IN_REMEDIATION", "OPEN")
    result["evidence_status"] = "SYNTHETIC_EVIDENCE"
    result["servicenow_ticket"] = [f"CHG-SYN-{i:04d}" for i in range(1, len(result) + 1)]
    return result


def _kpis(identity, fraud, network, infrastructure, ai, grc, vendors, incidents, risks, control_assessments, access_reviews, continuity_tests, remediation_actions) -> pd.DataFrame:
    values = [
        ("MFA coverage", "Identity & Access", round(identity["mfa_enabled"].mean() * 100, 1), "%", 100.0, "KPI"),
        ("Privileged access current", "Identity & Access", round(identity.loc[identity["privileged"], "access_review_status"].eq("CURRENT").mean() * 100, 1), "%", 100.0, "KRI"),
        ("Fraud duplicate candidates", "Fraud Investigation", int(fraud["duplicate_invoice"].sum()), "cases", 0.0, "KRI"),
        ("Critical network assets", "Network Security", int((network["vulnerability_severity"] == "CRITICAL").sum()), "assets", 0.0, "KRI"),
        ("Backup freshness <24h", "Infrastructure & Systems", round((infrastructure["backup_age_hours"] < 24).mean() * 100, 1), "%", 95.0, "KPI"),
        ("Registered AI use cases", "AI Governance", round(ai["registered"].mean() * 100, 1), "%", 100.0, "KPI"),
        ("Controls passing", "IT GRC", round((grc["status"] == "PASS").mean() * 100, 1), "%", 90.0, "KPI"),
        ("Vendors reviewed <365d", "Third-Party Risk", round((vendors["last_review_days"] <= 365).mean() * 100, 1), "%", 95.0, "KPI"),
        ("High-severity incidents open", "Incident Investigation", int(((incidents["severity"] == "HIGH") & (incidents["status"] == "OPEN")).sum()), "events", 0.0, "KRI"),
        ("Open high/critical risks", "Enterprise", int(risks["risk_rating"].isin(["HIGH", "CRITICAL"]).sum()), "risks", 0.0, "KRI"),
        ("Control design adequate", "IT GRC", round((control_assessments["design_adequacy"] == "ADEQUATE").mean() * 100, 1), "%", 90.0, "KPI"),
        ("Controls operating effectively", "IT GRC", round((control_assessments["operating_effectiveness"] == "EFFECTIVE").mean() * 100, 1), "%", 90.0, "KPI"),
        ("Privileged reviews completed", "Identity & Access", round((access_reviews["review_status"] == "COMPLETED").mean() * 100, 1), "%", 100.0, "KPI"),
        ("Continuity tests passing", "Infrastructure & Systems", round((continuity_tests["restore_test_status"] == "PASS").mean() * 100, 1), "%", 100.0, "KPI"),
        ("Actions in active treatment", "Enterprise", int((remediation_actions["action_status"] == "IN_PROGRESS").sum()), "actions", 0.0, "KRI"),
    ]
    return pd.DataFrame(values, columns=["metric", "domain", "value", "unit", "target", "type"])


def _evidence(identity, fraud, network, infrastructure, ai, grc, vendors, incidents) -> pd.DataFrame:
    rows = [
        ("EVD-SYN-001", "Identity & Access", "AD export + MFA status", "identity_users.csv", "EXECUTED", "Python synthetic fixture"),
        ("EVD-SYN-002", "Fraud Investigation", "Duplicate invoice query", "fraud_transactions.csv", "EXECUTED", "SQL/Python reproducible test"),
        ("EVD-SYN-003", "Network Security", "Nmap/Nessus scan summary", "network_assets.csv", "SIMULATED", "No live network scan"),
        ("EVD-SYN-004", "Infrastructure & Systems", "Backup and logging control test", "infrastructure_systems.csv", "EXECUTED", "Synthetic control assertions"),
        ("EVD-SYN-005", "AI Governance", "AI inventory and shadow AI review", "ai_use_cases.csv", "EXECUTED", "Synthetic inventory"),
        ("EVD-SYN-006", "IT GRC", "ISO/NIST/ITGC control matrix", "grc_controls.csv", "EXECUTED", "Static control mapping"),
        ("EVD-SYN-007", "Third-Party Risk", "Vendor access and assurance review", "vendors.csv", "EXECUTED", "Synthetic vendor register"),
        ("EVD-SYN-008", "Incident Investigation", "Correlated SIEM timeline", "incidents.csv", "SIMULATED", "Sentinel/Splunk event fixture"),
    ]
    return pd.DataFrame(rows, columns=["evidence_id", "domain", "description", "artifact", "status", "method"])


def write_artifacts(root: str | Path, seed: int = 2027) -> dict[str, Path]:
    """Write synthetic CSV/JSON/Markdown artifacts and return their paths."""
    root = Path(root)
    lab = build_lab(seed)
    data_dir = root / "data" / "audit_lab"
    report_dir = root / "reports" / "audit_lab"
    asset_dir = report_dir / "assets"
    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for name in ("identity", "fraud", "network", "infrastructure", "ai_governance", "grc", "control_assessments", "access_reviews", "continuity_tests", "vendors", "incidents", "risks", "remediation_actions", "kpis", "evidence", "tools"):
        path = data_dir / f"{name}.csv"
        lab[name].to_csv(path, index=False)
        paths[name] = path
    summary = {"metadata": lab["metadata"], "kpis": lab["kpis"].to_dict(orient="records"), "risk_count": len(lab["risks"]), "evidence_count": len(lab["evidence"]), "control_assessment_count": len(lab["control_assessments"]), "remediation_action_count": len(lab["remediation_actions"])}
    summary_path = root / "reports" / "audit_lab_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    paths["summary"] = summary_path
    executive = root / "reports" / "audit_lab_executive.md"
    executive.write_text(_executive_report(lab), encoding="utf-8")
    technical = root / "reports" / "audit_lab_technical.md"
    technical.write_text(_technical_report(lab), encoding="utf-8")
    paths.update({"executive": executive, "technical": technical})
    _write_charts(lab, asset_dir)
    return paths


def _executive_report(lab: dict[str, Any]) -> str:
    risks = lab["risks"]
    return f"""# Executive report — CFGI Enterprise Audit Lab\n\n**Classification:** SYNTHETIC / EDUCATIONAL LAB\n**Scenario date:** {lab['metadata']['as_of']}\n**Reproducible seed:** {lab['metadata']['seed']}\n\n## Scope\n\nThe lab covers eight domains: Identity & Access, Fraud Investigation, Network Security, Infrastructure & Systems, AI Governance, IT GRC, Third-Party Risk, and Incident Investigation. No live systems were accessed.\n\n## Results\n\n- Open or in-remediation risks: **{len(risks)}**.\n- HIGH/CRITICAL risks: **{int(risks['risk_rating'].isin(['HIGH', 'CRITICAL']).sum())}**.\n- GRC controls marked PASS: **{int((lab['grc']['status'] == 'PASS').sum())} of {len(lab['grc'])}**.\n- Control designs marked adequate: **{int((lab['control_assessments']['design_adequacy'] == 'ADEQUATE').sum())} of {len(lab['control_assessments'])}**.\n- Continuity exercises passing: **{int((lab['continuity_tests']['restore_test_status'] == 'PASS').sum())} of {len(lab['continuity_tests'])}**.\n- Duplicate invoice candidates: **{int(lab['fraud']['duplicate_invoice'].sum())}**.\n- Open HIGH incidents in the incident timeline: **{int(((lab['incidents']['severity'] == 'HIGH') & (lab['incidents']['status'] == 'OPEN')).sum())}**.\n\n## Recommended actions\n\n1. Segment critical assets and remove external access without MFA.\n2. Complete MFA and recertify privileged access.\n3. Test a restore in an isolated environment.\n4. Register AI use cases and apply human oversight, logging, and DLP.\n5. Convert synthetic evidence into controlled tickets in an authorized environment.\n\nAll figures above come from data generated by this lab.\n"""


def _technical_report(lab: dict[str, Any]) -> str:
    governance = "\n".join(
        f"- **{row.control_id}:** design={row.design_adequacy}; operation={row.operating_effectiveness}; reviewer={row.independent_reviewer}; evidence={row.evidence_quality}."
        for row in lab["control_assessments"].itertuples()
    )
    return f"""# Technical report — CFGI Enterprise Audit Lab\n\n## Evidence and execution\n\nThe test scenario uses dates from January 2027 and can be reproduced with `seed={lab['metadata']['seed']}`. The seed is not a measurement year or a forecast. Python generated the fixtures and calculated the indicators. SQL represents the repository’s PostgreSQL controls. Nmap, Nessus, Wireshark, Sentinel, Splunk, Power BI, and ServiceNow GRC are shown as simulated integrations, not tools run against live infrastructure.\n\n## Findings by domain\n\n""" + "\n".join(f"- **{row.domain}:** {row.finding} ({row.risk_rating}, score {row.inherent_score}). Remediation: {row.remediation}. Evidence: {row.evidence_status}." for row in lab["risks"].itertuples()) + f"\n\n## Control assessment trace\n\n{governance}\n\n## Evidence handling\n\nEach artifact is labeled `EXECUTED` or `SIMULATED`. No row is presented as evidence from a real network, identity provider, ERP, SIEM, or database.\n"


def _write_charts(lab: dict[str, Any], directory: Path) -> None:
    import matplotlib.pyplot as plt

    plt.style.use("dark_background")
    assessments = lab["control_assessments"]
    control_counts = pd.DataFrame({
        "Design adequacy": assessments["design_adequacy"].value_counts(),
        "Operating effectiveness": assessments["operating_effectiveness"].value_counts(),
    }).fillna(0)
    fig, ax = plt.subplots(figsize=(12, 6))
    control_counts.plot.bar(ax=ax, color=["#38bdf8", "#a78bfa"])
    ax.set_title("CFGI — Control design and operating effectiveness")
    ax.set_ylabel("Controls")
    ax.tick_params(axis="x", rotation=20)
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(directory / "control_effectiveness.png", dpi=180, facecolor="#0b1220")
    plt.close(fig)

    access = lab["access_reviews"]["review_status"].value_counts()
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(access.index, access.values, color=["#38bdf8" if value == "COMPLETED" else "#ef4444" for value in access.index])
    ax.set_title("CFGI — Access recertification status")
    ax.set_ylabel("Reviews")
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(directory / "access_review_status.png", dpi=180, facecolor="#0b1220")
    plt.close(fig)

    continuity = lab["continuity_tests"]["restore_test_status"].value_counts()
    actions = lab["remediation_actions"]["action_status"].value_counts()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].bar(continuity.index, continuity.values, color=["#38bdf8" if value == "PASS" else "#ef4444" for value in continuity.index])
    axes[0].set_title("Recovery exercises")
    axes[0].set_ylabel("Tests")
    axes[1].bar(actions.index, actions.values, color="#a78bfa")
    axes[1].set_title("Remediation action status")
    axes[1].set_ylabel("Actions")
    for axis in axes:
        axis.tick_params(axis="x", rotation=20)
    fig.suptitle("CFGI — Continuity and remediation follow-up")
    fig.tight_layout()
    fig.savefig(directory / "continuity_remediation.png", dpi=180, facecolor="#0b1220")
    plt.close(fig)

    incidents = lab["incidents"].copy()
    fig, ax = plt.subplots(figsize=(12, 4))
    colors = incidents["severity"].map({"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#38bdf8"})
    ax.scatter(pd.to_datetime(incidents["event_time"]), incidents["incident_id"], s=100, c=colors)
    ax.set_title("CFGI — Synthetic incident correlation timeline")
    ax.set_xlabel("UTC event time")
    fig.tight_layout()
    fig.savefig(directory / "incident_timeline.png", dpi=180, facecolor="#0b1220")
    plt.close(fig)
