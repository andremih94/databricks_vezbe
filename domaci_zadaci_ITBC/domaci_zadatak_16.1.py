# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
from pyspark.sql import functions as F 
df = spark.table("workspace.refined.dostave")
zone = spark.table("workspace.refined.zone_dostave")

# COMMAND ----------

# 1. Python i SQL zajedno:

skupe_dostave = df.filter(F.col('delivery_fee') > 300)

# COMMAND ----------

skupe_dostave.createOrReplaceTempView('skupe_dostave_v')

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   payment_type,
# MAGIC   COUNT(*) AS broj_dostava,
# MAGIC   ROUND(AVG(delivery_fee), 2) AS prosecna_delivery_fee
# MAGIC FROM skupe_dostave_v
# MAGIC GROUP BY payment_type
# MAGIC ORDER BY broj_dostava DESC;

# COMMAND ----------

rezultat = spark.sql('''
    SELECT
        payment_type,
        COUNT(*) AS broj_dostava,
        ROUND(AVG(delivery_fee), 2) AS prosecna_delivery_fee
    FROM skupe_dostave_v
    GROUP BY payment_type
    ORDER BY broj_dostava DESC
''')

display(rezultat.limit(10))

# COMMAND ----------

# 2. UDF i SQL 

def kategorija_naknade(naknada):
    if naknada is None:
        return None
    if naknada <= 100:
        return 'niska'
    if naknada <= 500:
        return 'srednja'
    return 'visoka'

# COMMAND ----------

naknada_udf = F.udf(kategorija_naknade)

# COMMAND ----------

df_kategorije = df.withColumn('kategorija', naknada_udf(F.col('delivery_fee')))

rezultat1 = df_kategorije.groupBy('kategorija').agg(F.count('*').alias('broj_dostava'))

display(rezultat1)

# COMMAND ----------

spark.udf.register('kategorija_naknade', kategorija_naknade, 'string')

# COMMAND ----------

df.createOrReplaceTempView('sve_dostave_v')

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   kategorija_naknade(delivery_fee) AS kategorija,
# MAGIC   COUNT(*) AS broj_dostava
# MAGIC FROM sve_dostave_v
# MAGIC GROUP BY kategorija_naknade(delivery_fee);

# COMMAND ----------

# MAGIC %md
# MAGIC Rezultati su potpuno isti koriscenjem obe metode.

# COMMAND ----------

# 3. Particije DataFrame-a:

po_regionu = df.join(zone, df.pickup_location_id == zone.location_id)

# COMMAND ----------

grupe_region = po_regionu.groupBy('region').agg(F.count('*').alias('broj_dostava'))
display(grupe_region)

# COMMAND ----------

def broj_particija(df):
    return df.select(F.spark_partition_id()).distinct().count()

# COMMAND ----------

print(broj_particija(grupe_region))

# COMMAND ----------

df6 = po_regionu.repartition(6)
print('repartition(6):', broj_particija(df6))

df2 = df6.coalesce(2)
print('coalesce(2):', broj_particija(df2))

df8 = df2.coalesce(8)
print('coalesce(8):', broj_particija(df8))

# COMMAND ----------

# MAGIC %md
# MAGIC **Zašto repartition() može da bude sporiji od coalesce()?**
# MAGIC _repartition() radi potpuni shuffle: ponovo raspoređuje sve podatke između particija, često i preko mreže između računara u klasteru, što troši vreme i resurse. coalesce() pri smanjivanju uglavnom samo spaja postojeće particije, pa premešta manje podataka. Zauzvrat, repartition() daje ravnomernije particije._
# MAGIC
# MAGIC **Da li coalesce() može da poveća broj particija?**
# MAGIC _Ne. coalesce() nad DataFrame-om može samo da zadrži ili smanji broj particija. Ako zatražite veći broj, on se neće povećati. Za povećanje se koristi repartition()._

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Optimizacija i analiza MERGE naredbe
# MAGIC - Kod koji treba da sagledamo:
# MAGIC `MERGE INTO workspace.silver.dostave AS t
# MAGIC USING (
# MAGIC     SELECT DISTINCT *
# MAGIC     FROM workspace.bronze.dostave
# MAGIC     WHERE izvorni_fajl = 'dostave_2024-01-08.csv' 
# MAGIC     ) AS s
# MAGIC     ON t.delivery_id = s.delivery_id
# MAGIC     WHEN MATCHED THEN UPDATE SET *
# MAGIC     WHEN NOT MATCHED THEN INSERT *;`
# MAGIC 1. Zašto ova naredba može da bude spora kada ciljna tabela sadrži podatke za više godina?
# MAGIC - Zato što se u ON poredi samo delivery_id, pa Spark ne zna da treba da gleda samo jedan dan. Mora da prodje veliki deo ili celu ciljnu-target tabelu, sa podacima za sve godine.
# MAGIC 2. Koji dodatni uslov biste dodali u ON kako bi Spark mogao da preskoči fajlove koji ne sadrže podatke za 8. januar? Koristite kolonu t.pickup_datetime i opseg od 8. januara do 9. januara:
# MAGIC `ON t.delivery_id = s.delivery_id
# MAGIC AND t.pickup_datetime >= '2024-01-08'
# MAGIC AND t.pickup_datetime < '2024-01-09'`
# MAGIC 3. Zašto uslov mora biti nad t?
# MAGIC - Zato što želimo da smanjimo čitanje velike - ciljane tabele. Uslov nad t.pickup_datetime daje Sparku da preskoči fajlove koji nisu u okviru osmog januara. Uslov nad s filtrira samo izvor i ne govori koji fajlovi ciljne tabele mogu da se preskoče.
