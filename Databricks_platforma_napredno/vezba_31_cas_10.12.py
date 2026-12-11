# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
from pyspark.sql import functions as F
df = spark.table("workspace.refined.dostave")
zone = spark.table("workspace.refined.zone_dostave")
orders = spark.table("samples.tpch.orders")

# COMMAND ----------

df_filter = df.filter(F.col('delivery_distance') > 5.00)

# COMMAND ----------

df_group = df_filter.groupBy('courier_id').count()

# COMMAND ----------

df_group.display()

# COMMAND ----------

display(df_filter)

# COMMAND ----------

lose = df.withColumn("x", F.col("delivery_distance") / F.lit(0))

# COMMAND ----------

display(lose)

# COMMAND ----------

print(lose)

# COMMAND ----------

print(lose.first())

# COMMAND ----------

print(lose.count()) # ne smeta mu deljenje sa 0 da bi izvrsio komandu count() da zapravo prebroji sve redove koje ce podeliti sa nulom. Samo izvrsavanje deljenja on tu prakticno preskace jer mu to nije zatrazeno - stoga, time se ne bavi.

# COMMAND ----------

print(df.filter(F.col("delivery_fee") > 500).count())

# COMMAND ----------

print(df.filter(F.col("delivery_fee") > 500).count()) # vec je u (Cache) kes memoriji, odradjeno je, tako da on daleko brze drugi put izvrsava upit.

# COMMAND ----------

# G
g = df.filter(F.col("delivery_fee") > 0).groupBy("courier_id").count() #transformacija
print(g.count()) #akcija    
print(g.collect()) #akcija
# H
h = df.select("payment_type").distinct().orderBy("payment_type") #transformacija
# I
for t in [1, 2, 3]:
    print(t, df.filter(F.col("payment_type") == t).count()) #akcija
# J
print(df.groupBy("payment_type").count().collect()) #transformacija
# K
df.filter(F.col("delivery_fee") > 500).write.mode("overwrite").saveAsTable("workspace.refined.skupe_IME") # akcija

# COMMAND ----------

g = df.filter(F.col("delivery_fee") > 0).groupBy("courier_id").count() #transformacija

# COMMAND ----------

print(g.count()) #akcija 

# COMMAND ----------

print(g.collect()) #akcija

# COMMAND ----------

h = df.select("payment_type").distinct().orderBy("payment_type") #transformacija

# COMMAND ----------

for t in [1, 2, 3]:
    print(t, df.filter(F.col("payment_type") == t).count()) #akcija

# COMMAND ----------

print(df.groupBy("payment_type").count().collect()) #akcija   drugi nacin daje brzi rezultat, jasan upit nema loop ne prolazi kroz petlju.

# COMMAND ----------

df.filter(F.col("delivery_fee") > 500).write.mode("overwrite").saveAsTable("workspace.refined.skupe_IME") # akcija

# COMMAND ----------



# COMMAND ----------

import time
from pyspark.sql import functions as F
# 1. Koliko puta se čita tabela? Pokrenite tri print(df.filter(...).count()) (cena < 0, distanca 0, distanca > 100). Zatim isto u jednoj akciji:
# df.agg(F.sum(F.when(F.col("delivery_fee") < 0, 1).otherwise(0)).alias("negativna"),
# ...).show() . Uporedite vreme.
start = time.time()
print(df.filter(F.col('delivery_fee') < 0).count())
print(df.filter(F.col('delivery_distance') == 0).count())
print(df.filter(F.col('delivery_distance') > 100).count())
print('Vreme(tri akcije):', time.time() - start)

# COMMAND ----------

start = time.time()
df.agg(
    F.sum(F.when(F.col('delivery_fee') < 0, 1).otherwise(0)).alias('negativna'),
    F.sum(F.when(F.col('delivery_distance') == 0, 1).otherwise(0)).alias('nulta_distanca'),
    F.sum(F.when(F.col('delivery_distance') > 100, 1).otherwise(0)).alias('distanca_preko_100'),
).show()
print('Vreme(tri akcije):', time.time() - start)