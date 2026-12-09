-- Review before execution. Run only against a disposable test database or an approved migration window.
BEGIN;

DROP POLICY IF EXISTS datasets_auditor_policy ON public.datasets;
DROP POLICY IF EXISTS fraud_events_auditor_policy ON public.fraud_events;
DROP POLICY IF EXISTS detection_rules_auditor_policy ON public.detection_rules;
DROP POLICY IF EXISTS risk_signals_auditor_policy ON public.risk_signals;
DROP POLICY IF EXISTS fraud_cases_auditor_policy ON public.fraud_cases;
DROP POLICY IF EXISTS evidence_auditor_policy ON public.evidence;
DROP POLICY IF EXISTS datasets_ingestion_policy ON public.datasets;
DROP POLICY IF EXISTS fraud_events_ingestion_policy ON public.fraud_events;
DROP POLICY IF EXISTS datasets_analysis_policy ON public.datasets;
DROP POLICY IF EXISTS fraud_events_analysis_policy ON public.fraud_events;
DROP POLICY IF EXISTS detection_rules_analysis_policy ON public.detection_rules;
DROP POLICY IF EXISTS risk_signals_analysis_policy ON public.risk_signals;
DROP POLICY IF EXISTS fraud_cases_analysis_policy ON public.fraud_cases;
DROP POLICY IF EXISTS evidence_analysis_policy ON public.evidence;
DROP POLICY IF EXISTS datasets_reviewer_policy ON public.datasets;
DROP POLICY IF EXISTS fraud_events_reviewer_policy ON public.fraud_events;
DROP POLICY IF EXISTS detection_rules_reviewer_policy ON public.detection_rules;
DROP POLICY IF EXISTS risk_signals_reviewer_policy ON public.risk_signals;
DROP POLICY IF EXISTS risk_signals_reviewer_update_policy ON public.risk_signals;
DROP POLICY IF EXISTS fraud_cases_reviewer_policy ON public.fraud_cases;
DROP POLICY IF EXISTS fraud_cases_reviewer_update_policy ON public.fraud_cases;
DROP POLICY IF EXISTS evidence_reviewer_policy ON public.evidence;
DROP POLICY IF EXISTS datasets_migrator_policy ON public.datasets;
DROP POLICY IF EXISTS fraud_events_migrator_policy ON public.fraud_events;
DROP POLICY IF EXISTS detection_rules_migrator_policy ON public.detection_rules;
DROP POLICY IF EXISTS risk_signals_migrator_policy ON public.risk_signals;
DROP POLICY IF EXISTS fraud_cases_migrator_policy ON public.fraud_cases;
DROP POLICY IF EXISTS evidence_migrator_policy ON public.evidence;

ALTER TABLE public.datasets NO FORCE ROW LEVEL SECURITY;
ALTER TABLE public.fraud_events NO FORCE ROW LEVEL SECURITY;
ALTER TABLE public.audit_events NO FORCE ROW LEVEL SECURITY;
ALTER TABLE public.detection_rules NO FORCE ROW LEVEL SECURITY;
ALTER TABLE public.risk_signals NO FORCE ROW LEVEL SECURITY;
ALTER TABLE public.fraud_cases NO FORCE ROW LEVEL SECURITY;
ALTER TABLE public.evidence NO FORCE ROW LEVEL SECURITY;

ALTER TABLE public.fraud_events DROP CONSTRAINT IF EXISTS fraud_events_amount_nonnegative_ck;
ALTER TABLE public.audit_events DROP CONSTRAINT IF EXISTS audit_events_metadata_size_ck;
ALTER TABLE public.evidence DROP CONSTRAINT IF EXISTS evidence_checksum_nonempty_ck;

REVOKE ALL ON public.datasets, public.fraud_events, public.detection_rules,
    public.risk_signals, public.fraud_cases, public.evidence
    FROM cfgi_ingestion, cfgi_analysis, cfgi_reviewer, cfgi_migrator;
REVOKE USAGE ON SCHEMA public
    FROM cfgi_ingestion, cfgi_analysis, cfgi_reviewer, cfgi_migrator;

-- Roles are not dropped automatically because external login roles may depend
-- on them. Remove them only in a separately reviewed environment operation.

GRANT CREATE ON SCHEMA public TO PUBLIC;

-- Grants and existing policies from migrations 001/002 are intentionally left
-- intact. Re-apply those migrations or a separately reviewed privilege script
-- to restore the exact pre-003 state.

COMMIT;
