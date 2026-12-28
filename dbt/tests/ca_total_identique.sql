SELECT
    m.total AS total_modele,
    s.total AS total_source
FROM (SELECT sum(chiffre_affaires) AS total FROM {{ ref('ca_par_jour') }}) AS m
CROSS JOIN (SELECT sum(montant) AS total FROM {{ source('brut', 'ventes') }}) AS s
WHERE m.total != s.total