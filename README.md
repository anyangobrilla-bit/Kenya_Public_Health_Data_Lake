# Kenya public health data lake

A small working data lake for Afya Data Hub, a fictional Kenyan public health organisation. It takes in hospital admissions, vaccination records and water-quality sensor readings from five counties (Nairobi, Mombasa, Kisumu, Nakuru and Kiambu), moves them through raw, cleansed and curated zones, and checks for disease outbreaks.

The full architecture, covering ingestion tools, cloud vs on-premises, governance under Kenya's Data Protection Act and Digital Health Act, and production SQL, is in `Kenya_Public_Health_Data_Lake_Report.pdf`.

## Zones

| Zone | Folder | Contents |
| --- | --- | --- |
| Raw | `data/raw/` | Files exactly as received, including duplicate uploads, inconsistent spelling, sensor gaps and faulty readings |
| Cleansed | `data/cleansed/` | De-duplicated, standardised, validated records; patient IDs replaced with one-way tokens; rejected rows in `quarantine_*.csv` with a reason |
| Curated | `data/curated/` | `monthly_cases`, `outbreak_analytics_master`, `vaccination_summary` and `outbreak_alerts` |

## Pipeline

| Script | Step |
| --- | --- |
| `main.py` | Simulates the three sources (fixed seed, including a cholera cluster in Kisumu in October 2026) and lands them in the raw zone |
| `cleanse_data.py` | Removes duplicates, standardises county and disease names, quarantines impossible sensor values, fills sensor gaps with the county median, pseudonymises patient IDs |
| `curate_and_analyze.py` | Builds the curated tables and runs two outbreak checks |
| `sql/outbreak_queries.sql` | The same checks written for Spark SQL or Trino at production scale |

```bash
pip install -r requirements.txt
python main.py
python cleanse_data.py
python curate_and_analyze.py
```

Set `PSEUDONYM_SALT` in the environment before running `cleanse_data.py`; the default value is for testing only.

## Results

| Source | Raw rows | Clean rows | What cleansing did |
| --- | --- | --- | --- |
| Hospital admissions | 219 | 209 | Removed 10 duplicates; fixed upper-case county names; tokenised patient IDs |
| Vaccination records | 155 | 150 | Removed 5 duplicates |
| Water sensors | 155 | 147 | Removed 5 duplicates; quarantined 3 readings with pH outside 0-14; filled 8 gaps |

Both outbreak checks flag Kisumu:

- Unusual rise: 11 cholera admissions in October 2026, against a usual month of 0.6 and an alert threshold of 2.0.
- Contaminated water: 19 waterborne-disease admissions from August to October 2026, with coliform found in 10 of 26 water tests (38%).
