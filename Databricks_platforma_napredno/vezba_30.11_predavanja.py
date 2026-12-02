# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %sql
# MAGIC SELECT COUNT(*) AS broj_zona, region
# MAGIC FROM workspace.source.zone_dostave_v2
# MAGIC GROUP BY region;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT COUNT(*) AS broj_dostava, payment_type
# MAGIC FROM workspace.source.dostave
# MAGIC GROUP BY payment_type
# MAGIC ORDER BY payment_type DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT delivery_id, delivery_distance
# MAGIC FROM workspace.source.dostave
# MAGIC ORDER BY delivery_distance DESC
# MAGIC LIMIT 1;