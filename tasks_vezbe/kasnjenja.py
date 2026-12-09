# Databricks notebook source
# MAGIC %sql
# MAGIC -- kasnjenja
# MAGIC CREATE OR REPLACE TABLE workspace.modeled.kasnjenja AS
# MAGIC SELECT z.region,
# MAGIC        coalesce(k.naziv, 'Nepoznata') AS sluzba,
# MAGIC        count(*) AS broj_dostava,
# MAGIC        round(100 * avg(CASE WHEN d.trajanje_min > k.obecano_vreme_min THEN 1 ELSE 0 END), 1) AS procenat_kasnih
# MAGIC FROM workspace.refined.dostave d
# MAGIC LEFT JOIN workspace.refined.zone_dostave z ON d.pickup_location_id = z.location_id
# MAGIC LEFT JOIN workspace.refined.kurirske_sluzbe k ON d.courier_id = k.courier_id
# MAGIC GROUP BY z.region, k.naziv;