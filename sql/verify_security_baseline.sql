-- Run as a privileged verification role after applying 001_security_baseline.sql.
-- Each failed assertion raises an error and makes the verification non-passing.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'datasets_classification_ck'
    ) THEN
        RAISE EXCEPTION 'Missing dataset classification constraint';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'datasets_status_ck'
    ) THEN
        RAISE EXCEPTION 'Missing dataset status constraint';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_policies
        WHERE tablename = 'datasets'
          AND policyname = 'datasets_app_policy'
    ) THEN
        RAISE EXCEPTION 'Missing datasets RLS policy';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_policies
        WHERE tablename = 'fraud_events'
          AND policyname = 'fraud_events_app_policy'
    ) THEN
        RAISE EXCEPTION 'Missing fraud_events RLS policy';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_policies
        WHERE tablename = 'audit_events'
          AND policyname = 'audit_events_app_policy'
    ) THEN
        RAISE EXCEPTION 'Missing audit_events insert policy';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_policies
        WHERE tablename = 'risk_signals'
          AND policyname = 'risk_signals_app_policy'
    ) THEN
        RAISE EXCEPTION 'Missing risk_signals RLS policy';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_policies
        WHERE tablename = 'fraud_cases'
          AND policyname = 'fraud_cases_app_policy'
    ) THEN
        RAISE EXCEPTION 'Missing fraud_cases RLS policy';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgname = 'audit_events_append_only'
    ) THEN
        RAISE EXCEPTION 'Missing audit append-only trigger';
    END IF;

    IF has_table_privilege('cfgi_app', 'public.audit_events', 'UPDATE') THEN
        RAISE EXCEPTION 'cfgi_app must not have UPDATE on audit_events';
    END IF;

    IF has_table_privilege('cfgi_app', 'public.audit_events', 'DELETE') THEN
        RAISE EXCEPTION 'cfgi_app must not have DELETE on audit_events';
    END IF;
END;
$$;

SELECT
    tablename,
    rowsecurity
FROM pg_tables
WHERE schemaname = 'public'
  AND tablename IN ('datasets', 'fraud_events', 'audit_events')
ORDER BY tablename;
