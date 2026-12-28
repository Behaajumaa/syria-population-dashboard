-- Table and view read by the Power BI report (MySQL 8)
CREATE DATABASE IF NOT EXISTS populationdb1;
USE populationdb1;

CREATE TABLE IF NOT EXISTS population (
  national_id             BIGINT NOT NULL PRIMARY KEY,
  gender                  ENUM('Male','Female'),
  city_of_origin          VARCHAR(30),
  alive_status            ENUM('Alive','Deceased'),
  current_location_status ENUM('Inside Syria','Outside Syria'),
  date_of_birth           DATE
);

-- The report drops alive_status and Age and works them out per selected year in DAX
CREATE OR REPLACE VIEW population_with_age AS
SELECT p.*, TIMESTAMPDIFF(YEAR, p.date_of_birth, CURDATE()) AS Age
FROM population p;
