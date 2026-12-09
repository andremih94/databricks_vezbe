# Databricks notebook source
from pyspark.sql.functions import count, sum

dostave = spark.table("workspace.jobs_domaci.dostave")
kuriri = spark.table("workspace.jobs_domaci.kuriri")

izvestaj = (
    dostave
    .join(kuriri, on="kurir_id")
    .groupBy("kurir_id", "ime")
    .agg(
        count("dostava_id").alias("broj_dostava"),
        sum("cena").alias("ukupna_zarada")
    )
)

izvestaj.write.format("delta").mode("overwrite").saveAsTable(
    "workspace.jobs_domaci.izvestaj_kurira"
)

print("Izveštaj o kuririma je kreiran.")