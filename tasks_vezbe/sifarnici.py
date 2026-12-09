# Databricks notebook source
# MAGIC %sql
# MAGIC -- sifarnici
# MAGIC CREATE OR REPLACE TABLE workspace.refined.zone_dostave AS
# MAGIC SELECT location_id, region, zone FROM workspace.raw.zone_dostave
# MAGIC UNION ALL
# MAGIC SELECT location_id, region, zone FROM workspace.raw.zone_dostave_dodatak;
# MAGIC
# MAGIC CREATE OR REPLACE TABLE workspace.refined.kurirske_sluzbe AS
# MAGIC SELECT courier_id, naziv, obecano_vreme_min FROM workspace.raw.kurirske_sluzbe;