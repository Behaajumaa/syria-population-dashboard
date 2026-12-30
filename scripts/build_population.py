"""Builds sql/01_create_population.sql. Run it from the repository root: python scripts/build_population.py
2000-2011: total population, births and deaths follow the UN World Population Prospects series.
2012-2026: ASSUMPTION (births/deaths chosen to reach about 30M). City split: 2004 census. Age spread: estimate."""
import math
from collections import defaultdict
UN={2000:16637888,2001:17051338,2002:17468332,2003:17889296,2004:18336875,2005:18814091,2006:19637022,2007:20884125,2008:21636564,2009:21976969,2010:22482421,2011:22878098}
B=dict(zip(range(2000,2012),[500,519,529,541,553,567,579,625,673,650,641,629])); D=dict(zip(range(2000,2012),[72,70,70,70,72,73,72,75,81,80,83,90]))
B.update(zip(range(2012,2027),[620,610,600,590,585,585,585,590,595,600,610,620,630,640,650])); D.update(zip(range(2012,2027),[148,173,168,143,133,120,115,112,118,122,120,122,124,126,128]))
CENSUS=[("Aleppo",4045166),("Damascus Countryside",2273074),("Damascus",1552161),("Homs",1529402),("Hama",1384953),("Al-Hasakah",1275118),("Idlib",1258427),("Deir ez-Zor",1004747),("Latakia",879551),("Daraa",843478),("Raqqa",793514),("Tartus",701395),("As-Suwayda",313231),("Quneitra",66593)]
def split(total,w):
    s=sum(w.values()); r={k:total*v/s for k,v in w.items()}; o={k:int(v) for k,v in r.items()}
    for k in sorted(r,key=lambda k:o[k]-r[k])[:total-sum(o.values())]: o[k]+=1
    return o
def q(a): return .02 if a==0 else min(.6,.0004+.00006*math.exp(.095*a))
def take(total,pool,w):
    o=split(total,{k:pool[k]*w(k) for k in pool if pool[k]*w(k)>0}); 
    for k,n in o.items(): assert n<=pool[k],(k,n,pool[k]); pool[k]-=n
    return o
