# ==========================================================
# AFYA DATA HUB: KENYAN PUBLIC HEALTH DATA LAKE
# STEP 2: CLEANSED ZONE (VALIDATE, STANDARDISE, PSEUDONYMISE)
# ==========================================================
# Reads data/raw/, never edits it, and writes:
#   data/cleansed/*_clean.csv   rows that passed every check
#   data/cleansed/quarantine_*  rows that failed, with the reason
import hashlib
import os

import pandas as pd

print("Starting cleansing pipeline...")

VALID_COUNTIES = {"Nairobi", "Kisumu", "Nakuru", "Kiambu", "Mombasa"}
# Secret salt for pseudonymisation. In production it comes from a key vault,
# never from the code; the lake stores only the token.
SALT = os.environ.get("PSEUDONYM_SALT", "change-me")


def pseudonymise(value):
    """Replace a patient identifier with a one-way token."""
    return hashlib.sha256((SALT + str(value)).encode()).hexdigest()[:16]


def standardise_county(series):
    return series.astype(str).str.strip().str.title()


quarantine_counts = {}


def quarantine(df, bad_mask, reason, name):
    """Move rows that fail a check to the quarantine file."""
    bad = df[bad_mask].assign(reject_reason=reason)
    if not bad.empty:
        path = f"data/cleansed/quarantine_{name}.csv"
        bad.to_csv(path, mode="a", header=not os.path.exists(path), index=False)
        quarantine_counts[name] = quarantine_counts.get(name, 0) + len(bad)
    return df[~bad_mask]


# Start each run with fresh quarantine files
for name in ["hospital", "vaccination", "water"]:
    path = f"data/cleansed/quarantine_{name}.csv"
    if os.path.exists(path):
        os.remove(path)

# 1. Load the raw zone
df_hospital = pd.read_csv("data/raw/hospital_admissions.csv")
df_vax = pd.read_csv("data/raw/vaccination_records.csv")
df_water = pd.read_csv("data/raw/water_quality.csv")
raw_counts = (len(df_hospital), len(df_vax), len(df_water))

# 2. Hospital admissions
df_hospital = df_hospital.drop_duplicates()
df_hospital["county"] = standardise_county(df_hospital["county"])
df_hospital["disease"] = df_hospital["disease"].str.strip().str.title()
df_hospital["admission_date"] = pd.to_datetime(df_hospital["admission_date"])
df_hospital = quarantine(df_hospital, ~df_hospital["county"].isin(VALID_COUNTIES),
                         "unknown county", "hospital")
df_hospital = quarantine(df_hospital, df_hospital["admission_date"] > pd.Timestamp.today(),
                         "admission date in the future", "hospital")
df_hospital["patient_token"] = df_hospital["patient_id"].map(pseudonymise)
df_hospital = df_hospital.drop(columns=["patient_id"])

# 3. Vaccination records
df_vax = df_vax.drop_duplicates()
df_vax["county"] = standardise_county(df_vax["county"])
df_vax["date"] = pd.to_datetime(df_vax["date"])
df_vax = quarantine(df_vax, ~df_vax["county"].isin(VALID_COUNTIES),
                    "unknown county", "vaccination")

# 4. Water-quality readings
df_water = df_water.drop_duplicates()
df_water["county"] = standardise_county(df_water["county"])
df_water["timestamp"] = pd.to_datetime(df_water["timestamp"])
out_of_range = df_water["ph_level"].notna() & ~df_water["ph_level"].between(0, 14)
df_water = quarantine(df_water, out_of_range, "pH outside 0-14 (sensor fault)", "water")
df_water = quarantine(df_water, df_water["turbidity_ntu"] < 0,
                      "negative turbidity (sensor fault)", "water")

# Fill sensor gaps with the county median, and flag the filled values
for col in ["ph_level", "turbidity_ntu"]:
    df_water[f"{col}_imputed"] = df_water[col].isna()
    df_water[col] = df_water[col].fillna(df_water.groupby("county")[col].transform("median"))

# 5. Save the cleansed zone
df_hospital.to_csv("data/cleansed/hospital_admissions_clean.csv", index=False)
df_vax.to_csv("data/cleansed/vaccination_records_clean.csv", index=False)
df_water.to_csv("data/cleansed/water_quality_clean.csv", index=False)

print("\nCLEANSING COMPLETE")
print("-" * 38)
for label, before, after in zip(
        ["Hospital admissions", "Vaccination records", "Water sensor records"],
        raw_counts, (len(df_hospital), len(df_vax), len(df_water))):
    print(f"{label:22s} {before:4d} raw -> {after:4d} clean")
print(f"Sensor values filled with county median: "
      f"{int(df_water['ph_level_imputed'].sum() + df_water['turbidity_ntu_imputed'].sum())}")
print(f"Rows quarantined: {quarantine_counts or 'none'}")
print("Patient IDs replaced with tokens in hospital_admissions_clean.csv")
