# ==========================================================
# KENYAN PUBLIC HEALTH DATA LAKE
# STEP 2: DATA CLEANSING AND STANDARDIZATION
# ==========================================================
import os
import pandas as pd

print("Starting data cleansing pipeline...")

# 1. Load Raw Datasets
df_hospital = pd.read_csv("data/raw/hospital_admissions.csv")
df_vax = pd.read_csv("data/raw/vaccination_records.csv")
df_water = pd.read_csv("data/raw/water_quality.csv")

# 2. Clean Hospital Admissions Data
df_hospital = df_hospital.drop_duplicates()
df_hospital["county"] = df_hospital["county"].str.strip().str.title()
df_hospital["disease"] = df_hospital["disease"].str.strip().str.title()
df_hospital["admission_date"] = pd.to_datetime(df_hospital["admission_date"])

# 3. Clean Vaccination Records
df_vax = df_vax.drop_duplicates()
df_vax["county"] = df_vax["county"].str.strip().str.title()
df_vax["date"] = pd.to_datetime(df_vax["date"])

# 4. Clean Water Quality Data
df_water = df_water.drop_duplicates()
df_water["county"] = df_water["county"].str.strip().str.title()
df_water["timestamp"] = pd.to_datetime(df_water["timestamp"])

# Handle missing values without warnings
df_water["ph_level"] = df_water["ph_level"].fillna(df_water["ph_level"].median())
df_water["turbidity_ntu"] = df_water["turbidity_ntu"].fillna(df_water["turbidity_ntu"].median())

# 5. Save Cleansed Data to CSV files in data/cleansed/
df_hospital.to_csv("data/cleansed/hospital_admissions_clean.csv", index=False)
df_vax.to_csv("data/cleansed/vaccination_records_clean.csv", index=False)
df_water.to_csv("data/cleansed/water_quality_clean.csv", index=False)

print("\nDATA CLEANSING COMPLETED SUCCESSFULLY!")
print("-" * 38)
print(f"Cleansed Hospital records: {len(df_hospital)}")
print(f"Cleansed Vaccination records: {len(df_vax)}")
print(f"Cleansed Water sensor records: {len(df_water)}")
print("\nAll cleansed datasets saved to 'data/cleansed/'!")