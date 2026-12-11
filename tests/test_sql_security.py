from pathlib import Path

SQL = (Path(__file__).parents[1] / "sql" / "001_security_baseline.sql").read_text()
DETECTION_SQL = (Path(__file__).parents[1] / "sql" / "002_detection_schema.sql").read_text()
HARDENING_SQL = (Path(__file__).parents[1] / "sql" / "003_postgresql_hardening.sql").read_text()
GOVERNANCE_SQL = (Path(__file__).parents[1] / "sql" / "004_governance_risk_controls.sql").read_text()


def test_dataset_gate_has_classification_and_status_constraints():
    assert "datasets_classification_ck" in SQL
    assert "datasets_status_ck" in SQL
    assert "authorization_ref" in SQL
    assert "retention_until" in SQL


def test_event_store_is_idempotent():
    assert "event_id UUID PRIMARY KEY" in SQL
    assert "source_dataset_id UUID NOT NULL REFERENCES datasets" in SQL


def test_audit_log_is_append_only():
    assert "prevent_audit_mutation" in SQL
    assert "BEFORE UPDATE OR DELETE ON audit_events" in SQL
    assert "audit_events is append-only" in SQL


def test_rls_and_least_privilege_are_enabled():
    assert "ENABLE ROW LEVEL SECURITY" in SQL
    assert "REVOKE ALL ON datasets, fraud_events, audit_events FROM PUBLIC" in SQL
    assert "GRANT SELECT ON datasets, fraud_events, audit_events TO cfgi_auditor" in SQL
    assert "current_setting('app.role', true)" in SQL


def test_dangerous_sql_is_not_present():
    forbidden = ("COPY ", "pg_read_file", "dblink", "DROP DATABASE")
    assert not any(token.lower() in SQL.lower() for token in forbidden)


def test_detection_schema_has_required_entities_and_integrity():
    for table in ("detection_rules", "risk_signals", "fraud_cases", "evidence"):
        assert f"CREATE TABLE IF NOT EXISTS {table}" in DETECTION_SQL
    assert "REFERENCES detection_rules(rule_id)" in DETECTION_SQL
    assert "REFERENCES fraud_cases(case_id)" in DETECTION_SQL
    assert "CREATE OR REPLACE VIEW audit_logs" in DETECTION_SQL


def test_postgresql_hardening_has_explicit_auditor_rls_and_safe_defaults():
    assert "REVOKE CREATE ON SCHEMA public FROM PUBLIC" in HARDENING_SQL
    assert "FORCE ROW LEVEL SECURITY" in HARDENING_SQL
    for policy in (
        "datasets_auditor_policy",
        "fraud_events_auditor_policy",
        "detection_rules_auditor_policy",
        "risk_signals_auditor_policy",
        "fraud_cases_auditor_policy",
        "evidence_auditor_policy",
    ):
        assert policy in HARDENING_SQL
    assert "search_path = pg_catalog, public" in HARDENING_SQL
    assert "fraud_events_amount_nonnegative_ck" in HARDENING_SQL


def test_postgresql_hardening_defines_business_roles_and_rls_boundaries():
    for role in ("cfgi_ingestion", "cfgi_analysis", "cfgi_reviewer", "cfgi_migrator"):
        assert f"rolname = '{role}'" in HARDENING_SQL
    for policy in (
        "datasets_ingestion_policy",
        "risk_signals_analysis_policy",
        "fraud_cases_reviewer_update_policy",
        "evidence_migrator_policy",
    ):
        assert policy in HARDENING_SQL
    assert "WITH CHECK (is_simulated = true)" in HARDENING_SQL
    assert "WITH CHECK (status = 'PENDING_REVIEW')" in HARDENING_SQL


def test_governance_schema_tracks_control_access_continuity_and_actions():
    for table in ("control_assessments", "access_reviews", "continuity_tests", "remediation_actions"):
        assert f"CREATE TABLE IF NOT EXISTS {table}" in GOVERNANCE_SQL
    for field in ("design_adequacy", "operating_effectiveness", "next_review_due", "rto_target_minutes", "verification_method"):
        assert field in GOVERNANCE_SQL
    assert "CHECK (review_status <> 'COMPLETED' OR reviewed_at IS NOT NULL)" in GOVERNANCE_SQL
    assert "REVOKE ALL ON control_assessments, access_reviews, continuity_tests, remediation_actions FROM PUBLIC" in GOVERNANCE_SQL
    assert "ENABLE ROW LEVEL SECURITY" in GOVERNANCE_SQL
    for policy in (
        "control_assessments_app_policy",
        "access_reviews_app_policy",
        "continuity_tests_app_policy",
        "remediation_actions_app_policy",
    ):
        assert f"DROP POLICY IF EXISTS {policy}" in GOVERNANCE_SQL


def test_governance_tables_allow_auditor_select_through_rls():
    for table in ("control_assessments", "access_reviews", "continuity_tests", "remediation_actions"):
        policy = f"{table}_auditor_policy"
        assert f"CREATE POLICY {policy} ON {table} FOR SELECT TO cfgi_auditor USING (true)" in GOVERNANCE_SQL
