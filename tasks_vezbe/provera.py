# Databricks notebook source
# provera
raw = spark.table("workspace.raw.dostave").count()
refined = spark.table("workspace.refined.dostave").count()
modeled = spark.sql("SELECT sum(broj_dostava) FROM workspace.modeled.dostave_po_danu").first()[0]
print(f"raw {raw}, refined {refined}, modeled {modeled}")

assert refined <= raw, "refined ima više redova od raw"
assert modeled == refined, "modeled i refined se ne slažu"