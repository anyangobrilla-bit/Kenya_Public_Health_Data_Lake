-- Afya Data Hub: outbreak detection queries for the curated zone (Spark SQL / Trino).
-- Each source is aggregated before it is joined, so no case is counted twice.

-- Query 1: unusual rise in cases by sub-county
-- Last 7 days against the sub-county's usual week over the previous 8 weeks.
WITH recent AS (
  SELECT county, sub_county, disease, SUM(cases) AS cases_7d
  FROM curated.daily_cases
  WHERE report_date > current_date - INTERVAL 7 DAYS
  GROUP BY county, sub_county, disease),
baseline AS (
  SELECT county, sub_county, disease,
         AVG(weekly_cases) AS avg_week, STDDEV(weekly_cases) AS sd_week
  FROM curated.weekly_cases
  WHERE week_start BETWEEN current_date - INTERVAL 63 DAYS
                       AND current_date - INTERVAL 8 DAYS
  GROUP BY county, sub_county, disease)
SELECT r.county, r.sub_county, r.disease, r.cases_7d,
       ROUND(b.avg_week, 1) AS usual_week
FROM recent r
JOIN baseline b USING (county, sub_county, disease)
WHERE r.cases_7d >= 5
  AND r.cases_7d > b.avg_week + 2 * COALESCE(b.sd_week, 0)
ORDER BY r.cases_7d / NULLIF(b.avg_week, 0) DESC;

-- Query 2: waterborne disease next to contaminated water
WITH cases AS (
  SELECT county, sub_county, SUM(cases) AS waterborne_cases
  FROM curated.daily_cases
  WHERE disease IN ('Cholera', 'Typhoid', 'Acute watery diarrhoea')
    AND report_date > current_date - INTERVAL 7 DAYS
  GROUP BY county, sub_county),
water AS (
  SELECT sub_county,
         COUNT(DISTINCT clinic_id) AS clinics_reporting,
         SUM(CASE WHEN e_coli_detected THEN 1 ELSE 0 END) AS contaminated_days
  FROM curated.daily_water_quality
  WHERE report_date > current_date - INTERVAL 14 DAYS
  GROUP BY sub_county)
SELECT c.county, c.sub_county, c.waterborne_cases,
       w.clinics_reporting, w.contaminated_days
FROM cases c
JOIN water w ON w.sub_county = c.sub_county
WHERE c.waterborne_cases >= 3 AND w.contaminated_days >= 1
ORDER BY c.waterborne_cases DESC;

-- Query 3: measles risk from low first-dose (MCV1) coverage
SELECT v.county, v.sub_county, v.mcv1_coverage_pct,
       COALESCE(m.measles_cases, 0) AS measles_cases_30d
FROM curated.vaccination_coverage v
LEFT JOIN (
  SELECT sub_county, SUM(cases) AS measles_cases
  FROM curated.daily_cases
  WHERE disease = 'Measles'
    AND report_date > current_date - INTERVAL 30 DAYS
  GROUP BY sub_county) m ON m.sub_county = v.sub_county
WHERE v.year = 2026 AND v.mcv1_coverage_pct < 80
ORDER BY measles_cases_30d DESC, v.mcv1_coverage_pct;
