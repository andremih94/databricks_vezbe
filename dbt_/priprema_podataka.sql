-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Priprema podataka za dbt
-- MAGIC
-- MAGIC U prvoj ćeliji upišite **ime svoje šeme koju je dbt napravio** (npr. `dbt_snikitovic`).
-- MAGIC Ostatak notebook-a ne menjate.

-- COMMAND ----------

-- ⬇️ OVDE UPIŠITE IME SVOJE dbt ŠEME (ona koju ste zadali pri povezivanju dbt-a)
DECLARE OR REPLACE VARIABLE schema_name STRING DEFAULT 'dbt_amihailovic';

-- COMMAND ----------

CREATE SCHEMA IF NOT EXISTS IDENTIFIER('workspace.' || schema_name);

-- COMMAND ----------

CREATE VOLUME IF NOT EXISTS IDENTIFIER('workspace.' || schema_name || '.sirovi_fajlovi');

-- COMMAND ----------

-- MAGIC %md
-- MAGIC Sada prebacite fajlove iz `class_13/za_studente/podaci/` u volume:
-- MAGIC **Catalog** → `workspace` → vaša šema → `sirovi_fajlovi` → **Upload to this volume**.
-- MAGIC Dnevne fajlove stavite u folder `dnevno`.

-- COMMAND ----------

CREATE OR REPLACE TABLE IDENTIFIER('workspace.' || schema_name || '.raw_dostave') AS
SELECT *, _metadata.file_name AS izvorni_fajl, current_timestamp() AS ucitano_u
FROM read_files('/Volumes/workspace/' || schema_name || '/sirovi_fajlovi/podaci/dnevno/',
  format => 'csv', header => true, inferColumnTypes => false);

-- COMMAND ----------

CREATE OR REPLACE TABLE IDENTIFIER('workspace.' || schema_name || '.raw_zone_dostave') AS
SELECT *, _metadata.file_name AS izvorni_fajl, current_timestamp() AS ucitano_u
FROM read_files('/Volumes/workspace/' || schema_name || '/sirovi_fajlovi/podaci/zone_dostave.csv',
  format => 'csv', header => true, inferColumnTypes => false);

-- COMMAND ----------

CREATE OR REPLACE TABLE IDENTIFIER('workspace.' || schema_name || '.raw_zone_dostave_dodatak') AS
SELECT *, _metadata.file_name AS izvorni_fajl, current_timestamp() AS ucitano_u
FROM read_files('/Volumes/workspace/' || schema_name || '/sirovi_fajlovi/podaci/zone_dostave_dodatak.csv',
  format => 'csv', header => true, inferColumnTypes => false);

-- COMMAND ----------

CREATE OR REPLACE TABLE IDENTIFIER('workspace.' || schema_name || '.raw_kurirske_sluzbe') AS
SELECT *, _metadata.file_name AS izvorni_fajl, current_timestamp() AS ucitano_u
FROM read_files('/Volumes/workspace/' || schema_name || '/sirovi_fajlovi/podaci/kurirske_sluzbe.csv',
  format => 'csv', header => true, inferColumnTypes => false);

-- COMMAND ----------

-- Očekivano: raw_dostave 6.672, raw_zone_dostave 51, raw_zone_dostave_dodatak 4, raw_kurirske_sluzbe 2
SELECT 'raw_dostave' AS tabela, count(*) AS redova FROM IDENTIFIER('workspace.' || schema_name || '.raw_dostave')
UNION ALL SELECT 'raw_zone_dostave',    count(*) FROM IDENTIFIER('workspace.' || schema_name || '.raw_zone_dostave')
UNION ALL SELECT 'raw_zone_dostave_dodatak', count(*) FROM IDENTIFIER('workspace.' || schema_name || '.raw_zone_dostave_dodatak')
UNION ALL SELECT 'raw_kurirske_sluzbe', count(*) FROM IDENTIFIER('workspace.' || schema_name || '.raw_kurirske_sluzbe');

-- COMMAND ----------

DELETE FROM IDENTIFIER('workspace.' || schema_name || '.raw_dostave')
WHERE izvorni_fajl = 'dostave_2024-01-03.csv';

-- COMMAND ----------

SELECT datum_key, count(*) AS redova, sum(broj_dostava) AS dostava
FROM IDENTIFIER('workspace.' || schema_name || '.fact_dnevne_dostave_po_sluzbi')
GROUP BY datum_key ORDER BY datum_key;

-- COMMAND ----------

INSERT INTO IDENTIFIER('workspace.' || schema_name || '.raw_dostave')
SELECT *, _metadata.file_name AS izvorni_fajl, current_timestamp() AS ucitano_u
FROM read_files('/Volumes/workspace/' || schema_name || '/sirovi_fajlovi/podaci/dnevno/dostave_2024-01-03.csv', format => 'csv', header => true, inferColumnTypes => false);

-- COMMAND ----------

SELECT datum_key, count(*) AS redova, sum(broj_dostava) AS dostava
FROM IDENTIFIER('workspace.' || schema_name || '.fact_dnevne_dostave_po_sluzbi')
GROUP BY datum_key ORDER BY datum_key;

-- COMMAND ----------

SELECT (SELECT sum(broj_dostava) FROM IDENTIFIER('workspace.' || schema_name || '.fact_dnevne_dostave_po_sluzbi')) AS u_incremental,
       (SELECT count(*) FROM IDENTIFIER('workspace.' || schema_name || '.fact_dostave')) AS u_fact_dostave;

-- COMMAND ----------

SELECT (SELECT sum(broj_dostava) FROM IDENTIFIER('workspace.' || schema_name || '.fact_dnevne_dostave_po_sluzbi')) AS u_incremental,
       (SELECT count(*) FROM IDENTIFIER('workspace.' || schema_name || '.fact_dostave')) AS u_fact_dostave;