bands=[14,13.5,13.2,12.2,9.9,7.9,6.6,5.5,4.4,3.3,2.5,2.0,1.8,1.3,1.0]
age={a:bands[a//5]/5 for a in range(1,75)}; age.update({a:.9*.80**(a-75) for a in range(75,92)}); 
rows=[] # birth_year, arrival_year, death_year, departure_year, n
pool=defaultdict(int)   # key (birth_year, arrival_year)
start=UN[2000]-B[2000]*1000+D[2000]*1000
for a,n in split(start,age).items(): pool[(2000-a,0)]=n
pop=start; alive={}
for y in range(2000,2027):
    m=0
    if 2000<y<=2011: m=UN[y]-UN[y-1]-(B[y]-D[y])*1000
    pool[(y,0)]+=B[y]*1000
    for k,n in take(D[y]*1000,pool,lambda k:q(y-k[0]) if k[1]!=y else 0).items():
        if n: rows.append((k[0],k[1],y,0,n))
    if m<0:
        for k,n in take(-m,pool,lambda k:1.0 if 18<=y-k[0]<=45 and k[1]==0 else 0).items():
            if n: rows.append((k[0],0,0,y,n))
    if m>0:
        for a,n in split(m,{a:age[a] for a in range(1,65)}).items(): pool[(y-a,y)]+=n
    pop=sum(pool.values()); alive[y]=pop
    if y<=2011: assert pop==UN[y]
    print(y,pop,"births",B[y],"deaths",D[y],"migration",m)
rows+=[(b,a,0,0,n) for (b,a),n in pool.items() if n]
rows.sort(); tot=sum(r[4] for r in rows); print("cohorts",len(rows),"rows",tot,"max",max(r[4] for r in rows))
for y in(2000,2010,2026):
    pass
# city thresholds out of 1,000,000
s=sum(p for _,p in CENSUS); c=0; case=""
for n,p in CENSUS[:-1]: c+=p; case+=f"            WHEN r_city < {round(c/s*1e6)} THEN '{n}'\n"
case+=f"            ELSE '{CENSUS[-1][0]}'\n"
start_id=1; vals=[]
for i,(b,a,d,e,n) in enumerate(rows,1): vals.append(f"({i},{start_id},{b},{a},{d},{e},{n})"); start_id+=n
f=open("sql/01_create_population.sql","w"); w=f.write
w(f"""-- Creates the table populationdb1.population_real.
-- 2000-2011 totals, births and deaths: UN World Population Prospects. City split: 2004 census.
-- 2012-2026 and all individual records are SIMULATED. Expected rows: {tot}
CREATE DATABASE IF NOT EXISTS populationdb1;
USE populationdb1;
DROP TABLE IF EXISTS population_real_cohorts;
CREATE TABLE population_real_cohorts (cohort_id INT PRIMARY KEY, start_id INT, birth_year INT, arrival_year INT, death_year INT, departure_year INT, n INT);
""")
for i in range(0,len(vals),500): w("INSERT INTO population_real_cohorts VALUES\n"+",\n".join(vals[i:i+500])+";\n")
mx=max(r[4] for r in rows)
w(f"""
DROP TABLE IF EXISTS population_real_numbers;
CREATE TABLE population_real_numbers (i INT PRIMARY KEY);
INSERT INTO population_real_numbers
WITH d AS (SELECT 0 x UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9)
SELECT v FROM (SELECT a.x+10*b.x+100*c.x+1000*e.x+10000*f.x+100000*g.x v FROM d a, d b, d c, d e, d f, d g) t WHERE v < {mx} ORDER BY v;

CREATE TABLE population_real (
  national_id INT NOT NULL PRIMARY KEY,
  gender ENUM('Male','Female') NOT NULL,
  city_of_origin VARCHAR(30) NOT NULL,
  current_location_status ENUM('Inside Syria','Outside Syria') NOT NULL,
  date_of_birth DATE NOT NULL,
  date_of_arrival DATE NULL,
  date_of_death DATE NULL,
  date_of_departure DATE NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

DROP PROCEDURE IF EXISTS fill_population_real;
DELIMITER $$
CREATE PROCEDURE fill_population_real()
BEGIN
  DECLARE k INT DEFAULT 1;
  DECLARE last_k INT;
  SELECT MAX(cohort_id) INTO last_k FROM population_real_cohorts;
  WHILE k <= last_k DO
    INSERT INTO population_real
    SELECT id, IF(r_gender < 505,'Male','Female'),
        CASE
{case}        END,
        IF(r_loc < 147,'Outside Syria','Inside Syria'),
        born,
        IF(arrival_year=0,NULL,MAKEDATE(arrival_year,1+r_day2)),
        IF(death_year=0,NULL,IF(death_year=birth_year,DATE_ADD(born,INTERVAL FLOOR((359-r_day)*r_day2/360) DAY),MAKEDATE(death_year,1+r_day2))),
        IF(departure_year=0,NULL,MAKEDATE(departure_year,1+r_day2))
    FROM (
      SELECT c.start_id+n.i AS id, c.birth_year, c.arrival_year, c.death_year, c.departure_year,
        CONV(SUBSTR(MD5(c.start_id+n.i),1,6),16,10) % 1000 AS r_gender,
        CONV(SUBSTR(MD5(c.start_id+n.i),8,7),16,10) % 1000000 AS r_city,
        CONV(SUBSTR(MD5(c.start_id+n.i),15,5),16,10) % 1000 AS r_loc,
        CONV(SUBSTR(MD5(c.start_id+n.i),20,6),16,10) % 360 AS r_day,
        CONV(SUBSTR(MD5(c.start_id+n.i),26,6),16,10) % 360 AS r_day2,
        MAKEDATE(c.birth_year, 1 + CONV(SUBSTR(MD5(c.start_id+n.i),20,6),16,10) % 360) AS born
      FROM population_real_cohorts c STRAIGHT_JOIN population_real_numbers n ON n.i < c.n
      WHERE c.cohort_id BETWEEN k AND k+19
    ) x;
    COMMIT;
    SET k = k + 20;
  END WHILE;
END$$
DELIMITER ;
-- Runs once on the server, so the 30-second Workbench limit does not stop it.
CREATE EVENT fill_population_real_once ON SCHEDULE AT CURRENT_TIMESTAMP DO CALL fill_population_real();
-- Progress (finished when both numbers are equal):
SELECT MAX(national_id) AS rows_created, {tot} AS rows_expected, @@event_scheduler AS scheduler FROM population_real;
""")
f.close()
