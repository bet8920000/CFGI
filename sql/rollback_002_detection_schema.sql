-- Review before execution. This rollback removes views and tables only in an approved test database.
BEGIN;
DROP VIEW IF EXISTS audit_logs;
DROP TABLE IF EXISTS evidence;
DROP TABLE IF EXISTS fraud_cases;
DROP TABLE IF EXISTS risk_signals;
DROP TABLE IF EXISTS detection_rules;
COMMIT;
