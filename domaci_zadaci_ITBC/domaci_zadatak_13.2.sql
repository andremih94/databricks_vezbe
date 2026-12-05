SELECT table_schema, table_name, table_type
FROM workspace.information_schema.tables
WHERE table_schema IN ('raw', 'refined', 'modeled')
ORDER BY table_schema, table_name;
-- Za svaku tabelu iz šeme refined prikažite: broj redova:
SELECT 'dostave' AS tabela, COUNT(*) AS broj_redova FROM workspace.refined.dostave
UNION ALL
SELECT 'kurirske_sluzbe' AS tabela, COUNT(*) FROM workspace.refined.kurirske_sluzbe
UNION ALL
SELECT 'zone_dostave'AS tabela, COUNT(*) FROM workspace.refined.zone_dostave;
-- Za svaku tabelu iz šeme refined prikažite: broj kolona:
SELECT table_name, COUNT(*) AS broj_kolona
FROM workspace.information_schema.columns
WHERE table_schema = 'refined'
GROUP BY table_name
ORDER BY table_name;
-- Za svaku tabelu iz šeme refined prikažite: nazive i tipove kolona:
SELECT table_name, column_name, full_data_type
FROM workspace.information_schema.columns
WHERE table_schema = 'refined'
ORDER BY table_name, ordinal_position;

-- 2. Analiza kvaliteta podataka:
-- 1.Pronađite koliko dostava nema vrednost u svakoj od kolona.
SELECT
  COUNT(*) - COUNT(delivery_id) AS delivery_id,
  COUNT(*) - COUNT(courier_id) AS courier_id,
  COUNT(*) - COUNT(pickup_datetime) AS pickup_datetime,
  COUNT(*) - COUNT(dropoff_datetime) AS dropoff_datetime,
  COUNT(*) - COUNT(package_count) AS package_count,
  COUNT(*) - COUNT(delivery_distance) AS delivery_distance,
  COUNT(*) - COUNT(pickup_location_id) AS pickup_location_id,
  COUNT(*) - COUNT(dropoff_location_id) AS dropoff_location_id,
  COUNT(*) - COUNT(payment_type) AS payment_type,
  COUNT(*) - COUNT(delivery_fee) AS delivery_fee,
  COUNT(*) - COUNT(handling_fee) AS handling_fee,
  COUNT(*) - COUNT(extra_fee) AS extra_fee,
  COUNT(*) - COUNT(order_value) AS order_value,
  COUNT(*) - COUNT(_rescued_data) AS _rescued_data,
  COUNT(*) - COUNT(izvorni_fajl) AS izvorni_fajl
FROM workspace.raw.dostave;

-- 2. Za svaku numeričku kolonu izračunajte minimalnu, maksimalnu i prosečnu vrednost:
SELECT 'package_count' AS kolona,
       MIN(replace(package_count, ',', '.')::DOUBLE) AS minimum,
       MAX(replace(package_count, ',', '.')::DOUBLE) AS maksimum,
       AVG(replace(package_count, ',', '.')::DOUBLE) AS prosek
FROM workspace.raw.dostave
UNION ALL
SELECT 'delivery_distance', MIN(replace(delivery_distance, ',', '.')::DOUBLE), MAX(replace(delivery_distance, ',', '.')::DOUBLE), AVG(replace(delivery_distance, ',', '.')::DOUBLE) FROM workspace.raw.dostave
UNION ALL
SELECT 'delivery_fee', MIN(replace(delivery_fee, ',', '.')::DOUBLE), MAX(replace(delivery_fee, ',', '.')::DOUBLE), AVG(replace(delivery_fee, ',', '.')::DOUBLE) FROM workspace.raw.dostave
UNION ALL
SELECT 'handling_fee', MIN(replace(handling_fee, ',', '.')::DOUBLE), MAX(replace(handling_fee, ',', '.')::DOUBLE), AVG(replace(handling_fee, ',', '.')::DOUBLE) FROM workspace.raw.dostave
UNION ALL
SELECT 'extra_fee', MIN(replace(extra_fee, ',', '.')::DOUBLE), MAX(replace(extra_fee, ',', '.')::DOUBLE), AVG(replace(extra_fee, ',', '.')::DOUBLE) FROM workspace.raw.dostave
UNION ALL
SELECT 'order_value', MIN(replace(order_value, ',', '.')::DOUBLE), MAX(replace(order_value, ',', '.')::DOUBLE), AVG(replace(order_value, ',', '.')::DOUBLE) FROM workspace.raw.dostave;

-- 3. Pronađite sve redove u kojima je package_count NULL:
SELECT *
FROM workspace.raw.dostave
WHERE package_count IS NULL;

-- 4. Ispitajte da li postoje neočekivane vrednosti u kolonama koje predstavljaju status dostave:

-- U tabeli ne postoji kolona sa statusom dostave, ali treba sagledati nelogicnosti sa vremenom preuzimanja iz restorana i vremenom same dostave musteriji. Cesto mogu doci neke nelogicnosti, ukrstanje vremena, itd.

DESCRIBE TABLE workspace.raw.dostave;

SELECT
  CASE
    WHEN pickup_datetime IS NULL THEN 'nema vreme preuzimanja'
    WHEN dropoff_datetime IS NULL THEN 'nema vreme dostave'
    WHEN dropoff_datetime::TIMESTAMP < pickup_datetime::TIMESTAMP THEN 'dostavljeno pre preuzimanja'
    WHEN dropoff_datetime::TIMESTAMP = pickup_datetime::TIMESTAMP THEN 'trajanje 0'
    ELSE 'ispravno'
  END AS status_provera,
  COUNT(*) AS broj
FROM workspace.raw.dostave
GROUP BY ALL
ORDER BY broj DESC;
-- Od 90115 dostava, 447 (oko 0,5%) ima dropoff_datetime pre pickup_datetime,
-- što je logički nemoguće i ukazuje na grešku u podacima.
-- Nema dostava bez vremena preuzimanja ili dostave, niti sa trajanjem 0.