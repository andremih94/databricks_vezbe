# Databricks notebook source
tabele = [
    "dostave",
    "kuriri",
    "statistika",
    "izvestaj_kurira"
]

for tabela in tabele:
    naziv = f"workspace.jobs_domaci.{tabela}"

    df = spark.table(naziv)
    broj_redova = df.count()

    if broj_redova == 0:
        raise Exception(f"Tabela {tabela} je prazna!")

    print(f"{tabela}: {broj_redova} redova")

print("Sve provere su uspešno završene!")