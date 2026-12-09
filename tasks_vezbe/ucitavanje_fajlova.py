# Databricks notebook source
# ucitavanje fajlova
osnova = '/Volumes/workspace/raw/fajlovi/brzakorpa_februar_2024/'

for tabela, putanja, fmt in [
    ("dostave", "dnevno/", "csv"),
    ("zone_dostave", "zone_dostave.json", "json"),
    ("zone_dostave_dodatak", "zone_dostave_dodatak.csv", "csv"),
    ("kurirske_sluzbe", "kurirske_sluzbe.json", "json"),
]:
    df = (spark.read.format(fmt).option("header", True)
          .load(f'{osnova}{putanja}'))
    if tabela == "dostave":
        df = df.withColumn("izvorni_fajl", df["_metadata.file_name"])
    df.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(f"workspace.raw.{tabela}")
    print(tabela, spark.table(f"workspace.raw.{tabela}").count())