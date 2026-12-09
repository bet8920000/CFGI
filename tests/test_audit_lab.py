from cfgi.audit_lab import DOMAINS, build_lab


def test_audit_lab_is_reproducible_and_synthetic():
    first = build_lab(seed=2027)
    second = build_lab(seed=2027)
    assert first["metadata"]["data_classification"] == "SYNTHETIC"
    assert first["identity"].equals(second["identity"])
    assert first["fraud"].equals(second["fraud"])
    assert first["risks"].equals(second["risks"])
    assert set(first["risks"]["domain"]).issubset(set(DOMAINS))


def test_audit_lab_has_evidence_status_for_every_domain():
    lab = build_lab(seed=2027)
    assert set(lab["evidence"]["domain"]) == set(DOMAINS)
    assert set(lab["evidence"]["status"]).issubset({"EXECUTED", "SIMULATED"})
    assert (lab["risks"]["evidence_status"] == "SYNTHETIC_EVIDENCE").all()


def test_audit_lab_contains_fraud_network_ai_and_incident_scenarios():
    lab = build_lab(seed=2027)
    assert lab["fraud"]["duplicate_invoice"].any()
    assert (lab["network"]["vulnerability_severity"] == "CRITICAL").any()
    assert lab["ai_governance"]["shadow_ai"].any()
    assert lab["incidents"]["incident_id"].nunique() >= 3
