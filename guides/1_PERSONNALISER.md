# 1. Personnaliser le modèle

Tout ce qui est à vous se trouve dans quatre dossiers : `site/contenu/` (textes), `site/medias/` (images),
`site/documents/` (PDF) et `site/videos/` (films). Vous ne touchez ni au HTML ni au CSS.

Gardez l'aperçu ouvert et relancez-le après chaque modification.

## L'ordre conseillé

| Étape | Fichier | Ce que vous y mettez |
|---|---|---|
| 1 | `site/contenu/accueil.toml`, bloc `[site]` | Votre nom, votre domaine, votre adresse, vos liens |
| 2 | `site/contenu/accueil.toml`, de `[hero]` à `[cv]` | Les textes de la page d'accueil et de la page CV, section par section |
| 3 | `site/contenu/projets.toml` | Vos études de cas (une page par projet) |
| 4 | `site/contenu/stories.toml` | Vos stories |
| 5 | `site/contenu/carnet.toml` | Les photos de l'album |
| 6 | `site/contenu/bio.toml` | Votre biographie et votre identité pour les moteurs de recherche |
| 7 | `originaux/` puis `preparer_medias.py` | Vos images |
| 8 | `site/documents/`, `site/videos/` | Vos CV en PDF, vos films |
| 9 | `site/images/` | Votre portrait et votre carte de partage |
| 10 | `site/contenu/anglais.txt` | La traduction de vos textes |
| 11 | `site/favicon.svg` | La petite icône de l'onglet |

## Adapter le modèle à votre profil

Le modèle reprend un profil d'ingénieur qui a lancé un produit et qui fait aussi du design. Le vôtre est peut-être
très différent : tout se règle dans `site/contenu/accueil.toml`, sans toucher au code.

| Vous voulez | Ce que vous faites |
|---|---|
| Retirer une section (produit, design, stories, album...) | Ôtez son nom de la ligne `sections` du bloc `[site]`. Les menus, la barre du bas et les liens qui y menaient suivent tout seuls |
| Changer l'ordre des sections | Changez l'ordre des noms dans `sections` |
| Renommer une section | Changez son `sur_titre` : c'est aussi son nom dans les menus. Pour le produit, la ligne `menu` |
| Plus ou moins de projets, chiffres, cartes, diplômes, photos | Copiez ou supprimez des blocs `[[...]]`. Les grilles s'ajustent au nombre d'éléments |
| Pas de projet en vedette, pas de zoom sur une réalisation | Supprimez le bloc `[dev.vedette]` ou `[ia.veille]`, avec ses sous-blocs |
| Une partie seulement du design UI/UX | Supprimez les lignes des blocs dont vous n'avez pas besoin (voir le commentaire de `[uiux]`) |
| Pas d'application sur Google Play | Supprimez la ligne `play` du bloc `[produit]` |

Les noms possibles dans `sections` : `hero`, `preuves`, `stories`, `manifeste`, `profil`, `produit`, `ia`, `projets`,
`uiux`, `graphisme`, `parcours`, `documents`, `loisirs`, `album`, `contact`. Seuls `hero` et `contact` sont obligatoires.

Quelques repères pour un bel équilibre : de deux à cinq chiffres dans le bandeau, de deux à quatre dimensions dans le
profil, un nombre pair de projets ou un multiple de trois de cartes de savoir-faire.

## Les règles des fichiers de texte

- Un texte s'écrit entre guillemets droits : `titre = "Mon titre"`. Pour un guillemet dans le texte, utilisez « ».
- `**mot**` met un mot en valeur.
- Un bloc qui commence par `[[...]]` est un élément d'une liste : copiez le bloc pour en ajouter un, supprimez-le pour
  en retirer un.
- `attente = "pourquoi"` sur un élément : il s'affiche en aperçu avec une étiquette, et ne part pas en ligne. Pratique
  pour un projet dont vous attendez l'accord du client.
- Une ligne facultative se supprime simplement (le badge Google Play, le second bouton du projet en vedette...). Les
  commentaires de chaque fichier disent lesquelles.

## Ce que le site refuse de publier

`python site/construire.py --publier` s'arrête s'il reste :

