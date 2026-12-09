# Databricks notebook source
# dnevni pregled
from pyspark.sql import functions as F

(spark.table("workspace.refined.dostave")
 .groupBy(F.to_date("pickup_datetime").alias("dan"))
 .agg(F.count("*").alias("broj_dostava"),
      F.round(F.sum("order_value")).alias("ukupna_vrednost"))
 .write.mode("overwrite").saveAsTable("workspace.modeled.dostave_po_danu"))