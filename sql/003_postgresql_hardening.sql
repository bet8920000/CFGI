-- CFGI PostgreSQL hardening practices.
-- Apply after 001_security_baseline.sql and 002_detection_schema.sql.
-- Requires PostgreSQL 15+. Review in an isolated database before production use.

BEGIN;

-- The runtime roles must not create objects in the application schema.
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO cfgi_app, cfgi_auditor;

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
GRANT SELECT ON public.datasets, public.fraud_events, public.detection_rules,
    public.risk_signals, public.fraud_cases, public.evidence, public.audit_logs
    TO cfgi_auditor;

COMMIT;
