# 3. Être trouvé sous votre nom

Ce guide dit ce que le modèle fait déjà pour vous, ce qu'il reste à faire à la main, et ce que vous pouvez en attendre.

## Le principe

Google et les assistants d'IA apprennent qui est quelqu'un de deux façons :

1. **Une source officielle qui le dit clairement.** C'est votre site, et surtout sa page biographie.
2. **D'autres endroits sérieux qui répètent la même chose et renvoient vers cette source** : LinkedIn, GitHub, le site
   de votre école ou de votre entreprise, des articles.

Le modèle s'occupe du point 1. Le point 2 est un travail de fond, qui dépend de vous.

## Ce que le modèle fait déjà

- **La biographie**, à l'adresse `/bio/` : « Qui est... ? », question par question. C'est la page que les IA citent.
- **La fiche d'identité pour les moteurs** (données schema.org, invisibles) sur chaque page : votre nom et ses
  variantes, votre métier, vos écoles, votre entreprise, vos profils, votre portrait. Elle vient de `bio.toml`.
- **`sitemap.xml`** : la liste des pages, avec leur date et le lien entre le français et l'anglais.
- **`robots.txt`** : tout le site est ouvert, y compris aux robots des assistants d'IA, nommés un par un.
  Si vous ne voulez pas que vos textes servent à l'entraînement des IA, modifiez la fonction `fichiers_des_moteurs`
  de `site/construire.py`.
- **`llms.txt`** : le résumé du site en texte simple, pour les assistants d'IA.
- **La carte de partage** : l'image affichée quand on colle votre lien dans LinkedIn, WhatsApp ou Slack.
- **IndexNow** : `python site/outils/prevenir_les_moteurs.py` prévient Bing, Yandex, Seznam et Naver après une mise
  en ligne.

## Ce qu'il vous reste à faire, dans l'ordre

### 1. Google Search Console (10 minutes, le plus important)

1. Ouvrez `search.google.com/search-console` et ajoutez une propriété de type **Domaine**.
2. Google donne une ligne `google-site-verification=...` à ajouter dans les réglages DNS de votre domaine
   (enregistrement de type TXT, nom `@`). Chez Cloudflare, Google propose de le faire pour vous.
3. Une fois le domaine validé : menu **Sitemaps**, envoyez `https://votre-domaine/sitemap.xml`.
4. Dans la barre du haut, inspectez l'adresse de votre accueil et de votre biographie, en français et en anglais,
   et cliquez **Demander une indexation** pour chacune.

### 2. Bing Webmaster Tools (5 minutes)

Sur `bing.com/webmasters`, choisissez **Importer depuis Google Search Console**. Bing compte double : plusieurs
assistants d'IA cherchent dans son index.

### 3. Votre hébergeur

Chez Cloudflare, vérifiez dans **AI Crawl Control** que les robots d'IA sont sur **Autoriser** : ils sont parfois
bloqués par défaut, ce qui annule tout le reste pour les IA.

### 4. Vos profils

Partout, le même nom, la même photo, la même phrase de présentation, et le lien vers votre site : LinkedIn, GitHub,
puis les plateformes de votre métier. Ajoutez ces adresses dans `accueil.toml` (`linkedin`, `github`, `[[site.lien]]`) :
le site les déclare aux moteurs comme étant les vôtres.

## Ce que vous pouvez en attendre

| Recherche | Ce qui est réaliste |
|---|---|
| Votre nom complet, s'il est rare | Votre site en tête, quelques jours à quelques semaines après le passage de Google |
| Votre nom, s'il est courant | Plus long : il faut que d'autres sites parlent de vous |
| « Qui est... ? » posé à une IA qui cherche sur le web | Une réponse juste dès que Google et Bing ont lu le site |
| La même question à une IA sans recherche web | Elle ne vous connaîtra qu'à son prochain entraînement |
| Un métier (« développeur web », « data scientist ») | Hors de portée d'un portfolio seul : il faut publier des articles, sur la durée |

Personne ne peut garantir un délai : chaque moteur décide seul quand il passe.

## Ce qu'il ne faut pas faire

- Créer des dizaines de profils vides ou acheter des liens : les moteurs le repèrent et le sanctionnent.
- Écrire des choses différentes selon les endroits. Un fait faux répété par une IA est très difficile à corriger.

## Après chaque modification du site

```bash
python site/construire.py --publier
(mise en ligne, voir 2_METTRE_EN_LIGNE.md)
python site/outils/prevenir_les_moteurs.py
```

Les dates des pages se mettent à jour toutes seules, dans `site/dates_des_pages.json` : gardez ce fichier dans votre
dépôt et ne le modifiez pas à la main.
