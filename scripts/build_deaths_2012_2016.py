"""Builds sql/02_deaths_2012_2016.sql: raises simulated deaths to about 250,000 a year for 2012-2016.
This is an assumption of the simulation, NOT a published figure (UN estimates: 133,000-173,000 a year).
Run it from the repository root, after build_population.py."""
import re
from collections import defaultdict
NOW={2012:148000,2013:173000,2014:168000,2015:143000,2016:133000}
NEW={2012:238412,2013:261875,2014:267340,2015:249618,2016:236927}
rows=[tuple(map(int,m)) for m in re.findall(r"^\((\d+),(\d+),(\d+),(\d+),(\d+),(\d+),(\d+)\)",open("sql/01_create_population.sql").read(),re.M)]
S={r[0]:r for r in rows if r[4]==0 and r[5]==0 and r[2]<=2010 and r[3]<=2011}
left={k:r[6] for k,r in S.items()}; got=defaultdict(dict)
def w(a): return .5 if a<15 else 3 if a<=50 else 1.5
for y,t in NEW.items():
    x=t-NOW[y]; q={k:left[k]*w(y-S[k][2]) for k in left if left[k]}; s=sum(q.values()); f={k:x*v/s for k,v in q.items()}; o={k:int(v) for k,v in f.items()}
    for k in sorted(f,key=lambda k:o[k]-f[k])[:x-sum(o.values())]: o[k]+=1
    for k,n in o.items():
        if n: assert n<=left[k]; left[k]-=n; got[k][y]=n
v=[]
for k,g in got.items():
    m=sum(g.values()); j=0
    for y,n in g.items(): v.append(f"({S[k][1]},{S[k][6]},{m},{j},{n},{y})"); j+=n
extra=sum(NEW.values())-sum(NOW.values())
open("sql/02_deaths_2012_2016.sql","w").write(f"""-- Changes only population_real: adds {extra} SIMULATED deaths in 2012-2016. Run it after 01_create_population.sql has finished.
USE populationdb1;
CREATE TABLE population_real_death_plan (start_id INT, n INT, m INT, j_from INT, cnt INT, y INT);
INSERT INTO population_real_death_plan VALUES
"""+",\n".join(v)+f""";
CREATE TABLE population_real_added_deaths (national_id INT PRIMARY KEY, death_date DATE NOT NULL);
DELIMITER $$
CREATE PROCEDURE raise_population_real_deaths()
BEGIN
  INSERT INTO population_real_added_deaths
  SELECT id, MAKEDATE(y, 1 + CONV(SUBSTR(MD5(id),4,6),16,10) % 360)
  FROM (SELECT p.start_id + (x.i * p.n) DIV p.m AS id, p.y
        FROM population_real_death_plan p STRAIGHT_JOIN population_real_numbers x ON x.i >= p.j_from AND x.i < p.j_from + p.cnt) t;
  UPDATE population_real r JOIN population_real_added_deaths a ON a.national_id = r.national_id
     SET r.date_of_death = a.death_date
   WHERE r.date_of_death IS NULL AND r.date_of_departure IS NULL;
  COMMIT;
END$$
DELIMITER ;
CREATE EVENT raise_population_real_deaths_once ON SCHEDULE AT CURRENT_TIMESTAMP DO CALL raise_population_real_deaths();
""")
print(len(v),"plan rows, extra",extra)
T=dict(zip(range(2011,2027),[22878098,23350098,23787098,24219098,24666098,25118098,25583098,26053098,26531098,27008098,27486098,27976098,28474098,28980098,29494098,30016098]))
O=dict(zip(range(2011,2027),[.1,.7,2.4,3.9,4.9,5.5,6.0,6.3,6.45,6.55,6.65,6.75,6.8,6.6,4.6,4.42]))
s=.147;c=0;out=[]
for y in T: 
    c+=NEW.get(y,0)-NOW.get(y,0); T[y]-=c
pk=O[2023]*1e6/T[2023]; bp=(pk-s)/(1-s)
for y in T:
    x=O[y]*1e6/T[y]; a=1 if y>=2018 else min(1,x/pk); b=max(0,(x-s*a)/(1-s)); out.append("{%d, %.4f, %.4f}"%(y,a,b)); print(y,T[y],round((s*a+(1-s)*b)*T[y]))
print(", ".join(out))
