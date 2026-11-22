# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# 1. Sistem beleži broj aktivnih korisnika tokom 12 uzastopnih sati. Potrebno je: Prikazati broj korisnika za peti sat. Prikazati broj korisnika za poslednja četiri sata. Izračunati ukupan broj aktivnih korisnika kroz svih 12 sati. Izračunati prosečan broj korisnika po satu. Pronaći sat sa najvećim brojem korisnika.
import numpy as np
korisnici = np.array([120, 135, 150, 180, 210, 250, 300, 280, 260, 220, 190, 160])

print(f'Peti sat: {korisnici[4]}')

print(f'Poslednja 4 sata: {korisnici[-4:]}')

print(f'Ukupno: {korisnici.sum()}')

print(f'Prosek po satu: {korisnici.mean()}')

sat = np.argmax(korisnici) + 1
print(f'Najvise korisnika u satu: {sat} ({korisnici.max()} korisnika)')

# COMMAND ----------

# 2. Sistem beleži CPU, RAM i disk usage za pet različitih servera. Redovi predstavljaju servere, a kolone CPU, RAM i disk usage. Potrebno je: Prikazati dimenzije matrice. Prikazati broj servera i broj metrika. Izračunati prosečnu vrednost svake metrike. Izračunati prosečnu potrošnju resursa za svaki server. Pronaći server sa najvećom prosečnom potrošnjom resursa.
# redovi = serveri, kolone = CPU, RAM, disk (primer podataka)
podaci = np.array([
    [45, 60, 70],
    [80, 75, 65],
    [30, 40, 55],
    [90, 85, 95],
    [50, 55, 60]
])
# 1. Dimenzije matrice
print(f'Dimenzije: {podaci.shape}')
# 2. Broj servera i broj metrika
broj_servera = podaci.shape[0]
broj_metrika = podaci.shape[1]
print(f'Broj servera: {broj_servera}')
print(f'Broj metrika: {broj_metrika}')
# 3. Prosek svake metrike (po kolonama)
print(f'Prosek CPU, RAM, disk: {podaci.mean(axis=0)}')
# 4. Prosek za svaki server (po redovima)
prosek_servera = podaci.mean(axis=1)
print(f'Prosek po serveru: {prosek_servera}')
# 5. Server sa najvećom prosečnom potrošnjom
server = np.argmax(prosek_servera) + 1
print(f'Najveca potrosnja: server {server} ({prosek_servera.max():.2f})')

# COMMAND ----------

# 3. Sistem beleži vreme izvršavanja 15 različitih procesa u sekundama. Potrebno je: Pronaći sve procese koji su trajali duže od 100 sekundi. Pronaći procese koji su trajali između 40 i 100 sekundi. Izbrojati procese koji su trajali kraće od 50 sekundi. Pronaći indekse procesa koji su trajali duže od 100 sekundi. Izračunati prosečno vreme izvršavanja svih procesa.

# vreme izvršavanja 15 procesa u sekundama
vreme = np.array([25, 120, 45, 90, 150, 60, 30, 110, 75, 200, 40, 55, 100, 85, 130])
# 1. Procesi duži od 100 s
print(f'Duzi od 100 s: {vreme[vreme > 100]}')
# 2. Procesi između 40 i 100 s
print(f'Izmedju 40 i 100 s: {vreme[(vreme >= 40) & (vreme <= 100)]}')
# 3. Broj procesa kraćih od 50 s
print(f'Krati od 50 s: {np.sum(vreme < 50)}')
# 4. Indeksi procesa dužih od 100 s
print(f'Indeksi: {np.where(vreme > 100)[0]}')
# 5. Prosečno vreme izvršavanja
print(f'Prosek: {vreme.mean():.2f} s')

# COMMAND ----------

