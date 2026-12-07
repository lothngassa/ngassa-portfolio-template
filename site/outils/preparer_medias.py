"""Prépare vos images pour le site : réduit, retire les métadonnées, floute ce qui doit l'être, écrit du WebP.

Mode d'emploi
1. Déposez votre image dans le dossier originaux/ (à la racine du projet), sous le nom de son emplacement :
   originaux/ecran-01.jpg remplace l'image d'attente « ecran-01 ». Formats lus : jpg, jpeg, png, webp.
2. Lancez :  python site/outils/preparer_medias.py   (il faut Pillow :  pip install pillow)
3. Regardez le résultat avec l'aperçu.

Vos originaux ne sont jamais modifiés. Un emplacement sans original garde son image d'attente.
Pour ajouter un emplacement, ajoutez une ligne à PHOTOS, puis citez son nom dans un fichier de site/contenu/.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from flou import flouter

SITE = Path(__file__).resolve().parent.parent
ORIGINAUX = SITE.parent / "originaux"
EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")

# (nom de l'emplacement, largeur maximale en pixels, zones à flouter)
# Une zone à flouter s'écrit en fractions de l'image : (gauche, haut, droite, bas).
# Exemple : [(.35, .93, .78, .96)] floute une bande en bas, pour cacher un numéro de téléphone.
# Après avoir ajouté une zone, vérifiez toujours le résultat :  python site/outils/controler_flous.py
PHOTOS = [
    ("ecran-01",        720, []),
    ("ecran-02",        720, []),
    ("ecran-03",        720, []),
    ("ecran-04",        720, []),
    ("ecran-05",        720, []),
    ("ecran-06",        720, []),
    ("film-affiche",    810, []),
    ("ecran-07",        390, []),
    ("maquette-01",    1036, []),
    ("maquette-02",    1147, []),
    ("maquette-03",    1120, []),
    ("maquette-04",    1073, []),
    ("ecran-08",        720, []),
    ("ecran-09",        720, []),
    ("ecran-10",        720, []),
    ("ecran-11",        720, []),
    ("ecran-12",        720, []),
    ("variante-01",     720, []),
    ("variante-02",     720, []),
    ("variante-03",     720, []),
    ("variante-04",     720, []),
    ("serie1-01",      1200, []),
    ("serie1-02",      1200, []),
    ("serie1-03",      1200, []),
    ("serie1-04",      1200, []),
    ("serie1-05",      1200, []),
    ("serie1-06",      1200, []),
    ("serie1-07",      1200, []),
    ("serie1-08",      1200, []),
    ("serie1-09",       900, []),
    ("serie2-01",      1200, []),
    ("serie2-02",      1200, []),
    ("serie2-03",      1200, []),
    ("serie2-04",      1200, []),
    ("serie2-05",      1200, []),
    ("serie2-06",      1200, []),
    ("serie3-01",      1400, []),
    ("serie3-02",      1400, []),
    ("serie3-03",      1400, []),
    ("serie3-04",      1400, []),
    ("serie4-01",      1200, []),
    ("serie4-02",      1200, []),
    ("serie4-03",      1200, []),
    ("serie4-04",       827, []),
    ("serie5-01",      1200, []),
    ("serie5-02",      1200, []),
    ("serie6-01",      1400, []),
    ("serie6-02",      1200, []),
    ("serie7-01",      1200, []),
    ("serie7-02",       905, []),
    ("serie7-03",      1200, []),
    ("serie7-04",       512, []),
    ("serie7-05",      1400, []),
    ("serie7-06",      1000, []),
    ("loisir-01",       756, []),
    ("loisir-02",      1100, []),
    ("loisir-03",      1100, []),
    ("loisir-04",      1100, []),
    ("parcours-photo", 1280, []),
    ("diplome-01",     1400, []),
    ("diplome-02",     1400, []),
    ("diplome-03",     1400, []),
    ("diplome-04",     1400, []),
    ("cv-fr",           909, []),
    ("cv-en",           909, []),
    ("album-01",       1280, []),
    ("album-02",       1280, []),
    ("album-03",        720, []),
    ("album-04",        960, []),
    ("projet-01",       390, []),
    ("projet-02",       390, []),
    ("projet-03",       810, []),
    ("projet-04",       810, []),
    ("story-01",        810, []),
]

# Les images qui existent en deux tailles : celle de la page, et une grande (nom-hd) que la visionneuse charge
# quand on ouvre l'image, pour qu'on puisse zoomer sans voir de flou. nom -> largeur de la grande version.
HAUTE_DEFINITION = {
    "loisir-02": 2000,
    "loisir-03": 2000,
    "loisir-04": 2000,
}

# Fond à adoucir : le contour de ce qui entoure le sujet, en fractions (x, y) de l'image. Tout ce qui est dans
# ce contour est flouté et un peu assombri, le sujet reste net. Utile quand le décor d'une photo distrait.
# Exemple : FONDS = {"loisir-04": [(0, 0), (1, 0), (1, .55), (.70, .05), (0, .22)]}
FONDS = {}


def original(nom):
    """Le fichier déposé dans originaux/ pour cet emplacement, ou None."""
    for extension in EXTENSIONS:
        for fichier in (ORIGINAUX / f"{nom}{extension}", ORIGINAUX / f"{nom}{extension.upper()}"):
            if fichier.exists():
                return fichier
    return None


# la même liste, avec le fichier d'origine : c'est elle que lit controler_flous.py
IMAGES = [(nom, original(nom), largeur, flous) for nom, largeur, flous in PHOTOS]


def adoucir_le_fond(image, contour):
    """Floute et assombrit le fond d'une photo, comme un arrière-plan hors de la mise au point."""
    largeur, hauteur = image.size
    masque = Image.new("L", image.size, 0)
    ImageDraw.Draw(masque).polygon([(x * largeur, y * hauteur) for x, y in contour], fill=255)
    masque = masque.filter(ImageFilter.GaussianBlur(largeur / 600))  # un bord fondu, sans ligne visible
    fond = ImageEnhance.Brightness(image.filter(ImageFilter.GaussianBlur(largeur / 90))).enhance(.8)
    image.paste(fond, (0, 0), masque)


