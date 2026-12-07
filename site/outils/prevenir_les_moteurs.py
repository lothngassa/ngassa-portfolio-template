"""Annonce aux moteurs de recherche que des pages du site ont changé (protocole IndexNow).

IndexNow est lu par Bing, Yandex, Seznam et Naver. Google ne le lit pas : pour lui, passez par la Search Console
(voir guides/3_REFERENCEMENT.md).

À lancer après une mise en ligne, une fois le site visible :
    python site/outils/prevenir_les_moteurs.py

Le script lit l'adresse du site dans contenu/accueil.toml, la liste des pages dans sortie/sitemap.xml et la clé dans
site/indexnow.txt. Cette clé n'est pas un secret : elle est servie à la racine du site, c'est ce qui prouve que
l'annonce vient de vous.
"""
import json
import re
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    adresse = tomllib.loads((SITE / "contenu" / "accueil.toml").read_text(encoding="utf-8"))["site"]["domaine"]
    domaine = adresse.split("//")[-1].strip("/")
    cle = (SITE / "indexnow.txt").read_text(encoding="utf-8").strip()
    pages = re.findall(r"<loc>(https://[^<]+)</loc>", (SITE / "sortie" / "sitemap.xml").read_text(encoding="utf-8"))
    pages = [p for p in pages if "/images/" not in p]
    # avant d'annoncer : la clé doit être en ligne, sinon les moteurs refusent
    try:
        # certains hébergeurs refusent les requêtes sans signature de navigateur : on en donne une
        lecture = urllib.request.Request(f"https://{domaine}/{cle}.txt", headers={"User-Agent": "Mozilla/5.0 (verification du site)"})
        en_ligne = urllib.request.urlopen(lecture, timeout=20).read().decode().strip()
    except urllib.error.URLError as erreur:
        raise SystemExit(f"La clé n'est pas en ligne ({erreur}). Mettez le site en ligne d'abord.")
    if en_ligne != cle:
        raise SystemExit("La clé en ligne n'est pas celle de indexnow.txt : mettez le site en ligne d'abord.")
    corps = json.dumps({"host": domaine, "key": cle, "keyLocation": f"https://{domaine}/{cle}.txt", "urlList": pages}).encode()
    demande = urllib.request.Request("https://api.indexnow.org/indexnow", data=corps,
                                     headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        reponse = urllib.request.urlopen(demande, timeout=30)
        print(f"{len(pages)} pages annoncées. Réponse : {reponse.status} (200 ou 202 : annonce reçue).")
    except urllib.error.HTTPError as erreur:
        raise SystemExit(f"Annonce refusée : {erreur.code} {erreur.reason}. {erreur.read().decode(errors='replace')[:300]}")


if __name__ == "__main__":
    main()
