# Databricks notebook source
from pyspark.sql import Row

podaci = [
    Row(kurir_id=101, ime="Marko"),
    Row(kurir_id=102, ime="Ana"),
    Row(kurir_id=103, ime="Petar")
]

df = spark.createDataFrame(podaci)

df.write.format("delta").mode("overwrite").saveAsTable(
    "workspace.jobs_domaci.kuriri"
)

print("Podaci o kuririma su učitani.")