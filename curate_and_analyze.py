# ==========================================================
# AFYA DATA HUB: KENYAN PUBLIC HEALTH DATA LAKE
# STEP 3: CURATED ZONE AND OUTBREAK DETECTION
# ==========================================================
# Builds aggregated tables in data/curated/ and runs two outbreak checks:
#   1. a disease in a county rising above its own usual monthly level;
#   2. waterborne disease in a county where water tests show contamination.
# Each source is aggregated before any join, so no admission is counted twice.
import pandas as pd

print("Starting curation and analytics pipeline...")

WATERBORNE = ["Cholera", "Typhoid", "Diarrhoea"]

# 1. Load the cleansed zone
df_hospital = pd.read_csv("data/cleansed/hospital_admissions_clean.csv",
                          parse_dates=["admission_date"])
df_vax = pd.read_csv("data/cleansed/vaccination_records_clean.csv", parse_dates=["date"])
df_water = pd.read_csv("data/cleansed/water_quality_clean.csv", parse_dates=["timestamp"])

# 2. Curated tables
# 2a. Monthly admissions by county and disease
df_hospital["month"] = df_hospital["admission_date"].dt.to_period("M")
monthly_cases = (df_hospital.groupby(["county", "disease", "month"])
                 .size().rename("cases").reset_index())
monthly_cases.to_csv("data/curated/monthly_cases.csv", index=False)

# 2b. Water quality by county
water_summary = df_water.groupby("county").agg(
    readings=("sensor_id", "count"),
    avg_ph=("ph_level", "mean"),
    avg_turbidity=("turbidity_ntu", "mean"),
    contamination_reports=("coliform_present", lambda x: (x == "Yes").sum()),
).reset_index()
water_summary["contamination_rate"] = (water_summary["contamination_reports"]
                                       / water_summary["readings"])

# 2c. Admissions by county and disease, joined to water quality
hospital_summary = df_hospital.groupby(["county", "disease"]).agg(
    total_admissions=("admission_id", "count"),
    avg_patient_age=("age", "mean"),
    critical_cases=("status", lambda x: (x == "Critical").sum()),
).reset_index()
df_curated = pd.merge(hospital_summary, water_summary, on="county", how="inner")
df_curated.round(2).to_csv("data/curated/outbreak_analytics_master.csv", index=False)

# 2d. Vaccination doses by county and vaccine
vax_summary = (df_vax.groupby(["county", "vaccine_type"])["doses_administered"]
               .sum().rename("doses").reset_index())
vax_summary.to_csv("data/curated/vaccination_summary.csv", index=False)

print(f"\nCurated tables written: monthly_cases ({len(monthly_cases)} rows), "
      f"outbreak_analytics_master ({len(df_curated)} rows), "
      f"vaccination_summary ({len(vax_summary)} rows)")

# 3. Outbreak check 1: unusual rise compared with the county's usual month
latest = df_hospital["month"].max() - 1          # last complete month
history = df_hospital["month"].min()
full = (monthly_cases.set_index(["county", "disease", "month"])["cases"]
        .unstack("month", fill_value=0)
        .reindex(columns=pd.period_range(history, latest, freq="M"), fill_value=0))
baseline = full.drop(columns=[latest])
rise = pd.DataFrame({
    "cases_latest_month": full[latest],
    "usual_month": baseline.mean(axis=1).round(1),
    "threshold": (baseline.mean(axis=1) + 2 * baseline.std(axis=1)).round(1),
}).reset_index()
rise_alerts = rise[(rise["cases_latest_month"] >= 3)
                   & (rise["cases_latest_month"] > rise["threshold"])]

print(f"\nCHECK 1: cases in {latest} above the usual month + 2 SD (minimum 3 cases)")
print("=" * 65)
print(rise_alerts.to_string(index=False) if not rise_alerts.empty
      else "No county-disease pair above its usual level.")

# 4. Outbreak check 2: waterborne disease where water is contaminated
recent = df_hospital[df_hospital["month"] > latest - 3]   # last 3 complete months
recent = recent[recent["month"] <= latest]
recent_cases = (recent[recent["disease"].isin(WATERBORNE)]
                .groupby("county").size().rename("waterborne_cases_3m").reset_index())
water_alerts = (pd.merge(recent_cases, water_summary, on="county")
                .query("waterborne_cases_3m >= 3 and contamination_rate >= 0.3")
                .sort_values("contamination_rate", ascending=False))
water_alerts = water_alerts[["county", "waterborne_cases_3m", "contamination_reports",
                             "readings", "contamination_rate"]].round(2)

print(f"\nCHECK 2: waterborne cases (last 3 months) in counties where at least "
      f"30% of water tests found coliform")
print("=" * 65)
print(water_alerts.to_string(index=False) if not water_alerts.empty
      else "No county crossed both thresholds.")

alerts = pd.concat([
    rise_alerts.assign(check="unusual rise"),
    water_alerts.assign(check="contaminated water"),
], ignore_index=True)
alerts.to_csv("data/curated/outbreak_alerts.csv", index=False)
print("=" * 65)
print(f"{len(alerts)} alert(s) saved to data/curated/outbreak_alerts.csv")
