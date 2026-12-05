# Organizacija podataka u katalogu `workspace`
 
Podaci su organizovani po slojevima (medallion arhitektura): `raw` → `refined` → `modeled`.
 
## Šema `raw` (bronze sloj)
 
**Namena:** prihvat i čuvanje podataka onako kako su stigli iz izvora. Služi kao polazna tačka za ponovnu obradu i proveru porekla podataka.
 
**Očekivani podaci:**
- tabele učitane direktno iz fajlova (CSV, JSON, Parquet) ili izvornih sistema;
- izvorni nazivi kolona i minimalne ili nikakve transformacije;
- mogući duplikati, nedostajuće vrednosti, neujednačeni formati i pogrešni tipovi;
- eventualno tehničke kolone, npr. vreme učitavanja i naziv izvornog fajla.
 
## Šema `refined` (silver sloj)
 
**Namena:** očišćeni, provereni i standardizovani podaci spremni za dalju obradu.
 
**Očekivani podaci:**
- uklonjeni duplikati i obrađene nedostajuće ili neispravne vrednosti;
- ispravni tipovi podataka (datumi, brojevi, tekst);
- ujednačeni nazivi kolona i formati;
- po potrebi povezani ili obogaćeni podaci, još uvek na detaljnom nivou.
 
## Šema `modeled` (gold sloj)
 
**Namena:** podaci modelovani za analizu, izveštavanje i poslovne korisnike.
 
**Očekivani podaci:**
- tabele činjenica (fact) i dimenzija (dimension), npr. u zvezdastoj šemi;
- agregacije i ključni pokazatelji (KPI);
- tabele ili pogledi koje direktno koriste dashboard-i i izveštaji.
 
## Pomoćna šema `backup`
 
Sadrži volume `izvestaji` (`/Volumes/workspace/backup/izvestaji/`) za čuvanje izveštaja i dokumentacije.
