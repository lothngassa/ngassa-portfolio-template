# 2. Mettre en ligne

Le site assemblé est un simple dossier de fichiers : `site/sortie/`. N'importe quel hébergeur de sites statiques
convient. Ce guide décrit Cloudflare Pages, gratuit, qui est l'hébergeur du site d'origine.

## Avant tout

```bash
python site/construire.py --publier
```

Ne mettez en ligne que si la réponse se termine par « Contrôle : aucune erreur. ». Sinon, la liste indique ce qu'il
reste à corriger (voir [1_PERSONNALISER.md](1_PERSONNALISER.md)).

## Cloudflare Pages, pas à pas

Il faut Node.js pour l'outil de Cloudflare, `wrangler`.

1. Créez un compte gratuit sur `dash.cloudflare.com`.
2. Dans un terminal, à la racine du projet, connectez l'outil à votre compte :
   ```bash
   npx wrangler login
   ```
3. Envoyez le site. Choisissez un nom de projet (lettres minuscules et tirets) :
   ```bash
   npx wrangler pages deploy site/sortie --project-name mon-portfolio --branch main
   ```
   À la première fois, l'outil propose de créer le projet : acceptez. Il affiche ensuite l'adresse du site, de la
   forme `mon-portfolio.pages.dev`.

Chaque nouvelle version se publie avec les deux mêmes commandes : `construire.py --publier`, puis `wrangler pages deploy`.
Cloudflare garde les versions précédentes : vous pouvez revenir en arrière depuis son tableau de bord.

## Votre nom de domaine

Un domaine à votre nom est conseillé, mais pas obligatoire. Sans domaine, écrivez dans `accueil.toml`, ligne
`domaine`, l'adresse donnée par Cloudflare (`https://mon-portfolio.pages.dev`) : le site fonctionne et se référence
à cette adresse.

1. Achetez un domaine (chez Cloudflare ou ailleurs). Si vous l'achetez ailleurs, ajoutez-le à Cloudflare et suivez
   ses instructions pour changer les serveurs de noms chez votre vendeur.
2. Dans Cloudflare : **Workers et Pages**, votre projet, **Domaines personnalisés**, **Configurer un domaine**.
   Saisissez votre domaine et validez. Le certificat HTTPS est créé tout seul.
3. Écrivez ce domaine dans `site/contenu/accueil.toml`, ligne `domaine`, sans barre finale, avec son extension
   telle quelle (`.com`, `.fr`, `.dev`...). Il sert aux liens de partage et aux moteurs de recherche. Republiez.
4. Pour que `www.votre-domaine` renvoie vers le domaine nu : **Règles**, **Créer une règle**, **Règle de redirection**,
   modèle « Rediriger de WWW vers la racine ».

## Ce que le modèle règle déjà

Le fichier `_headers`, écrit dans `site/sortie/` à chaque assemblage, est lu par Cloudflare Pages (et par Netlify) :

- **Sécurité** : une règle Content-Security-Policy qui n'autorise que les fichiers du site, HTTPS obligatoire,
  interdiction d'afficher le site dans un cadre.
- **Cache** : images, films et polices sont gardés une semaine ou plus par les navigateurs. Leur adresse change quand
  leur contenu change, donc une image remplacée s'affiche tout de suite.
- **L'adresse technique `.pages.dev`** n'est pas référencée par les moteurs, pour ne pas concurrencer votre domaine.

Sur un hébergeur qui ne lit pas `_headers` (GitHub Pages, par exemple), le site fonctionne, sans ces réglages.

## Si vous remplacez une image qui montrait une information à cacher

Corriger l'image ne suffit pas : Cloudflare garde l'ancienne en mémoire jusqu'à une semaine. Videz son cache :
**Mise en cache**, **Configuration**, **Vider tous les éléments**.

## Une adresse à votre nom

Cloudflare peut renvoyer `contact@votre-domaine` vers votre boîte habituelle, gratuitement : dans le tableau de bord
du domaine, **E-mail**, **Routage des e-mails**. Mettez ensuite cette adresse dans `accueil.toml`, ligne `courriel`.
