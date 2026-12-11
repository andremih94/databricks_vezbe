# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# 1. zadatak:
    
from pyspark.sql import functions as F

df = spark.table("workspace.refined.dostave")
zone = spark.table("workspace.refined.zone_dostave")
orders = spark.table("samples.tpch.orders")

# COMMAND ----------

import time

top10 = (orders.select("o_orderkey", "o_totalprice").orderBy(F.col("o_totalprice").desc()).limit(10))

start = time.time()

top10.show()

print(f"Vreme izvršavanja: {time.time() - start:.2f} s")

# COMMAND ----------

top10.explain(True)
# GlobalLimit 10
# +- LocalLimit 10
#    +- Sort [o_totalprice DESC NULLS LAST], true
#       +- Project [o_orderkey, o_totalprice]
#          +- Relation samples.tpch.orders[...] parquet

# Cita se odozdo na gore, prvo uzme tabelu orders, izabere o_orderkey i o_totalprice, sortira po o_totalprice opadajuće, LocalLimit 10 i GlobalLimit 10: zadržava prvih 10 redova.

# COMMAND ----------

# 1. Da li Spark mora da sortira celu tabelu?
# Ne. PhotonTopK iz svakog dela podataka zadržava samo 10 najvećih vrednosti, a zatim od tih kandidata bira konačnih 10. I dalje mora da pregleda vrednosti o_totalprice, osim delova koje uspe da preskoči (topkpruning), ali ne pravi sortiranu verziju cele tabele.

# 2. Da li se u planu pojavljuje Exchange?
# Da - PhotonShuffleExchangeSink SinglePartition i PhotonShuffleExchangeSource. Kandidati se prebacuju u jednu particiju da bi se izabralo konačnih 10. Pošto se prenose samo kandidati, a ne cela tabela, taj shuffle je mali.

# 3. Koju ulogu ima limit(10)?
# Ograničava rezultat na 10 redova. Uz to omogućava Spark-u da spoji sortiranje i limit u PhotonTopK i tako izbegne skupo sortiranje cele tabele.
# 4. Koliko je vremena potrebno za izvršavanje upita? Odg: Videti celiju br. 2.

# COMMAND ----------

# 2. zadatak:

from pyspark.sql import functions as F

orders = spark.table("samples.tpch.orders")

# ID-jevi prvih 100 porudžbina (po o_orderkey)
odabrane = orders.select("o_orderkey").orderBy("o_orderkey").limit(100)

# 1. običan join
upit1 = orders.join(odabrane, on="o_orderkey", how="inner")
upit1.show()

# COMMAND ----------

upit1.explain(True)

# COMMAND ----------

# 2. broadcast join
upit2 = orders.join(F.broadcast(odabrane), on="o_orderkey", how="inner")
upit2.show()

# COMMAND ----------

upit2.explain(True)

# COMMAND ----------

# 1. Šta predstavlja broadcast join?
# To je vrsta spajanja u kojoj se manja tabela kopira na sve executore, pa svaki od njih spaja svoj deo velike tabele sa tom kopijom.

# 2. Koji deo podataka se šalje executorima?
# Šalje se manja strana spajanja, a to je DataFrame "odabrane" sa 100 vrednosti o_orderkey.

# 3. Kako se u planu prepoznaje BroadcastHashJoin?
# U fizičkom planu se pojavljuje operacija BroadcastHashJoin, odnosno PhotonBroadcastHashJoin kada se koristi Photon.

# 4. Da li se planovi dva upita razlikuju?
# Fizički planovi su suštinski isti: oba koriste PhotonBroadcastHashJoin sa BuildRight, jer je Spark i bez hinta procenio da je odabrane (100 redova) dovoljno mala. Razlika je u logičkom planu, gde drugi upit ima ResolvedHint (strategy=broadcast)

# 5. Zašto je pogodan kada jedna strana ima mali broj redova?
# Mala tabela se jeftino i relativno brzo kopira na sve executore, pa nije potreban shuffle velike tabele za spajanje. Time se se stede resursi i upit se najčešće brže izvršava.

# COMMAND ----------

# 3. zadatak:

po_statusu = (orders.groupBy("o_orderstatus")
              .agg(
                  F.sum("o_totalprice").alias("ukupan_iznos"), 
                  F.avg("o_totalprice").alias("prosecan_iznos"),
                  F.count("*").alias("broj_porudzbina"))
              .orderBy(F.col("ukupan_iznos").desc()
                  ))

po_statusu.show()

# COMMAND ----------

po_statusu.explain(True)

# COMMAND ----------

