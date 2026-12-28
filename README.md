# formation_kestra

Projet d'apprentissage : une chaîne dlt, ClickHouse et dbt, orchestrée par Kestra.
Toutes les données sont fictives.

## Démarrer

Commandes à lancer depuis ce dossier :

1. Copier `.env.exemple` sous le nom `.env` et y mettre vos mots de passe
   (à faire une seule fois).
2. Démarrer : `docker compose up -d`
3. Ouvrir <http://localhost:8080> : la connexion est automatique.
4. Arrêter sans rien perdre : `docker compose stop`

`docker compose down -v` efface aussi les volumes, donc l'historique de Kestra.

## ClickHouse

- Page SQL : <http://localhost:8123/play> (sans mot de passe, accessible depuis ce poste seulement)
- Générer les données fictives : `docker compose run --rm generateur`

- Ajouter 10 000 nouvelles ventes au fichier : `docker compose run --rm generateur --en-plus 10000`

## dlt

- Lancer un script du dossier `dlt/` : `docker compose run --rm dlt nom_du_script.py`

## dbt

- Calculer et tester les modèles du dossier `dbt/models/` : `docker compose run --rm dbt build`

## Versions

| Outil | Version |
|---|---|
| Kestra | 2.0.17 |
| PostgreSQL | 18.7 |
| ClickHouse | 26.8.78.4 |
| Python (générateur, dlt et dbt) | 3.12.16 |
| dlt | 1.34.0 |
| dbt-core | 1.12.8 |
| dbt-clickhouse | 1.10.4 |
| nginx (connexion automatique) | 1.30.9 |

## Modifier un flux

Kestra charge les fichiers du dossier `flux/` nommés ainsi :
`main_<espace de noms>_<identifiant du flux>.yml`

Exemple : `main_formation_mon_flux.yml`

Kestra ne voit pas les changements faits depuis Windows. Après avoir enregistré
un fichier, signalez-le lui :

`docker compose exec kestra sh -c "touch /app/flux/*.yml"`

- Un flux modifié dans l'interface met à jour son fichier.
- Pour supprimer un flux, supprimez-le dans l'interface : son fichier disparaît aussi.
