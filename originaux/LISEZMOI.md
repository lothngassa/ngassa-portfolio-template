# Vos fichiers d'origine

Déposez ici vos photos, captures et documents tels qu'ils sortent de votre téléphone ou de votre ordinateur.

- Ce dossier ne part pas sur GitHub (voir `.gitignore`) : vos originaux restent chez vous.
- Nommez chaque image comme son emplacement : `ecran-01.jpg` remplace l'image d'attente `ecran-01`.
  La liste des emplacements est dans `site/outils/preparer_medias.py` et dans `guides/1_PERSONNALISER.md`.
- Lancez ensuite `python site/outils/preparer_medias.py` : il réduit les images, retire leurs métadonnées
  (date, appareil, lieu) et les range dans `site/medias/`.
- Votre portrait se dépose ici sous le nom `portrait.jpg` (voir `site/outils/images_d_identite.mjs`).
