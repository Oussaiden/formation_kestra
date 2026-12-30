# Mode d'emploi de la formation Kestra

De A à Z : on part de fichiers CSV, on les charge dans une base d'analyse, on calcule un
chiffre d'affaires, et on apprend à piloter le tout avec Kestra.

Toutes les données sont fictives.

## Sommaire

1. [Le trajet des données](#1-le-trajet-des-données)
2. [Installer et démarrer](#2-installer-et-démarrer)
3. [Créer les fichiers CSV](#3-créer-les-fichiers-csv)
4. [Kestra : les bases](#4-kestra--les-bases)
5. [ClickHouse : lire et charger les CSV](#5-clickhouse--lire-et-charger-les-csv)
6. [dlt : charger seulement les nouveautés](#6-dlt--charger-seulement-les-nouveautés)
7. [dbt : calculer et tester](#7-dbt--calculer-et-tester)
8. [Kestra : tout enchaîner](#8-kestra--tout-enchaîner)
9. [Refaire tourner la chaîne](#9-refaire-tourner-la-chaîne)
10. [Recommencer à zéro](#10-recommencer-à-zéro)
11. [En cas de problème](#11-en-cas-de-problème)
12. [Petit lexique](#12-petit-lexique)

---

## 1. Le trajet des données

```text
générateur Python        dlt                    dbt
       |                  |                      |
       v                  v                      v
  ventes.csv  ---->  brut.ventes  ---->  analyse.ca_par_jour
 (ton dossier)       (ClickHouse)           (ClickHouse)

Kestra : lance les traitements à l'heure voulue, réessaie, alerte
```

| Outil | Son rôle | Dans Talend, ce serait |
|---|---|---|
| Kestra | Planifier, enchaîner, réessayer, alerter | Le planificateur et les jobs qui en lancent d'autres |
| dlt | Copier les données d'un endroit à un autre | `tFileInputDelimited` vers `tDBOutput` |
| ClickHouse | Stocker et interroger de gros volumes | La base de destination |
| dbt | Calculer et tester en SQL | `tMap`, `tAggregateRow` et les contrôles |

Aux étapes 3 à 7, chaque outil se lance à la main. À l'étape 8, un seul flux Kestra enchaîne
dlt puis dbt tout seul.

## 2. Installer et démarrer

**Il faut** : Docker Desktop (démarré), Git et un éditeur comme VS Code. Rien d'autre à
installer : tous les outils tournent dans Docker.

**A.** Récupère le projet (seulement si tu ne l'as pas déjà) :

```powershell
git clone https://github.com/Oussaiden/formation_kestra.git
```

**B.** Place-toi dans le dossier. **Toutes les commandes de ce document se lancent d'ici** :

```powershell
cd formation_kestra
```

**C.** Pour faire les exercices toi-même, vide d'abord le projet. Le dépôt contient en effet
les exercices déjà faits. Docker Desktop étant démarré, double-clique sur
`remettre_a_zero.bat` et tape `EFFACER`.

Ce programme efface, **sur ton poste seulement** : les flux, le script dlt, les modèles et
tests dbt, les CSV, et le contenu des bases PostgreSQL et ClickHouse. Le dépôt GitHub ne
change pas. Pour voir le projet terminé, saute cette étape.

**D.** Démarre, toujours depuis PowerShell :

```powershell
docker compose up -d
```

`-d` veut dire « en arrière-plan ». La première fois, Docker télécharge les outils : cela
prend plusieurs minutes. Attends ensuite environ une minute que Kestra démarre.

**E.** Ouvre les deux pages. Il n'y a ni identifiant ni mot de passe à saisir :

| Page | Adresse |
|---|---|
| Kestra | <http://localhost:8080> |
| ClickHouse (page SQL) | <http://localhost:8123/play> |

Dans la page de ClickHouse, laisse les cases `user` et `password` vides.

**F.** Pour arrêter sans rien perdre :

```powershell
docker compose stop
```

### Les dossiers

| Dossier ou fichier | Contenu |
|---|---|
| `donnees/generer.py` | Le programme qui crée les CSV |
| `donnees/sortie/` | Les CSV créés (jamais envoyés dans Git) |
| `flux/` | Les flux Kestra |
| `dlt/` | Le script de chargement |
| `dbt/models/` et `dbt/tests/` | Les calculs et leurs tests |
| `docker-compose.yml` | La liste des outils et leurs réglages |

Si tu as vidé le projet, tu vas recréer les flux, le script et les modèles : leur code complet
est dans ce document. Sinon, ils sont déjà en place.

## 3. Créer les fichiers CSV

**La notion.** Un CSV (« comma-separated values », valeurs séparées par des virgules) est un
fichier texte : une ligne par enregistrement, la première donnant le nom des colonnes.

**A.** Lance le générateur :

```powershell
docker compose run --rm generateur
```

`run` lance un conteneur pour une seule tâche ; `--rm` le supprime à la fin. Compte environ
20 secondes. Dernière ligne attendue :

```text
Terminé : 50 magasins, 1000 produits, 5000000 ventes.
```

**B.** Regarde dans `donnees/sortie` :

| Fichier | Lignes | Colonnes |
|---|---|---|
| `magasins.csv` | 50 | `magasin_id`, `nom`, `ville` |
| `produits.csv` | 1 000 | `produit_id`, `nom`, `categorie`, `prix_unitaire` |
| `ventes.csv` | 5 000 000 | `vente_id`, `date_vente`, `magasin_id`, `produit_id`, `quantite`, `montant` |

Le début de `ventes.csv` :

```text
vente_id,date_vente,magasin_id,produit_id,quantite,montant
1,2025-01-01 00:00:00,37,871,3,55800
2,2025-01-01 00:00:12,43,605,2,1300
```

- Les montants sont en francs Pacifique, sans centimes.
- Les ventes vont du 1er janvier 2025 au 27 décembre 2026.
- `ventes.csv` pèse environ 200 Mo : ne l'ouvre pas dans VS Code ni dans Excel.
- Relancer le générateur redonne **exactement** les mêmes fichiers.

Seul `ventes.csv` est utilisé pour l'instant. `magasins.csv` et `produits.csv` serviront à
afficher des noms à la place des numéros.

## 4. Kestra : les bases

**La notion.** Un **flux** est une liste de tâches écrite en YAML (un format texte où les
décalages d'espaces comptent). C'est l'équivalent d'un job Talend.

**Créer un flux** : page **Flows**, bouton **+ Créer**, colle le code, vérifie la coche
**Valide**, puis **Enregistrer** et **Exécuter**. Le résultat se lit dans **Fichiers journaux**.
Kestra écrit lui-même le fichier dans le dossier `flux/`.

### 4.1 Un premier flux

```yaml
id: mon_flux
namespace: formation

labels:
  projet: Exercice 1

tasks:
  - id: affiche_message
    type: io.kestra.plugin.core.log.Log
    message: Bonjour, c'est mon premier flux!
```

- `id` : le nom du flux. `namespace` : l'espace de noms, une sorte de dossier.
- `labels` : des étiquettes, pour s'y retrouver.
- `type` : le composant utilisé, ici `Log`, qui affiche un message (comme `tLogRow`).

### 4.2 Une date en entrée, une valeur transmise

```yaml
id: flux_date
namespace: formation

labels:
  projet: Exercice 2

inputs:
  - id: date_vente
    type: DATE

tasks:
  - id: preparer
    type: io.kestra.plugin.core.output.OutputValues
    values:
      nom_fichier: "ventes_{{ inputs.date_vente }}.csv"

  - id: afficher
    type: io.kestra.plugin.core.log.Log
    message: "Date : {{ inputs.date_vente }}, fichier : {{ outputs.preparer.values.nom_fichier }}"
```

- `inputs` : ce que Kestra demande au lancement (comme une variable de contexte).
- `{{ inputs.date_vente }}` : la valeur saisie.
- `{{ outputs.preparer.values.nom_fichier }}` : le résultat de la tâche `preparer`.

### 4.3 Chaque nuit à 2 h, et rattraper des jours manqués

```yaml
id: flux_date_cron
namespace: formation

labels:
  projet: Exercice 3

inputs:
  - id: date_vente
    type: DATE
    required: false

tasks:
  - id: preparer
    type: io.kestra.plugin.core.output.OutputValues
    values:
      nom_fichier: "ventes_{{ inputs.date_vente }}.csv"

  - id: afficher
    type: io.kestra.plugin.core.log.Log
    message: "Date : {{ inputs.date_vente }}, fichier : {{ outputs.preparer.values.nom_fichier }}"

triggers:
  - id: chaque_nuit
    type: io.kestra.plugin.core.trigger.Schedule
    cron: "0 2 * * *"
    timezone: Pacific/Noumea
    inputs:
      date_vente: "{{ trigger.date | dateAdd(-1, 'DAYS') | date('yyyy-MM-dd') }}"
```

- `cron: "0 2 * * *"` : minute 0, heure 2, tous les jours. Pour midi et 21 h : `"0 12,21 * * *"`.
- `trigger.date` moins un jour : la nuit du 28 traite les ventes du 27.
- `required: false` : indispensable pour pouvoir lancer un rattrapage.

**Rattraper des nuits manquées** (« backfill ») :

1. Onglet **Déclencheurs**, puis **Backfill d'exécutions** sur la ligne `chaque_nuit`.
2. **Date de début** : le premier jour voulu, à `00:00:00`.
3. **Date de fin** : laisse vide pour aller jusqu'à maintenant.
4. `date_vente` : laisse vide, sinon tous les jours auront la même date.
5. **Exécuter le backfill**.

Kestra rejoue toutes les nuits de la période, même celles qui avaient réussi.

### 4.4 Une panne, trois nouvelles tentatives, une alerte

```yaml
id: flux_panne
namespace: formation

labels:
  projet: Exercice 4

tasks:
  - id: charger_ventes
    type: io.kestra.plugin.core.execution.Fail
    errorMessage: "La base des ventes ne répond pas"
    retry:
      type: constant
      interval: PT5S
      maxAttempts: 4

  - id: suite
    type: io.kestra.plugin.core.log.Log
    message: "Ventes chargées, je continue"

errors:
  - id: alerte
    type: io.kestra.plugin.core.log.Log
    level: ERROR
    message: "ALERTE : le flux {{ flow.id }} a échoué sur la tâche {{ tasksWithState('FAILED')[0]['taskId'] }}"
```

- `Fail` : échoue exprès, comme `tDie`.
- `retry` : réessaie tout seul. `maxAttempts: 4` compte le premier essai, donc 1 + 3.
- `interval: PT5S` : 5 secondes d'attente (`PT5M` ferait 5 minutes).
- `errors` : ne s'exécute que si le flux échoue, comme `OnSubjobError`.

Résultat normal : quatre erreurs, le flux en rouge, puis une seule ligne `ALERTE`.

## 5. ClickHouse : lire et charger les CSV

**La notion.** ClickHouse range les données colonne par colonne. Pour additionner des
montants, il ne lit que la colonne `montant` : c'est ce qui le rend rapide.

Tout se passe dans <http://localhost:8123/play>. Lance les requêtes **une par une**.

### 5.1 Lire le CSV sans le charger

```sql
SELECT *
FROM file('donnees/ventes.csv', 'CSVWithNames')
LIMIT 10
```

### 5.2 Créer une table rangée par date, et charger le CSV

```sql
CREATE TABLE ventes_par_date
(
    vente_id    UInt64,
    date_vente  DateTime,
    magasin_id  UInt16,
    produit_id  UInt16,
    quantite    UInt8,
    montant     UInt32
)
ENGINE = MergeTree
ORDER BY (date_vente, vente_id)
```

```sql
INSERT INTO ventes_par_date
SELECT *
FROM file('donnees/ventes.csv', 'CSVWithNames')
```

Lance ce chargement **une seule fois** : ClickHouse n'empêche pas les doublons.

### 5.3 La même table, rangée par magasin

```sql
CREATE TABLE ventes_par_magasin
(
    vente_id    UInt64,
    date_vente  DateTime,
    magasin_id  UInt16,
    produit_id  UInt16,
    quantite    UInt8,
    montant     UInt32
)
ENGINE = MergeTree
ORDER BY (magasin_id, date_vente)
```

```sql
INSERT INTO ventes_par_magasin
SELECT *
FROM ventes_par_date
```

Vérifie que les deux tables ont bien 5 000 000 de lignes :

```sql
SELECT
    (SELECT count() FROM ventes_par_date) AS par_date,
    (SELECT count() FROM ventes_par_magasin) AS par_magasin
```

### 5.4 Comparer

Lance chaque requête sur les deux tables, et regarde `Read ... rows` en haut à droite.

```sql
SELECT count() AS nb_ventes, sum(montant) AS total
FROM ventes_par_magasin
WHERE magasin_id = 12
```

```sql
SELECT count() AS nb_ventes, sum(montant) AS total
FROM ventes_par_date
WHERE date_vente >= '2026-12-01'
  AND date_vente < '2026-12-02'
```

| Lignes lues (ordre de grandeur) | Rangée par date | Rangée par magasin |
|---|---|---|
| Un magasin (141 936 ventes) | 5 000 000 | **170 000** |
| Une journée (6 887 ventes) | **16 000** | 920 000 |

**À retenir** : on choisit `ORDER BY` selon les filtres les plus fréquents.

### 5.5 La clé primaire n'empêche pas les doublons

```sql
CREATE TABLE test_doublons
(
    vente_id  UInt64,
    montant   UInt32
)
ENGINE = MergeTree
PRIMARY KEY vente_id
ORDER BY vente_id
```

Lance celle-ci **deux fois** :

```sql
INSERT INTO test_doublons VALUES (1, 500)
```

```sql
SELECT *
FROM test_doublons
```

Deux lignes identiques, sans aucune erreur. La clé primaire sert à retrouver vite les
lignes, pas à les contrôler.

## 6. dlt : charger seulement les nouveautés

**La notion.** dlt (« data load tool », outil de chargement de données) retient le dernier
`vente_id` chargé. Au lancement suivant, il ne prend que les numéros plus grands.

Dans VS Code, crée le fichier `dlt/charger_ventes.py` :

```python
import dlt
import pyarrow as pa
from pyarrow import csv


@dlt.resource(name="ventes", write_disposition="append", primary_key="vente_id")
def lire_ventes(memoire=dlt.sources.incremental("vente_id", initial_value=0)):
    for lot in csv.open_csv("/donnees/ventes.csv"):
        yield pa.Table.from_batches([lot])


chargement = dlt.pipeline(
    pipeline_name="charger_ventes",
    destination="clickhouse",
    dataset_name="brut",
)

print(chargement.run(lire_ventes()))
print("Lignes chargées :", chargement.last_trace.last_normalize_info.row_counts.get("ventes", 0))
```

- `/donnees/ventes.csv` : ton dossier `donnees/sortie`, vu depuis le conteneur.
- `append` : ajoute à la suite. `incremental` : la mémoire.
- `dataset_name="brut"` : la base ClickHouse de destination, créée automatiquement.

**A.** Charge le CSV :

```powershell
docker compose run --rm dlt charger_ventes.py
```

La première fois, Docker prépare l'image. Dernière ligne attendue :
`Lignes chargées : 5000000`. Un message `WARNING` sur les colonnes est sans gravité.

**B.** Relance la même commande : `Lignes chargées : 0`.

**C.** Ajoute 10 000 ventes au CSV, puis relance le chargement :

```powershell
docker compose run --rm generateur --en-plus 10000
```

```powershell
docker compose run --rm dlt charger_ventes.py
```

Résultat : `Lignes chargées : 10000`.

**D.** Vérifie qu'il n'y a pas de doublon. Les deux nombres doivent être égaux :

```sql
SELECT
    count() AS nb_lignes,
    uniqExact(vente_id) AS nb_ventes_differentes
FROM brut.ventes
```

**La limite** : une ancienne vente corrigée ou supprimée dans le CSV n'est pas détectée. Pour
les corrections, il faut suivre une date de modification et remplacer les lignes (`merge`).

## 7. dbt : calculer et tester

**La notion.** dbt transforme des requêtes SQL en tables, puis vérifie le résultat. Un test
est une requête qui cherche des erreurs : zéro ligne trouvée veut dire « réussi ».

Dans VS Code, crée les dossiers `models` et `tests` dans `dbt`, puis les cinq fichiers suivants.

`dbt/models/sources.yml` : d'où viennent les données.

```yaml
sources:
  - name: brut
    schema: brut
    tables:
      - name: ventes
```

`dbt/models/ca_par_jour.sql` : le chiffre d'affaires par jour et par magasin.

```sql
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
```

- `assumeNotNull` : indique à ClickHouse que la colonne n'est jamais vide.
- `incremental` : au premier lancement, dbt calcule tout ; ensuite, seulement les derniers jours.
- `delete+insert` : remplace les jours recalculés au lieu de les empiler.
- `>=` : recalcule aussi le dernier jour connu, souvent incomplet.

`dbt/models/ca_par_jour.yml` : aucune date ni aucun magasin vide.

```yaml
models:
  - name: ca_par_jour
    columns:
      - name: jour
        data_tests:
          - not_null
      - name: magasin_id
        data_tests:
          - not_null
```

`dbt/tests/ca_sans_doublon.sql` : un magasin n'apparaît qu'une fois par jour.

```sql
SELECT jour, magasin_id
FROM {{ ref('ca_par_jour') }}
GROUP BY jour, magasin_id
HAVING count() > 1
```

`dbt/tests/ca_total_identique.sql` : aucune vente perdue ni comptée deux fois.

```sql
SELECT
    m.total AS total_modele,
    s.total AS total_source
FROM (SELECT sum(chiffre_affaires) AS total FROM {{ ref('ca_par_jour') }}) AS m
CROSS JOIN (SELECT sum(montant) AS total FROM {{ source('brut', 'ventes') }}) AS s
WHERE m.total != s.total
```

**A.** Calcule et teste :

```powershell
docker compose run --rm dbt build
```

La dernière ligne doit commencer par `Done. PASS=5 WARN=0 ERROR=0` : 1 table et 4 tests.

**B.** Vérifie :

```sql
SELECT
    count() AS nb_lignes,
    sum(nb_ventes) AS nb_ventes,
    sum(chiffre_affaires) AS total
FROM analyse.ca_par_jour
```

| Ventes dans le CSV | nb_lignes | nb_ventes | total |
|---|---|---|---|
| 5 010 000 (étape 6 faite une fois) | 36400 | 5010000 | 98776788250 |
| 5 020 000 (après `--en-plus 20000`) | 36450 | 5020000 | 98976115400 |

**La limite** : une vente ajoutée en retard sur un jour ancien n'est pas recalculée. Le test
`ca_total_identique` échoue alors ; pour tout recalculer :

```powershell
docker compose run --rm dbt build --full-refresh
```

## 8. Kestra : tout enchaîner

**La notion.** Un seul flux lance dlt, **puis** dbt. Si dlt échoue, dbt ne part pas. C'est le job
principal Talend, avec ses `tRunJob` reliés par `OnSubjobOk`.

Fais d'abord les étapes 6 et 7 : elles préparent les images que Kestra va utiliser.

**A.** Dans Kestra, crée ce flux :

```yaml
id: chaine_ventes
namespace: formation

labels:
  projet: Exercice 8

tasks:
  - id: charger_dlt
    type: io.kestra.plugin.docker.Run
    containerImage: formation-dlt:1.34.0
    pullPolicy: NEVER
    networkMode: formation_kestra_default
    volumes:
      - "{{ envs.dossier }}/dlt:/projet"
      - "{{ envs.dossier }}/donnees/sortie:/donnees:ro"
    commands:
      - /projet/charger_ventes.py
    retry:
      type: constant
      interval: PT5S
      maxAttempts: 4

  - id: calculer_dbt
    type: io.kestra.plugin.docker.Run
    containerImage: formation-dbt:1.12.8
    pullPolicy: NEVER
    networkMode: formation_kestra_default
    volumes:
      - "{{ envs.dossier }}/dbt:/projet"
    commands:
      - build
    retry:
      type: constant
      interval: PT5S
      maxAttempts: 4

errors:
  - id: alerte
    type: io.kestra.plugin.core.log.Log
    level: ERROR
    message: "ALERTE : le flux {{ flow.id }} a échoué sur la tâche {{ tasksWithState('FAILED')[0]['taskId'] }}"

triggers:
  - id: chaque_nuit
    type: io.kestra.plugin.core.trigger.Schedule
    cron: "0 2 * * *"
    timezone: Pacific/Noumea
```

- `docker.Run` : lance un conteneur, comme `docker compose run`.
- `pullPolicy: NEVER` : utilise l'image du poste, sans la chercher sur Internet.
- `networkMode` : le réseau Docker où se trouve ClickHouse.
- `volumes` : partage les dossiers avec le conteneur. `envs.dossier` est le dossier du projet,
  `:ro` veut dire « lecture seule ».
- `retry`, `errors` et `triggers` : vus aux étapes 4.3 et 4.4.

**B.** **Enregistrer**, puis **Exécuter**. Compte 10 à 20 secondes. Dans **Fichiers journaux** :

```text
Lignes chargées : 0
Done. PASS=5 WARN=0 ERROR=0
```

Le `0` est normal si toutes les ventes sont déjà chargées.

**C.** Provoque une vraie panne, en arrêtant ClickHouse :

```powershell
docker compose stop clickhouse
```

Exécute le flux. Après environ 45 secondes et quatre essais, il finit en échec, dbt n'est pas
lancé, et tu lis :

```text
ALERTE : le flux chaine_ventes a échoué sur la tâche charger_dlt
```

**D.** Répare, puis exécute à nouveau le flux :

```powershell
docker compose start clickhouse
```

Il réussit, sans doublon : dlt sait ce qu'il a déjà chargé, et dbt remplace les jours recalculés.

Le flux part ensuite tout seul chaque nuit à 2 h, si le poste et Docker sont allumés.

## 9. Refaire tourner la chaîne

Kestra le fait chaque nuit. À la main, ce sont trois commandes, dans cet ordre :

```powershell
docker compose run --rm generateur --en-plus 20000
```

```powershell
docker compose run --rm dlt charger_ventes.py
```

```powershell
docker compose run --rm dbt build
```

`--en-plus` donne le nombre **total** de ventes ajoutées aux 5 millions de départ. Augmente-le
à chaque fois, de 10 000 en 10 000 : 20000, puis 30000, puis 40000.

## 10. Recommencer à zéro

**Tout remettre à vide, exercices compris** : double-clique sur `remettre_a_zero.bat` et tape
`EFFACER`. C'est définitif sur ton poste.

**Seulement les données**, sans toucher à Kestra. Dans la page SQL, une par une :

```sql
DROP TABLE IF EXISTS ventes_par_date
```

```sql
DROP TABLE IF EXISTS ventes_par_magasin
```

```sql
DROP TABLE IF EXISTS test_doublons
```

```sql
DROP DATABASE IF EXISTS analyse
```

```sql
DROP DATABASE IF EXISTS brut
```

La mémoire de dlt est rangée dans `brut` : elle est donc effacée aussi. Reprends ensuite à
l'étape 3.

**Toutes les bases, y compris l'historique de Kestra**, en gardant tes fichiers. C'est définitif :

```powershell
docker compose down -v
```

Les CSV, les flux, le script et les modèles restent, car ils sont dans ton dossier.

## 11. En cas de problème

| Ce que tu vois | Ce qu'il faut faire |
|---|---|
| `no configuration file provided` | Tu n'es pas dans le dossier `formation_kestra` : fais `cd` d'abord |
| Kestra ne s'ouvre pas | Attends une minute après le démarrage, puis `docker compose ps` pour voir l'état |
| `port is already allocated` | Un autre programme utilise le port 8080, 8123 ou 5432 : arrête-le |
| Le bouton **Enregistrer** d'un flux ne marche pas | Le code a une erreur : vérifie les espaces et les majuscules (`log.Log`) |
| Le rattrapage ne lance rien | La date de fin est avant 2 h : laisse-la vide |
| `table ... already exists` | La table existe déjà : passe à la suite, ou voir l'étape 10 |
| Deux fois trop de lignes dans une table | Le `INSERT` a été lancé deux fois : supprime la table et recommence |
| `Lignes chargées : 0` | Normal si le CSV n'a pas de nouvelles ventes |
| Kestra : `can't open file '/projet/charger_ventes.py'` | Lance `docker compose up -d` depuis PowerShell, dans le dossier du projet |
| dbt : `UNKNOWN_DATABASE` sur `brut` | Lance dlt (étape 6) avant dbt |
| Un flux modifié dans VS Code ne change pas dans Kestra | `docker compose exec kestra sh -c "touch /app/flux/*.yml"` |

`touch` est une commande Linux qui met à jour la date d'un fichier : Kestra le relit alors.

### Voir la base de Kestra avec DBeaver

Connexion PostgreSQL : hôte `localhost`, port `5432`, base `kestra`, utilisateur `kestra`,
mot de passe : la valeur de `POSTGRES_PASSWORD` dans le fichier `.env`.
**Regarde sans rien modifier** : c'est la mémoire interne de Kestra.

### Avant un usage réel

Ce projet est réglé pour apprendre sur un seul poste : mots de passe dans Git, connexion
automatique, Kestra administrateur de Docker. **Ne le mets pas en production tel quel.**

## 12. Petit lexique

| Mot | Sens |
|---|---|
| Conteneur | Un programme isolé, lancé par Docker |
| Image | Le modèle à partir duquel Docker crée un conteneur |
| Volume | L'espace où Docker garde les données d'un conteneur |
| Flux | Une suite de tâches dans Kestra |
| Déclencheur | Ce qui lance un flux tout seul, par exemple une heure |
| Backfill | Rattrapage : rejouer des dates passées |
| Incrémental | Qui ne traite que les nouveautés |
| Modèle (dbt) | Une requête SQL que dbt transforme en table |
| YAML | Format texte de réglages, où les décalages d'espaces comptent |
