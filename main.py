# ==========================================================
# AFYA DATA HUB: KENYAN PUBLIC HEALTH DATA LAKE
# STEP 1: RAW ZONE INGESTION (SIMULATED SOURCES)
# ==========================================================
# Simulates three daily feeds from five counties and lands them, unchanged,
# in data/raw/. The feeds contain the kinds of problems real facility
# exports have (duplicate uploads, inconsistent spelling, gaps and faulty
# sensor readings) so that the cleansing step has real work to do.
import os

import numpy as np
import pandas as pd

np.random.seed(42)  # reproducible output

# 1. Create the data lake zones
for folder in ["data/raw", "data/cleansed", "data/curated"]:
    os.makedirs(folder, exist_ok=True)
print("Data lake folders ready: data/raw, data/cleansed, data/curated")

counties = ["Nairobi", "Kisumu", "Nakuru", "Kiambu", "Mombasa"]
facilities = [
    "Central Hospital",
    "County Health Centre",
    "Rural Medical Clinic",
    "Sub-County Hospital",
]
diseases = ["Malaria", "Cholera", "Typhoid", "Respiratory Infection", "Diarrhoea"]
dates = pd.date_range("2026-01-01", "2026-11-01")

# 2. Hospital admissions (200 records)
n_hospital = 200
df_hospital = pd.DataFrame({
    "admission_id": [f"ADM-{i:03d}" for i in range(1, n_hospital + 1)],
    "patient_id": [f"PT-{np.random.randint(10000, 99999)}" for _ in range(n_hospital)],
    "county": np.random.choice(counties, n_hospital),
    "facility": np.random.choice(facilities, n_hospital),
    "disease": np.random.choice(diseases, n_hospital),
    "age": np.random.randint(1, 90, n_hospital),
    "admission_date": np.random.choice(dates, n_hospital),
    "status": np.random.choice(["Discharged", "Admitted", "Critical"], n_hospital,
                               p=[0.7, 0.2, 0.1]),
})

# 2b. A simulated cholera cluster: 9 extra admissions in Kisumu in October,
#     so the outbreak checks have a real signal to find
n_cluster = 9
cluster = pd.DataFrame({
    "admission_id": [f"ADM-{i:03d}" for i in range(n_hospital + 1, n_hospital + n_cluster + 1)],
    "patient_id": [f"PT-{np.random.randint(10000, 99999)}" for _ in range(n_cluster)],
    "county": "Kisumu",
    "facility": np.random.choice(["Sub-County Hospital", "Rural Medical Clinic"], n_cluster),
    "disease": "Cholera",
    "age": np.random.randint(1, 70, n_cluster),
    "admission_date": np.random.choice(pd.date_range("2026-10-08", "2026-10-24"), n_cluster),
    "status": np.random.choice(["Admitted", "Critical"], n_cluster, p=[0.7, 0.3]),
})
df_hospital = pd.concat([df_hospital, cluster], ignore_index=True)
n_hospital = len(df_hospital)

# 3. Vaccination records (150 records)
n_vax = 150
df_vax = pd.DataFrame({
    "vax_id": [f"VAX-{i:03d}" for i in range(1, n_vax + 1)],
    "county": np.random.choice(counties, n_vax),
    "facility": np.random.choice(facilities, n_vax),
    "vaccine_type": np.random.choice(["BCG", "Polio", "Measles", "HPV", "COVID-19"], n_vax),
    "doses_administered": np.random.choice([1, 2], n_vax, p=[0.4, 0.6]),
    "date": np.random.choice(dates, n_vax),
})

# 4. Water-quality sensor readings (150 records)
n_water = 150
df_water = pd.DataFrame({
    "sensor_id": [f"WTR-{i:03d}" for i in range(1, n_water + 1)],
    "county": np.random.choice(counties, n_water),
    "ph_level": np.round(np.random.uniform(5.5, 9.0, n_water), 2),
    "turbidity_ntu": np.round(np.random.uniform(1.0, 15.0, n_water), 2),
    "coliform_present": np.random.choice(["Yes", "No"], n_water, p=[0.3, 0.7]),
    "timestamp": np.random.choice(dates, n_water),
})

# 5. Add the problems found in real facility exports
# 5a. Inconsistent spelling of counties and diseases
messy = np.random.choice(n_hospital, 15, replace=False)
df_hospital.loc[messy[:8], "county"] = df_hospital.loc[messy[:8], "county"].str.upper()
df_hospital.loc[messy[8:], "disease"] = "  " + df_hospital.loc[messy[8:], "disease"].str.lower()
messy_w = np.random.choice(n_water, 6, replace=False)
df_water.loc[messy_w, "county"] = " " + df_water.loc[messy_w, "county"].str.lower() + " "

# 5b. Sensor gaps (battery or network loss) and faulty readings
gaps = np.random.choice(n_water, 8, replace=False)
df_water.loc[gaps[:5], "ph_level"] = np.nan
df_water.loc[gaps[5:], "turbidity_ntu"] = np.nan
faulty = np.random.choice(n_water, 3, replace=False)
df_water.loc[faulty, "ph_level"] = [15.2, -1.0, 14.8]  # outside the 0-14 pH scale

# 5c. Duplicate uploads: the same rows sent twice
df_hospital = pd.concat([df_hospital, df_hospital.sample(10, random_state=1)])
df_vax = pd.concat([df_vax, df_vax.sample(5, random_state=1)])
df_water = pd.concat([df_water, df_water.sample(5, random_state=1)])

# 6. Land the files in the raw zone exactly as received
df_hospital.to_csv("data/raw/hospital_admissions.csv", index=False)
df_vax.to_csv("data/raw/vaccination_records.csv", index=False)
df_water.to_csv("data/raw/water_quality.csv", index=False)

print("\nRAW ZONE INGESTION COMPLETE")
print("-" * 32)
print(f"Hospital admissions:  {len(df_hospital)} rows (incl. duplicates)")
print(f"Vaccination records:  {len(df_vax)} rows (incl. duplicates)")
print(f"Water sensor records: {len(df_water)} rows (incl. duplicates)")
