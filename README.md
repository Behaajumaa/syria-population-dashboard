<img src="brand/header.webp" width="100%" alt="Syria population dashboard: one page for a very large table. 33.5 million generated records. Synthetic data, not official statistics.">

# Project 09 — Syria Population Dashboard (synthetic data)

[![Population dashboard for 2026: total population, deaths and births, population per governorate, inside and outside the country since 2000, gender and age structure](images/dashboard.jpg)](https://app.powerbi.com/view?r=eyJrIjoiYTc3Y2U0NDYtNDJmMS00ODJhLWFmNTMtOTBmZjNlN2E1ZTQ4IiwidCI6ImJiYjhjYzEzLTBkOTctNDY1Ny04YTk2LTc2Y2Y5MmRkNzUyOSJ9)

**[Open the live dashboard](https://app.powerbi.com/view?r=eyJrIjoiYTc3Y2U0NDYtNDJmMS00ODJhLWFmNTMtOTBmZjNlN2E1ZTQ4IiwidCI6ImJiYjhjYzEzLTBkOTctNDY1Ny04YTk2LTc2Y2Y5MmRkNzUyOSJ9)**

> **The records in this project are synthetic.** The 33.5 million people in the table were generated and do not describe real people. National totals, births and deaths for 2000–2011 follow published UN-based figures. Everything after 2011 is simulated and must not be quoted as a statistic about Syria. This project is not connected to any government body.

**Goal:** build a one-page Power BI report on a 33.5-million-row table, where the user picks a year and sees the population as it stood at the end of that year.

**Tools:** Python for the plan · MySQL 8 to generate and store the records · Power BI (PBIP, Power Query, DAX) for the report.

## 1. What is real and what is simulated

| Part | 2000–2011 | 2012–2026 |
|---|---|---|
| Total population | World Bank series, based on UN estimates (16.6M in 2000, 22.9M in 2011) | Simulated, reaching 29.5M in 2026 |
| Births and deaths | UN estimates, rounded to thousands | Simulated |
| Inside and outside the country | Everyone is inside, because the published totals count residents only | Simulated: people outside peak at 6.8M in 2023, then about 2M return in 2025 |
| Governorate shares | 2004 census | 2004 census shares, kept constant |
| Age, gender and single records | Simulated | Simulated |

**Deaths in 2012–2016 are set to about 250,000 a year.** That is an assumption of this simulation and is higher than the UN estimates of 133,000–173,000 a year.

Sources: [World Bank total population](https://fred.stlouisfed.org/data/POPTOTSYA647NWDB) · [UN births and deaths](https://en.wikipedia.org/wiki/Demographics_of_Syria) · [2004 census by governorate](https://statoids.com/usy.html)

## 2. Data

`scripts/build_population.py` plans the population year by year in groups that share a birth, arrival, death and departure year, and writes the SQL. MySQL then expands the groups into one row per person.

| Field | Meaning |
|---|---|
| `national_id` | Running number from 1 to 33,499,361 (not a real ID) |
| `gender`, `city_of_origin` | Gender and one of 14 governorates |
| `current_location_status` | Inside or outside Syria today |
| `date_of_birth`, `date_of_death` | Fixed dates, so totals do not change on refresh |
| `date_of_arrival`, `date_of_departure` | Migration in 2001–2011, which closes the gap between births, deaths and the published totals |

## 3. Dashboard

One 1920 × 1080 page with year (2000–2026) and city filters:

- **KPIs:** total population, births and deaths in the selected year, and change against ten years earlier
- **Population per governorate** (bar chart)
- **Inside vs outside the country** since 2000 (line chart)
- **Gender distribution** (donut)
- **Age structure:** 0–20, 21–40, 41–60 and over 60

## 4. Making it fast

The first version loaded every person. The file was 487 MB, the inside/outside chart took 157 seconds to calculate, and it failed online with "Resources Exceeded".

| | One row per person | Grouped |
|---|---|---|
| Rows in Power BI | 33.5 million | 213,332 |
| File size | 487 MB | 1 MB |
| Inside/outside chart | 157 seconds | under 1 second |

- **Power Query** groups people with the same gender, governorate, status and years into one row with a `people` count. The report works by year, so every number stays the same.
- **DAX** no longer tests four dates on every row. `Alive Population` is now born here + arrived − died − left, up to the end of the selected year.

## 5. Run it

1. Run `sql/01_create_population.sql` in MySQL 8 with the event scheduler on. It fills the table in the background, which took about 50 minutes on a laptop.
2. When `SELECT MAX(national_id) FROM populationdb1.population_real;` returns 33499361, run `sql/02_deaths_2012_2016.sql`.
3. Open `powerbi/population Dashboard.pbip` in Power BI Desktop, enter your MySQL login and click **Refresh**.

To change the assumptions, edit the numbers in `scripts/`, then run both scripts from the repository root to rewrite the SQL. They need only Python 3.

## Folder
```
images    dashboard screenshot
scripts   build the SQL from the yearly figures
sql       create and fill the table
powerbi   Power BI project (PBIP)
```

---

<a href="https://behaajumaa.github.io/"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/mark-dark.svg"><img src="brand/mark-light.svg" width="28" alt="Behaa Jumaa logo"></picture></a>

**Behaa Jumaa**, data analyst. [Portfolio](https://behaajumaa.github.io/) · [LinkedIn](https://www.linkedin.com/in/behaa-jumaa/) · [More projects](https://github.com/Behaajumaa)
