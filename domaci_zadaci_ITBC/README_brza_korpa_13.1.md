# BrzaKorpa: plan Medallion obrade podataka

Podaci idu ovim redom: izvorni fajlovi -> bronze -> silver -> gold.

## Bronze sloj

**Izvor:** dnevni CSV fajlovi o dostavama iz volume-a
`/Volumes/workspace/source/sirovi_fajlovi/dnevno/`

Podaci se učitavaju sirovi, bez čišćenja. Dodaju se dve kolone:
- `izvorni_fajl`: iz kog fajla je red došao
- `ucitano_u`: kada je red učitan

Ponovo učitan fajl ne sme da napravi duplikate.

## Silver sloj

Pravila čišćenja i transformacije:
1. Uklanjaju se duplikati.
2. Cena dostave (`delivery_fee`) ne sme biti negativna.
3. Vreme predaje ne sme biti pre vremena preuzimanja.
4. Vremena i iznosi pretvaraju se u odgovarajuće tipove podataka.
5. Dodaje se kolona `trajanje_min` (trajanje dostave u minutima).

Podaci se upisuju pomoću `MERGE` po `delivery_id`. Red se ažurira samo ako se promeni `delivery_fee` ili `order_value`.

## Gold sloj

### 1. gold.dostave_po_danu

- **Sadrži:** dan, broj dostava, ukupnu vrednost porudžbina, ukupnu cenu dostava
- **Poslovno pitanje:** Kako se broj dostava i vrednost porudžbina menjaju iz dana u dan?
- **Jedan red:** jedan dan
- **Zašto ova granularnost:** dovoljna je za praćenje dnevnog trenda, a tabela ostaje mala.
- **Agregiranje i povezivanje:** dani se mogu sabirati u nedelje i mesece. Preko datuma se može povezati sa kalendarom ili podacima o vremenskim prilikama. Iz nje se ne može videti učinak pojedine službe.

### 2. gold.dostave_po_regionu

- **Sadrži:** region, kurirsku službu, `broj_dostava`, `prosecno_trajanje_min`, `procenat_kasnih`
- **Poslovno pitanje:** Koja služba više kasni i da li je tako u svakom regionu?
- **Jedan red:** jedan region i jedna kurirska služba
- **Zašto ova granularnost:** omogućava poređenje službi unutar istog regiona, kao i poređenje regiona.
- **Agregiranje:** `broj_dostava` se može sabirati po regionu ili po službi. Prosek i procenat se ne smeju prosto uprosečiti, već se moraju ponderisati brojem dostava.
- **Povezivanje:** preko službe sa tabelom `kurirske_sluzbe`, a preko regiona sa drugim podacima po regionu. Nema datum, pa se ne može pratiti promena kroz vreme.
- **Izvor:** silver dostave, `zone_dostave` (region magacina preko `pickup_location_id`) i `kurirske_sluzbe` (obećano vreme). Dostava kasni ako traje duže od obećanog vremena.