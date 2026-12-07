# Modèle Ngassa Portfolio

Un portfolio complet, prêt à remplir : sombre, sobre, bilingue, pensé d'abord pour le téléphone.
C'est le modèle du site [lothngassa.com](https://lothngassa.com), vidé de son contenu. Chaque texte, chaque image,
chaque document a son emplacement, étiqueté « À remplacer ».

![Le haut de la page d'accueil du modèle, sur ordinateur](guides/apercus/accueil-ordinateur.png)

| Sur téléphone | Une story | Une étude de cas |
|---|---|---|
| ![Le modèle sur téléphone](guides/apercus/accueil-telephone.png) | ![Une story ouverte en plein écran](guides/apercus/story-telephone.png) | ![Une page d'étude de cas](guides/apercus/etude-telephone.png) |

## Ce que vous obtenez

- **Une page d'accueil en quinze sections** : haut de page, chiffres clés, stories, manifeste, profil, produit,
  savoir-faire, projets, design UI/UX, design graphique, parcours, documents, loisirs, album, contact.
- **Trois types de pages en plus** : un CV « en 60 secondes », une biographie, une étude de cas par projet.
- **Un modèle qui s'adapte à votre profil** : retirez les sections qui ne vous concernent pas (produit, design,
  stories...), changez leur ordre et leur nom, mettez autant de projets, de chiffres ou de diplômes que vous voulez.
  Les menus, les grilles et les liens suivent tout seuls. Développeur, designer, chercheur, étudiant : le site reste
  cohérent.
- **N'importe quel nom de domaine** : `.com`, `.fr`, `.dev`, `.io`... ou l'adresse gratuite de votre hébergeur.
- **Deux langues** : le français à la racine, l'anglais sous `/en/`, avec le bouton FR / EN.
- **Une vraie version téléphone** : barre du bas avec la section en cours, sommaire plein écran, rangées à faire
  glisser, stories et images pilotées au doigt, bouton « retour » qui referme ce qui est ouvert.
- **Thème sombre et thème clair**, selon le réglage de l'appareil ou au choix du visiteur.
- **Le référencement déjà en place** : fiche d'identité pour les moteurs (schema.org), plan du site daté,
  `robots.txt` ouvert aux assistants d'IA, `llms.txt`, carte de partage, annonce IndexNow.
- **Des garde-fous** : la publication est refusée tant qu'il reste un texte ou une image du modèle, un mot que
  vous avez interdit, ou un texte marqué comme non validé.
- **Aucune dépendance pour le site** : pas de cadriciel, pas de base de données, pas de service tiers. Des fichiers
  de texte, un script Python, des pages HTML.

## Démarrer

Il faut **Python 3.12 ou plus récent**. Rien d'autre pour voir le site.

1. Sur GitHub, cliquez **Use this template**, puis **Create a new repository**. Récupérez votre dépôt sur votre ordinateur.
2. Lancez l'aperçu :
   - Windows : double-cliquez `APERCU.bat`.
   - macOS, Linux : `sh apercu.sh`.
3. Le site s'ouvre à l'adresse `http://localhost:8137/`. Vous voyez le modèle, avec ses consignes.
4. Ouvrez `site/contenu/accueil.toml`, remplacez une consigne par votre texte, relancez l'aperçu.

La suite est dans [guides/1_PERSONNALISER.md](guides/1_PERSONNALISER.md) : l'ordre conseillé et la liste de tous
les emplacements.

## Comment ça marche

```text
site/contenu/*.toml      vos textes, en français
site/contenu/anglais.txt leur traduction
site/medias/             vos images          ──►  python site/construire.py  ──►  site/sortie/
site/documents/          vos PDF                                                  (le site, prêt à héberger)
site/videos/             vos films
```

Vous n'écrivez jamais de HTML. Vous modifiez des fichiers de texte, et `construire.py` assemble les pages.

| Commande | Ce qu'elle fait |
|---|---|
| `python site/construire.py` | Aperçu : tout s'affiche, les éléments en attente sont étiquetés |
| `python site/construire.py --publier` | Version à mettre en ligne : les éléments en attente sont retirés, puis le contrôle passe |
| `python controle/verifier.py` | Le contrôle seul |
| `python site/outils/preparer_medias.py` | Prépare vos images à partir du dossier `originaux/` |

Sous Windows, remplacez `python` par `py` si `python` n'est pas reconnu.

## Organisation du dépôt

```text
├── README.md
├── APERCU.bat, apercu.sh     lancer l'aperçu
├── site/
│   ├── construire.py         le script qui assemble le site
│   ├── site.js               les comportements (menus, stories, visionneuse, gestes)
│   ├── style.css             les styles du portfolio
│   ├── gabarits/             le socle de styles et les icônes
│   ├── contenu/              VOS TEXTES : accueil, stories, projets, album, biographie, anglais
│   ├── medias/               VOS IMAGES, préparées (WebP) et leur index
│   ├── images/               portrait, carte de partage, cadre de téléphone, badges
│   ├── documents/            VOS PDF (CV)
│   ├── videos/               VOS FILMS (MP4)
│   ├── polices/              Sora et Inter, hébergées avec le site
│   └── outils/               préparation des images, flou, carte de partage, annonce aux moteurs
├── originaux/                vos fichiers d'origine (ne partent pas sur GitHub)
├── controle/                 le contrôle avant mise en ligne et vos mots interdits
└── guides/                   personnaliser, mettre en ligne, se faire référencer
```

`site/sortie/` est créé par l'assemblage. Il ne se modifie pas à la main et ne part pas sur GitHub.

## Vos images

Chaque emplacement d'image a un nom (`ecran-01`, `serie2-03`, `diplome-01`...) et une image d'attente qui porte ce
nom. Pour la remplacer :

1. Déposez votre image dans `originaux/` sous le nom de l'emplacement : `originaux/ecran-01.jpg`.
2. Lancez `python site/outils/preparer_medias.py` (il faut Pillow : `pip install pillow`).

L'outil réduit l'image, retire ses métadonnées (date, appareil, lieu) et l'enregistre en WebP. Il peut aussi
**flouter une zone** (un numéro de téléphone sur une affiche) et **garder une version haute définition** pour le zoom.
Le détail est en tête de `site/outils/preparer_medias.py`.

## Les deux langues

Le français est la source. Chaque texte français a sa traduction dans `site/contenu/anglais.txt` :

```text
fr: Je construis des produits utiles.
en: I build useful products.
```

Le texte après `fr:` doit être exactement celui du fichier `.toml`. Un texte sans traduction reste en français sur
la version anglaise.

## Mettre en ligne

```bash
python site/construire.py --publier
```

Si la réponse est « Contrôle : aucune erreur. », le dossier `site/sortie/` est prêt pour n'importe quel hébergeur
de sites statiques. Le pas à pas pour Cloudflare Pages (gratuit) est dans
[guides/2_METTRE_EN_LIGNE.md](guides/2_METTRE_EN_LIGNE.md).

Puis, pour être trouvé sous votre nom par Google et par les assistants d'IA :
[guides/3_REFERENCEMENT.md](guides/3_REFERENCEMENT.md).

## Avant de rendre votre dépôt public

- `originaux/` ne part pas sur GitHub : vos photos non floutées et vos documents complets restent chez vous.
- Si `controle/mots_interdits.txt` contient des noms confidentiels, ajoutez-le à `.gitignore`.
- Un CV publié est lu par tout le monde : retirez-en votre numéro de téléphone et votre adresse postale.

## Licence et crédits

Le code du modèle est sous licence [MIT](LICENSE) : vous pouvez l'utiliser, le modifier et le publier, en gardant
la mention de droit d'auteur.

- Modèle conçu par [Loth Ngassa](https://lothngassa.com).
- Polices [Sora](https://github.com/sora-xor/sora-font) et [Inter](https://github.com/rsms/inter), sous licence SIL Open Font License 1.1.
- Le badge « Disponible sur Google Play » est une marque de Google : ne l'affichez que pour une application
  réellement publiée, selon les règles d'usage de Google.

Un lien vers ce dépôt ou vers lothngassa.com fait toujours plaisir, mais rien ne l'impose.
