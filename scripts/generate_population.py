"""Generate a synthetic population of 28 million people and load it into MySQL.

Every value is random. Nothing here describes real people or real statistics.

Usage:
    1. Run sql/01_schema.sql
    2. Set the connection string in an environment variable, for example
       DB_URL=mysql+pymysql://USER:PASSWORD@localhost:3306/populationdb1
    3. python scripts/generate_population.py [total_rows]
"""
import os
import sys

import numpy as np
import pandas as pd
from sqlalchemy import create_engine

TOTAL_ROWS = int(sys.argv[1]) if len(sys.argv) > 1 else 28_000_000
CHUNK_SIZE = 500_000  # adjust to your RAM

if "DB_URL" not in os.environ:
    sys.exit("Set the DB_URL environment variable first (see the top of this file).")
engine = create_engine(os.environ["DB_URL"])

# Rows per governorate used for the dashboard (thousands of people, out of 28,000)
GOVERNORATES = {
    "Aleppo": 7917, "Damascus": 6410, "Damascus Countryside": 3770, "Homs": 2828,
    "Hama": 1508, "Latakia": 1508, "Deir ez-Zor": 943, "Raqqa": 886,
    "Al-Hasakah": 698, "Idlib": 490, "Tartus": 434, "Daraa": 358,
    "Quneitra": 151, "As-Suwayda": 99,
}
names = list(GOVERNORATES)
weights = np.array(list(GOVERNORATES.values()), dtype=float)
weights /= weights.sum()

start_ns = pd.Timestamp("1950-01-01").value
end_ns = pd.Timestamp("2025-01-01").value

for start_id in range(1, TOTAL_ROWS + 1, CHUNK_SIZE):
    end_id = min(start_id + CHUNK_SIZE - 1, TOTAL_ROWS)
    size = end_id - start_id + 1

    df = pd.DataFrame({
        "national_id": range(start_id, end_id + 1),  # a running number, not a real ID
        "gender": np.random.choice(["Male", "Female"], size, p=[0.51, 0.49]),
        "city_of_origin": np.random.choice(names, size, p=weights),
        "alive_status": np.random.choice(["Alive", "Deceased"], size, p=[0.92, 0.08]),
        "current_location_status": np.random.choice(
            ["Inside Syria", "Outside Syria"], size, p=[0.65, 0.35]
        ),
        "date_of_birth": pd.to_datetime(np.random.uniform(start_ns, end_ns, size)).date,
    })

    with engine.begin() as conn:
        df.to_sql("population", conn, if_exists="append", index=False,
                  method="multi", chunksize=10_000)

    print(f"Inserted rows {start_id} to {end_id}")
