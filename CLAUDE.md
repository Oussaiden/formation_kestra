# formation_kestra

Projet d'apprentissage : apprendre Kestra en pratiquant, puis assembler une chaîne complète
dlt, ClickHouse et dbt, orchestrée par Kestra.

## Profil

- Maîtrise : SQL, dbt, Python, Talend, Docker, Git.
- Débute : Kestra, ClickHouse, dlt, Linux.
- Poste sous Windows.

## Règles de travail

- Répondre en français, avec des explications courtes et un exemple concret.
- Une petite étape à la fois, puis attendre le résultat.
- Éviter les termes anglais quand un équivalent existe ; expliquer chaque abréviation.
- Présenter la notion avant le code.
- Donner toujours des fichiers complets, jamais des extraits.
- Un exercice à la fois : s'arrêter à la fin et attendre l'accord.
- Expliquer chaque commande Linux à sa première apparition.
- Comparer avec Talend quand cela aide.
- Ne rien installer sans accord.
- Consulter la documentation officielle ; ne pas écrire la syntaxe de mémoire.
- Exécuter et vérifier soi-même avant de présenter, et montrer le résultat réel.
- L'utilisateur écrit lui-même les exercices (flux, scripts, modèles, requêtes) :
  donner le modèle dans la conversation, ne pas créer le fichier à sa place.
- Terminer chaque exercice par une petite variante à faire seul, sans donner la solution.
- Proposer un enregistrement Git une fois l'exercice validé.

## Contraintes techniques

- Tout tourne dans Docker Compose, versions fixées, jamais « latest ».
- Kestra en édition gratuite, avec PostgreSQL.
- dbt en version 1.x avec dbt-clickhouse.
- « dlt » est la bibliothèque Python de dltHub, pas Delta Live Tables de Databricks.
- Mots de passe dans `.env`, avec un `.env.exemple`. À la demande de l'utilisateur, `.env` est
  versionné : projet de formation, mots de passe locaux. Ne jamais y mettre un vrai secret.
  Autre demande : la connexion à Kestra est en dur dans `docker-compose.yml`,
  et rien n'est à saisir pour ouvrir Kestra ou ClickHouse. Le dépôt Git reste privé.
- Les flux Kestra sont des fichiers YAML versionnés dans Git (dossier `flux/`),
  créés et modifiés dans l'interface de Kestra.
- Un flux séparé par exercice, avec l'étiquette `projet: Exercice N`.
- Fuseau horaire des planifications : Pacific/Noumea.
- Données fictives uniquement, générées par `donnees/generer.py`.

## Avancement (à mettre à jour après chaque exercice)

- [x] 1. Démarrer : un flux d'une tâche qui affiche un message
- [x] 2. Paramétrer : une date en entrée, une sortie transmise entre deux tâches
- [x] 3. Planifier : chaque nuit à 2 h, rattraper trois jours
- [x] 4. Gérer les pannes : trois nouvelles tentatives, puis une alerte
- [x] 5. ClickHouse : plusieurs millions de ventes, deux ordres de tri, doublons
- [x] 6. dlt : charger les ventes, puis seulement les nouveautés
- [x] 7. dbt : chiffre d'affaires par magasin et par jour, tests, modèle incrémental
- [ ] 8. Assembler : un flux qui enchaîne dlt puis dbt chaque nuit, avec reprise et alerte
- [ ] Fin : `LISEZMOI.md` général pour lancer la démonstration devant un client
