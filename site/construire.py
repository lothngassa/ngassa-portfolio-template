"""Assemble le site : textes de contenu/ + gabarits de ce fichier -> pages HTML dans sortie/.

Modèle Ngassa Portfolio : sombre, un seul accent bleu, polices Sora et Inter, français et anglais.

py site/construire.py             aperçu local    : tout s'affiche, les éléments en attente sont étiquetés
py site/construire.py --publier   version    à mettre en ligne : les éléments en attente sont retirés,
                                     puis le contrôle de controle/verifier.py passe sur le résultat
"""
import base64
import hashlib
import html
import json
import re
import shutil
import sys
import time
import tomllib
from pathlib import Path

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "sortie"
PUBLIER = "--publier" in sys.argv
TAILLES = json.loads((ICI / "medias" / "index.json").read_text(encoding="utf-8"))
ICONES = (ICI / "gabarits" / "icones.html").read_text(encoding="utf-8")
medias_utilises = set()
empreintes = {}
films_utilises = set()
LANGUE = "fr"   # langue des pages en cours d'assemblage : "fr" ou "en"
ACTIFS = ""     # chemin vers les fichiers communs (images, polices) depuis l'accueil de cette langue
DICO = {}       # français -> anglais, lu dans contenu/anglais.txt
interface_sans_traduction = set()
BIO = {}        # contenu/bio.toml dans la langue en cours : la biographie et l'identité donnée aux moteurs
DATES_FICHIER = ICI / "dates_des_pages.json"
DATES = json.loads(DATES_FICHIER.read_text(encoding="utf-8")) if DATES_FICHIER.exists() else {}
pages_du_plan = []  # (chemin, langue, date) de chaque page que les moteurs peuvent retenir
MOIS = {"fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(),
        "en": "January February March April May June July August September October November December".split()}


# ------------------------------------------------------------------ petits outils
def charger_dico():
    """Lit contenu/anglais.txt : des blocs « fr: ... » puis « en: ... », séparés par une ligne vide."""
    for bloc in (ICI / "contenu" / "anglais.txt").read_text(encoding="utf-8").split("\n\n"):
        lignes = [l for l in bloc.splitlines() if l.strip() and not l.startswith("#")]
        if not lignes:
            continue
        if len(lignes) != 2 or not lignes[0].startswith("fr: ") or not lignes[1].startswith("en: "):
            raise SystemExit("anglais.txt : bloc mal formé :\n" + bloc)
        DICO[lignes[0][4:]] = lignes[1][4:]


def T(texte):
    """Un texte de l'interface dans la langue en cours. En anglais, il doit être dans le dictionnaire."""
    if LANGUE == "fr":
        return texte
    if texte not in DICO:
        interface_sans_traduction.add(texte)
    return DICO.get(texte, texte)


def traduire(objet):
    """Remplace chaque texte du contenu qui a une traduction. Les noms d'images, liens et noms propres restent."""
    if isinstance(objet, dict):
        return {cle: traduire(valeur) for cle, valeur in objet.items()}
    if isinstance(objet, list):
        return [traduire(valeur) for valeur in objet]
    return DICO.get(objet, objet) if isinstance(objet, str) else objet


def lire(nom):
    donnees = tomllib.loads((ICI / "contenu" / nom).read_text(encoding="utf-8"))
    return traduire(donnees) if LANGUE == "en" else donnees


def typo(texte):
    """Protège le HTML, pose les espaces insécables du français, change **mot** en mot mis en valeur."""
    texte = html.escape(texte, quote=True)
    if LANGUE == "fr":
        for signe in (":", ";", "?", "!", "»"):
            texte = texte.replace(" " + signe, " " + signe)
        texte = texte.replace("« ", "« ")
    texte = re.sub(r"(?<=\d) (?=\d{3}(?!\d)|h\b)", "&nbsp;", texte)  # « 2 500 » et « 20 h » ne se coupent pas
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", texte)


def texte_simple(texte):
    """Le même soin typographique que typo(), pour un texte donné au script (pas de HTML)."""
    return html.unescape(re.sub(r"<[^>]+>", "", typo(texte)))


def garder(elements):
    """En publication, retire ce qui attend encore une validation."""
    return [e for e in elements if not (PUBLIER and e.get("attente"))]


def etiquette(element):
    if not element.get("attente"):
        return ""
    deux_points = " : " if LANGUE == "fr" else ": "
    return f'<p class="attente">{typo(T("En attente") + deux_points + element["attente"])}</p>'


def icone(nom):
    return f'<svg aria-hidden="true"><use href="#i-{nom}"/></svg>'


def media(racine, nom):
    """L'adresse d'une image, suivie de l'empreinte de son contenu.

    Les images sont gardées une semaine par le navigateur. Quand on remplace une image sous le même nom,
    son empreinte change, donc son adresse aussi : le navigateur va chercher la nouvelle.
    """
    if nom not in empreintes:
        empreintes[nom] = hashlib.md5((ICI / "medias" / f"{nom}.webp").read_bytes()).hexdigest()[:8]
    medias_utilises.add(nom)
    return f"{racine}medias/{nom}.webp?v={empreintes[nom]}"


def feuille_de_style():
    """Le style complet : le socle commun (gabarits/base.css), puis les règles du portfolio."""
    return (ICI / "gabarits" / "base.css").read_text(encoding="utf-8") + (ICI / "style.css").read_text(encoding="utf-8")


def version(nom):
    """L'empreinte du style ou du script, ajoutée à son adresse.

    Le navigateur garde ces deux fichiers plusieurs heures. Sans cela, un visiteur déjà venu recevrait
    la nouvelle page avec l'ancien style : la page serait cassée jusqu'à ce que son navigateur les redemande.
    """
    if nom not in empreintes:
        contenu = feuille_de_style().encode("utf-8") if nom == "style.css" else (ICI / nom).read_bytes()
        empreintes[nom] = hashlib.md5(contenu).hexdigest()[:8]
    return f"{nom}?v={empreintes[nom]}"


def film(racine, nom):
    """L'adresse d'un film, suivie de l'empreinte de son contenu (même principe que pour une image)."""
    cle = "film " + nom
    if cle not in empreintes:
        empreintes[cle] = hashlib.md5((ICI / "videos" / f"{nom}.mp4").read_bytes()).hexdigest()[:8]
    films_utilises.add(nom)
    return f"{racine}videos/{nom}.mp4?v={empreintes[cle]}"


def image(racine, nom, alt, differee=True):
    largeur, hauteur = TAILLES[nom]
    medias_utilises.add(nom)
    chargement = ' loading="lazy" decoding="async"' if differee else ' fetchpriority="high"'
    return (f'<img src="{media(racine, nom)}" width="{largeur}" height="{hauteur}" '
            f'alt="{typo(alt)}"{chargement}>')


def agrandissable(racine, nom, alt, indice=False):
    """Une image qu'un clic ouvre en grand. Sans JavaScript, le lien ouvre simplement l'image.

    Avec indice=True, une petite mention « Agrandir » rappelle sur téléphone que la planche se lit en grand.
    """
    mention = f'<span class="zoom__indice" aria-hidden="true">{icone("loupe")}{T("Agrandir")}</span>' if indice else ""
    # si l'image existe en grande taille (nom-hd), c'est elle que la visionneuse ouvre : on peut zoomer sans flou
    grande = f"{nom}-hd" if f"{nom}-hd" in TAILLES else nom
    return f'<a class="zoom" href="{media(racine, grande)}" data-zoom>{image(racine, nom, alt)}{mention}</a>'


def telephone(racine, nom, alt, classes="", attributs="", hero=False):
    """Une capture d'écran dans le cadre de téléphone."""
    eveil = '<span class="device__wake" aria-hidden="true"></span><span class="device__glint" aria-hidden="true"></span>' if hero else ""
    capture = image(racine, nom, "", differee=not hero).replace("<img ", '<img class="shot" ')
    return (f'<figure class="device {classes}" role="img" aria-label="{typo(alt)}" {attributs}>'
            f'<div class="device__screen">{capture}{eveil}</div>'
            f'<picture class="device__frame"><source srcset="{racine}images/device-frame.webp" type="image/webp">'
            f'<img src="{racine}images/device-frame.png" alt="" width="568" height="1200" decoding="async"></picture></figure>')


def mots(texte, depart=0):
    """Découpe un titre en mots qui montent l'un après l'autre (même sans JavaScript)."""
    return " ".join(f'<span class="w"><span class="wi" style="--wi:{depart + i}">{typo(m)}</span></span>'
                    for i, m in enumerate(texte.split()))


def tete(section, centre=False, niveau="h2"):
    classe = "sec-head sec-head--center" if centre else "sec-head"
    return (f'<header class="{classe}"><p class="kicker" data-reveal>{typo(section["sur_titre"])}</p>'
            f'<{niveau} class="h2" data-reveal data-split>{typo(section["titre"])}</{niveau}>'
            f'<p class="lead" data-reveal style="--d:3">{typo(section["texte"])}</p></header>')


def bouton(href, texte, style="ghost", icone_nom="", petit=False, fleche=False, moi=False):
    """moi=True : le lien mène à un profil de la personne (LinkedIn, GitHub). rel="me" le dit aux moteurs."""
    externe = f' rel="{"me " if moi else ""}noopener"' if href.startswith("http") else ""
    avant = icone(icone_nom) if icone_nom else ""
    apres = '<svg class="arrow" aria-hidden="true"><use href="#i-arrow"/></svg>' if fleche else ""
    taille = " btn--sm" if petit else ""
    return f'<a class="btn btn--{style}{taille}" href="{html.escape(href)}"{externe}>{avant}<span>{typo(texte)}</span>{apres}</a>'


