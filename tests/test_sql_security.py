from pathlib import Path

SQL = (Path(__file__).parents[1] / "sql" / "001_security_baseline.sql").read_text()
DETECTION_SQL = (Path(__file__).parents[1] / "sql" / "002_detection_schema.sql").read_text()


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
