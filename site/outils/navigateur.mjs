// Ouvre Chrome sans fenêtre, pour les outils qui fabriquent des images (carte de partage, image d'un film).
// Il faut puppeteer-core, installé une fois à la racine du projet :  npm install
// Chrome est cherché aux endroits habituels ; s'il est ailleurs, donnez son chemin dans la variable CHROME.
import { createRequire } from 'node:module'
import { existsSync } from 'node:fs'

const ENDROITS = [
  process.env.CHROME,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
]

export async function lancer(options = {}) {
  let puppeteer
  try {
    puppeteer = createRequire(import.meta.url)('puppeteer-core')
  } catch {
    throw new Error("puppeteer-core n'est pas installé : lancez « npm install » à la racine du projet.")
  }
  const chrome = ENDROITS.find((chemin) => chemin && existsSync(chemin))
  if (!chrome) throw new Error('Chrome est introuvable : donnez son chemin dans la variable CHROME.')
  return puppeteer.launch({ executablePath: chrome, headless: true, ...options })
}
