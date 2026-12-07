// Tire une ou plusieurs images d'un film, à des instants donnés (en secondes). Sert à faire la couverture
// d'une story et à contrôler qu'un film se lit et se parcourt bien.
// Usage : node site/outils/image_du_film.mjs <film.mp4> <sortie.png> <instant> [instant...]
// Avec plusieurs instants, les images sont posées côte à côte (planche de contrôle).
import { createServer } from 'node:http'
import { createReadStream, statSync } from 'node:fs'

import { lancer } from './navigateur.mjs'

const [film, sortie, ...instants] = process.argv.slice(2)
if (!film || !sortie || !instants.length) { console.log('Usage : node image_du_film.mjs <film.mp4> <sortie.png> <instant> [instant...]'); process.exit(1) }

// Un petit serveur local qui sait donner un morceau du film : le navigateur en a besoin pour avancer dedans.
const taille = statSync(film).size
const serveur = createServer((requete, reponse) => {
  if (requete.url !== '/film.mp4') { reponse.writeHead(200, { 'content-type': 'text/html' }); reponse.end('<body></body>'); return }
  const m = /bytes=(\d+)-(\d*)/.exec(requete.headers.range ?? '')
  const debut = m ? Number(m[1]) : 0, fin = m && m[2] ? Number(m[2]) : taille - 1
  reponse.writeHead(m ? 206 : 200, { 'content-type': 'video/mp4', 'accept-ranges': 'bytes', 'content-length': fin - debut + 1, ...(m ? { 'content-range': `bytes ${debut}-${fin}/${taille}` } : {}) })
  createReadStream(film, { start: debut, end: fin }).pipe(reponse)
})
await new Promise((pret) => serveur.listen(0, '127.0.0.1', pret))
const adresse = `http://127.0.0.1:${serveur.address().port}/`

const navigateur = await lancer()
try {
  const page = await navigateur.newPage()
  await page.goto(adresse)
  const infos = await page.evaluate(async (instants) => {
    const video = document.createElement('video')
    video.muted = true; video.preload = 'auto'; video.src = '/film.mp4'
    await new Promise((ok, rate) => { video.onloadeddata = ok; video.onerror = () => rate(new Error('film illisible')) })
    const seule = instants.length === 1
    const l = seule ? video.videoWidth : 270, h = seule ? video.videoHeight : Math.round(270 * video.videoHeight / video.videoWidth)
    const canevas = document.createElement('canvas')
    canevas.width = l * instants.length; canevas.height = h
    canevas.style.cssText = 'position:fixed;left:0;top:0'
    document.body.style.margin = '0'
    document.body.appendChild(canevas)
    const ctx = canevas.getContext('2d'), atteints = []
    for (const [i, t] of instants.entries()) {
      await new Promise((ok) => { video.onseeked = ok; video.currentTime = t })
      ctx.drawImage(video, i * l, 0, l, h)
      atteints.push(Number(video.currentTime.toFixed(2)))
    }
    return { duree: Number(video.duration.toFixed(2)), taille: [video.videoWidth, video.videoHeight], atteints, planche: [canevas.width, canevas.height] }
  }, instants.map(Number))
  await page.setViewport({ width: infos.planche[0], height: infos.planche[1], deviceScaleFactor: 1 })
  await page.screenshot({ path: sortie })
  console.log(JSON.stringify(infos))
} finally {
  await navigateur.close()
  serveur.close()
}
