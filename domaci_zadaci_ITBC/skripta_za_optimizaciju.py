# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
catalog = "workspace"
schema = "source"

tabele = spark.catalog.listTables(f"{catalog}.{schema}")

for t in tabele:
    # preskačemo view-ove i privremene tabele
    if t.isTemporary or t.tableType not in ("MANAGED", "EXTERNAL"):
        print(f"Preskačem: {t.name} ({t.tableType})")
        continue

    puno_ime = f'{catalog}.{schema}.{t.name}'
    
    try:
        print(f"OPTIMIZE {puno_ime} ...")
        spark.sql(f"OPTIMIZE {puno_ime}")

        print(f"VACUUM {puno_ime} ...")
        spark.sql(f"VACUUM {puno_ime}")

        print(f"Gotovo: {t.name}\n")
    except Exception as e:
        print(f"Greška na tabeli {t.name}: {e}\n")

print("Skripta je završena.")

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE HISTORY workspace.source.dostave;

# COMMAND ----------

catalog = 'workspace'
schema = 'source'

pregled = []

for t in spark.catalog.listTables(f'{catalog}.{schema}'):
    if t.isTemporary or t.tableType not in ('MANAGED', 'EXTERNAL'):
        continue

    try:
        istorija = spark.sql(f'DESCRIBE HISTORY {catalog}.{schema}.{t.name}').collect()

        optimize = [r['timestamp'] for r in istorija if r['operation'] == 'OPTIMIZE']
        vacuum = [r['timestamp'] for r in istorija if r['operation'] == 'VACUUM END']

        pregled.append((
            t.name,
            len(optimize),
            max(optimize, default=None),
            len(vacuum),
            max(vacuum, default=None)
        ))
    except Exception as e:
        print(f'Greška na tabeli {t.name}: {e}')

kolone = '''
    tabela string,
    broj_optimize int,
    poslednji_optimize timestamp,
    broj_vacuum int,
    poslednji_vacuum timestamp
'''

spark.createDataFrame(pregled, kolone).display()