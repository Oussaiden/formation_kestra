SELECT jour, magasin_id
FROM {{ ref('ca_par_jour') }}
GROUP BY jour, magasin_id
HAVING count() > 1