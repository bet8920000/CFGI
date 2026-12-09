-- CFGI PostgreSQL hardening practices.
-- Apply after 001_security_baseline.sql and 002_detection_schema.sql.
-- Requires PostgreSQL 15+. Review in an isolated database before production use.

BEGIN;

-- The runtime roles must not create objects in the application schema.
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO cfgi_app, cfgi_auditor;

-- Group roles represent business responsibilities. Login users are provisioned
-- separately and granted exactly one or more of these NOLOGIN roles.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'cfgi_ingestion') THEN
        CREATE ROLE cfgi_ingestion NOLOGIN NOINHERIT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'cfgi_analysis') THEN
        CREATE ROLE cfgi_analysis NOLOGIN NOINHERIT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'cfgi_reviewer') THEN
        CREATE ROLE cfgi_reviewer NOLOGIN NOINHERIT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'cfgi_migrator') THEN
        CREATE ROLE cfgi_migrator NOLOGIN NOINHERIT;
    END IF;
END;
$$;

GRANT USAGE ON SCHEMA public TO cfgi_ingestion, cfgi_analysis,
    cfgi_reviewer, cfgi_migrator;

-- Keep SECURITY DEFINER code independent from a caller-controlled search_path.
ALTER FUNCTION public.prevent_audit_mutation()
    SET search_path = pg_catalog, public;

-- FORCE RLS also applies to the table owner. Superusers and infrastructure
-- administrators remain outside this control and require separate restrictions.
ALTER TABLE public.datasets FORCE ROW LEVEL SECURITY;
ALTER TABLE public.fraud_events FORCE ROW LEVEL SECURITY;
ALTER TABLE public.audit_events FORCE ROW LEVEL SECURITY;
ALTER TABLE public.detection_rules FORCE ROW LEVEL SECURITY;
ALTER TABLE public.risk_signals FORCE ROW LEVEL SECURITY;
ALTER TABLE public.fraud_cases FORCE ROW LEVEL SECURITY;
ALTER TABLE public.evidence FORCE ROW LEVEL SECURITY;

-- A GRANT is not enough when RLS is enabled: auditors need explicit policies.
DROP POLICY IF EXISTS datasets_auditor_policy ON public.datasets;
CREATE POLICY datasets_auditor_policy ON public.datasets
    FOR SELECT TO cfgi_auditor USING (true);

DROP POLICY IF EXISTS fraud_events_auditor_policy ON public.fraud_events;
CREATE POLICY fraud_events_auditor_policy ON public.fraud_events
    FOR SELECT TO cfgi_auditor USING (true);

DROP POLICY IF EXISTS detection_rules_auditor_policy ON public.detection_rules;
CREATE POLICY detection_rules_auditor_policy ON public.detection_rules
    FOR SELECT TO cfgi_auditor USING (true);

DROP POLICY IF EXISTS risk_signals_auditor_policy ON public.risk_signals;
CREATE POLICY risk_signals_auditor_policy ON public.risk_signals
    FOR SELECT TO cfgi_auditor USING (true);

DROP POLICY IF EXISTS fraud_cases_auditor_policy ON public.fraud_cases;
CREATE POLICY fraud_cases_auditor_policy ON public.fraud_cases
    FOR SELECT TO cfgi_auditor USING (true);

DROP POLICY IF EXISTS evidence_auditor_policy ON public.evidence;
CREATE POLICY evidence_auditor_policy ON public.evidence
    FOR SELECT TO cfgi_auditor USING (true);

-- Ingestion can create datasets and normalized events, but cannot alter
-- detection results or audit history.
DROP POLICY IF EXISTS datasets_ingestion_policy ON public.datasets;
CREATE POLICY datasets_ingestion_policy ON public.datasets
    FOR INSERT TO cfgi_ingestion
    WITH CHECK (status = 'PENDING_REVIEW');

DROP POLICY IF EXISTS fraud_events_ingestion_policy ON public.fraud_events;
CREATE POLICY fraud_events_ingestion_policy ON public.fraud_events
    FOR INSERT TO cfgi_ingestion
    WITH CHECK (is_simulated = true);

