"""Contrôle avant mise en ligne. Il refuse la publication tant qu'il reste :

- un texte du modèle (« À remplacer », « Prénom Nom », « votre-domaine »...) dans une page ;
- une image, un document ou un film d'attente du modèle ;
- un mot de controle/mots_interdits.txt (vos projets confidentiels, par exemple) ;
- un texte marqué [à compléter ou [à valider ;
- un tiret long, un tiret moyen ou un point médian (voir SIGNES ci-dessous, à vider si vous y tenez).

    python controle/verifier.py     contrôle le dossier site/, y compris la dernière version assemblée

Il est aussi lancé par  python site/construire.py --publier . Code de sortie 1 s'il y a une erreur.
Le texte contenu dans les images, les films et les PDF n'est pas lu.
"""
import hashlib
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
TEXTE = {".md", ".html", ".css", ".js", ".mjs", ".json", ".svg", ".txt", ".xml", ".webmanifest"}
DOSSIERS_IGNORES = {"node_modules", ".git", "__pycache__"}
SIGNES = {"—": "tiret long", "–": "tiret moyen", "·": "point médian"}
NON_VALIDES = ("[à compléter", "[à valider")
# ce qui trahit un texte du modèle resté en place (cherché dans les pages assemblées seulement)
MARQUES_DU_MODELE = ("à remplacer", "to replace", "prénom nom", "votre-", "votre métier", "votre spécialité", "votre rôle",
                     "your job", "your specialty", "your role")


def lire_interdits():
    """Vos mots interdits : un par ligne. La liste peut être vide."""
    fichier = RACINE / "controle" / "mots_interdits.txt"
    if not fichier.exists():
        return []
    return [l.strip().lower() for l in fichier.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def fichiers_du_modele():
    """L'empreinte de chaque image, document et film d'attente livré avec le modèle."""
    fichier = RACINE / "controle" / "modele.json"
    return set(json.loads(fichier.read_text(encoding="utf-8")).values()) if fichier.exists() else set()


def controler(dossier, interdits, publie):
    """Renvoie la liste des erreurs trouvées dans un dossier. publie=True : contrôle complet avant mise en ligne."""
    erreurs, textes_du_modele, attentes = [], {}, []
    empreintes = fichiers_du_modele() if publie else set()
    for fichier in sorted(dossier.rglob("*")):
        if not fichier.is_file() or DOSSIERS_IGNORES & set(fichier.parts):
            continue
        nom = fichier.relative_to(RACINE).as_posix()
        assemble = "sortie" in fichier.parts
        erreurs += [f"{nom} : nom interdit ({mot})" for mot in interdits if mot in nom.lower()]
        if fichier.suffix.lower() not in TEXTE:
            if assemble and empreintes and hashlib.md5(fichier.read_bytes()).hexdigest() in empreintes:
                attentes.append(fichier.name)
            continue
        for numero, ligne in enumerate(fichier.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            bas = ligne.lower()
            trouves = [f"mot interdit ({mot})" for mot in interdits if mot in bas]
            trouves += [libelle for signe, libelle in SIGNES.items() if signe in ligne]
            if publie and any(motif in bas for motif in NON_VALIDES):
                trouves.append("texte non validé")
            erreurs += [f"{nom}:{numero} : {libelle}" for libelle in trouves]
            if publie and assemble:
                textes_du_modele[nom] = textes_du_modele.get(nom, 0) + sum(bas.count(marque) for marque in MARQUES_DU_MODELE)
    # les restes du modèle : une ligne par page, pas une ligne par texte
    restes = {nom: n for nom, n in textes_du_modele.items() if n}
    if restes:
        erreurs.append(f"Il reste des textes du modèle dans {len(restes)} fichiers (cherchez « À remplacer », « Prénom Nom », « votre- ») :")
        erreurs += [f"   {nom} : {n}" for nom, n in sorted(restes.items())]
    if attentes:
        erreurs.append(f"Il reste {len(attentes)} images, documents ou films d'attente du modèle : "
                       + ", ".join(attentes[:12]) + (f" et {len(attentes) - 12} autres" if len(attentes) > 12 else ""))
    return erreurs


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    erreurs = controler(RACINE / "site", lire_interdits(), publie=True)
    print("\n".join(erreurs) if erreurs else "Aucune erreur : le site peut partir en ligne.")
    return 1 if erreurs else 0


if __name__ == "__main__":
    raise SystemExit(main())
