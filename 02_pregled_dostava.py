# Databricks notebook source
# MAGIC %md
# MAGIC ## Šta se vidi na prikazima
# MAGIC - **Prikaz 1:** broj dostava za svaki grad, od najvećeg ka najmanjem,
# MAGIC - **Prikaz 2:** tri grada sa najviše dostava i grad sa najmanje dostava,
# MAGIC - **Prikaz 3:** procentualni udeo svakog grada u ukupnom broju dostava.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT z.region AS grad,
# MAGIC        count(*) AS broj_dostava
# MAGIC FROM workspace.source.dostave AS d
# MAGIC JOIN workspace.source.zone_dostave_v2 AS z
# MAGIC   ON d.dropoff_location_id = z.location_id
# MAGIC GROUP BY z.region
# MAGIC ORDER BY broj_dostava DESC;

# COMMAND ----------

# koriscenjem spark.sql i prevodjenje u toPandas df:
upit = spark.sql("""
    SELECT z.region AS grad, count(*) AS broj_dostava
    FROM workspace.source.dostave AS d
    JOIN workspace.source.zone_dostave_v2 AS z
        ON d.dropoff_location_id = z.location_id
    GROUP BY z.region
    ORDER BY broj_dostava DESC
    """).toPandas()

# COMMAND ----------

display(upit)

# COMMAND ----------

display(upit.head(3))
display(upit.tail(1))

# COMMAND ----------

upit['udeo_procenat'] = (upit['broj_dostava'] / upit['broj_dostava'].sum() * 100).round(1)
upit['ukupno_dostava'] = upit['broj_dostava'].sum()
display(upit[['grad', 'broj_dostava', 'ukupno_dostava', 'udeo_procenat']])