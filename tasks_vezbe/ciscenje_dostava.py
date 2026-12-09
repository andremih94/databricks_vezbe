# Databricks notebook source
# MAGIC %sql
# MAGIC -- ciscenje dostava
# MAGIC CREATE OR REPLACE TABLE workspace.refined.dostave AS
# MAGIC SELECT DISTINCT
# MAGIC   delivery_id, courier_id, pickup_datetime, dropoff_datetime, package_count,
# MAGIC   CAST(replace(delivery_fee, ',', '.') AS DOUBLE) AS delivery_fee,
# MAGIC   CAST(delivery_distance AS DOUBLE) AS delivery_distance, pickup_location_id, dropoff_location_id,
# MAGIC   payment_type, handling_fee, extra_fee, order_value,
# MAGIC   (unix_timestamp(dropoff_datetime) - unix_timestamp(pickup_datetime)) / 60 AS trajanje_min
# MAGIC FROM workspace.raw.dostave
# MAGIC WHERE (package_count IS NULL OR CAST(package_count AS DOUBLE) > 0)
# MAGIC   AND CAST(replace(delivery_fee, ',', '.') AS DOUBLE) >= 0
# MAGIC   AND CAST(delivery_distance AS DOUBLE) > 0 AND CAST(delivery_distance AS DOUBLE) <= 100
# MAGIC   AND dropoff_datetime > pickup_datetime;