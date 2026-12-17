# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# dependencies = [
#   "user-agents",
# ]
# ///
from pyspark.sql import functions as F
df = spark.table("workspace.refined.dostave")
zone = spark.table("workspace.refined.zone_dostave")

# COMMAND ----------

def vrsta(km):
    if km > 10:
        return "duga"
    return "kratka"

# COMMAND ----------

def nacin_placanja(t):
    if t is None:
        return None
    return "kartica" if t == '1' else "drugo"

# COMMAND ----------

def deo_dana(sat):
    if sat is None:
        return None
    if sat < 6:
        return "noć"
    if sat < 12:
        return "jutro"
    if sat < 18:
        return "popodne"
    return "veče"

# COMMAND ----------

df.createOrReplaceTempView('dostave_v')
spark.udf.register("nacin_placanja", nacin_placanja, "string")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT nacin_placanja(payment_type) AS nacin_placanja, 
# MAGIC        COUNT(*) AS broj
# MAGIC FROM dostave_v
# MAGIC GROUP BY nacin_placanja(payment_type);

# COMMAND ----------

spark.udf.register("deo_dana", deo_dana, "string")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT deo_dana(hour(pickup_datetime)) AS deo_dana,
# MAGIC        COUNT(*) AS broj
# MAGIC FROM dostave_v
# MAGIC GROUP BY deo_dana;

# COMMAND ----------

upit1 = spark.sql("""
    SELECT nacin_placanja(payment_type) AS nacin_placanja, 
           COUNT(*) AS broj
    FROM dostave_v
    GROUP BY nacin_placanja(payment_type)
                  """)
upit1.orderBy('broj', ascending=False).show()

# COMMAND ----------

# MAGIC %pip install user-agents

# COMMAND ----------

# MAGIC %restart_python

# COMMAND ----------

from pyspark.sql import functions as F
from user_agents import parse

def parse_user_agent_function(ua):
    if ua is None:
        return None
    return str(parse(ua))

x = F.udf(parse_user_agent_function, "string")

f = spark.sql("select 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:162.0) Gecko/20100101 Firefox/162.0' as ua")

f.withColumn('parsed_user_agent', x('ua')).display()

# COMMAND ----------

# Dodatni zadatak: imena zona bez kvačica

# Šef traži: sistem za SMS obaveštenja ne prima slova č, ć, š, ž i đ. Treba nam kolona naselje_ascii sa imenom zone bez kvačica.

# Vaš zadatak:

# U prvoj ćeliji instalirajte paket: %pip install unidecode  - https://pypi.org/project/Unidecode/
# Napravite UDF koji poziva unidecode
# Primenite ga na kolonu zone u tabeli zone_dostave i prikažite samo redove gde se ime promenilo


# Pomoć: from unidecode import unidecode, pa unidecode("Čačak") vraća "Cacak".

# COMMAND ----------

# MAGIC  %pip install unidecode

# COMMAND ----------

# MAGIC %restart_python

# COMMAND ----------

from pyspark.sql import functions as F
from unidecode import unidecode
def bez_kvacica(tekst):
    if tekst is None:
        return None
    return unidecode(tekst)

ascii_udf = F.udf(bez_kvacica, 'string')

rezultat = (zone
            .withColumn('naselje_ascii', ascii_udf('zone'))
            .filter(F.col('zone') != F.col('naselje_ascii')))

display(rezultat)

# COMMAND ----------

from pyspark.sql import functions as F
df = spark.table("workspace.refined.dostave")
zone = spark.table("workspace.refined.zone_dostave")
spoj = df.join(zone, df.pickup_location_id == zone.location_id)

# COMMAND ----------

spoj.show()

# COMMAND ----------

display(spoj.withColumn("particija_id", F.spark_partition_id()))

# COMMAND ----------

def broj_particija(df):
    return df.select(F.spark_partition_id()).distinct().count()
print(broj_particija(df))

# COMMAND ----------

print(broj_particija(spoj))

# COMMAND ----------

df.groupBy(F.spark_partition_id()).count().show()
