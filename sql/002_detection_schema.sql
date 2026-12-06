-- CFGI detection/evidence schema. Apply after 001_security_baseline.sql.
BEGIN;

CREATE TABLE IF NOT EXISTS detection_rules (
    rule_id TEXT PRIMARY KEY,
    rule_version TEXT NOT NULL,
    description TEXT NOT NULL,
    threshold NUMERIC NOT NULL,
    detection_window TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH')),
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (rule_id, rule_version)
);

CREATE TABLE IF NOT EXISTS risk_signals (
    signal_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rule_id TEXT NOT NULL REFERENCES detection_rules(rule_id),
    account_token TEXT NOT NULL,
    event_id UUID REFERENCES fraud_events(event_id),
    score INTEGER NOT NULL CHECK (score >= 0 AND score <= 100),
    evidence JSONB NOT NULL,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    status TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'REVIEWED', 'DISMISSED'))
);

CREATE TABLE IF NOT EXISTS fraud_cases (
    case_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_token TEXT NOT NULL,
    risk_score INTEGER NOT NULL CHECK (risk_score >= 0),
    risk_band TEXT NOT NULL CHECK (risk_band IN ('LOW', 'MEDIUM', 'HIGH')),
    human_review_required BOOLEAN NOT NULL DEFAULT TRUE,
    status TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'UNDER_REVIEW', 'RESOLVED', 'DISMISSED', 'ESCALATED')),
    model_version TEXT,
    feature_version TEXT,
    opened_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    resolved_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS evidence (
    evidence_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    case_id UUID NOT NULL REFERENCES fraud_cases(case_id),
    signal_id UUID REFERENCES risk_signals(signal_id),
    evidence_type TEXT NOT NULL,
    payload JSONB NOT NULL,
    checksum TEXT NOT NULL,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS risk_signals_account_time_idx
    ON risk_signals(account_token, generated_at DESC);
CREATE INDEX IF NOT EXISTS fraud_cases_status_idx
    ON fraud_cases(status, opened_at DESC);
CREATE INDEX IF NOT EXISTS evidence_case_idx
    ON evidence(case_id, captured_at DESC);

CREATE OR REPLACE VIEW audit_logs AS
SELECT audit_id AS log_id, actor_id, action, resource_type, resource_id,
       result, correlation_id, metadata, created_at
FROM audit_events;

REVOKE ALL ON detection_rules, risk_signals, fraud_cases, evidence, audit_logs FROM PUBLIC;
GRANT SELECT ON detection_rules, risk_signals, fraud_cases, evidence, audit_logs TO cfgi_auditor;
GRANT SELECT ON detection_rules TO cfgi_app;
GRANT SELECT, INSERT ON risk_signals, fraud_cases, evidence TO cfgi_app;

ALTER TABLE detection_rules ENABLE ROW LEVEL SECURITY;
ALTER TABLE risk_signals ENABLE ROW LEVEL SECURITY;
ALTER TABLE fraud_cases ENABLE ROW LEVEL SECURITY;
ALTER TABLE evidence ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS detection_rules_app_policy ON detection_rules;
CREATE POLICY detection_rules_app_policy ON detection_rules
    FOR SELECT TO cfgi_app
    USING (current_setting('app.role', true) IN ('analysis', 'service'));

DROP POLICY IF EXISTS risk_signals_app_policy ON risk_signals;
CREATE POLICY risk_signals_app_policy ON risk_signals
    FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) IN ('analysis', 'service'))
    WITH CHECK (current_setting('app.role', true) IN ('analysis', 'service'));

DROP POLICY IF EXISTS fraud_cases_app_policy ON fraud_cases;
CREATE POLICY fraud_cases_app_policy ON fraud_cases
    FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) IN ('analysis', 'service'))
    WITH CHECK (current_setting('app.role', true) IN ('analysis', 'service'));

DROP POLICY IF EXISTS evidence_app_policy ON evidence;
CREATE POLICY evidence_app_policy ON evidence
    FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) IN ('analysis', 'service'))
    WITH CHECK (current_setting('app.role', true) IN ('analysis', 'service'));

-- Reuse the existing append-only audit permissions and expose read-only evidence to auditors.
GRANT SELECT ON detection_rules, risk_signals, fraud_cases, evidence, audit_logs TO cfgi_auditor;

COMMIT;
