# Databricks notebook source
spark.sql("""
CREATE SCHEMA IF NOT EXISTS workspace.jobs_domaci
""")

print("Šema je uspešno pripremljena.")