def reduire(image, largeur_max):
    if image.width <= largeur_max:
        return image
    return image.resize((largeur_max, round(image.height * largeur_max / image.width)), Image.LANCZOS)


def preparer(nom, source, largeur_max, flous):
    """Écrit l'image publiée, et sa grande version si elle en a une. Renvoie {nom: (largeur, hauteur)}."""
    image = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
    if flous:
        flouter(image, flous)  # sur l'image en pleine taille, avant de la réduire
    if nom in FONDS:
        adoucir_le_fond(image, FONDS[nom])
    tailles = {}
    # Enregistrer sans passer d'EXIF : l'image publiée ne garde ni date, ni appareil, ni lieu.
    if nom in HAUTE_DEFINITION:
        grande = reduire(image, HAUTE_DEFINITION[nom])
        grande.save(SITE / "medias" / f"{nom}-hd.webp", "WEBP", quality=84, method=6)
        tailles[f"{nom}-hd"] = grande.size
    petite = reduire(image, largeur_max)
    petite.save(SITE / "medias" / f"{nom}.webp", "WEBP", quality=80 if nom in HAUTE_DEFINITION else 84, method=6)
    tailles[nom] = petite.size
    return tailles


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    index = SITE / "medias" / "index.json"
    tailles = json.loads(index.read_text(encoding="utf-8"))
    faites, en_attente = [], []
    for nom, source, largeur, flous in IMAGES:
        if source is None:
            en_attente.append(nom)
            continue
        tailles.update(preparer(nom, source, largeur, flous))
        faites.append(nom)
    index.write_text(json.dumps(tailles, indent=1), encoding="utf-8", newline="\n")
    pluriel = "s" if len(faites) > 1 else ""
    print(f"{len(faites)} image{pluriel} préparée{pluriel} : {', '.join(faites)}." if faites else "Aucune image à préparer : originaux/ ne contient aucun emplacement connu.")
    if en_attente:
        print(f"{len(en_attente)} emplacements sans original dans originaux/ (ils gardent leur image actuelle) : {', '.join(en_attente)}.")


if __name__ == "__main__":
    main()
