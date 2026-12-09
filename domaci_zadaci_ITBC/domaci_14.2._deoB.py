# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
from pyspark.sql import functions as F
df = spark.table('workspace.letovi2015.2015_summary')

# COMMAND ----------

display(df)

# COMMAND ----------

# 1. Izlistati sve letove iz SAD-a
df_sad = df.filter(F.col('ORIGIN_COUNTRY_NAME') == 'United States')
display(df_sad)

# COMMAND ----------

# 2. Izlistati sve letove iz SAD-a kod kojih je broj letova manji od 10:
df_manji = df.filter((F.col('ORIGIN_COUNTRY_NAME') == 'United States') & (F.col('count') < 10))
display(df_manji)

# COMMAND ----------

# 3. Prikazati koliko iz koje države ima ukupno letova. Sortirati opadajuće po dobijenom broju letova.
df_drzave = df.groupBy('ORIGIN_COUNTRY_NAME').agg(F.sum('count').alias('broj_letova')).orderBy(F.col('broj_letova').desc())
display(df_drzave)