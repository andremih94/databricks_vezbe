# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# 1. Informacije o svemirskoj stanici Napisati funkciju get_space_station() -> dict koja preko Open Notify API-ja (http://api.open-notify.org/iss-now.json) preuzima trenutnu poziciju Međunarodne svemirske stanice (ISS) i vraća rečnik koji sadrži: geografsku širinu (latitude), geografsku dužinu (longitude)
import requests
from datetime import datetime

def get_space_station() -> dict:

    url = 'http://api.open-notify.org/iss-now.json'
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    return {
        'latitude': float(data['iss_position']['latitude']),
        'longitude': float(data['iss_position']['longitude']),
        'time': datetime.fromtimestamp(data['timestamp']).strftime('%d.%m.%Y. %H:%M:%S')
    }
    
print(get_space_station())

# COMMAND ----------

# 2. Pretraga univerziteta Napisati funkciju get_universities(country: str) -> list koja preko Hipolabs API-ja (http://universities.hipolabs.com/search) preuzima univerzitete iz zadate države i vraća listu njihovih naziva. Koristiti params={'country': country} za prosleđivanje naziva države API-ju.
def get_universities(country: str) -> list:
    names = []
    params = {'country': country }
    data = requests.get('http://universities.hipolabs.com/search', params=params).json()
    for university in data:
        names.append(university['name'])
    return names

print(get_universities('Serbia'))

# COMMAND ----------

# 3. Informacije o kursu valuta Napisati funkciju get_exchange_rate(base: str, target: str) -> float koja preko Frankfurter API-ja (https://api.frankfurter.dev/v1/latest) preuzima kurs između dve valute. Funkcija treba da vrati koliko jedinica ciljne valute (target) se dobija za jednu jedinicu početne valute (base). Input: get_exchange_rate("EUR", "RSD") Output: 117.2
def get_exchange_rate(base: str, target: str) -> float:
    url = 'https://api.frankfurter.dev/v2/rates'
    params = {
        'base': base,
        'quotes': target
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()[0]['rate']

print(get_exchange_rate('EUR', 'RSD'))