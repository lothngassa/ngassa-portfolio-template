"""Montre de près chaque zone floutée des images publiées, pour vérifier à l'œil qu'on ne lit plus rien.

Une zone mal placée ne se voit pas dans le code : il faut regarder l'image. Ce contrôle découpe chaque zone
avec ce qui l'entoure et range le tout sur des planches. À lancer après toute modification des zones :

    python site/outils/controler_flous.py [dossier de sortie]

Sans dossier, les planches vont dans le dossier temporaire du système. Elles ne se publient pas.
"""
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

import preparer_medias as p

MARGE = 70        # pixels gardés autour de la zone : c'est là qu'un texte qui dépasse se voit
PAR_PLANCHE = 6


def vues():
    for nom, _, _, flous in p.IMAGES:
        if not flous:
            continue
        image = Image.open(p.SITE / "medias" / f"{nom}.webp").convert("RGB")
        largeur, hauteur = image.size
        for rang, (gauche, haut, droite, bas) in enumerate(flous):
            boite = (max(0, int(gauche * largeur) - MARGE), max(0, int(haut * hauteur) - MARGE),
                     min(largeur, int(droite * largeur) + MARGE), min(hauteur, int(bas * hauteur) + MARGE))
            morceau = image.crop(boite)
            echelle = min(3.0, 680 / morceau.width, 520 / morceau.height)
            taille = (max(1, int(morceau.width * echelle)), max(1, int(morceau.height * echelle)))
            yield f"{nom}, zone {rang + 1}", morceau.resize(taille, Image.LANCZOS)


def planche(lot, fichier):
    colonnes = [lot[0::2], lot[1::2]]
    hauteur = max(sum(image.height + 30 for _, image in colonne) for colonne in colonnes) + 10
    feuille = Image.new("RGB", (1400, hauteur), (30, 30, 34))
    dessin = ImageDraw.Draw(feuille)
    for rang, colonne in enumerate(colonnes):
        y = 6
        for titre, image in colonne:
            dessin.text((10 + rang * 700, y), titre, fill=(255, 220, 90))
            feuille.paste(image, (8 + rang * 700, y + 14))
            y += image.height + 30
    feuille.save(fichier)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.gettempdir()) / "controle_flous"
    sortie.mkdir(parents=True, exist_ok=True)
    toutes = list(vues())
    for debut in range(0, len(toutes), PAR_PLANCHE):
        planche(toutes[debut:debut + PAR_PLANCHE], sortie / f"planche_{debut // PAR_PLANCHE + 1}.png")
    print(f"{len(toutes)} zones à regarder, sur {-(-len(toutes) // PAR_PLANCHE)} planches, dans {sortie}")


if __name__ == "__main__":
    main()
