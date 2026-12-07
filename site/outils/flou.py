"""Le flou qui cache les numéros, adresses, signatures et cachets sur les images publiées.

La zone est d'abord réduite à quelques gros blocs de couleur (le texte est détruit, on ne peut pas le retrouver),
puis lissée, puis fondue dans l'image par un masque aux bords doux : pas de rectangle visible.
"""
from PIL import Image, ImageDraw, ImageFilter


def flouter(image, boites):
    """boites : liste de zones (gauche, haut, droite, bas) en fractions de l'image, de 0 à 1."""
    largeur, hauteur = image.size
    for gauche, haut, droite, bas in boites:
        x0, y0, x1, y1 = int(gauche * largeur), int(haut * hauteur), int(droite * largeur), int(bas * hauteur)
        petit_cote = min(x1 - x0, y1 - y0)
        marge = max(10, min(40, int(petit_cote * 0.6)))
        X0, Y0 = max(0, x0 - marge), max(0, y0 - marge)
        X1, Y1 = min(largeur, x1 + marge), min(hauteur, y1 + marge)
        zone = image.crop((X0, Y0, X1, Y1))
        l, h = zone.size
        bloc = max(8, petit_cote)  # un bloc aussi haut que le texte : il n'en reste qu'une couleur moyenne
        grossier = zone.resize((max(1, l // bloc), max(1, h // bloc)), Image.BILINEAR).resize((l, h), Image.BICUBIC)
        doux = grossier.filter(ImageFilter.GaussianBlur(bloc * 0.5))
        masque = Image.new("L", (l, h), 0)
        ImageDraw.Draw(masque).rounded_rectangle(
            (x0 - X0 - marge // 2, y0 - Y0 - marge // 2, x1 - X0 + marge // 2, y1 - Y0 + marge // 2),
            radius=marge, fill=255)
        masque = masque.filter(ImageFilter.GaussianBlur(marge / 4))
        image.paste(doux, (X0, Y0), masque)
    return image
