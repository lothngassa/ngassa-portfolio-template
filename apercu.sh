#!/bin/sh
# Assemble le site puis ouvre l'aperçu dans le navigateur (macOS, Linux). Ctrl+C arrête l'aperçu.
cd "$(dirname "$0")/site" || exit 1
python3 construire.py || exit 1
(sleep 1; (open http://localhost:8137/ || xdg-open http://localhost:8137/) >/dev/null 2>&1) &
python3 -m http.server 8137 --directory sortie
