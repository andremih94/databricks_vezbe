# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
from pyspark.sql import functions as F
df = spark.table("workspace.refined.dostave")
zone = spark.table("workspace.refined.zone_dostave")
print(df.count())

# COMMAND ----------

spoj = df.join(zone, df.dropoff_location_id == zone.location_id)
print(spoj.count())
print(spoj.groupBy("region").count().collect())
print(spoj.groupBy("region").agg(F.avg("delivery_fee")).collect())

# COMMAND ----------

spoj = spoj.cache()

# COMMAND ----------

spoj.unpersist()

# COMMAND ----------

spoj = df.join(zone, df.dropoff_location_id == zone.location_id)
spoj.show() # ne treba da kesiramo samo jedan prikaz, da ne trosimo memoriju.

# COMMAND ----------

# 2. Spojili smo dostave i zone u spoj . Iz istog spoj pravimo pet različitih izveštaja: broj po regionu, prosečna cena, najduže dostave... Da li keširamo spoj ? Da! Treba kesirati imamo vise upita, zgodno nam je da kesiramo i time ustedimo, da ne radimo join 5 puta...

# COMMAND ----------

# 3. Imamo očišćenu tabelu ciste . U for petlji, za 10 gradova, svaki put filtriramo ciste po gradu i radimo count() . Da li keširamo ciste ? Da, treba da kesiramo imamo petlju gde ce provlaciti 10 puta, kes sprecava da se tabela ponovo cita iznova u svakom prelasku..

# COMMAND ----------

# 4. Pročitamo tabelu, filtriramo je i odmah je upišemo sa saveAsTable . Ništa drugo ne radimo sa njom. Da li keširamo? Ne treba kes, samo jedna akcija.

# COMMAND ----------

# 5. Keširali smo spoj i napravili sve izveštaje iz situacije 2. Šta treba da uradimo na kraju i zašto? "spoj.unpersist()" - ovo odradimo, oslobodimo kes memoriju, ako nam vec vise ne treba.

# COMMAND ----------

# 1
df.filter(F.col("delivery_fee") > 500).select("delivery_id").show() #1 akcija, 0 shuffle-ova, uske transformacije su filter i select tako da nema Exchange 
# 2
df.groupBy("payment_type").count().show() # 1 kacija, 1 shuffle, groupBy pravi Exchange
# 3
df.groupBy("payment_type").count().orderBy("count").show() # 1 akcija, 2 shuffle: jedan za groupBy drugi za orderBy
# 5
print(df.filter(F.col("payment_type") == 1).count())
print(df.filter(F.col("payment_type") == 2).count())
print(df.filter(F.col("payment_type") == 3).count())
# Za 5: koliko puta se čita tabela? A koliko ako na početku uradimo df = df.cache() ?
#  U situaciji bez kesa (cache-a) 3 puta se cita tabela, a sa kesom 1. Na prvom cache-u se cita tabela, a naredna 2 puta (print...count()) se cita iz cache-a 'kesa'.

# COMMAND ----------

# 4
df.join(zone, df.dropoff_location_id == zone.location_id).groupBy("region").count().explain(True)

# COMMAND ----------

svi = df.join(zone, df.pickup_location_id == zone.location_id)
print(svi.count())

# COMMAND ----------

beograd = svi.filter(F.col("region") == "Beograd")
print(beograd.count())

# COMMAND ----------

skupe_b = beograd.filter(F.col('delivery_fee') > 500)
display(skupe_b.count())

# COMMAND ----------

for red in beograd.collect():
    if red["delivery_fee"] > 500:
        print(red["delivery_id"])

# ovo je lose, dugotrajno, iscrpljuje resurse, gornji metod filtera je brzi i jednostavniji za obradu.

# COMMAND ----------

df_count = df.agg(F.count('delivery_id').alias('broj_dostava'), F.round(F.avg('delivery_fee'), 2).alias('prosecna_cena'))
display(df_count)

# COMMAND ----------

spoj = df.join(zone, df.dropoff_location_id == zone.location_id)
ukupno = spoj.count()
bg = spoj.filter(F.col("region") == "Beograd").count()
ns = spoj.filter(F.col("region") == "Novi Sad").count()
print(f'Ukupno: {ukupno} dostava, za Beograd: {bg}, za Novi Sad: {ns}.')

# COMMAND ----------

df_pay = df.groupBy('payment_type').agg(
    F.count('delivery_id').alias('broj_dostava'), 
    F.round(F.avg('delivery_fee'), 2).alias('prosecna_cena'),
    F.round(F.avg('delivery_distance'), 2).alias('prosecna_distanca'))
display(df_pay)
