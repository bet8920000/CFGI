-- CFGI security baseline
-- Safe to review before applying. Requires PostgreSQL 15+.

BEGIN;

-- Required extensions should be enabled by an administrator after review.
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Dataset gate.
CREATE TABLE IF NOT EXISTS datasets (
    dataset_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type TEXT NOT NULL,
    owner_name TEXT NOT NULL,
    authorization_ref TEXT,
    purpose TEXT NOT NULL,
    classification TEXT NOT NULL,
    legal_basis_review_ref TEXT,
    retention_until DATE,
    schema_version TEXT NOT NULL,
    checksum TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING_REVIEW',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT datasets_classification_ck CHECK (classification IN (
        'PUBLIC_OFFICIAL', 'SYNTHETIC', 'CORPORATE_AUTHORIZED',
        'PERSONAL_DATA', 'CONFIDENTIAL', 'RESTRICTED', 'SENSITIVE'
    )),
    CONSTRAINT datasets_status_ck CHECK (status IN (
        'PENDING_REVIEW', 'APPROVED', 'REJECTED', 'INGESTED', 'RETIRED'
    )),
    CONSTRAINT datasets_retention_ck CHECK (
        retention_until IS NULL OR retention_until >= created_at::date
    )
);

-- Idempotent normalized event store.
CREATE TABLE IF NOT EXISTS fraud_events (
    event_id UUID PRIMARY KEY,
    event_type TEXT NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    account_token TEXT NOT NULL,
    amount NUMERIC(18,2),
    currency CHAR(3),
    source_dataset_id UUID NOT NULL REFERENCES datasets(dataset_id),
    is_simulated BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Append-only audit log.
CREATE TABLE IF NOT EXISTS audit_events (
    audit_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_id TEXT NOT NULL,
    action TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    resource_id TEXT NOT NULL,
    result TEXT NOT NULL,
    correlation_id UUID NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS audit_events_resource_idx
    ON audit_events(resource_type, resource_id, created_at DESC);

CREATE OR REPLACE FUNCTION prevent_audit_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION 'audit_events is append-only';
END;
$$;

DROP TRIGGER IF EXISTS audit_events_append_only ON audit_events;
CREATE TRIGGER audit_events_append_only
BEFORE UPDATE OR DELETE ON audit_events
FOR EACH ROW EXECUTE FUNCTION prevent_audit_mutation();

-- Application roles. Passwords must be provisioned by a secret manager.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'cfgi_app') THEN
        CREATE ROLE cfgi_app NOINHERIT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'cfgi_auditor') THEN
        CREATE ROLE cfgi_auditor NOINHERIT;
    END IF;
END;
$$;

REVOKE ALL ON datasets, fraud_events, audit_events FROM PUBLIC;
GRANT SELECT, INSERT ON datasets, fraud_events TO cfgi_app;
GRANT INSERT ON audit_events TO cfgi_app;
GRANT SELECT ON datasets, fraud_events, audit_events TO cfgi_auditor;

-- RLS is enabled before deployment; policies must match the authenticated tenant model.
ALTER TABLE datasets ENABLE ROW LEVEL SECURITY;
ALTER TABLE fraud_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_events ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS datasets_app_policy ON datasets;
CREATE POLICY datasets_app_policy ON datasets
    FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) = 'ingestion')
    WITH CHECK (current_setting('app.role', true) = 'ingestion');

DROP POLICY IF EXISTS fraud_events_app_policy ON fraud_events;
CREATE POLICY fraud_events_app_policy ON fraud_events
    FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) = 'ingestion')
    WITH CHECK (current_setting('app.role', true) = 'ingestion');

DROP POLICY IF EXISTS audit_events_app_policy ON audit_events;
CREATE POLICY audit_events_app_policy ON audit_events
    FOR INSERT TO cfgi_app
    WITH CHECK (current_setting('app.role', true) = 'service');

DROP POLICY IF EXISTS audit_events_auditor_policy ON audit_events;
CREATE POLICY audit_events_auditor_policy ON audit_events
    FOR SELECT TO cfgi_auditor
    USING (true);

COMMIT;
