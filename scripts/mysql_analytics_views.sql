-- CareerScope Read-Only MySQL 8.0 Analytics Views
USE careerscope_db;

CREATE OR REPLACE VIEW v_active_job_skill_matrix AS
SELECT
    j.id AS job_id,
    j.title AS job_title,
    j.category,
    j.location,
    j.work_mode,
    s.name AS required_skill,
    sc.name AS skill_category
FROM jobs j
JOIN job_required_skills jrs ON jrs.job_id = j.id
JOIN skills s ON s.id = jrs.skill_id
JOIN skill_categories sc ON sc.id = s.category_id
WHERE j.is_active = 1 AND j.status = 'approved';

CREATE OR REPLACE VIEW v_institution_readiness_summary AS
SELECT
    i.id AS institution_id,
    i.name AS institution_name,
    COUNT(sp.id) AS total_students,
    ROUND(AVG(sp.career_readiness_score), 2) AS avg_readiness_score,
    ROUND(AVG(sp.profile_completion_pct), 2) AS avg_profile_completion
FROM institutions i
LEFT JOIN student_profiles sp ON sp.institution_id = i.id
GROUP BY i.id, i.name;

CREATE OR REPLACE VIEW v_monthly_skill_demand_summary AS
SELECT
    sdr.period_month,
    s.name AS skill_name,
    sdr.industry,
    SUM(sdr.job_postings_count) AS total_postings,
    ROUND(AVG(sdr.avg_salary), 0) AS avg_salary_inr,
    ROUND(AVG(sdr.growth_rate), 2) AS avg_growth_pct
FROM skill_demand_records sdr
JOIN skills s ON s.id = sdr.skill_id
GROUP BY sdr.period_month, s.name, sdr.industry;
