# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
from pyspark.sql import functions as F
df = spark.table('workspace.silver.dostave_silver') # transformacija

# COMMAND ----------

df.count() # akcija

# COMMAND ----------

df_cast = df.withColumn('delivery_distance_num', F.col('delivery_distance').cast('double'))
# transformacija

# COMMAND ----------

df_fee = df_cast.withColumn('ukupna_naknada', F.col('delivery_fee').cast('double') + F.col('handling_fee').cast('double') + F.col('extra_fee').cast('double'))
# transformacija

# COMMAND ----------

df_final = df_fee.groupBy('courier_id').agg(F.round(F.avg('trajanje_min'), 1).alias('prosek_trajanja_min'), F.sum('ukupna_naknada').alias('zbir_naknada'))
# transformacija

# COMMAND ----------

df_final.show(10)
# akcija