# 4. Prodavnica beleži prihode od četiri različite kategorije proizvoda tokom šest meseci. Redovi predstavljaju kategorije proizvoda, a kolone mesece. Potrebno je: Izračunati ukupan prihod svake kategorije proizvoda. Izračunati ukupan prihod za svaki mesec. Pronaći kategoriju proizvoda sa najvećim ukupnim prihodom. Pronaći mesec sa najvećim ukupnim prihodom. Izračunati prosečan prihod po kategoriji proizvoda. Izračunati prosečan mesečni prihod svih kategorija.
# redovi = kategorije (4), kolone = meseci (6) (primer podataka)
prihodi = np.array([
    [1200, 1350, 1100, 1500, 1600, 1700],
    [ 800,  900,  950,  870, 1000, 1050],
    [2000, 2100, 1900, 2200, 2300, 2400],
    [ 500,  600,  550,  700,  650,  720]
])

# 1. Ukupan prihod svake kategorije:
po_kategoriji = prihodi.sum(axis=1)
print(f'Ukupan prihod po kategoriji: {po_kategoriji}')

# 2. Ukupan prihod za svaki mesec:
po_mesecu = prihodi.sum(axis=0)
print(f'Ukupan prihod po mesecu: {po_mesecu}')

# 3. Kategorija sa najvećim ukupnim prihodom:
kategorija = np.argmax(po_kategoriji) + 1
print(f'Najveci prihod: kategorija {kategorija} ({po_kategoriji.max()})')

# 4. Mesec sa najvećim ukupnim prihodom:
mesec = np.argmax(po_mesecu) + 1
print(f'Najveci prihod: mesec {mesec} ({po_mesecu.max()})')

# 5. Prosečan prihod po kategoriji:
print(f'Prosek po kategoriji: {prihodi.mean(axis=1)}')

# 6. Prosečan mesečni prihod svih kategorija:
print(f'Prosecan mesecni prihod: {po_mesecu.mean():.2f}')

# COMMAND ----------

# 5. Sistem beleži prosečne dnevne temperature tokom 15 dana. Neki podaci nedostaju ili nisu validni. Validna temperatura mora biti između -20 i 50 stepeni. Potrebno je: Identifikovati nedostajuće vrednosti. Identifikovati nevalidne temperature (vrednosti manje od -20 ili veće od 50). Pronaći indekse nevalidnih vrednosti. Izračunati broj nedostajućih i nevalidnih vrednosti. Izračunati procenat nevalidnih i nedostajućih zapisa zajedno. Kreirati novi niz koji sadrži samo validne temperature. Izračunati prosečnu temperaturu bez nedostajućih i nevalidnih vrednosti.
# 15 dana, np.nan = nedostaje (primer podataka)
temp = np.array([12.5, 15, np.nan, 18.2, -35, 22, 60, np.nan, 19, 14.5, 25, 80, np.nan, 17, 21])

# 1. Nedostajuće vrednosti
nedostaju = np.isnan(temp)
print(f'Nedostaju: {nedostaju}')
print(f'Indeksi nedostajucih: {np.where(nedostaju)[0]}')

# 2. Nevalidne temperature (manje od -20 ili veće od 50)
nevalidne = (temp < -20) | (temp > 50)
print(f'Nevalidne vrednosti: {temp[nevalidne]}')

# 3. Indeksi nevalidnih vrednosti
print(f'Indeksi nevalidnih: {np.where(nevalidne)[0]}')

# 4. Broj nedostajućih i nevalidnih
broj_nedostajucih = np.sum(nedostaju)
broj_nevalidnih = np.sum(nevalidne)
print(f'Nedostajucih: {broj_nedostajucih}, nevalidnih: {broj_nevalidnih}')

# 5. Procenat nevalidnih i nedostajućih zajedno
procenat = (broj_nedostajucih + broj_nevalidnih) / temp.size * 100
print(f'Procenat losih zapisa: {procenat}%')

# 6. Novi niz samo sa validnim temperaturama
validne = temp[(temp >= -20) & (temp <= 50)]
print(f'Validne temperature: {validne}')

# 7. Prosečna temperatura bez nedostajućih i nevalidnih
print(f'Prosecna temperatura: {validne.mean():.2f}')