# ------------------------------------------------------------------ le gabarit commun
PREPARER_THEME = ("<script>(function(d){var r=d.documentElement,t;try{t=localStorage.getItem('pf-theme')}catch(e){}"
                  "if(t!=='light'&&t!=='dark'){t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'}"
                  "r.setAttribute('data-theme',t);r.classList.add('js')})(document)</script>")
def bouton_theme():
    return (f'<button class="icon-btn" type="button" data-theme-toggle aria-label="{T("Changer de thème")}">'
            '<svg class="i-moon" aria-hidden="true"><use href="#i-moon"/></svg>'
            '<svg class="i-sun" aria-hidden="true"><use href="#i-sun"/></svg></button>')


def adresses(racine, chemin):
    """L'adresse de la même page en français et en anglais, vue depuis la page en cours."""
    ici = (racine + chemin) or "./"
    return (ici, racine + "en/" + chemin) if LANGUE == "fr" else (racine + "../" + chemin, ici)


# ------------------------------------------------------------------ ce que lisent les moteurs et les assistants d'IA
def absolue(site, chemin, langue=None):
    """L'adresse complète d'une page : celle que les moteurs de recherche doivent retenir."""
    return site["domaine"] + "/" + ("en/" if (langue or LANGUE) == "en" else "") + chemin


def date_de_la_page(chemin, contenu):
    """Le jour où le contenu de cette page a changé pour la dernière fois.

    Les moteurs s'en servent pour savoir s'ils doivent relire la page : la date ne bouge donc que si le
    contenu bouge. L'empreinte de chaque page est gardée dans dates_des_pages.json, mis à jour à la publication.
    """
    cle = f"{LANGUE}/{chemin}"
    empreinte = hashlib.md5(contenu.encode("utf-8")).hexdigest()[:12]
    connue = DATES.get(cle, {})
    if connue.get("empreinte") == empreinte:
        return connue["date"]
    aujourdhui = time.strftime("%Y-%m-%d")
    if PUBLIER:
        DATES[cle] = {"empreinte": empreinte, "date": aujourdhui}
    return aujourdhui


def date_longue(date):
    """« 2026-11-24 » devient « 24 novembre 2026 »."""
    annee, mois, jour = date.split("-")
    return f"{int(jour)} {MOIS[LANGUE][int(mois) - 1]} {annee}"


def brut(texte):
    """Un texte du contenu sans mise en valeur, pour ce que lisent les machines."""
    return texte.replace("**", "")


def fixe(nom):
    """L'adresse d'un fichier de images/ suivie de son empreinte : un réseau social qui a gardé l'ancienne
    carte de partage ira chercher la nouvelle."""
    if nom not in empreintes:
        empreintes[nom] = hashlib.md5((ICI / nom).read_bytes()).hexdigest()[:8]
    return f"{nom}?v={empreintes[nom]}"


def noeud_personne(site, complet=False):
    """La personne, décrite pour les moteurs (schema.org). La fiche complète va sur l'accueil et la biographie ;
    les autres pages y renvoient par son identifiant. Écoles et organisation viennent de contenu/bio.toml."""
    moi = site["domaine"] + "/#moi"
    if not complet:
        return {"@type": "Person", "@id": moi, "name": site["nom"], "url": site["domaine"] + "/"}
    i = BIO["identite"]

    def ecole(e):
        fiche = {"@type": "CollegeOrUniversity", "name": e["nom"],
                 "address": {"@type": "PostalAddress", "addressLocality": e["ville"], "addressCountry": e["pays"]}}
        if e.get("sigles"):
            fiche["alternateName"] = e["sigles"]
        return fiche

    finies = [ecole(e) for e in i.get("ecole", []) if not e.get("en_cours")]
    en_cours = [ecole(e) for e in i.get("ecole", []) if e.get("en_cours")]
    diplomes = [{"@type": "EducationalOccupationalCredential", "name": e["diplome"], "credentialCategory": "degree",
                 "recognizedBy": {"@type": "CollegeOrUniversity", "name": e["nom"]}}
                for e in i.get("ecole", []) if e.get("diplome") and not e.get("en_cours")]
    personne = {
        "@type": "Person", "@id": moi, "name": site["nom"], "alternateName": i["autres_noms"],
        "givenName": i["prenom"], "familyName": i["nom_de_famille"],
        "jobTitle": i["metier"], "description": brut(BIO["page"]["description"]),
        "url": site["domaine"] + "/", "mainEntityOfPage": absolue(site, "bio/"),
        "image": {"@type": "ImageObject", "@id": site["domaine"] + "/#portrait", "url": site["domaine"] + "/" + i["portrait"],
                  "width": 800, "height": 800, "caption": brut(BIO["page"]["portrait_legende"])},
        "sameAs": [site["linkedin"], site["github"]],
        "address": {"@type": "PostalAddress", "addressLocality": i["ville"], "addressCountry": i["pays"]},
        "knowsAbout": i["sujets"], "knowsLanguage": i["langues"],
    }
    if i.get("deuxieme_prenom"):
        personne["additionalName"] = i["deuxieme_prenom"]
    if finies:
        personne["alumniOf"] = finies if len(finies) > 1 else finies[0]
    if en_cours:
        personne["affiliation"] = en_cours if len(en_cours) > 1 else en_cours[0]
    if diplomes:
        personne["hasCredential"] = diplomes if len(diplomes) > 1 else diplomes[0]
    if i.get("organisation"):  # l'entreprise ou la structure de la personne, si elle en a une
        o = i["organisation"]
        personne["worksFor"] = {"@type": "Organization", "@id": o["url"].rstrip("/") + "/#organisation", "name": o["nom"],
                                "url": o["url"].rstrip("/") + "/"}
        if o.get("fondee"):
            personne["worksFor"]["founder"] = {"@id": moi}
    return personne


