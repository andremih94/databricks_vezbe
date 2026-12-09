# Databricks notebook source
from pyspark.sql import Row

podaci = [
    Row(dostava_id=1, kurir_id=101, grad="Nis", cena=250),
    Row(dostava_id=2, kurir_id=102, grad="Nis", cena=300),
    Row(dostava_id=3, kurir_id=101, grad="Beograd", cena=400),
    Row(dostava_id=4, kurir_id=103, grad="Nis", cena=200),
    Row(dostava_id=5, kurir_id=102, grad="Beograd", cena=350),
    Row(dostava_id=6, kurir_id=103, grad="Nis", cena=280)
]

df = spark.createDataFrame(podaci)

df.write.format("delta").mode("overwrite").saveAsTable(
    "workspace.jobs_domaci.dostave"
)

print("Podaci o dostavama su učitani.")