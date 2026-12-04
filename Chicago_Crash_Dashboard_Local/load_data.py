
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("MYSQL_USER", "crashuser"),
    password=os.getenv("MYSQL_PASSWORD", "crashpassword"),
    host=os.getenv("MYSQL_HOST", "mysql"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    database=os.getenv("MYSQL_DATABASE", "chicago_crashes"),
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# --------------------------------------------------
# LOAD CSV DATA
# --------------------------------------------------

file_path = Path(__file__).resolve().parent / "data" / "combined_crashes.csv"

print("Loading Chicago crash data...")

df = pd.read_csv(file_path, low_memory=False)

print(f"Loaded {len(df):,} crash records.")

# Convert date columns
df["crash_date"] = pd.to_datetime(
    df["crash_date"], errors="coerce", format="mixed"
)

df["date_police_notified"] = pd.to_datetime(
    df["date_police_notified"], errors="coerce", format="mixed"
)

# --------------------------------------------------
# DEFINE TABLE STRUCTURE
# --------------------------------------------------

table_columns = {
    "Crash_Facts": [
        "crash_record_id",
        "crash_date",
        "date_police_notified",
        "idot_control_no",
        "first_crash_type",
        "crash_type",
        "damage",
        "num_units",
        "crash_month",
        "crash_hour",
        "crash_day_of_week",
        "crash_date_est_i",
        "report_type",
        "photos_taken_i",
        "statements_taken_i",
        "hit_and_run_i",
    ],

    "Crash_Conditions": [
        "crash_record_id",
        "trafficway_type",
        "lane_cnt",
        "alignment",
        "roadway_surface_cond",
        "road_defect",
        "posted_speed_limit",
        "traffic_control_device",
        "device_condition",
        "weather_condition",
        "lighting_condition",
        "work_zone_i",
        "work_zone_type",
        "workers_present_i",
    ],

    "Crash_Locations": [
        "crash_record_id",
        "latitude",
        "longitude",
        "location",
        "intersection_related_i",
        "not_right_of_way_i",
        "street_no",
        "street_direction",
        "street_name",
        "beat_of_occurrence",
    ],

    "Crash_Injuries": [
        "crash_record_id",
        "most_severe_injury",
        "injuries_total",
        "injuries_fatal",
        "injuries_incapacitating",
        "injuries_non_incapacitating",
        "injuries_reported_not_evident",
        "injuries_no_indication",
        "injuries_unknown",
    ],

    "Crash_Causes": [
        "crash_record_id",
        "prim_contributory_cause",
        "sec_contributory_cause",
        "dooring_i",
    ],
}

# --------------------------------------------------
# VERIFY CSV COLUMNS
# --------------------------------------------------

required_columns = set()

for columns in table_columns.values():
    required_columns.update(columns)

missing_columns = required_columns - set(df.columns)

if missing_columns:
    raise ValueError(
        f"Missing CSV columns: {sorted(missing_columns)}"
    )

if df["crash_record_id"].isna().any():
    raise ValueError("CSV contains missing crash_record_id values.")

if df["crash_record_id"].duplicated().any():
    raise ValueError("CSV contains duplicate crash_record_id values.")

# --------------------------------------------------
# INSERT DATA INTO MYSQL
# --------------------------------------------------

print("Connecting to MySQL...")

with engine.begin() as connection:

    # Remove old records in foreign-key order.
    # This allows the script to safely reload the dataset.

    for table in [
        "Crash_Causes",
        "Crash_Injuries",
        "Crash_Locations",
        "Crash_Conditions",
        "Crash_Facts",
    ]:
        connection.execute(
            text(f"DELETE FROM `{table}`")
        )

    # Insert parent table first, followed by child tables.

    for table, columns in table_columns.items():

        table_df = df[columns].copy()

        print(f"Inserting {table}...")

        table_df.to_sql(
            name=table,
            con=connection,
            if_exists="append",
            index=False,
            chunksize=500,
        )

        print(f"Inserted {len(table_df):,} records into {table}.")

# --------------------------------------------------
# VERIFY DATABASE RECORD COUNTS
# --------------------------------------------------

print("\nDATABASE VERIFICATION")

with engine.connect() as connection:

    for table in table_columns:

        result = connection.execute(
            text(f"SELECT COUNT(*) FROM `{table}`")
        )

        count = result.scalar()

        print(f"{table}: {count:,} records")

        if count != len(df):
            raise ValueError(
                f"Expected {len(df):,} records in {table}, "
                f"but found {count:,}."
            )

print("\nChicago crash data successfully imported!")

engine.dispose()
