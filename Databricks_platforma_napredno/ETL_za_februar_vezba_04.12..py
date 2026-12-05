# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
spark.sql("""
          CREATE OR REPLACE TABLE workspace.raw.dostave AS
            SELECT
                 *,
                _metadata.file_name AS izvorni_fajl
            FROM read_files(
                '/Volumes/workspace/raw/fajlovi/brzakorpa_februar_2024/dnevno/',
            format => 'csv',
            header => true,
            inferColumnTypes => false)
            """)
schema = 'raw'
table = 'dostave'
df = spark.table('workspace.raw.dostave')
rows = df.count()

# raw.dostave: 86606 redova

print(f'{schema}.{table}: {rows} redova')

# COMMAND ----------

df = spark.read.json('/Volumes/workspace/raw/fajlovi/brzakorpa_februar_2024/kurirske_sluzbe.json')
df.write.mode('overwrite').saveAsTable('workspace.raw.kurirske_sluzbe')
print(f'raw.kurirske_sluzbe: {df.count()} redova')

# COMMAND ----------

df = spark.read.json('/Volumes/workspace/raw/fajlovi/brzakorpa_februar_2024/zone_dostave.json')
df.write.mode('overwrite').saveAsTable('workspace.raw.zone_dostave')
print(f'raw.zone_dostave: {df.count()} redova')

# COMMAND ----------

df = spark.read.csv('/Volumes/workspace/raw/fajlovi/brzakorpa_februar_2024/zone_dostave_dodatak.csv', header=True, inferSchema=False)
df.write.mode('overwrite').saveAsTable('workspace.raw.zone_dostave_dodatak')
print(f'raw.zone_dostave_dodatak: {df.count()} redova')

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE TABLE workspace.raw.dostave
# MAGIC -- sve su u string formatu moracemo da castujemo za naredne nase upite, shodno potrebi, npr. kad nam treba timestamp, float, itd.

# COMMAND ----------

spark.sql('''
    CREATE OR REPLACE TABLE workspace.refined.dostave AS
    WITH osnova AS (
        SELECT DISTINCT
            * EXCEPT (izvorni_fajl, delivery_fee, package_count, delivery_distance),
            REPLACE(delivery_fee, ',', '.')::DOUBLE AS delivery_fee,
            package_count::DOUBLE AS package_count,
            delivery_distance::DOUBLE AS delivery_distance
        FROM workspace.raw.dostave
    )
    SELECT *, (unix_timestamp(dropoff_datetime::TIMESTAMP) - unix_timestamp(pickup_datetime::TIMESTAMP)) / 60 AS trajanje_min
    FROM osnova
    WHERE COALESCE(package_count, 1) <> 0
      AND delivery_fee >= 0
      AND delivery_distance > 0 AND delivery_distance <= 100
      AND dropoff_datetime::TIMESTAMP >= pickup_datetime::TIMESTAMP
''')
# refined.dostave: 81716 redova
# Izbačeno: 4890
schema = 'refined'
table = 'dostave'
r = spark.table('workspace.refined.dostave')
rows = r.count()
b = spark.table('workspace.raw.dostave').count()
c = spark.table('workspace.refined.dostave').count()

print(f'{schema}.{table}: {rows} redova\n Izbačeno: {b - c}')

# COMMAND ----------

# E4: refined zone i službe
# workspace.refined.zone_dostave: sve zone dostave u jednoj tabeli
# kolone location_id , region , zone
# workspace.refined.kurirske_sluzbe : kolone courier_id , naziv ,
# obecano_vreme_min
# Problem: fajlovi sa zonama nemaju kolone istim redosledom
# Python ispiše:
# refined.zone_dostave: 55 zona
# Zona 53: Centar, Čačak
spark.sql('''
          CREATE OR REPLACE TABLE workspace.refined.zone_dostave AS 
SELECT location_id::INT AS location_id, region, zone FROM workspace.raw.zone_dostave
UNION
SELECT location_id::INT AS location_id, region, zone FROM workspace.raw.zone_dostave_dodatak
''')
df = spark.table('workspace.refined.zone_dostave')
rows = df.count()
r = df.filter('location_id = 53').first()
print(f'refined.zone_dostave: {rows} zona\nZona 53: {r['zone']}, {r['region']}')

spark.sql('''
          CREATE OR REPLACE TABLE workspace.refined.kurirske_sluzbe AS 
SELECT courier_id, naziv, obecano_vreme_min FROM workspace.raw.kurirske_sluzbe
''')
df1 = spark.table('workspace.refined.kurirske_sluzbe')

# COMMAND ----------

# E5: modeled
# workspace.modeled.dostave_po_danu : dan, broj dostava, ukupna vrednost porudžbina
# workspace.modeled.kasnjenja : po regionu preuzimanja i kurirskoj službi
# broj_dostava i procenat_kasnih
# dostava kasni kad je trajanje_min veće od obecano_vreme_min
# Problem: neke dostave imaju courier_id = 3 , a te službe nema u kurirske_sluzbe
# te dostave zadržite, služba im je 'Nepoznata'
# Python ispiše:
# dostave_po_danu: 28 dana
# Najjači dan: 2024-02-26, 3840 dostava
# kasnjenja: 18 redova
# Najviše kasni: Niš, Kompas, 17.2%

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE workspace.modeled.dostave_po_danu AS
# MAGIC SELECT
# MAGIC   pickup_datetime::TIMESTAMP::DATE AS dan,
# MAGIC   COUNT(*) AS broj_dostava,
# MAGIC   ROUND(SUM(order_value::DOUBLE), 2) AS ukupna_vrednost
# MAGIC FROM workspace.refined.dostave
# MAGIC GROUP BY ALL;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM workspace.modeled.dostave_po_danu;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE workspace.modeled.kasnjenja AS
# MAGIC SELECT
# MAGIC   z.region,
# MAGIC   COALESCE(k.naziv, 'Nepoznata') AS kurirska_sluzba,
# MAGIC   COUNT(*) AS broj_dostava,
# MAGIC   ROUND(100 * AVG(CASE WHEN d.trajanje_min > k.obecano_vreme_min THEN 1 ELSE 0 END), 1) AS procenat_kasnih
# MAGIC FROM workspace.refined.dostave AS d
# MAGIC LEFT JOIN workspace.refined.kurirske_sluzbe AS k
# MAGIC   ON d.courier_id::DOUBLE::INT = k.courier_id
# MAGIC LEFT JOIN workspace.refined.zone_dostave AS z
# MAGIC   ON d.pickup_location_id::DOUBLE::INT = z.location_id
# MAGIC GROUP BY ALL;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * 
# MAGIC FROM workspace.modeled.kasnjenja
# MAGIC ORDER BY procenat_kasnih DESC;

# COMMAND ----------

po_danu = spark.table("workspace.modeled.dostave_po_danu")
kasnjenja = spark.table("workspace.modeled.kasnjenja")

dan = po_danu.orderBy("broj_dostava", ascending=False).first()
kasni = kasnjenja.orderBy("procenat_kasnih", ascending=False).first()

print(f"dostave_po_danu: {po_danu.count()} dana")
print(f"Najjači dan: {dan['dan']}, {dan['broj_dostava']} dostava")
print(f"kasnjenja: {kasnjenja.count()} redova")
print(f"Najviše kasni: {kasni['region']}, {kasni['kurirska_sluzba']}, {kasni['procenat_kasnih']}%")