- un texte du modèle (« À remplacer », « Prénom Nom », « votre-domaine »...) ;
- une image, un PDF ou un film d'attente ;
- un mot de `controle/mots_interdits.txt` ;
- un texte que vous avez marqué `[à compléter` ou `[à valider` ;
- un tiret long, un tiret moyen ou un point médian (réglable en tête de `controle/verifier.py`).

Vous ne pouvez donc pas mettre en ligne un site à moitié rempli par mégarde. Une section que vous ne voulez pas
remplir se retire de la ligne `sections` (voir plus haut).

## Les images : tous les emplacements

Déposez votre image dans `originaux/` sous le nom de l'emplacement, puis lancez
`python site/outils/preparer_medias.py`. La taille indiquée est celle de l'image d'attente : la vôtre peut avoir une
autre hauteur, gardez seulement la même orientation.

Une même image peut servir à plusieurs endroits (dans une section et dans une story, par exemple).

| Emplacement | Taille de l'image d'attente | Où il apparaît |
|---|---|---|
| `ecran-01` | 720 × 1560 | Haut de page, Produit, Études de cas, Stories |
| `ecran-02` | 720 × 1560 | Produit, Études de cas |
| `ecran-03` | 720 × 1560 | Produit, Design UI/UX, Études de cas, Stories |
| `ecran-04` | 720 × 1560 | Produit, Design UI/UX, Études de cas, Stories |
| `ecran-05` | 720 × 1560 | Produit, Design UI/UX, Études de cas, Stories |
| `ecran-06` | 720 × 1560 | Produit, Design UI/UX, Études de cas |
| `film-affiche` | 810 × 1440 | Projets, Études de cas, Stories |
| `ecran-07` | 390 × 844 | Projets, Études de cas, Stories |
| `maquette-01` | 1036 × 875 | Design UI/UX, Stories |
| `maquette-02` | 1147 × 972 | Design UI/UX, Stories |
| `maquette-03` | 1120 × 437 | Design UI/UX |
| `maquette-04` | 1073 × 395 | Design UI/UX |
| `ecran-08` | 720 × 1560 | Design UI/UX |
| `ecran-09` | 720 × 1560 | Design UI/UX |
| `ecran-10` | 720 × 1560 | Design UI/UX |
| `ecran-11` | 720 × 1560 | Design UI/UX |
| `ecran-12` | 720 × 1560 | Design UI/UX |
| `variante-01` | 720 × 1560 | Design UI/UX |
| `variante-02` | 720 × 1560 | Design UI/UX |
| `variante-03` | 720 × 1560 | Design UI/UX |
| `variante-04` | 720 × 1560 | Design UI/UX |
| `serie1-01` | 1200 × 1907 | Design graphique |
| `serie1-02` | 1200 × 1709 | Design graphique |
| `serie1-03` | 1200 × 1781 | Design graphique |
| `serie1-04` | 1200 × 1907 | Design graphique |
| `serie1-05` | 1200 × 1697 | Design graphique |
| `serie1-06` | 1200 × 1697 | Design graphique |
| `serie1-07` | 1200 × 1697 | Design graphique |
| `serie1-08` | 1200 × 1697 | Design graphique |
| `serie1-09` | 900 × 1600 | Design graphique |
| `serie2-01` | 1200 × 900 | Design graphique |
| `serie2-02` | 1200 × 900 | Design graphique |
| `serie2-03` | 1200 × 900 | Design graphique |
| `serie2-04` | 1200 × 900 | Design graphique, Stories |
| `serie2-05` | 1200 × 900 | Design graphique |
| `serie2-06` | 1200 × 900 | Design graphique |
| `serie3-01` | 1400 × 960 | Design graphique |
| `serie3-02` | 1400 × 960 | Design graphique, Stories |
| `serie3-03` | 1400 × 960 | Design graphique |
| `serie3-04` | 1400 × 960 | Design graphique |
| `serie4-01` | 1200 × 1697 | Design graphique, Stories |
| `serie4-02` | 1200 × 1600 | Design graphique |
| `serie4-03` | 1200 × 1697 | Design graphique |
| `serie4-04` | 827 × 827 | Design graphique |
| `serie5-01` | 1200 × 1697 | Design graphique |
| `serie5-02` | 1200 × 1703 | Design graphique, Stories |
| `serie6-01` | 1400 × 933 | Design graphique |
| `serie6-02` | 1200 × 1802 | Design graphique |
| `serie7-01` | 1200 × 1583 | Design graphique, Stories |
| `serie7-02` | 905 × 1280 | Design graphique, Stories |
| `serie7-03` | 1200 × 1697 | Design graphique |
| `serie7-04` | 512 × 512 | Design graphique |
| `serie7-05` | 1400 × 933 | Design graphique |
| `serie7-06` | 1000 × 1001 | Design graphique |
| `loisir-01` | 756 × 1008 | Loisirs, Stories |
| `loisir-02` | 1100 × 1467 (et une version haute définition) | Loisirs, Stories |
| `loisir-03` | 1100 × 1467 (et une version haute définition) | Loisirs, Stories |
| `loisir-04` | 1100 × 1467 (et une version haute définition) | Loisirs, Stories |
| `parcours-photo` | 1280 × 853 | Parcours, Album, Stories |
| `diplome-01` | 1400 × 352 | Parcours |
| `diplome-02` | 1400 × 1041 | Parcours |
| `diplome-03` | 1400 × 991 | Parcours |
| `diplome-04` | 1400 × 972 | Parcours |
| `cv-fr` | 909 × 1287 | Documents |
| `cv-en` | 909 × 1287 | Documents |
| `album-01` | 1280 × 853 | Album, Stories |
| `album-02` | 1280 × 853 | Album, Stories |
| `album-03` | 720 × 1280 | Album, Stories |
| `album-04` | 960 × 1280 | Album, Stories |
| `projet-01` | 390 × 844 | Études de cas, Stories |
| `projet-02` | 390 × 844 | Études de cas |
| `projet-03` | 810 × 1440 | Études de cas, Stories |
| `projet-04` | 810 × 1440 | Études de cas, Stories |
| `story-01` | 810 × 1440 | Stories |