# 1. Zašto je za groupBy() potrebno grupisati podatke prema istom ključu?
# Redovi sa istim o_orderstatus mogu biti u različitim particijama. Moraju se spojiti da bi ukupan iznos, prosek i broj porudžbina za taj status bili tačni.

# 2. Šta predstavlja shuffle?
# Shuffle je preraspodela podataka između particija i executora, tako da redovi sa istim ključem završe zajedno. Skupa je operacija jer prenosi podatke preko mreže.

# 3. Koju ulogu ima AQE?
# AQE (Adaptive Query Execution) optimizuje upit tokom izvršavanja, na osnovu stvarnih podataka o njihovoj veličini i raspodeli.

# 4. Šta znači AdaptiveSparkPlan?
# To je oznaka u fizičkom planu da Spark za upit koristi AQE. Ako piše isFinalPlan=false, prikazani plan još nije konačan.

# 5. Da li Spark može tokom izvršavanja da promeni planirane operacije?
# Da. Može, na primer, da spoji male shuffle particije, da SortMergeJoin zameni sa BroadcastHashJoin ili da podeli prevelike particije pri join-u. Rezultat upita ostaje isti.

# COMMAND ----------

# 4. zadatak:

# 1. i 2. filtriranje i izbor kolona
skupe = df.filter(F.col('delivery_fee') > 100).select('delivery_id', 'courier_id', 'payment_type', 'delivery_fee')

# 3. čuvanje kao particionisana tabela
skupe.write.format('delta').mode('overwrite').partitionBy('payment_type').saveAsTable('workspace.refined.dostave_po_placanju')

# 4. šema i prvih 10 redova
nova = spark.table('workspace.refined.dostave_po_placanju')
nova.printSchema()
nova.show(10)

# COMMAND ----------

# 5. broj fajlova
spark.sql('DESCRIBE DETAIL workspace.refined.dostave_po_placanju').show()
#numFiles nam kaze 3 fajla.

# COMMAND ----------

# 1. Šta znači particionisanje tabele?
# Particionisanje tabele je način organizovanja podataka kojim se tabela fizički deli na manje celine, particije, prema vrednostima izabrane kolone. Redovi sa istom vrednošću te kolone čuvaju se zajedno, obično u posebnom folderu, dok korisnik i dalje radi sa jednom tabelom.

# 2. Prema kojoj koloni su podaci podeljeni?
# Prema koloni payment_type. Svaki način plaćanja ima svoju particiju.

# 3. Šta predstavlja numFiles?
# numFiles je podatak iz rezultata DESCRIBE DETAIL koji pokazuje od koliko se fajlova sa podacima sastoji aktuelna verzija tabele, uključujući sve particije. Ne označava broj redova ni broj particija, a stari fajlovi koji se čuvaju zbog istorije tabele u njega ne ulaze.

# 4. Zašto particionisanje može ubrzati čitanje kada se filtrira po payment_type?
# Spark čita samo particiju koja odgovara filteru, a ostale preskače (partition pruning). Čita manje podataka, pa je upit brži.

# 5. Da li particionisanje uvek poboljšava performanse?
# Ne. Ne pomaže mnogo ako se po toj koloni ne filtrira. Može i da uspori rad ako je tabela mala ili kolona ima mnogo različitih vrednosti, jer tada nastaje mnogo malih fajlova.

# COMMAND ----------

# 5. zadatak:

rezultat = (
    orders
    .filter(F.col('o_totalprice') > 100000)
    .groupBy('o_orderpriority')
    .agg(
        F.count('o_orderkey').alias('broj_porudzbina'),
        F.sum('o_totalprice').alias('ukupan_iznos')
    )
    .orderBy(F.col('ukupan_iznos').desc())
)

rezultat.show()

# COMMAND ----------

rezultat.explain(True)

# COMMAND ----------

# U fizičkom planu pojavljuju se dve Exchange operacije: 
# PhotonShuffleExchangeSink hashpartitioning(o_orderpriority, 287) - potrebna je zbog groupBy(), kako bi se međurezultati za isti prioritet našli u istoj particiji i dobili tačan broj porudžbina i ukupan iznos.
# PhotonShuffleExchangeSink rangepartitioning(ukupan_iznos DESC, 287) - potrebna je zbog orderBy(), kako bi ceo rezultat bio pravilno sortiran po ukupnom iznosu.

# Za filter() Exchange nije potreban, jer se filtriranje radi nezavisno nad svakim delom podataka.

# Vreme izvršavanja upita: 943 ms (oko 0,94 s).