@echo off
rem Assemble le site puis ouvre l apercu dans le navigateur. Fermer cette fenetre arrete l apercu.
cd /d "%~dp0site"
py construire.py || (pause & exit /b 1)
start "" http://localhost:8137/
py -m http.server 8137 --directory sortie