-- Analysis can read source data and create explainable signals, cases and evidence.
DROP POLICY IF EXISTS datasets_analysis_policy ON public.datasets;
CREATE POLICY datasets_analysis_policy ON public.datasets
    FOR SELECT TO cfgi_analysis USING (status IN ('APPROVED', 'INGESTED'));

DROP POLICY IF EXISTS fraud_events_analysis_policy ON public.fraud_events;
CREATE POLICY fraud_events_analysis_policy ON public.fraud_events
    FOR SELECT TO cfgi_analysis USING (true);

DROP POLICY IF EXISTS detection_rules_analysis_policy ON public.detection_rules;
CREATE POLICY detection_rules_analysis_policy ON public.detection_rules
    FOR SELECT TO cfgi_analysis USING (enabled = true);

DROP POLICY IF EXISTS risk_signals_analysis_policy ON public.risk_signals;
CREATE POLICY risk_signals_analysis_policy ON public.risk_signals
    FOR ALL TO cfgi_analysis
    USING (true) WITH CHECK (score BETWEEN 0 AND 100);

DROP POLICY IF EXISTS fraud_cases_analysis_policy ON public.fraud_cases;
CREATE POLICY fraud_cases_analysis_policy ON public.fraud_cases
    FOR ALL TO cfgi_analysis
    USING (true) WITH CHECK (human_review_required = true);

DROP POLICY IF EXISTS evidence_analysis_policy ON public.evidence;
CREATE POLICY evidence_analysis_policy ON public.evidence
    FOR ALL TO cfgi_analysis
    USING (true) WITH CHECK (length(btrim(checksum)) >= 16);

-- Reviewers can inspect analytical data and update review outcomes only.
DROP POLICY IF EXISTS datasets_reviewer_policy ON public.datasets;
CREATE POLICY datasets_reviewer_policy ON public.datasets
    FOR SELECT TO cfgi_reviewer USING (true);

DROP POLICY IF EXISTS fraud_events_reviewer_policy ON public.fraud_events;
CREATE POLICY fraud_events_reviewer_policy ON public.fraud_events
    FOR SELECT TO cfgi_reviewer USING (true);

DROP POLICY IF EXISTS detection_rules_reviewer_policy ON public.detection_rules;
CREATE POLICY detection_rules_reviewer_policy ON public.detection_rules
    FOR SELECT TO cfgi_reviewer USING (true);

DROP POLICY IF EXISTS risk_signals_reviewer_policy ON public.risk_signals;
CREATE POLICY risk_signals_reviewer_policy ON public.risk_signals
    FOR SELECT TO cfgi_reviewer USING (true);

DROP POLICY IF EXISTS risk_signals_reviewer_update_policy ON public.risk_signals;
CREATE POLICY risk_signals_reviewer_update_policy ON public.risk_signals
    FOR UPDATE TO cfgi_reviewer
    USING (status IN ('OPEN', 'REVIEWED'))
    WITH CHECK (status IN ('OPEN', 'REVIEWED', 'DISMISSED'));

DROP POLICY IF EXISTS fraud_cases_reviewer_policy ON public.fraud_cases;
CREATE POLICY fraud_cases_reviewer_policy ON public.fraud_cases
    FOR SELECT TO cfgi_reviewer USING (true);

DROP POLICY IF EXISTS fraud_cases_reviewer_update_policy ON public.fraud_cases;
CREATE POLICY fraud_cases_reviewer_update_policy ON public.fraud_cases
    FOR UPDATE TO cfgi_reviewer
    USING (status IN ('OPEN', 'UNDER_REVIEW', 'ESCALATED'))
    WITH CHECK (status IN ('OPEN', 'UNDER_REVIEW', 'RESOLVED', 'DISMISSED', 'ESCALATED'));

DROP POLICY IF EXISTS evidence_reviewer_policy ON public.evidence;
CREATE POLICY evidence_reviewer_policy ON public.evidence
    FOR SELECT TO cfgi_reviewer USING (true);

