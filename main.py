# ==========================================================
# KENYAN PUBLIC HEALTH DATA LAKE
# STEP 1: GENERATING RAW DATA
# ==========================================================
import os
import numpy as np
import pandas as pd

# Make results reproducible
np.random.seed(42)

# 1. Create the data lake folders
folders = ["data/raw", "data/cleansed", "data/curated"]
for folder in folders:
  os.makedirs(folder, exist_ok=True)

print("Data lake folders created successfully!")

# 2. Define sample counties and health facilities
counties = ["Nairobi", "Kisumu", "Nakuru", "Kiambu", "Mombasa"]
facilities = [
    "Central Hospital",
    "County Health Centre",
    "Rural Medical Clinic",
    "Sub-County Hospital",
]
diseases = ["Malaria", "Cholera", "Typhoid", "Respiratory Infection", "Diarrhoea"]

# 3. Simulate Hospital Admissions Data (200 records)
n_hospital = 200
hospital_data = {
    "admission_id": [f"ADM-{i:03d}" for i in range(1, n_hospital + 1)],
    "county": np.random.choice(counties, n_hospital),
    "facility": np.random.choice(facilities, n_hospital),
    "disease": np.random.choice(diseases, n_hospital),
    "age": np.random.randint(1, 90, n_hospital),
    "admission_date": pd.to_datetime(
        np.random.choice(pd.date_range("2026-01-01", "2026-11-01"), n_hospital)
    ),
    "status": np.random.choice(["Discharged", "Admitted", "Critical"], n_hospital, p=[0.7, 0.2, 0.1]),
}
df_hospital = pd.DataFrame(hospital_data)

# 4. Simulate Vaccination Records (150 records)
n_vax = 150
vax_data = {
    "vax_id": [f"VAX-{i:03d}" for i in range(1, n_vax + 1)],
    "county": np.random.choice(counties, n_vax),
    "facility": np.random.choice(facilities, n_vax),
    "vaccine_type": np.random.choice(["BCG", "Polio", "Measles", "HPV", "COVID-19"], n_vax),
    "doses_administered": np.random.choice([1, 2], n_vax, p=[0.4, 0.6]),
    "date": pd.to_datetime(
        np.random.choice(pd.date_range("2026-01-01", "2026-11-01"), n_vax)
    ),
}
df_vax = pd.DataFrame(vax_data)

# 5. Simulate Water Quality Sensor Records (150 records)
n_water = 150
water_data = {
    "sensor_id": [f"WTR-{i:03d}" for i in range(1, n_water + 1)],
    "county": np.random.choice(counties, n_water),
    "ph_level": np.round(np.random.uniform(5.5, 9.0, n_water), 2),
    "turbidity_ntu": np.round(np.random.uniform(1.0, 15.0, n_water), 2),
    "coliform_present": np.random.choice(["Yes", "No"], n_water, p=[0.3, 0.7]),
    "timestamp": pd.to_datetime(
        np.random.choice(pd.date_range("2026-01-01", "2026-11-01"), n_water)
    ),
}
df_water = pd.DataFrame(water_data)

# 6. Save Raw Data to CSV files
df_hospital.to_csv("data/raw/hospital_admissions.csv", index=False)
df_vax.to_csv("data/raw/vaccination_records.csv", index=False)
df_water.to_csv("data/raw/water_quality.csv", index=False)

print("\nRAW DATA INGESTION COMPLETED!")
print("-" * 32)
print(f"Hospital admissions: {len(df_hospital)}")
print(f"Vaccination records: {len(df_vax)}")
print(f"Water sensor records: {len(df_water)}")

print("\nHospital data preview:")
print(df_hospital.head(2))

print("\nVaccination data preview:")
print(df_vax.head(2))

print("\nWater quality data preview:")
print(df_water.head(2))

print("\nAll raw datasets saved successfully!")