# formation_kestra

Projet d'apprentissage : une chaîne dlt, ClickHouse et dbt, orchestrée par Kestra.
Toutes les données sont fictives.

**Pour tout faire de A à Z : [le mode d'emploi](MODE_EMPLOI.md).**

## Démarrer

Commandes à lancer depuis ce dossier :

1. Démarrer : `docker compose up -d` (le fichier `.env` est fourni).
2. Ouvrir <http://localhost:8080> : la connexion est automatique.
3. Arrêter sans rien perdre : `docker compose stop`

`docker compose down -v` efface aussi les volumes, donc l'historique de Kestra.

## Partir d'un projet vide (apprenant)

Le dépôt contient les exercices déjà faits. Pour les faire soi-même, après le `git clone` :

1. Démarrer Docker Desktop.
2. Double-cliquer sur `remettre_a_zero.bat`, puis taper `EFFACER`.
3. Lancer `docker compose up -d` et suivre le [mode d'emploi](MODE_EMPLOI.md).

Ce programme efface les flux, le script dlt, les modèles dbt, les CSV et le contenu des bases
PostgreSQL et ClickHouse **sur ce poste**. Le dépôt GitHub ne change pas.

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
