# Databricks notebook source
# spoljni izvor
import random, time

time.sleep(5)
if random.random() < 0.5:
    raise Exception("Izvor nije odgovorio")
print("Izvor je odgovorio")