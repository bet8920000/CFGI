-- Run as a privileged verification role after applying migrations 001, 002 and 003.

DO $$
DECLARE
    required_policy TEXT;
BEGIN
    FOREACH required_policy IN ARRAY ARRAY[
        'datasets_auditor_policy',
        'fraud_events_auditor_policy',
        'detection_rules_auditor_policy',
        'risk_signals_auditor_policy',
        'fraud_cases_auditor_policy',
        'evidence_auditor_policy'
    ] LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'public' AND policyname = required_policy
        ) THEN
            RAISE EXCEPTION 'Missing auditor RLS policy: %', required_policy;
        END IF;
    END LOOP;

    IF NOT EXISTS (
        SELECT 1 FROM pg_tables
        WHERE schemaname = 'public'
          AND tablename = 'datasets'
          AND rowsecurity
          AND force_row_security
    ) THEN
        RAISE EXCEPTION 'FORCE ROW LEVEL SECURITY is not enabled on datasets';
    END IF;

    IF has_schema_privilege('cfgi_app', 'public', 'CREATE') THEN
        RAISE EXCEPTION 'cfgi_app must not CREATE in public schema';
    END IF;

    IF has_table_privilege('cfgi_app', 'public.audit_events', 'UPDATE')
       OR has_table_privilege('cfgi_app', 'public.audit_events', 'DELETE') THEN
        RAISE EXCEPTION 'cfgi_app must not mutate audit_events';
    END IF;
END;
$$;

SELECT conname
FROM pg_constraint
WHERE conname IN (
    'fraud_events_amount_nonnegative_ck',
    'audit_events_metadata_size_ck',
    'evidence_checksum_nonempty_ck'
)
ORDER BY conname;
