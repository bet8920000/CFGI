-- Review before execution. Run only against a disposable test database or an approved migration window.
BEGIN;

DROP POLICY IF EXISTS audit_events_auditor_policy ON audit_events;
DROP POLICY IF EXISTS audit_events_app_policy ON audit_events;
DROP POLICY IF EXISTS fraud_events_app_policy ON fraud_events;
DROP POLICY IF EXISTS datasets_app_policy ON datasets;

DROP TRIGGER IF EXISTS audit_events_append_only ON audit_events;
DROP FUNCTION IF EXISTS prevent_audit_mutation();

-- Tables and roles are intentionally not dropped automatically. Data destruction requires an explicit,
-- separately reviewed operation. This rollback removes policies/triggers only.

COMMIT;