def donnees_structurees(site, chemin, titre, description, date, genre, noeuds, fil):
    """Les données structurées d'une page, dans une balise que les moteurs lisent et que le navigateur ignore.

    genre : « ProfilePage » pour l'accueil et la biographie (la page parle d'une personne), « WebPage » ailleurs.
    fil : le chemin depuis l'accueil, [(nom, chemin), ...], pour les pages secondaires.
    """
    adresse, moi, profil = absolue(site, chemin), {"@id": site["domaine"] + "/#moi"}, genre == "ProfilePage"
    feuille = {"@type": genre, "@id": adresse + "#page", "url": adresse, "name": titre, "description": description,
               "inLanguage": LANGUE, "isPartOf": {"@id": site["domaine"] + "/#site"}, "dateModified": date,
               "primaryImageOfPage": {"@type": "ImageObject", "url": site["domaine"] + "/" + BIO["identite"]["carte"], "width": 1200, "height": 630}}
    feuille.update({"mainEntity": moi, "dateCreated": BIO["identite"]["mise_en_ligne"]} if profil else {"about": moi, "author": moi})
    graphe = [feuille, noeud_personne(site, complet=profil)]
    if not chemin:
        graphe.append({"@type": "WebSite", "@id": site["domaine"] + "/#site", "url": site["domaine"] + "/", "name": site["nom"],
                       "alternateName": [site["nom_complet"], site["domaine"].split("//")[-1]], "inLanguage": ["fr", "en"], "publisher": moi})
    if fil:
        etapes = [(T("Accueil"), "")] + list(fil)
        graphe.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": nom, "item": absolue(site, lieu)} for n, (nom, lieu) in enumerate(etapes, 1)]})
    texte = json.dumps({"@context": "https://schema.org", "@graph": graphe + list(noeuds)}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + texte.replace("<", "\\u003c") + "</script>"


def bascule(racine, chemin):
    fr, en = adresses(racine, chemin)
    return (f'<div class="lang" role="group" aria-label="{T("Langue")}">'
            f'<a href="{fr}" hreflang="fr" lang="fr" aria-current="{str(LANGUE == "fr").lower()}">FR</a>'
            f'<a href="{en}" hreflang="en" lang="en" aria-current="{str(LANGUE == "en").lower()}">EN</a></div>')


MENU = [("projets", "Projets"), ("uiux", "Design UI/UX"), ("graphisme", "Design graphique"), ("diplomes", "Diplômes"), ("album", "Album")]
MENU_COMPLET = [("profil", "Profil"), ("produit", "Produit"), ("ia", "IA et data"), ("projets", "Projets"), ("uiux", "Design UI/UX"),
                ("graphisme", "Design graphique"), ("diplomes", "Diplômes et certifications"), ("documents", "Documents"),
                ("loisirs", "Loisirs"), ("album", "Album")]


SECTIONS_ACTIVES = []  # les ancres des sections affichées sur l'accueil, dans l'ordre de la page
LIBELLES = {}          # ancre -> (nom dans les menus, nom court) : lus dans contenu/accueil.toml
ANCRES = {"parcours": "diplomes"}  # une section dont l'ancre ne porte pas le même nom


def libelle(identifiant, nom, court=False):
    """Le nom d'une section dans les menus : celui du contenu s'il existe, sinon celui du dictionnaire."""
    if identifiant in LIBELLES:
        return LIBELLES[identifiant][1 if court else 0]
    return T(nom)


def menu(entrees, minimum=0):
    """Les entrées dont la section est affichée, dans l'ordre de la page.

    minimum : si la liste est plus courte, on la complète avec les autres sections affichées (barre du haut).
    """
    rang = {ancre: k for k, ancre in enumerate(SECTIONS_ACTIVES)}
    gardees = [e for e in entrees if e[0] in rang]
    for e in MENU_COMPLET:
        if len(gardees) >= minimum:
            break
        if e[0] in rang and e[0] not in dict(gardees):
            gardees.append(e)
    return sorted(gardees, key=lambda e: rang[e[0]])


def vers_section(*candidates):
    """L'ancre de la première de ces sections qui est affichée (pour un bouton), sinon le contact."""
    return "#" + next((s for s in candidates if s in SECTIONS_ACTIVES), "contact")


def navigation(racine, site, accueil, chemin):
    marque = f'<a class="brand" href="{racine or "./"}" aria-label="{typo(site["nom"])}, {T("accueil")}"><span>{typo(site["nom"]).upper()}</span></a>'
    if not accueil:
        retour = f'<a class="back" href="{racine}"><svg aria-hidden="true" style="transform:rotate(180deg)"><use href="#i-arrow"/></svg><span>{T("Retour au portfolio")}</span></a>'
        return f'<header class="nav nav--simple" data-nav><div class="nav__in wrap">{marque}<div class="nav__actions">{retour}{bascule(racine, chemin)}{bouton_theme()}</div></div></header>'
    liens = "".join(f'<a href="#{i}">{typo(libelle(i, n, court=True))}</a>' for i, n in menu(MENU, minimum=4))
    tout = "".join(f'<a href="#{i}" data-section="{i}" data-court="{typo(libelle(i, n, court=True))}" style="--k:{k}">{typo(libelle(i, n))}</a>'
                   for k, (i, n) in enumerate(menu(MENU_COMPLET + [("contact", "Contact")])))
    return f"""<header class="nav" data-nav>
<div class="nav__in wrap">{marque}
<nav class="nav__links" aria-label="{T("Navigation principale")}">{liens}</nav>
<div class="nav__actions">{bascule(racine, chemin)}{bouton_theme()}
<a class="btn btn--primary btn--sm nav__cta" href="#contact">{T("Me contacter")}</a>
<button class="icon-btn nav__burger" type="button" data-burger aria-expanded="false" aria-controls="menu" aria-label="{T("Ouvrir le menu")}">
<svg class="i-open" aria-hidden="true"><use href="#i-menu"/></svg><svg class="i-x" aria-hidden="true"><use href="#i-close"/></svg></button>
</div></div>
<div class="menu wrap" id="menu" hidden><p class="menu__titre">{T("Sommaire")}</p>
<nav class="menu__liste" aria-label="{T("Sommaire")}">{tout}</nav>
<div class="menu__bas"><a class="btn btn--primary" href="#contact">{T("Me contacter")}</a><a class="btn btn--ghost" href="cv/">{T("CV en 60 secondes")}</a></div></div>
</header>"""


def pied(racine, site, accueil):
    ancre = "" if accueil else racine
    tout = menu(MENU_COMPLET)
    moitie = (len(tout) + 1) // 2
    autres = "".join(f'<li><a href="{html.escape(l["url"])}" rel="noopener">{typo(l["nom"])}</a></li>' for l in site.get("lien", []))
    sections = "".join(f'<li><a href="{ancre}#{i}">{typo(libelle(i, n))}</a></li>' for i, n in tout[:moitie])
    suite = "".join(f'<li><a href="{ancre}#{i}">{typo(libelle(i, n))}</a></li>' for i, n in tout[moitie:])
    return f"""<footer class="footer">
<div class="wrap">
<div class="footer__grid">
<div class="footer__brand"><a class="brand" href="{racine or "./"}"><span>{typo(site["nom"]).upper()}</span></a>
<p>{typo(site["pied"])}</p></div>
<div><h2>{T("Travaux")}</h2><ul>{sections}</ul></div>
<div><h2>{T("Parcours")}</h2><ul>{suite}<li><a href="{racine}bio/">{T("Biographie")}</a></li></ul></div>
<div><h2>{T("Contact")}</h2><ul>
<li><a href="mailto:{site["courriel"]}">{site["courriel"]}</a></li>
<li><a href="{site["linkedin"]}" rel="me noopener">LinkedIn</a></li>
<li><a href="{site["github"]}" rel="me noopener">GitHub</a></li>
{autres}</ul></div>
</div>
<div class="footer__bottom"><p>© {time.strftime("%Y")} {typo(site["nom_complet"])}.</p><p>{typo(site["ville"])}</p></div>
</div>
<div class="wordmark" data-reveal aria-hidden="true"><span class="wordmark__in" data-letters>{typo(site["signature"])}</span></div>
</footer>"""


def quai():
    """Sur téléphone : la barre du bas. Elle dit dans quelle section on se trouve, montre l'avancée dans la page,
    ouvre le sommaire et mène à la section suivante. Le script la remplit ; sans script, elle reste cachée."""
    return (f'<div class="quai" data-quai><button class="quai__lieu" type="button" data-quai-menu aria-label="{T("Ouvrir le sommaire")}">'
            f'<span class="quai__anneau"><svg viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="16"/>'
            f'<circle class="quai__trait" cx="18" cy="18" r="16" pathLength="100"/></svg><b data-quai-n>00</b></span>'
            f'<span class="quai__nom" data-quai-nom>{T("Sommaire")}</span>{icone("menu")}</button>'
            f'<a class="quai__suite" href="#contact" data-quai-suite aria-label="{T("Section suivante")}">{icone("arrow")}</a></div>')


def page(racine, titre, description, corps, site, accueil=False, chemin="", genre="WebPage", noeuds=(), fil=(), retenue=True):
    """Le gabarit commun à toutes les pages.

    genre, noeuds, fil : ce que la page dit d'elle-même aux moteurs (voir donnees_structurees).
    retenue=False : la page ne doit pas être retenue par les moteurs (page introuvable).
    """
    actifs = racine + ACTIFS
    apercu = "" if PUBLIER else f'<p class="apercu">{T("Aperçu local")}</p>'
    robots = "" if PUBLIER and retenue else '<meta name="robots" content="noindex">'
    moteurs = ""
    if retenue:
        officielle, ident = absolue(site, chemin), BIO["identite"]
        date = date_de_la_page(chemin, titre + description + corps)
        pages_du_plan.append((chemin, LANGUE, date))
        corps = corps.replace("@@date@@", date).replace("@@date longue@@", date_longue(date))
        personne = (f'\n<meta property="profile:first_name" content="{ident["prenom"]}">'
                    f'\n<meta property="profile:last_name" content="{site["nom"].split()[-1]}">'
                    # les profils de la personne, déclarés aussi dans l'en-tête : rel="me" dit « c'est la même personne »
                    f'\n<link rel="me" href="{site["linkedin"]}">\n<link rel="me" href="{site["github"]}">') if genre == "ProfilePage" else ""
        moteurs = f"""<link rel="canonical" href="{officielle}">
<link rel="alternate" hreflang="fr" href="{absolue(site, chemin, "fr")}">
<link rel="alternate" hreflang="en" href="{absolue(site, chemin, "en")}">
<link rel="alternate" hreflang="x-default" href="{absolue(site, chemin, "fr")}">
<meta property="og:type" content="{"profile" if genre == "ProfilePage" else "website"}">{personne}
<meta property="og:site_name" content="{typo(site["nom"])}">
<meta property="og:url" content="{officielle}">
<meta property="og:title" content="{typo(titre)}">
<meta property="og:description" content="{typo(description)}">
<meta property="og:locale" content="{"fr_FR" if LANGUE == "fr" else "en_GB"}">
<meta property="og:locale:alternate" content="{"en_GB" if LANGUE == "fr" else "fr_FR"}">
<meta property="og:image" content="{site["domaine"]}/{fixe(ident["carte"])}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{typo(ident["carte_alt"])}">
<meta name="twitter:card" content="summary_large_image">
{donnees_structurees(site, chemin, brut(titre), brut(description), date, genre, noeuds, fil)}"""
    return f"""<!doctype html>
<html lang="{LANGUE}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{typo(titre)}</title>
<meta name="description" content="{typo(description)}">
<meta name="author" content="{typo(site["nom_complet"])}">
<meta name="theme-color" content="#08080B">
{moteurs}
{robots}
{PREPARER_THEME}
<link rel="preload" href="{actifs}polices/sora-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{actifs}polices/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{actifs}{version("style.css")}">
<link rel="icon" href="{actifs}favicon.svg" type="image/svg+xml">
</head>
<body>
{ICONES}
<a class="skip" href="#contenu">{T("Aller au contenu")}</a>
{navigation(racine, site, accueil, chemin)}
<main id="contenu">
{corps}
</main>
{pied(racine, site, accueil)}
{quai() if accueil else ""}
{apercu}
<script src="{actifs}{version("site.js")}" defer></script>
</body>
</html>
"""


def ecrire(chemin, contenu):
    fichier = SORTIE / ("en" if LANGUE == "en" else "") / chemin
    fichier.parent.mkdir(parents=True, exist_ok=True)
    fichier.write_text(contenu, encoding="utf-8", newline="\n")


# ------------------------------------------------------------------ les sections de l'accueil
def section_hero(a):
    h, site = a["hero"], a["site"]
    faits = "".join(f'<li>{icone("check")}<span>{typo(f)}</span></li>' for f in h["faits"])
    n = len(h["titre"].split())
    # les trois rôles : une seule ligne, séparée par des points dessinés (une virgule pour les lecteurs d'écran)
    roles, rang = "", n
    for i, role in enumerate(h["roles"]):
        if i:
            roles += '<i class="hero__sep" aria-hidden="true"></i><span class="sr-only">, </span>'
        roles += f'<span class="hero__role">{mots(role, rang)}</span>'
        rang += len(role.split())
    return f"""<section class="hero" id="top" aria-labelledby="hero-title">
<div class="wrap hero__grid">
<div class="hero__copy">
<a class="pill-link" href="#contact" data-rise style="--i:0"><span class="dot" aria-hidden="true"></span><span>{typo(h["pastille"])}</span><span class="go" aria-hidden="true"><svg><use href="#i-arrow"/></svg></span></a>
<h1 class="hero__title" id="hero-title"><span class="l">{mots(h["titre"])}</span> <span class="l hero__roles">{roles}</span></h1>
<p class="hero__accroche" data-rise style="--i:7">{typo(h["accroche"])}</p>
<p class="lead hero__sub" data-rise style="--i:8">{typo(h["texte"])}</p>
<div class="hero__cta" data-rise style="--i:9">{bouton(vers_section("produit", "projets"), T("Voir mes projets"), "primary", fleche=True)}{bouton("cv/", T("CV en 60 secondes"))}</div>
<ul class="hero__facts" data-rise style="--i:10">{faits}</ul>
</div>
<div class="hero__visual"><div class="tilt" data-tilt>{telephone(ACTIFS, h["ecran"], h["ecran_alt"], "device-in", hero=True)}</div></div>
</div>
<a class="cue" href="#manifeste" data-cue aria-hidden="true" tabindex="-1"><span>{T("Défiler")}</span><i></i></a>
</section>"""


def section_preuves(a):
    items = "".join(
        f'<div class="proof__item"><p class="proof__v" data-reveal data-split>{typo(p["valeur"])}</p>'
        f'<p class="proof__l" data-reveal style="--d:{i + 2}">{typo(p["legende"])}</p></div>'
        for i, p in enumerate(a["preuve"]))
    return f'<section class="proof" aria-label="{T("En chiffres")}"><div class="wrap proof__in" style="--n:{len(a["preuve"])}">{items}</div></section>'


def section_stories(stories):
    """Les bulles. Leurs pages sont données au script en JSON ; sans script, une bulle ouvre sa première image."""
    bulles, donnees = [], []
    for k, s in enumerate(stories):
        pages = garder(s["page"])
        if not pages:
            continue
        couverture = pages[0]["image"]
        filmee = any(pg.get("video") for pg in pages)  # une story avec un film porte un petit signe « lecture »
        signe = f'<span class="bulle__film">{icone("play")}</span>' if filmee else ""
        bulles.append(f'<li><a class="bulle" href="{media(ACTIFS, couverture)}" data-story="{len(donnees)}">'
                      f'<span class="bulle__img">{image(ACTIFS, couverture, "", differee=False).replace(" fetchpriority=\"high\"", "")}{signe}</span>'
                      f'<span>{typo(s["nom"])}</span></a></li>')
        feuilles = []
        for pg in pages:
            feuille = {"src": media(ACTIFS, pg["image"]), "alt": pg["ligne"], "date": pg.get("date", ""), "ligne": texte_simple(pg["ligne"])}
            largeur, hauteur = TAILLES[pg["image"]]
            if hauteur / largeur > 1.95:
                feuille["forme"] = "haute"   # une capture d'écran de téléphone
            elif largeur / hauteur > 1.15:
                feuille["forme"] = "large"   # une photo ou une planche en largeur
            if pg.get("video"):
                feuille["video"], feuille["duree"] = film(ACTIFS, pg["video"]), pg["duree"]
            if pg.get("lien"):
                feuille["lien"] = pg["lien"]
            feuilles.append(feuille)
        donnees.append({"nom": s["nom"], "pages": feuilles})
    return (f'<section class="stories-bande" aria-label="Stories"><ul class="bulles">{"".join(bulles)}</ul>'
            f'<script type="application/json" id="stories-donnees">{json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/")}</script></section>')


def section_manifeste(a):
    return (f'<section class="manifesto" id="manifeste" aria-label="{T("En quelques mots")}"><div class="wrap">'
            f'<p class="manifesto__text" data-lit>{typo(a["manifeste"]["texte"])}</p></div></section>')


def section_profil(a):
    """Le profil : à gauche le titre, à droite l'histoire, puis les trois dimensions dans un seul cadre.

    Un trait bleu traverse le haut du cadre d'un bord à l'autre : trois colonnes, une seule ligne.
    """
    p = a["profil"]
    histoire = "".join(f'<p data-reveal style="--d:{i + 1}">{typo(t)}</p>' for i, t in enumerate(p["histoire"]))
    dimensions = ""
    for i, d in enumerate(p["dimension"]):
        preuves = "".join(f'<li>{icone("check")}<span>{typo(x)}</span></li>' for x in d["preuves"])
        dimensions += (
            f'<article class="dim" data-reveal style="--d:{i * 2}"><p class="dim__n">{typo(d["numero"])}</p>'
            f'<h3 class="dim__nom">{typo(d["nom"])}</h3><p class="dim__phrase">{typo(d["phrase"])}</p>'
            f'<ul class="dim__preuves">{preuves}</ul><p class="dim__outils">{typo(d["outils"])}</p>'
            + (f'<a class="textlink" href="#{d["ancre"]}">{typo(d["lien"])}{icone("arrow")}</a>'
               if d.get("ancre") in SECTIONS_ACTIVES else "") + "</article>")
    # le lien du bas mène au produit : il disparaît si la section n'est pas affichée
    suite_du_fil = (f'<a class="textlink" href="#produit">{typo(p["fil_lien"])}{icone("arrow")}</a>'
                    if "produit" in SECTIONS_ACTIVES and p.get("fil_lien") else "")
    return f"""<section class="section" id="profil" aria-labelledby="profil-titre">
<div class="wrap">
<header class="profil__tete"><div><p class="kicker" data-reveal>{typo(p["sur_titre"])}</p>
<h2 class="h2" id="profil-titre" data-reveal data-split>{typo(p["titre"])}</h2></div>
<div class="profil__histoire">{histoire}<p data-reveal style="--d:4"><a class="textlink" href="bio/">{T("Lire la biographie complète")}{icone("arrow")}</a></p></div></header>
<div class="trio" style="--n:{len(p["dimension"])}" data-reveal><div class="trio__fil" aria-hidden="true"><i></i></div>{dimensions}
<p class="trio__bas"><span>{typo(p["fil"])}</span>{suite_du_fil}</p></div>
</div>
</section>"""


def section_produit(a, fiches):
    """Le produit ou le projet phare : ses écrans en rangée, trois temps forts, puis l'appel à l'essayer."""
    n = a["produit"]
    ecrans = "".join(
        f'<li>{telephone(ACTIFS, e["f"], e["legende"])}<p class="rail__l">{typo(e["legende"])}</p></li>' for e in n.get("ecran", []))
    temps = "".join(
        f'<article class="mode"><p class="mode__tag">{typo(t["etiquette"])}</p><h3 class="mode__name">{typo(t["nom"])}</h3>'
        f'<p>{typo(t["texte"])}</p></article>' for t in n.get("temps", []))
    eventail = "".join(telephone(ACTIFS, f, "", attributs=f'data-fan-i="{i}"')
                       for i, f in enumerate(n.get("eventail", [])))
    etude = bouton(f'projets/{n["fiche"]}/', T("Lire l'étude de cas"), fleche=True) if n.get("fiche") in fiches else ""
    # le badge Google Play ne s'affiche que si [produit] play est rempli ; le bouton du site, si [produit] url l'est
    boutique = (f'<a class="play" href="{html.escape(n["play"])}" rel="noopener"><img src="{ACTIFS}images/google-play-{LANGUE}.webp" '
                f'alt="{T("Disponible sur Google Play")}" width="162" height="48" loading="lazy"></a>' if n.get("play") else "")
    site_du_produit = bouton(n["url"], n["url_nom"]) if n.get("url") else ""
    # la rangée d'écrans et les temps forts sont facultatifs
    rangee = (f'<div class="rail" data-defile data-defile-pilote tabindex="0" role="region" aria-label="{typo(n["menu"])}">'
              f'<ul class="rail__in">{ecrans}</ul></div>' if ecrans else "")
    temps = f'<div class="power power--temps" style="--n:{len(n["temps"])}" data-reveal>{temps}</div>' if temps else ""
    return f"""<section class="section" id="produit" aria-labelledby="produit-titre">
<div class="wrap">{tete(n, centre=True).replace('<h2 class="h2"', '<h2 class="h2" id="produit-titre"')}</div>
{rangee}
<div class="wrap">
{temps}
<div class="cta" data-cta data-reveal>
<div class="cta__copy"><h3 class="h2">{typo(n["appel_titre"])}</h3><p class="lead">{typo(n["appel_texte"])}</p>
<div class="cta__actions">{boutique}{etude}{site_du_produit}</div></div>
<div class="fan" data-fan aria-hidden="true">{eventail}</div>
</div>
</div>
</section>"""


def section_ia(a):
    cartes = "".join(
        f'<article class="cell draw" data-spot data-reveal style="--d:{i % 3}">{icone(c["icone"])}'
        f'<h3>{typo(c["titre"])}</h3><p>{typo(c["texte"])}</p>{etiquette(c)}</article>'
        for i, c in enumerate(garder(a["ia"]["carte"])))
    return (f'<section class="section" id="ia"><div class="wrap">{tete(a["ia"])}<div class="grid9" data-defile>{cartes}</div>'
            f'{bloc_veille(a["ia"]["veille"]) if a["ia"].get("veille") else ""}</div></section>')


def bloc_veille(v):
    """Le zoom sur une réalisation : à gauche un message d'exemple, à droite un entonnoir en quelques étapes."""
    etapes = "".join(
        f'<li data-reveal style="--d:{i}"><div class="etape__tete"><span class="etape__n">{i + 1:02d}</span>'
        f'<h4>{typo(e["nom"])}</h4><span class="etape__v">{typo(e["valeur"])}</span></div>'
        f'<div class="etape__barre" aria-hidden="true"><i style="--part:{e["part"]}%"></i></div><p>{typo(e["texte"])}</p></li>'
        for i, e in enumerate(v["etape"]))
    chiffres = "".join(f"<li>{typo(c)}</li>" for c in v["message_chiffres"])
    return f"""<article class="veille" id="veille">
<div class="veille__copy"><p class="kicker" data-reveal>{typo(v["sur_titre"])}</p>
<h3 class="h3" data-reveal data-split>{typo(v["titre"])}</h3><p class="lead" data-reveal style="--d:2">{typo(v["texte"])}</p>
<figure class="brief" data-reveal style="--d:3"><div class="brief__bulle">
<p class="brief__de">{icone("send")}<span>{typo(v["message_canal"])}</span><time>{typo(v["message_heure"])}</time></p>
<p class="brief__t">{typo(v["message_titre"])}</p><ul class="brief__c">{chiffres}</ul>
<p class="brief__s">{icone("arrow")}<span>{typo(v["message_suite"])}</span></p></div>
<figcaption class="legende">{typo(v["message_legende"])}</figcaption></figure></div>
<ol class="entonnoir">{etapes}</ol>
</article>"""


def section_dev(a, fiches):
    morceaux = []
    for i, p in enumerate(garder(a["dev"].get("projet", []))):
        liens = "".join(f'<a class="textlink" href="{html.escape(l["url"])}" rel="noopener">{typo(l["nom"])}{icone("arrow")}</a>'
                        for l in p.get("liens", []))
        if p.get("fiche") in fiches:
            liens += f'<a class="textlink" href="projets/{p["fiche"]}/">{T("Lire l'étude de cas")}{icone("arrow")}</a>'
        morceaux.append(
            f'<article class="why__item draw" data-reveal style="--d:{i % 2}"><div class="why__top"><span class="why__n">{typo(p["annee"])}</span>{icone(p["icone"])}</div>'
            f'<h3>{typo(p["titre"])}</h3><p>{typo(p["texte"])}</p>{etiquette(p)}<p class="why__liens">{liens}</p></article>')
    # le projet en vedette et la grille des autres projets sont facultatifs l'un comme l'autre
    vedette = bloc_vedette(a["dev"]["vedette"], fiches) if a["dev"].get("vedette") else ""
    autres = f'<div class="why">{"".join(morceaux)}</div>' if morceaux else ""
    return f'<section class="section" id="projets"><div class="wrap">{tete(a["dev"])}{vedette}{autres}</div></section>'


def bloc_vedette(v, fiches):
    """Le projet mis en avant : son film, ses chiffres et, bien en vue, le bouton qui l'ouvre.

    Le film se lance seul quand il arrive à l'écran. Un clic ouvre la story du même nom en plein écran ;
    sans JavaScript, le lien ouvre simplement le film.
    """
    faits = "".join(f'<div><dt>{typo(f["valeur"])}</dt><dd>{typo(f["legende"])}</dd></div>' for f in v.get("fait", []))
    faits = f'<dl class="vedette__faits" data-reveal style="--d:4">{faits}</dl>' if faits else ""
    role = f'<p class="vedette__role" data-reveal>{typo(v["role"])}</p>' if v.get("role") else ""
    mention = f'<p class="legende" data-reveal>{typo(v["mention"])}</p>' if v.get("mention") else ""
    etude = (f'<a class="textlink" href="projets/{v["fiche"]}/">{T("Lire l'étude de cas")}{icone("arrow")}</a>'
             if v.get("fiche") in fiches else "")
    adresse_film = film(ACTIFS, v["film"])
    return f"""<article class="vedette" id="{v["id"]}" aria-labelledby="{v["id"]}-titre">
<div class="vedette__copy">
<p class="kicker" data-reveal>{typo(v["sur_titre"])}</p>
<h3 class="h2" id="{v["id"]}-titre" data-reveal data-split>{typo(v["titre"])}</h3>
<p class="vedette__phrase" data-reveal style="--d:1">{typo(v["phrase"])}</p>
<p class="lead" data-reveal style="--d:2">{typo(v["texte"])}</p>
<div class="cta__actions cta__actions--gauche" data-reveal style="--d:3">{bouton(v["url"], v["ouvrir"], "primary", fleche=True)}{bouton(v["url2"], v["bouton2"]) if v.get("url2") else ""}</div>
<p class="vedette__liens" data-reveal style="--d:3"><a class="textlink" href="{html.escape(v["url"])}" rel="noopener">{icone("globe")}{typo(v["adresse"])}</a>{etude}</p>
{faits}
{role}
{mention}
</div>
<div class="vedette__scene" data-reveal style="--d:2">
<a class="film" href="{adresse_film}" data-film data-ouvre-story="{typo(v["story"])}" aria-label="{typo(v["film_titre"])}">
<video muted loop playsinline preload="none" poster="{media(ACTIFS, v["affiche"])}" width="810" height="1440"><source src="{adresse_film}" type="video/mp4"></video>
<span class="film__badge"><span class="film__play">{icone("play")}</span><span>{typo(v["film_titre"])}</span></span></a>
{telephone(ACTIFS, v["ecran"], v["ecran_alt"], classes="vedette__tel")}
</div>
</article>"""


def section_uiux(a):
    """Le design d'interface. Chaque bloc est facultatif : il ne s'affiche que si ses lignes sont dans accueil.toml."""
    u = a["uiux"]

    def titre(cle):
        return (f'<div class="bloc-titre"><h3 class="h3" data-reveal data-split>{typo(u[cle + "_titre"])}</h3>'
                f'<p class="lead" data-reveal style="--d:2">{typo(u[cle + "_texte"])}</p></div>')

    blocs, rangee = [], ""
    if u.get("planche"):  # la grande planche du haut
        legende = f'<p class="legende" data-reveal>{typo(u["planche_legende"])}</p>' if u.get("planche_legende") else ""
        blocs.append(f'<figure class="cadre" data-reveal="image">{agrandissable(ACTIFS, u["planche"], u["planche_alt"], indice=True)}</figure>{legende}')
    if u.get("maquette"):  # les planches détaillées
        planches = "".join(f'<figure class="cadre" data-reveal style="--d:{i}">{agrandissable(ACTIFS, p["f"], p["alt"], indice=True)}</figure>'
                           for i, p in enumerate(u["maquette"]))
        blocs.append(f'{titre("planches")}<div class="planches" data-galerie>{planches}</div>')
    if u.get("variante"):  # une rangée de captures nommées
        variantes = "".join(
            f'<li data-reveal style="--d:{i}">{telephone(ACTIFS, v["f"], v["nom"])}<p class="voix__n">{typo(v["nom"])}</p>'
            f'<p class="voix__c">{typo(v["caractere"])}</p></li>' for i, v in enumerate(u["variante"]))
        blocs.append(f'{titre("variantes")}<ul class="voix" data-defile>{variantes}</ul>')
    if u.get("detail_ecran"):  # un détail, texte à gauche et téléphone à droite
        blocs.append(f'<div class="duo"><div><h3 class="h3" data-reveal data-split>{typo(u["detail_titre"])}</h3>'
                     f'<p class="lead" data-reveal style="--d:2">{typo(u["detail_texte"])}</p></div>'
                     f'<div class="duo__visuel" data-reveal style="--d:1">{telephone(ACTIFS, u["detail_ecran"], u["detail_alt"])}</div></div>')
    if u.get("ecran"):  # la rangée de captures du bas, à faire glisser
        ecrans = "".join(f'<li>{telephone(ACTIFS, e["f"], e["legende"])}<p class="rail__l">{typo(e["legende"])}</p></li>' for e in u["ecran"])
        blocs.append(titre("ecrans"))
        rangee = (f'<div class="rail rail--libre" data-defile tabindex="0" role="region" aria-label="{typo(u["ecrans_titre"])}">'
                  f'<ul class="rail__in">{ecrans}</ul></div>')
    corps = "\n".join(blocs)
    return f"""<section class="section" id="uiux">
<div class="wrap">{tete(u)}
{corps}
</div>
{rangee}
</section>"""


def section_graphisme(a):
    """Une série par client : à gauche son nom et son genre, à droite ses visuels en colonnes."""
    series = []
    for s in garder(a["graphisme"]["serie"]):
        visuels = "".join(f'<figure class="visuel" data-reveal style="--d:{i % s["colonnes"]}">{agrandissable(ACTIFS, v["f"], v["alt"])}</figure>'
                          for i, v in enumerate(s["images"]))
        nombre = f'{len(s["images"])} {T("visuels")}' if len(s["images"]) > 1 else T("1 visuel")
        series.append(
            f'<article class="serie"><header class="serie__tete"><p class="kicker" data-reveal>{typo(s["genre"])}</p>'
            f'<h3 class="h3" data-reveal data-split>{typo(s["titre"])}</h3><p class="lead" data-reveal style="--d:2">{typo(s["texte"])}</p>'
            f'<p class="serie__n" data-reveal style="--d:3">{nombre}</p>{etiquette(s)}</header>'
            f'<div class="serie__mur" data-galerie style="--colonnes:{s["colonnes"]}">{visuels}</div></article>')
    return f'<section class="section" id="graphisme"><div class="wrap">{tete(a["graphisme"])}{"".join(series)}</div></section>'


def section_atelier(a):
    t = a["atelier"]
    notes = "".join(f'<figure class="papier" data-reveal style="--d:{i % 2 * 2}">{agrandissable(ACTIFS, n["f"], n["alt"])}{etiquette(n)}</figure>'
                    for i, n in enumerate(garder(t.get("note", []))))
    lignes = "".join(f'<div><dt>{typo(l["nom"])}</dt><dd>{typo(l["texte"])}</dd></div>' for l in t["ligne"])
    return f"""<section class="section" id="loisirs">
<div class="wrap atelier">
<div>{tete(t)}<div data-reveal><dl class="facts">{lignes}</dl></div></div>
<div class="papiers" data-galerie>{notes}</div>
</div>
</section>"""


def section_parcours(a):
    p = a["parcours"]
    etapes = "".join(f'<div><dt>{typo(e["date"])}</dt><dd><b>{typo(e["titre"])}</b><span>{typo(e["detail"])}</span></dd></div>'
                     for e in p["etape"])
    documents = "".join(
        f'<figure class="document" data-reveal style="--d:{i}">{agrandissable(ACTIFS, d["f"], d["alt"])}<figcaption>{typo(d["titre"])}</figcaption></figure>'
        for i, d in enumerate(garder(p.get("document", []))))
    return f"""<section class="section" id="diplomes" aria-labelledby="parcours-titre">
<div class="wrap founder">
<div class="founder__id">
<p class="kicker" data-reveal>{typo(p["sur_titre"])}</p>
<h2 class="founder__name" id="parcours-titre" data-reveal data-split>{typo(p["titre"])}</h2>
<p class="founder__role" data-reveal style="--d:3">{typo(p["role"])}</p>
<figure class="founder__photo" data-reveal="image">{image(ACTIFS, p["photo"], p["photo_alt"])}</figure>
<p class="legende" data-reveal>{typo(p["photo_legende"])}</p>
</div>
<div data-reveal style="--d:2"><dl class="facts facts--parcours">{etapes}</dl>
<div class="documents" data-galerie data-defile>{documents}</div>
<p class="legende">{T("Les informations personnelles des attestations sont floutées.")}</p></div>
</div>
</section>"""


def section_documents(a):
    cartes = "".join(
        f'<article class="fichier" data-reveal style="--d:{i}"><a class="fichier__vue" href="{ACTIFS}documents/{d["fichier"]}">{image(ACTIFS, d["f"], d["alt"])}</a>'
        f'<div class="fichier__bas"><h3>{typo(d["titre"])}</h3>{bouton(ACTIFS + "documents/" + d["fichier"], T("Télécharger le PDF"), "ghost", "doc", petit=True)}</div></article>'
        for i, d in enumerate(garder(a["documents"]["fichier"])))
    return (f'<section class="section" id="documents"><div class="wrap">{tete(a["documents"])}<div class="fichiers">{cartes}</div>'
            f'<p class="legende"><a class="textlink" href="cv/">{T("Lire la version courte, en 60 secondes")}{icone("arrow")}</a></p></div></section>')


def section_album(a, album):
    """Les photos en mosaïque : la première occupe quatre cases."""
    photos = "".join(
        f'<figure class="album__photo" data-reveal style="--d:{i % 4}">{agrandissable(ACTIFS, p["image"], p["alt"])}'
        f'<figcaption>{typo(p["ligne"])}</figcaption>{etiquette(p)}</figure>' for i, p in enumerate(garder(album["photo"])))
    return f'<section class="section" id="album"><div class="wrap">{tete(a["carnet"])}<div class="album" data-galerie>{photos}</div></div></section>'


def section_contact(a):
    c, site = a["contact"], a["site"]
    return f"""<section class="section" id="contact">
<div class="wrap"><div class="cta cta--simple" data-reveal>
<div class="cta__copy"><p class="kicker">{typo(c["sur_titre"])}</p><h2 class="h2" data-reveal data-split>{typo(c["titre"])}</h2><p class="lead">{typo(c["texte"])}</p>
<div class="cta__actions">{bouton("mailto:" + site["courriel"], T("M'écrire"), "primary", "mail")}{bouton(site["linkedin"], "LinkedIn", moi=True)}{bouton(site["github"], "GitHub", moi=True)}</div>
<a class="textlink" href="cv/">{T("CV en 60 secondes")}{icone("arrow")}</a></div>
</div></div>
</section>"""


# ------------------------------------------------------------------ les pages secondaires
def page_cv(a):
    racine, cv, site = "../", a["cv"], a["site"]
    competences = "".join(f'<tr><th>{typo(c["nom"])}</th><td>{typo(c["outils"])}</td></tr>' for c in cv["competence"])
    pdf = (f'<div class="cta__actions cta__actions--gauche">{bouton(racine + ACTIFS + "documents/" + cv["pdf_fr"], T("CV en français (PDF)"), "ghost", "doc")}'
           f'{bouton(racine + ACTIFS + "documents/" + cv["pdf_en"], T("CV en anglais (PDF)"), "ghost", "doc")}</div>')
    etude = f'<p><a href="{racine}projets/{cv["etude"]}/">{T("Lire l'étude de cas")}</a></p>' if cv.get("etude") else ""
    diplomes = f'<p><a href="{racine}#diplomes">{T("Voir les diplômes et certificats")}</a></p>' if "diplomes" in SECTIONS_ACTIVES else ""
    corps = f"""<article class="doc"><div class="doc__in">
<header class="doc__head"><p class="kicker">{T("Version recruteur")}</p><h1>{typo(cv["titre"])}</h1><p class="intro">{typo(cv["qui"])}</p>
<p class="intro"><strong>{typo(cv["recherche"])}</strong></p>
<div class="cta__actions cta__actions--gauche">{bouton("mailto:" + site["courriel"], T("M'écrire"), "primary", "mail")}{bouton(site["linkedin"], "LinkedIn", moi=True)}{bouton(site["github"], "GitHub", moi=True)}</div>{pdf}</header>
<h2>{T("Trois preuves")}</h2><ol>{"".join(f"<li>{typo(p)}</li>" for p in cv["preuves"])}</ol>
{etude}
<h2>{T("Formation")}</h2><ul>{"".join(f"<li>{typo(f)}</li>" for f in cv["formation"])}</ul>
{diplomes}
<h2>{T("Compétences")}</h2><div class="table"><table>{competences}</table></div>
<h2>{T("Langues")}</h2><p>{typo(cv["langues"])}</p>
</div></article>"""
    ecrire("cv/index.html", page(racine, f'CV, {site["nom"]}', cv["qui"], corps, site, chemin="cv/", fil=[("CV", "cv/")]))


def page_bio(a):
    """La biographie : « Qui est cette personne ? ». Écrite à la troisième personne, question par question,
    pour être lue, citée et comprise sans le reste du site."""
    racine, site, p, ident = "../", a["site"], BIO["page"], BIO["identite"]
    faits = "".join(f'<tr><th scope="row">{typo(f["nom"])}</th><td>{typo(f["valeur"])}</td></tr>' for f in p["fait"])
    competences = "".join(f'<tr><th scope="row">{typo(c["nom"])}</th><td>{typo(c["outils"])}</td></tr>' for c in a["cv"]["competence"])
    profils = (f'<ul><li><a href="{site["linkedin"]}" rel="me noopener">LinkedIn</a></li>'
               f'<li><a href="{site["github"]}" rel="me noopener">GitHub</a></li>'
               + "".join(f'<li><a href="{html.escape(l["url"])}" rel="noopener">{typo(l["nom"])}</a></li>' for l in site.get("lien", [])) +
               f'<li><a href="mailto:{site["courriel"]}">{site["courriel"]}</a></li></ul>')
    suite = ""
    for partie in p["partie"]:
        suite += f'<h2>{typo(partie["titre"])}</h2>' + "".join(f"<p>{typo(x)}</p>" for x in partie.get("textes", []))
        if partie.get("liste"):
            suite += "<ul>" + "".join(f"<li>{typo(x)}</li>" for x in partie["liste"]) + "</ul>"
        if partie.get("competences"):
            suite += f'<div class="table"><table>{competences}</table></div>'
        if partie.get("profils"):
            suite += profils
        # un lien vers une section de l'accueil ne s'affiche que si cette section existe
        if partie.get("lien") and not (partie["vers"].startswith("#") and partie["vers"][1:] not in SECTIONS_ACTIVES):
            vers = partie["vers"]
            cible, externe = (site[vers], ' rel="noopener"') if vers in site else (racine + vers, "")
            suite += f'<p><a href="{cible}"{externe}>{typo(partie["lien"])}</a></p>'
    corps = f"""<article class="doc bio"><div class="doc__in">
<header class="doc__head"><div class="bio__tete"><div><p class="kicker">{typo(p["sur_titre"])}</p><h1>{typo(p["titre"])}</h1></div>
<figure class="bio__portrait"><img src="{racine}{ACTIFS}{fixe(ident["portrait"])}" width="800" height="800" alt="{typo(p["portrait_alt"])}" fetchpriority="high"></figure></div>
{"".join(f'<p class="intro">{typo(x)}</p>' for x in p["resume"])}
<div class="cta__actions cta__actions--gauche">{bouton(racine or "./", T("Voir le portfolio"), "primary", fleche=True)}{bouton(racine + "cv/", T("CV en 60 secondes"))}</div></header>
<h2>{typo(p["en_bref"])}</h2><div class="table"><table>{faits}</table></div>
{suite}
<p class="doc__end">{typo(p["fin"])} {typo(p["maj"] + (" : " if LANGUE == "fr" else ": "))}<time datetime="@@date@@">@@date longue@@</time>.</p>
</div></article>"""
    ecrire("bio/index.html", page(racine, p["titre_onglet"], p["description"], corps, site, chemin="bio/", genre="ProfilePage",
                                  fil=[(p["sur_titre"], "bio/")]))


def page_projet(p, site):
    racine = "../../"
    captures = "".join(f'<figure>{agrandissable(racine + ACTIFS, i["f"], i["alt"])}</figure>' for i in p.get("images", []))
    parties = [(T("Le problème"), "".join(f"<p>{typo(t)}</p>" for t in p.get("probleme", []))),
               (T("Mon rôle"), "".join(f"<p>{typo(t)}</p>" for t in p.get("role", []))),
               (T("En images"), f'<div class="captures" data-galerie>{captures}</div>' if captures else ""),
               (T("Les choix"), "<ul>" + "".join(f"<li>{typo(t)}</li>" for t in p["choix"]) + "</ul>" if p.get("choix") else ""),
               (T("Le résultat"), "<ul>" + "".join(f"<li>{typo(t)}</li>" for t in p["resultat"]) + "</ul>" if p.get("resultat") else ""),
               (T("Les liens"), "<ul>" + "".join(f'<li><a href="{html.escape(l["url"])}" rel="noopener">{typo(l["nom"])}</a></li>'
                                              for l in p["liens"]) + "</ul>" if p.get("liens") else "")]
    suite = "".join(f"<h2>{titre}</h2>{contenu}" for titre, contenu in parties if contenu)
    mention = f'<p class="doc__end">{typo(p["mention"])}</p>' if p.get("mention") else ""
    ouvrir = (f'<div class="cta__actions cta__actions--gauche">{bouton(p["url"], p["ouvrir"], "primary", fleche=True)}</div>'
              if p.get("url") else "")
    corps = f"""<article class="doc"><div class="doc__in doc__in--large">
<header class="doc__head"><p class="kicker">{T("Étude de cas")}</p><h1>{typo(p["nom"])}</h1><p class="intro">{typo(p["phrase"])}</p>{etiquette(p)}{ouvrir}</header>
{suite}{mention}
</div></article>"""
    chemin = f'projets/{p["id"]}/'
    # le projet lui-même, décrit pour les moteurs : son nom, ce qu'il est, qui l'a fait, où le voir
    oeuvre = {"@type": "CreativeWork", "@id": absolue(site, chemin) + "#projet", "name": p["nom"], "description": brut(p["phrase"]),
              "creator": {"@id": site["domaine"] + "/#moi"}, "inLanguage": LANGUE, "mainEntityOfPage": absolue(site, chemin)}
    if p.get("url"):
        oeuvre["url"] = p["url"]
    if p.get("liens"):
        oeuvre["sameAs"] = [lien["url"] for lien in p["liens"]]
    if p.get("images"):
        oeuvre["image"] = [site["domaine"] + "/medias/" + i["f"] + ".webp" for i in p["images"][:3]]
    ecrire(f'{chemin}index.html', page(racine, f'{p["nom"]}, {site["nom"]}', p["phrase"], corps, site, chemin=chemin,
                                       noeuds=[oeuvre], fil=[(p["nom"], chemin)]))


# ------------------------------------------------------------------ l'assemblage
def vider_sortie():
    """Supprime sortie/. Sous Windows, un antivirus ou l'aperçu peut tenir un dossier un instant : on réessaie."""
    for essai in range(8):
        try:
            if SORTIE.exists():
                shutil.rmtree(SORTIE)
            return
        except PermissionError:
            time.sleep(0.4)
    raise SystemExit("Impossible de vider sortie/ : fermer ce qui l'utilise, puis relancer.")


SECTIONS = ["hero", "preuves", "stories", "manifeste", "profil", "produit", "ia", "projets", "uiux", "graphisme",
            "parcours", "documents", "loisirs", "album", "contact"]


def assembler():
    """Assemble toutes les pages de la langue en cours.

    Les sections de l'accueil et leur ordre viennent de contenu/accueil.toml ([site] sections).
    Sans cette ligne, toutes les sections s'affichent, dans l'ordre de SECTIONS.
    """
    global BIO
    a, album, BIO = lire("accueil.toml"), lire("carnet.toml"), lire("bio.toml")
    site = a["site"]
    fiches = {p["id"]: p for p in garder(lire("projets.toml")["projet"])}
    fabriques = {
        "hero": lambda: section_hero(a), "preuves": lambda: section_preuves(a),
        "stories": lambda: section_stories(lire("stories.toml")["story"]), "manifeste": lambda: section_manifeste(a),
        "profil": lambda: section_profil(a), "produit": lambda: section_produit(a, fiches), "ia": lambda: section_ia(a),
        "projets": lambda: section_dev(a, fiches), "uiux": lambda: section_uiux(a), "graphisme": lambda: section_graphisme(a),
        "parcours": lambda: section_parcours(a), "documents": lambda: section_documents(a),
        "loisirs": lambda: section_atelier(a), "album": lambda: section_album(a, album), "contact": lambda: section_contact(a)}
    choisies = site.get("sections", SECTIONS)
    inconnues = [s for s in choisies if s not in fabriques]
    if inconnues or len(set(choisies)) != len(choisies):
        raise SystemExit(f"accueil.toml, [site] sections : nom inconnu ou en double ({', '.join(inconnues) or 'doublon'}). "
                         f"Noms possibles : {', '.join(SECTIONS)}.")
    manquantes = [s for s in ("hero", "contact") if s not in choisies]
    if manquantes:
        raise SystemExit(f"accueil.toml, [site] sections : {' et '.join(manquantes)} ne se retire pas (les boutons de la page y mènent).")
    SECTIONS_ACTIVES[:] = [ANCRES.get(s, s) for s in choisies]
    # le nom de chaque section dans les menus vient de son sur-titre : renommer une section se fait dans le contenu
    LIBELLES.clear()
    for ancre, cle in (("profil", "profil"), ("ia", "ia"), ("projets", "dev"), ("uiux", "uiux"), ("graphisme", "graphisme"),
                       ("documents", "documents"), ("loisirs", "atelier"), ("album", "carnet"), ("contact", "contact")):
        if cle in a:
            LIBELLES[ancre] = (a[cle].get("menu", a[cle]["sur_titre"]),) * 2
    if "produit" in a:
        LIBELLES["produit"] = (a["produit"]["menu"],) * 2
    if "parcours" in a and a["parcours"].get("menu"):
        LIBELLES["diplomes"] = (a["parcours"]["menu"], a["parcours"].get("menu_court", a["parcours"]["menu"]))
    corps = "\n".join(fabriques[s]() for s in choisies)
    titre = site["titre"]
    ecrire("index.html", page("", titre, site["description"], corps, site, accueil=True, genre="ProfilePage"))
    for projet in fiches.values():
        page_projet(projet, site)
    page_cv(a)
    page_bio(a)
    if LANGUE == "fr":
        page_introuvable(site)
    else:
        texte_pour_les_ia(a, fiches)


def page_introuvable(site):
    """La page servie pour une adresse qui n'existe pas. Ses chemins partent de la racine du site."""
    corps = f"""<section class="section introuvable"><div class="wrap"><p class="kicker">404</p>
<h1 class="h2">Page introuvable.</h1><p class="lead">Cette page n'existe pas, ou elle a changé d'adresse.</p>
<div class="cta__actions cta__actions--gauche">{bouton("/", "Revenir à l'accueil", "primary", fleche=True)}{bouton("/en/", "English version")}</div>
</div></section>"""
    ecrire("404.html", page("/", f'Page introuvable, {site["nom"]}', "Page introuvable.", corps, site, retenue=False))


def cle_indexnow():
    """La clé IndexNow du site : 32 caractères tirés au hasard au premier assemblage, puis gardés dans indexnow.txt."""
    fichier = ICI / "indexnow.txt"
    if not fichier.exists():
        import secrets
        fichier.write_text(secrets.token_hex(16) + "\n", encoding="utf-8")
    return fichier.read_text(encoding="utf-8").strip()


CLE_INDEXNOW = cle_indexnow()
# Les robots des assistants d'IA, nommés un par un : ceux qui lisent pour répondre, ceux qui construisent un index
# de recherche, ceux qui collectent pour l'entraînement. Les noms d'OpenAI, Anthropic, Perplexity, Google, Apple
# et Mistral viennent de leur documentation ; ceux de xAI (Grok) ne sont cités que par des annuaires de robots.
ROBOTS_IA = ["GPTBot", "OAI-SearchBot", "ChatGPT-User",                      # OpenAI (ChatGPT)
             "ClaudeBot", "Claude-SearchBot", "Claude-User",                 # Anthropic (Claude)
             "Google-Extended",                                              # Google (Gemini)
             "PerplexityBot", "Perplexity-User",                             # Perplexity
             "MistralAI-User", "MistralAI-Index", "MistralAI-Training",      # Mistral (Le Chat)
             "GrokBot", "xAI-Grok", "xAI-SearchBot", "Grok-DeepSearch",      # xAI (Grok)
             "Meta-WebIndexer", "Meta-ExternalAgent", "Meta-ExternalFetcher", "FacebookBot",  # Meta AI
             "Applebot-Extended", "Amazonbot",                               # Apple, Amazon
             "Bravebot", "DuckAssistBot", "YouBot", "cohere-ai", "CCBot"]    # Brave, DuckDuckGo, You.com, Cohere, Common Crawl


def texte_pour_les_ia(a, fiches):
    """llms.txt : le résumé du site en texte simple, à la racine, pour les assistants d'IA qui le lisent.

    Il est écrit en anglais (appelé pendant l'assemblage de la version anglaise) et reprend la biographie :
    une seule source, donc jamais deux versions des mêmes faits.
    """
    site, p, ident = a["site"], BIO["page"], BIO["identite"]
    lignes = [f'# {site["nom"]}', "", "> " + brut(p["description"]), "",
              f'Official website of {site["nom"]}: {site["domaine"]}/. Full name: {site["nom_complet"]}. '
              f'Also written: {", ".join(ident["autres_noms"][1:])}. All these names refer to the same person.', "",
              "## Key facts", ""]
    lignes += [f'- {f["nom"]}: {brut(f["valeur"])}' for f in p["fait"]]
    for partie in p["partie"]:
        if partie.get("profils"):
            continue
        lignes += ["", "## " + partie["titre"]]
        for texte in partie.get("textes", []):
            lignes += ["", brut(texte)]
        lignes += [""] + ["- " + brut(x) for x in partie.get("liste", [])] if partie.get("liste") else []
        lignes += [""] + [f'- {c["nom"]}: {c["outils"]}' for c in a["cv"]["competence"]] if partie.get("competences") else []
    lignes += ["", "## Pages", "",
               f'- [Biography]({absolue(site, "bio/")}): who {site["nom"]} is, question by question',
               f'- [Portfolio]({absolue(site, "")}): projects, design, degrees and certificates',
               f'- [CV in 60 seconds]({absolue(site, "cv/")}): the short version for recruiters']
    lignes += [f'- [{f["nom"]}, case study]({absolue(site, "projets/" + f["id"] + "/")})' for f in fiches.values()]
    lignes += [f'- [Version française]({absolue(site, "", "fr")}), [biographie en français]({absolue(site, "bio/", "fr")})',
               "", "## Official profiles", "",
               f'- LinkedIn: {site["linkedin"]}', f'- GitHub: {site["github"]}',
               *[f'- {l["nom"]}: {l["url"]}' for l in site.get("lien", [])], f'- Email: {site["courriel"]}', ""]
    (SORTIE / "llms.txt").write_text("\n".join(lignes), encoding="utf-8", newline="\n")


def fichiers_des_moteurs(site):
    """robots.txt et sitemap.xml : ce qui est ouvert à la lecture, et la liste des pages avec leur date.

    Tout le site est ouvert, aux moteurs de recherche comme aux assistants d'IA : c'est ce qui leur permet
    de répondre à « Qui est cette personne ? ». Les robots des IA sont nommés un par un pour que ce soit dit clairement.
    """
    rang = {"": 0, "bio/": 1, "cv/": 2}
    portrait = site["domaine"] + "/" + tomllib.loads((ICI / "contenu" / "bio.toml").read_text(encoding="utf-8"))["identite"]["portrait"]
    plan = ""
    for chemin, langue, date in sorted(pages_du_plan, key=lambda e: (rang.get(e[0], 3), e[0], e[1] != "fr")):
        versions = "".join(f'<xhtml:link rel="alternate" hreflang="{code}" href="{absolue(site, chemin, l)}"/>'
                           for code, l in (("fr", "fr"), ("en", "en"), ("x-default", "fr")))
        image = f"<image:image><image:loc>{portrait}</image:loc></image:image>" if chemin == "bio/" else ""
        plan += f"<url><loc>{absolue(site, chemin, langue)}</loc><lastmod>{date}</lastmod>{versions}{image}</url>\n"
    (SORTIE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        f"{plan}</urlset>\n", encoding="utf-8", newline="\n")
    ia = "".join(f"User-agent: {robot}\n" for robot in ROBOTS_IA)
    (SORTIE / "robots.txt").write_text(
        f'# {site["domaine"].split("//")[-1]} : tout le site est ouvert à la lecture.\n'
        "# Les moteurs de recherche peuvent le référencer, les assistants d'IA peuvent le lire, le citer et l'apprendre.\n\n"
        "User-agent: *\nContent-Signal: search=yes, ai-input=yes, ai-train=yes\nAllow: /\n\n"
        f"{ia}Allow: /\n\n"
        f'Sitemap: {site["domaine"]}/sitemap.xml\n', encoding="utf-8", newline="\n")
    # IndexNow : le fichier que Bing et les moteurs associés lisent pour vérifier que l'annonce vient bien du site
    # (voir outils/prevenir_les_moteurs.py, à lancer après une mise en ligne)
    (SORTIE / f"{CLE_INDEXNOW}.txt").write_text(CLE_INDEXNOW, encoding="utf-8")


def entetes_de_securite(site):
    """_headers : lu par Cloudflare Pages, il ajoute ces en-têtes à chaque réponse.

    La règle Content-Security-Policy n'autorise que les fichiers du site. Le seul script écrit dans la page
    (celui qui choisit le thème avant l'affichage) est autorisé par son empreinte, calculée ici.
    """
    script = PREPARER_THEME.removeprefix("<script>").removesuffix("</script>")
    empreinte = base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode()
    regles = "; ".join([
        "default-src 'self'", f"script-src 'self' 'sha256-{empreinte}'", "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data:", "font-src 'self'", "object-src 'none'", "base-uri 'self'", "form-action 'none'",
        "frame-ancestors 'none'"])
    # Avec un domaine à soi, l'adresse technique de l'hébergeur ne doit pas être référencée à sa place.
    # Sans domaine (le site vit à l'adresse .pages.dev), on la laisse aux moteurs.
    secours = "" if ".pages.dev" in site["domaine"] else "https://:projet.pages.dev/*\n  X-Robots-Tag: noindex\n"
    (SORTIE / "_headers").write_text(f"""/*
  Content-Security-Policy: {regles}
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()

/medias/*
  Cache-Control: public, max-age=604800

/videos/*
  Cache-Control: public, max-age=604800

/polices/*
  Cache-Control: public, max-age=31536000, immutable

/images/*
  Cache-Control: public, max-age=604800

{secours}""", encoding="utf-8", newline="\n")


def main():
    global LANGUE, ACTIFS
    sys.stdout.reconfigure(encoding="utf-8")
    charger_dico()
    vider_sortie()
    for LANGUE, ACTIFS in (("fr", ""), ("en", "../")):  # le français à la racine, l'anglais sous en/
        assembler()
    LANGUE, ACTIFS = "fr", ""
    fichiers_des_moteurs(lire("accueil.toml")["site"])
    entetes_de_securite(lire("accueil.toml")["site"])
    if interface_sans_traduction:
        raise SystemExit("Textes de l'interface à ajouter dans contenu/anglais.txt :\n" + "\n".join(sorted(interface_sans_traduction)))
    (SORTIE / "style.css").write_text(feuille_de_style(), encoding="utf-8", newline="\n")
    for fichier in ("site.js", "favicon.svg"):
        shutil.copy(ICI / fichier, SORTIE / fichier)
    for dossier in ("polices", "images", "documents"):
        shutil.copytree(ICI / dossier, SORTIE / dossier)
    (SORTIE / "medias").mkdir()
    for nom in sorted(medias_utilises):  # seules les images réellement affichées partent dans sortie/
        shutil.copy(ICI / "medias" / f"{nom}.webp", SORTIE / "medias" / f"{nom}.webp")
    (SORTIE / "videos").mkdir()
    for nom in sorted(films_utilises):
        shutil.copy(ICI / "videos" / f"{nom}.mp4", SORTIE / "videos" / f"{nom}.mp4")
    pages = len(list(SORTIE.rglob("*.html")))
    print(f'{"Publication" if PUBLIER else "Aperçu"} : {pages} pages en français et en anglais, {len(medias_utilises)} images, dans {SORTIE}')
    if PUBLIER:
        sys.path.insert(0, str(ICI.parent / "controle"))
        import verifier
        erreurs = verifier.controler(SORTIE, verifier.lire_interdits(), publie=True)
        print("\n".join(erreurs) if erreurs else "Contrôle : aucune erreur.")
        if not erreurs:
            DATES_FICHIER.write_text(json.dumps(DATES, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        return 1 if erreurs else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
