# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
from pyspark.sql import functions as F
from pyspark.sql.types import BooleanType

df = spark.table("workspace.refined.dostave")
zone = spark.table("workspace.refined.zone_dostave")

# COMMAND ----------

dostave = df.withColumn(
    'ukupna_naknada',
    F.coalesce(F.col('delivery_fee').cast('float'), F.lit(0))
    + F.coalesce(F.col('handling_fee').cast('float'), F.lit(0))
    + F.coalesce(F.col('extra_fee').cast('float'), F.lit(0))
)

# COMMAND ----------

skupe = dostave.filter(F.col('ukupna_naknada') > 500)

# COMMAND ----------

spojeno = skupe.join(
    zone,
    skupe['pickup_location_id'] == zone['location_id'],
    'inner'
)

# COMMAND ----------

rezultat = (
    spojeno
    .groupBy('region')
    .agg(
        F.count('pickup_location_id').alias('broj_dostava'),
        F.avg('ukupna_naknada').alias('prosecna_naknada'),
        F.round(F.max('ukupna_naknada'), 2).alias('najveca_naknada')
    )
    .orderBy(F.col('prosecna_naknada').desc())
)

display(rezultat)

# COMMAND ----------

rezultat.explain()
# Shuffle zahtevaju groupBy (hashpartitioning po regionu) i orderBy (rangepartitioning po prosečnoj naknadi). join ne zahteva shuffle velike tabele, jer Spark koristi BroadcastHashJoin i šalje malu tabelu zone_dostave svim izvršiocima - egzekutorima.

# COMMAND ----------

# 2: 2. Optimizacija PySpark koda 
spoj = df.join(
    zone,
    df.dropoff_location_id == zone.location_id
)

print("Ukupan broj dostava:", spoj.count())

skupе = spoj.filter(
    F.col("delivery_fee") +
    F.col("handling_fee") +
    F.col("extra_fee") > 800
)

print("Broj skupih dostava:", skupe.count())

for red in skupe.collect():
    print(
        red["region"],
        red["delivery_id"],
        red["delivery_fee"]
    )  # Kod uz zadatak 2

# 1. Problemi u kodu
# Više akcija: spoj.count(), skupe.count() i collect() svaki put ponovo pokreću upit.
# collect(): prebacuje sve redove na drajver, pa može ponestati memorije i do zakocenja, sporijeg rada sistema.
# Python petlja: radi samo na drajveru, red po red, bez paralelizacije, uzasno sporo, nije prakticno - treba izbegavati!
# Nepotrebne kolone: nema select, pa collect() povlači sve kolone iz obe tabele - uvek se treba fokusirati samo na ono sto nam je zaista potrebno i time dolazimo do optimalne obrade upita

# COMMAND ----------

# Optimizovaniji kod:
from pyspark.sql import functions as F

dostave = spark.table('workspace.refined.dostave')
zone = spark.table('workspace.refined.zone_dostave')

ukupna_cena = (
    F.coalesce(F.col('delivery_fee').cast('double'), F.lit(0))
    + F.coalesce(F.col('handling_fee').cast('double'), F.lit(0))
    + F.coalesce(F.col('extra_fee').cast('double'), F.lit(0))
)

skupe = (
    dostave
    .select('dropoff_location_id', ukupna_cena.alias('ukupna_cena'))
    .filter(F.col('ukupna_cena') > 800)
)

rezultat1 = (
    skupe
    .join(
        zone.select('location_id', 'region'),
        F.col('dropoff_location_id') == F.col('location_id')
    )
    .groupBy('region')
    .agg(F.count('dropoff_location_id').alias('broj_skupih_dostava'))
)

display(rezultat1)

# COMMAND ----------

rezultat1.explain()
# explain() ne izvršava upit, već samo prikazuje plan po kom bi ga Spark izvršio.
# Exchange u planu predstavlja shuffle, odnosno preraspodelu podataka između particija i egzekutora. U ovom upitu nastaje zbog groupBy('region'), da bi se svi redovi istog regiona našli u istoj particiji (hashpartitioning(region)). Pošto je shuffle skupa operacija, dobro je da ga bude što manje.

# COMMAND ----------

# 3: Keširanje i ponovna upotreba podataka 

df = spark.table('workspace.refined.dostave')
zone = spark.table('workspace.refined.zone_dostave')

spoj = df.join(
    zone,
    df['dropoff_location_id'] == zone['location_id']
)

# COMMAND ----------

izabrane = spoj.filter(F.col('region').isin('Beograd', 'Novi Sad'))

# COMMAND ----------

izvestaj1 = (
    izabrane
    .groupBy('region')
    .agg(F.count('delivery_id').alias('broj_dostava'))
)

display(izvestaj1)

# COMMAND ----------

izvestaj2 = (
    izabrane
    .groupBy('region')
    .agg(
        F.round(F.avg(F.col('delivery_fee').cast('double')), 2).alias('prosecna_naknada'),
        F.round(F.max(F.col('delivery_fee').cast('double')), 2).alias('najveca_naknada')
    )
)

display(izvestaj2)

# COMMAND ----------

izabrane.cache()

# COMMAND ----------

display(izvestaj1)
display(izvestaj2)

# COMMAND ----------

izabrane.unpersist()

# COMMAND ----------

# Zašto je korisno koristiti cache() kada isti DataFrame koristimo više puta? 
# Kada isti DataFrame koristimo više puta, Spark ga posle prvog izračunavanja čuva. Ne mora ponovo da čita, spaja i filtrira podatke, pa su sledeće akcije brže.
# Da li se podaci računaju i čuvaju u kešu odmah nakon poziva cache()?
# Ne. cache() je lenj (lazy): podaci se računaju i čuvaju tek pri prvoj akciji, npr. display() ili count(). 
# Zašto je važno pozvati unpersist() kada nam keširani podaci više nisu potrebni?
# Keš zauzima memoriju i disk na egzekutorima. Kad nam podaci više ne trebaju, unpersist() oslobađa te resurse za druge operacije.