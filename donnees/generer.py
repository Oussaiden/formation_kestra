"""Génère des données fictives : magasins, produits et ventes.

Même graine = mêmes données : on peut donc relancer le script sans surprise.

Utilisation, depuis le dossier du projet :
    docker compose run --rm generateur
    docker compose run --rm generateur --ventes 1000000
    docker compose run --rm generateur --en-plus 10000   (ajoute de nouvelles ventes à la fin)
"""

import argparse
import csv
import random
from datetime import datetime, timedelta
from itertools import accumulate
from pathlib import Path

DEBUT = datetime(2025, 1, 1)
FIN = datetime(2026, 12, 28)  # exclue : dernière vente le 27 décembre 2026
NB_MAGASINS = 50
NB_PRODUITS = 1_000
TAILLE_LOT = 250_000
TAILLE_LOT_EN_PLUS = 10_000  # --en-plus : par multiples de 10 000, pour garder les mêmes ventes

VILLES = ["Nouméa", "Dumbéa", "Païta", "Mont-Dore", "Bourail", "Koné", "Poindimié", "La Foa"]
CATEGORIES = ["Épicerie", "Boissons", "Hygiène", "Maison", "Jouets"]


def ecrire(chemin: Path, entetes: list[str], lignes) -> None:
    with chemin.open("w", encoding="utf-8", newline="") as f:
        sortie = csv.writer(f, lineterminator="\n")
        sortie.writerow(entetes)
        sortie.writerows(lignes)


def main() -> None:
    options = argparse.ArgumentParser(description="Génère des ventes fictives.")
    options.add_argument("--ventes", type=int, default=5_000_000, help="nombre de ventes")
    options.add_argument(
        "--en-plus", type=int, default=0, help="nouvelles ventes ajoutées après les autres"
    )
    options.add_argument("--graine", type=int, default=42, help="graine du tirage")
    options.add_argument("--sortie", type=Path, default=Path("/donnees/sortie"))
    args = options.parse_args()

    alea = random.Random(args.graine)
    args.sortie.mkdir(parents=True, exist_ok=True)

    magasins = [
        (i, f"Magasin {i:02d}", alea.choice(VILLES)) for i in range(1, NB_MAGASINS + 1)
    ]
    ecrire(args.sortie / "magasins.csv", ["magasin_id", "nom", "ville"], magasins)

    # Prix en francs Pacifique (XPF) : pas de centimes.
    produits = [
        (i, f"Produit {i:04d}", alea.choice(CATEGORIES), alea.randrange(100, 20_001, 50))
        for i in range(1, NB_PRODUITS + 1)
    ]
    ecrire(
        args.sortie / "produits.csv",
        ["produit_id", "nom", "categorie", "prix_unitaire"],
        produits,
    )
    prix = {p[0]: p[3] for p in produits}

    # Certains magasins et produits vendent plus que d'autres.
    ids_magasins = range(1, NB_MAGASINS + 1)
    poids_magasins = list(accumulate(alea.randint(1, 10) for _ in ids_magasins))
    ids_produits = range(1, NB_PRODUITS + 1)
    poids_produits = list(accumulate(alea.randint(1, 10) for _ in ids_produits))

    # Les ventes avancent régulièrement dans le temps, comme dans une vraie caisse.
    secondes = int((FIN - DEBUT).total_seconds())
    chemin = args.sortie / "ventes.csv"
    # Les ventes « en plus » sont tirées après les autres : les premières ne changent pas.
    lots = [
        (debut, min(taille, fin - debut))
        for depart, fin, taille in (
            (0, args.ventes, TAILLE_LOT),
            (args.ventes, args.ventes + args.en_plus, TAILLE_LOT_EN_PLUS),
        )
        for debut in range(depart, fin, taille)
    ]
    with chemin.open("w", encoding="utf-8", newline="") as f:
        f.write("vente_id,date_vente,magasin_id,produit_id,quantite,montant\n")
        for debut_lot, n in lots:
            lot_magasins = alea.choices(ids_magasins, cum_weights=poids_magasins, k=n)
            lot_produits = alea.choices(ids_produits, cum_weights=poids_produits, k=n)
            lot_quantites = alea.choices((1, 2, 3, 4, 5), cum_weights=(50, 75, 88, 95, 100), k=n)
            f.writelines(
                f"{i + 1},{DEBUT + timedelta(seconds=i * secondes // args.ventes)},{m},{p},{q},{q * prix[p]}\n"
                for i, m, p, q in zip(
                    range(debut_lot, debut_lot + n), lot_magasins, lot_produits, lot_quantites
                )
            )
            print(f"{debut_lot + n:>10,} ventes écrites".replace(",", " "), flush=True)

    print(f"Terminé : {len(magasins)} magasins, {len(produits)} produits, {args.ventes + args.en_plus} ventes.")


if __name__ == "__main__":
    main()
