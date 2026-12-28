{{ config(
    materialized='incremental',
    incremental_strategy='delete+insert',
    unique_key=['jour', 'magasin_id'],
    order_by=['jour', 'magasin_id']
) }}

SELECT
    toDate(assumeNotNull(date_vente)) AS jour,
    assumeNotNull(magasin_id) AS magasin_id,
    count() AS nb_ventes,
    sum(montant) AS chiffre_affaires
FROM {{ source('brut', 'ventes') }}
{% if is_incremental() %}
WHERE toDate(assumeNotNull(date_vente)) >= (SELECT max(jour) FROM {{ this }})
{% endif %}
GROUP BY jour, magasin_id