-- Migration operators are explicit database owners/operators. Their login
-- account is provisioned outside this migration; RLS policies are fail-closed
-- until that role is granted table privileges during an approved migration.
DROP POLICY IF EXISTS datasets_migrator_policy ON public.datasets;
CREATE POLICY datasets_migrator_policy ON public.datasets
    FOR ALL TO cfgi_migrator USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS fraud_events_migrator_policy ON public.fraud_events;
CREATE POLICY fraud_events_migrator_policy ON public.fraud_events
    FOR ALL TO cfgi_migrator USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS detection_rules_migrator_policy ON public.detection_rules;
CREATE POLICY detection_rules_migrator_policy ON public.detection_rules
    FOR ALL TO cfgi_migrator USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS risk_signals_migrator_policy ON public.risk_signals;
CREATE POLICY risk_signals_migrator_policy ON public.risk_signals
    FOR ALL TO cfgi_migrator USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS fraud_cases_migrator_policy ON public.fraud_cases;
CREATE POLICY fraud_cases_migrator_policy ON public.fraud_cases
    FOR ALL TO cfgi_migrator USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS evidence_migrator_policy ON public.evidence;
CREATE POLICY evidence_migrator_policy ON public.evidence
    FOR ALL TO cfgi_migrator USING (true) WITH CHECK (true);

-- Prevent invalid values from entering the normalized analytical store.
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'fraud_events_amount_nonnegative_ck'
          AND conrelid = 'public.fraud_events'::regclass
    ) THEN
        ALTER TABLE public.fraud_events
            ADD CONSTRAINT fraud_events_amount_nonnegative_ck
            CHECK (amount IS NULL OR amount >= 0);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'audit_events_metadata_size_ck'
          AND conrelid = 'public.audit_events'::regclass
    ) THEN
        ALTER TABLE public.audit_events
            ADD CONSTRAINT audit_events_metadata_size_ck
            CHECK (pg_column_size(metadata) <= 16384);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'evidence_checksum_nonempty_ck'
          AND conrelid = 'public.evidence'::regclass
    ) THEN
        ALTER TABLE public.evidence
            ADD CONSTRAINT evidence_checksum_nonempty_ck
            CHECK (length(btrim(checksum)) >= 16);
    END IF;
END;
$$;

-- Runtime roles cannot modify the schema or audit history.
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM cfgi_app;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM cfgi_app;
GRANT SELECT, INSERT ON public.datasets, public.fraud_events TO cfgi_app;
GRANT SELECT ON public.detection_rules TO cfgi_app;
GRANT SELECT, INSERT ON public.risk_signals, public.fraud_cases, public.evidence TO cfgi_app;
GRANT INSERT ON public.audit_events TO cfgi_app;
GRANT INSERT ON public.datasets, public.fraud_events TO cfgi_ingestion;
GRANT SELECT ON public.datasets, public.fraud_events TO cfgi_analysis;
GRANT SELECT ON public.detection_rules TO cfgi_analysis, cfgi_reviewer;
GRANT SELECT, INSERT, UPDATE ON public.risk_signals TO cfgi_analysis;
GRANT SELECT, INSERT, UPDATE ON public.fraud_cases TO cfgi_analysis;
GRANT SELECT, INSERT ON public.evidence TO cfgi_analysis;
GRANT SELECT ON public.datasets, public.fraud_events, public.risk_signals,
    public.fraud_cases, public.evidence TO cfgi_reviewer;
GRANT UPDATE ON public.risk_signals, public.fraud_cases TO cfgi_reviewer;
GRANT ALL ON public.datasets, public.fraud_events, public.detection_rules,
    public.risk_signals, public.fraud_cases, public.evidence TO cfgi_migrator;
GRANT SELECT ON public.datasets, public.fraud_events, public.detection_rules,
    public.risk_signals, public.fraud_cases, public.evidence, public.audit_logs
    TO cfgi_auditor;

COMMIT;
