<img src="brand/header.webp" width="100%" alt="Syria population dashboard: one page for a very large table. 28 million generated records. Synthetic data, not official statistics.">

# Project 09 — Syria Population Dashboard (synthetic data)

![Dashboard background](powerbi/population%20Dashboard.Report/StaticResources/RegisteredResources/SyriaGlassBackground.jpg)

> **All data in this project is synthetic.** The 28 million records were randomly generated to practise working with a large table in MySQL and Power BI. They do not describe real people, and no number here is an official or estimated statistic about Syria. This project is not connected to any government body.

**Goal:** build a one-page Power BI report on a 28-million-row table, where the user picks a year and sees the population as it stood at the end of that year.

**Tools:** Python (pandas, NumPy, SQLAlchemy) for the data · MySQL 8 for storage · Power BI (PBIP, Power Query, DAX) for the report.

## 1. Data
`scripts/generate_population.py` creates the records in chunks of 500,000 and loads them into MySQL.

| Field | How it is generated |
|---|---|
| `national_id` | Running number from 1 to 28,000,000 (not a real ID) |
| `gender` | 51% male, 49% female |
| `city_of_origin` | 14 governorates with fixed weights, from Aleppo (28%) to As-Suwayda (0.4%) |
| `current_location_status` | 65% inside Syria, 35% outside |
| `date_of_birth` | Uniform between 1950 and the end of 2024 |
| `date_of_death` | Added in Power BI: birth date plus a random 1 to 95 years, blank if that is in the future |

## 2. Dashboard
One 1920 × 1080 page with year (2000–2026) and city filters:

- **KPIs:** total population, births and deaths in the selected year, and change against ten years earlier
- **Population per governorate** (bar chart)
- **Inside vs outside the country** over time (stacked area)
- **Gender distribution** (donut)
- **Age structure:** 0–20, 21–40, 41–60 and over 60

## 3. DAX approach
`Year` is a disconnected table. The core measure, `Alive Population`, counts people born on or before 31 December of the selected year who had not died by then. The gender, age, location and comparison measures all build on it, so every visual follows the selected year.

## 4. Limits of the data
- Nobody is born before 1950, so the over-60 group is missing or too small in earlier years and the growth over time comes from how the data is generated.
- Births are zero after 2024.
- `date_of_death` uses `RANDBETWEEN`, so deaths and population totals change a little on every refresh.

## 5. Run it
1. `pip install -r requirements.txt`
2. Run `sql/01_schema.sql` in MySQL 8. It creates the `populationdb1` database, the table and the view the report reads.
3. Set `DB_URL`, for example `mysql+pymysql://USER:PASSWORD@localhost:3306/populationdb1`, then run `python scripts/generate_population.py`. Add a row count (such as `1000000`) for a smaller test.
4. Open `powerbi/population Dashboard.pbip` in Power BI Desktop, enter your MySQL login and click **Refresh**.

The database export (1.9 GB) and the `.pbix` file (1 GB) are too large for GitHub and are not included.

## Folder
```
scripts   data generator
sql       table and view
powerbi   Power BI project (PBIP)
```

---

<a href="https://behaajumaa.github.io/"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/mark-dark.svg"><img src="brand/mark-light.svg" width="28" alt="Behaa Jumaa logo"></picture></a>

**Behaa Jumaa**, data analyst. [Portfolio](https://behaajumaa.github.io/) · [LinkedIn](https://www.linkedin.com/in/behaa-jumaa/) · [More projects](https://github.com/Behaajumaa)
