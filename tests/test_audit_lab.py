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


def test_governance_records_have_owners_dates_and_evidence_links():
    lab = build_lab(seed=2027)
    assessments = lab["control_assessments"]
    assert len(assessments) == len(lab["grc"])
    assert assessments["design_adequacy"].isin({"ADEQUATE", "PARTIAL", "INADEQUATE"}).all()
    assert assessments["operating_effectiveness"].isin({"EFFECTIVE", "PARTIALLY_EFFECTIVE", "INEFFECTIVE"}).all()
    assert assessments["independent_reviewer"].notna().all()
    assert assessments["next_test_due"].notna().all()

    reviews = lab["access_reviews"]
    assert reviews["evidence_ref"].str.startswith("EVD-ACCESS-").all()
    assert (reviews.loc[reviews["review_status"] == "COMPLETED", "reviewed_at"] != "NOT_COMPLETED").all()
    assert (reviews["review_status"] == "ESCALATED").any()


def test_continuity_and_remediation_records_expose_follow_up():
    lab = build_lab(seed=2027)
    continuity = lab["continuity_tests"]
    assert continuity["continuity_test_id"].is_unique
    assert (continuity["restore_test_status"] == "FAIL").any()
    assert continuity["follow_up"].notna().all()

    actions = lab["remediation_actions"]
    assert set(actions["risk_id"]) == set(lab["risks"]["risk_id"])
    assert actions["verification_method"].notna().all()
    assert actions["target_date"].notna().all()
