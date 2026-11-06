# ==========================================================
# KENYAN PUBLIC HEALTH DATA LAKE
# STEP 3: CURATED ZONE & OUTBREAK DETECTION ANALYTICS
# ==========================================================
import os
import pandas as pd

print("Starting curation and analytics pipeline...")

# 1. Load Cleansed Datasets
df_hospital = pd.read_csv("data/cleansed/hospital_admissions_clean.csv")
df_water = pd.read_csv("data/cleansed/water_quality_clean.csv")

# 2. Build Curated Master Table
# Group water quality metrics by county (calculating average pH and tracking contamination events)
water_summary = df_water.groupby("county").agg(
    avg_ph=("ph_level", "mean"),
    avg_turbidity=("turbidity_ntu", "mean"),
    contamination_reports=("coliform_present", lambda x: (x == "Yes").sum())
).reset_index()

# Group hospital admissions by county and disease
hospital_summary = df_hospital.groupby(["county", "disease"]).agg(
    total_admissions=("admission_id", "count"),
    avg_patient_age=("age", "mean")
).reset_index()

# Merge into a final curated analytical dataset
df_curated = pd.merge(hospital_summary, water_summary, on="county", how="inner")

# Save to Curated Zone
df_curated.to_csv("data/curated/outbreak_analytics_master.csv", index=False)

print("\nCURATION COMPLETED SUCCESSFULLY!")
print("-" * 38)
print(f"Curated master records generated: {len(df_curated)}")

# 3. Simulate Outbreak Detection Analytics Query
print("\nRUNNING OUTBREAK DETECTION ANALYTICS (SQL-equivalent simulation):")
print("=" * 65)

# Filter for waterborne/gastrointestinal concerns linked with environmental indicators
outbreak_alert = df_curated[
    df_curated["disease"].isin(["Cholera", "Typhoid", "Diarrhoea"]) & 
    (df_curated["contamination_reports"] > 0)
].sort_values(by="total_admissions", ascending=False)

if not outbreak_alert.empty:
    print(outbreak_alert[["county", "disease", "total_admissions", "contamination_reports", "avg_turbidity"]])
else:
    print("No immediate anomaly threshold crossed.")

print("=" * 65)
print("All curated datasets and analytics reports saved to 'data/curated/'!")