-- CFGI governance, risk and control testing extension.
-- Apply after 003_postgresql_hardening.sql in an isolated authorized database.
BEGIN;

CREATE TABLE IF NOT EXISTS control_assessments (
    assessment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    control_id TEXT NOT NULL,
    design_adequacy TEXT NOT NULL CHECK (design_adequacy IN ('ADEQUATE', 'PARTIAL', 'INADEQUATE')),
    operating_effectiveness TEXT NOT NULL CHECK (operating_effectiveness IN ('EFFECTIVE', 'PARTIALLY_EFFECTIVE', 'INEFFECTIVE', 'NOT_TESTED')),
    control_owner TEXT NOT NULL,
    independent_reviewer TEXT NOT NULL,
    test_method TEXT NOT NULL,
    evidence_ref TEXT NOT NULL,
    tested_at DATE NOT NULL,
    next_test_due DATE NOT NULL,
    assessment_status TEXT NOT NULL CHECK (assessment_status IN ('CLOSED', 'FOLLOW_UP', 'REMEDIATION_REQUIRED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (next_test_due >= tested_at)
);

CREATE TABLE IF NOT EXISTS access_reviews (
    review_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id TEXT NOT NULL,
    access_scope TEXT NOT NULL CHECK (access_scope IN ('STANDARD', 'STANDARD_EXCEPTION', 'PRIVILEGED')),
    reviewer TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('RETAIN', 'REVOKE', 'HOLD_PENDING_REVIEW')),
    evidence_ref TEXT NOT NULL,
    reviewed_at DATE,
    next_review_due DATE NOT NULL,
    review_status TEXT NOT NULL CHECK (review_status IN ('COMPLETED', 'ESCALATED', 'PENDING')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (review_status <> 'COMPLETED' OR reviewed_at IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS continuity_tests (
    continuity_test_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    system_id TEXT NOT NULL,
    scenario TEXT NOT NULL,
    rto_target_minutes INTEGER NOT NULL CHECK (rto_target_minutes > 0),
    observed_rto_minutes INTEGER CHECK (observed_rto_minutes IS NULL OR observed_rto_minutes > 0),
    rpo_target_minutes INTEGER NOT NULL CHECK (rpo_target_minutes >= 0),
    observed_rpo_minutes INTEGER CHECK (observed_rpo_minutes IS NULL OR observed_rpo_minutes >= 0),
    restore_test_status TEXT NOT NULL CHECK (restore_test_status IN ('PASS', 'FAIL', 'NOT_RUN')),
    test_owner TEXT NOT NULL,
    witness TEXT NOT NULL,
    tested_at DATE NOT NULL,
    evidence_ref TEXT NOT NULL,
    follow_up TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS remediation_actions (
    action_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    risk_id TEXT NOT NULL,
    action_owner TEXT NOT NULL,
    action_reviewer TEXT NOT NULL,
    action_priority TEXT NOT NULL CHECK (action_priority IN ('P1', 'P2', 'P3', 'P4')),
    target_date DATE NOT NULL,
    action_status TEXT NOT NULL CHECK (action_status IN ('OPEN', 'IN_PROGRESS', 'BLOCKED', 'COMPLETE', 'ACCEPTED')),
    verification_method TEXT NOT NULL,
    last_update DATE NOT NULL,
    closure_evidence TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS control_assessments_due_idx ON control_assessments(next_test_due, assessment_status);
CREATE INDEX IF NOT EXISTS access_reviews_due_idx ON access_reviews(next_review_due, review_status);
CREATE INDEX IF NOT EXISTS continuity_tests_status_idx ON continuity_tests(restore_test_status, tested_at DESC);
CREATE INDEX IF NOT EXISTS remediation_actions_status_idx ON remediation_actions(action_status, target_date);

REVOKE ALL ON control_assessments, access_reviews, continuity_tests, remediation_actions FROM PUBLIC;
GRANT SELECT ON control_assessments, access_reviews, continuity_tests, remediation_actions TO cfgi_auditor;
GRANT SELECT, INSERT ON control_assessments, access_reviews, continuity_tests, remediation_actions TO cfgi_app;

ALTER TABLE control_assessments ENABLE ROW LEVEL SECURITY;
ALTER TABLE access_reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE continuity_tests ENABLE ROW LEVEL SECURITY;
ALTER TABLE remediation_actions ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS control_assessments_app_policy ON control_assessments;
CREATE POLICY control_assessments_app_policy ON control_assessments FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) IN ('analysis', 'service'));
DROP POLICY IF EXISTS access_reviews_app_policy ON access_reviews;
CREATE POLICY access_reviews_app_policy ON access_reviews FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) IN ('analysis', 'service'));
DROP POLICY IF EXISTS continuity_tests_app_policy ON continuity_tests;
CREATE POLICY continuity_tests_app_policy ON continuity_tests FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) IN ('analysis', 'service'));
DROP POLICY IF EXISTS remediation_actions_app_policy ON remediation_actions;
CREATE POLICY remediation_actions_app_policy ON remediation_actions FOR ALL TO cfgi_app
    USING (current_setting('app.role', true) IN ('analysis', 'service'));

DROP POLICY IF EXISTS control_assessments_auditor_policy ON control_assessments;
CREATE POLICY control_assessments_auditor_policy ON control_assessments FOR SELECT TO cfgi_auditor USING (true);
DROP POLICY IF EXISTS access_reviews_auditor_policy ON access_reviews;
CREATE POLICY access_reviews_auditor_policy ON access_reviews FOR SELECT TO cfgi_auditor USING (true);
DROP POLICY IF EXISTS continuity_tests_auditor_policy ON continuity_tests;
CREATE POLICY continuity_tests_auditor_policy ON continuity_tests FOR SELECT TO cfgi_auditor USING (true);
DROP POLICY IF EXISTS remediation_actions_auditor_policy ON remediation_actions;
CREATE POLICY remediation_actions_auditor_policy ON remediation_actions FOR SELECT TO cfgi_auditor USING (true);

COMMIT;
