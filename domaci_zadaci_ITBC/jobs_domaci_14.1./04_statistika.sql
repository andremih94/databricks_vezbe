CREATE OR REPLACE TABLE workspace.jobs_domaci.statistika AS

SELECT
    grad,
    COUNT(*) AS broj_dostava,
    SUM(cena) AS ukupna_zarada,
    AVG(cena) AS prosecna_cena
FROM workspace.jobs_domaci.dostave
GROUP BY grad;