Pour ajouter un emplacement : une ligne dans la liste `PHOTOS` de `site/outils/preparer_medias.py`, puis son nom dans
un fichier de `site/contenu/`.

### Cacher un numéro ou une adresse sur un visuel

Dans `PHOTOS`, la dernière valeur d'une ligne est la liste des zones à flouter, en fractions de l'image :
`(gauche, haut, droite, bas)`. Après toute modification, lancez `python site/outils/controler_flous.py` : il découpe
chaque zone floutée et la range sur des planches à regarder une par une. Une zone mal placée ne se voit pas dans le
code, seulement à l'œil.

### Les images hors de `medias/`

| Fichier | Taille | Rôle |
|---|---|---|
| `site/images/portrait.jpg` | 800 × 800 | Votre portrait : biographie et moteurs de recherche |
| `site/images/carte-de-partage.jpg` | 1200 × 630 | L'image affichée quand on partage un lien vers le site |

`site/outils/images_d_identite.mjs` fabrique les deux à partir de `originaux/portrait.jpg` et du haut de votre page
d'accueil. Il lui faut Node.js, Chrome, et une fois `npm install` à la racine.

## Les documents et les films

- **CV** : remplacez `site/documents/cv-fr.pdf` et `cv-en.pdf`. Leurs images d'aperçu sont les emplacements `cv-fr` et
  `cv-en` (une capture de la première page convient).
- **Films** : un MP4 vertical dans `site/videos/`, cité par son nom sans `.mp4`. Le film du projet en vedette est
  attendu en 810 × 1440. Un film enregistré par un navigateur se lit mal sur certains téléphones :
  `python site/outils/film_classique.py <film brut> <film de sortie>` le remet en MP4 classique, sans le réencoder.

## La biographie

`site/contenu/bio.toml` sert deux fois : la page `/bio/`, et la fiche d'identité que lisent Google et les assistants
d'IA. Écrivez-la à la troisième personne, une question par partie, et n'y mettez que des faits que vous pouvez prouver.
Le bloc `[identite]` ne s'affiche pas : il dit aux moteurs vos écoles, votre métier et toutes les façons dont votre
nom s'écrit.

## Aller plus loin

- **Couleurs** : les variables sont en tête de `site/gabarits/base.css` (`--accent`, `--bg`, `--text`...).
- **Icônes** : `site/gabarits/icones.html`. Le nom d'une icône est son identifiant sans le `i-`.
- **Textes de l'interface** (boutons, menus) : ils sont dans `site/construire.py`, entre `T("` et `")`, et leur
  traduction dans la première partie de `anglais.txt`.
