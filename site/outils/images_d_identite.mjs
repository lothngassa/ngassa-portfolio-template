// Fabrique les deux images qui vous représentent hors du site :
//   site/images/portrait.jpg          votre portrait, 800 x 800, donné aux moteurs de recherche et à la biographie
//   site/images/carte-de-partage.jpg  la carte 1200 x 630 affichée quand on partage un lien (LinkedIn, WhatsApp, Slack)
// La carte reprend le haut de votre page d'accueil : mêmes polices, mêmes couleurs, même téléphone, vos textes.
//
// Mode d'emploi
// 1. Déposez votre photo dans originaux/portrait.jpg et réglez CADRE ci-dessous (le carré à garder).
// 2. Lancez l'aperçu (APERCU.bat ou apercu.sh) et laissez-le ouvert.
// 3. Dans une autre fenêtre :  node site/outils/images_d_identite.mjs
import { existsSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'
import { lancer } from './navigateur.mjs'

const SITE = join(dirname(fileURLToPath(import.meta.url)), '..')
const APERCU = process.env.APERCU ?? 'http://127.0.0.1:8137/'
const PORTRAIT = join(SITE, '..', 'originaux', 'portrait.jpg')
const CADRE = { x: 0, y: 0, cote: 800 }   // le carré gardé dans votre photo : coin haut gauche (x, y) et côté, en pixels

const navigateur = await lancer()
try {
  const page = await navigateur.newPage()

  // 1. Le portrait : votre photo, recadrée en carré.
  if (existsSync(PORTRAIT)) {
    const photo = 'data:image/jpeg;base64,' + readFileSync(PORTRAIT).toString('base64')
    const echelle = 800 / CADRE.cote
    await page.setViewport({ width: 800, height: 800, deviceScaleFactor: 1 })
    await page.setContent(`<body style="margin:0;overflow:hidden;background:#000"><img src="${photo}" style="display:block;transform-origin:0 0;` +
      `transform:translate(${-CADRE.x * echelle}px,${-CADRE.y * echelle}px) scale(${echelle})"></body>`)
    await page.evaluate(() => document.images[0].decode())
    await page.screenshot({ path: join(SITE, 'images', 'portrait.jpg'), type: 'jpeg', quality: 88 })
    console.log('Portrait écrit : site/images/portrait.jpg')
  } else {
    console.log('Pas de originaux/portrait.jpg : le portrait actuel est gardé.')
  }

  // 2. La carte de partage : on ouvre l'aperçu pour avoir le style du site et vos textes, puis on compose la carte.
  await page.setViewport({ width: 1200, height: 630, deviceScaleFactor: 1 })
  await page.evaluateOnNewDocument(() => { try { localStorage.setItem('pf-theme', 'dark') } catch (e) {} })
  await page.goto(APERCU, { waitUntil: 'networkidle0' }).catch(() => { throw new Error("L'aperçu ne répond pas : lancez APERCU.bat (ou apercu.sh) d'abord.") })
  await page.evaluate(async () => {
    const texte = (selecteur) => (document.querySelector(selecteur)?.textContent ?? '').replace(/\s+/g, ' ').trim()
    const nom = texte('.hero__title .l').replace(/\.$/, '')
    const roles = [...document.querySelectorAll('.hero__role')].map((e) => e.textContent.replace(/\s+/g, ' ').trim())
    const accroche = texte('.hero__accroche')
    const domaine = new URL(document.querySelector('link[rel="canonical"]').href).hostname
    const telephone = document.querySelector('.hero .device').cloneNode(true)
    telephone.className = 'device'
    telephone.querySelectorAll('.device__wake,.device__glint').forEach((e) => e.remove())
    const proteger = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;')
    document.body.innerHTML = `<style>
      html,body{margin:0;overflow:hidden;background:var(--bg)}
      .carte{position:relative;isolation:isolate;width:1200px;height:630px;overflow:hidden;background:var(--bg);color:var(--text)}
      .carte::before{content:'';position:absolute;inset:0;z-index:-1;background:radial-gradient(40% 62% at 80% 52%,var(--glow),transparent 72%),radial-gradient(38% 30% at 12% 0,rgba(var(--accent-rgb),.07),transparent 70%)}
      .carte__texte{position:absolute;left:80px;top:0;bottom:0;width:700px;display:flex;flex-direction:column;justify-content:center}
      .carte__site{font:600 22px/1 var(--font-ui);letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
      .carte h1{margin:34px 0 0;font:600 110px/1 var(--font-display);letter-spacing:-.045em;white-space:nowrap}
      .carte__roles{display:flex;align-items:center;gap:15px;margin-top:38px;font:600 25px/1.2 var(--font-display);letter-spacing:-.015em;white-space:nowrap}
      .carte__roles i{flex:none;width:6px;height:6px;border-radius:50%;background:var(--accent-solid)}
      .carte__accroche{margin-top:26px;max-width:600px;font:500 28px/1.35 var(--font-display);letter-spacing:-.02em;color:var(--text-2)}
      .carte .device{position:absolute;right:92px;top:74px;--w:316px;animation:none;transform:none;opacity:1}
    </style>
    <div class="carte"><div class="carte__texte"><p class="carte__site">${proteger(domaine)}</p><h1><span>${proteger(nom)}</span></h1>
    <p class="carte__roles">${roles.map((r) => `<span>${proteger(r)}</span>`).join('<i></i>')}</p>
    <p class="carte__accroche">${proteger(accroche)}</p></div></div>`
    document.querySelector('.carte').append(telephone)
    // un nom long ne doit pas passer sous le téléphone : on le réduit jusqu'à ce qu'il tienne
    await document.fonts.ready
    const titre = document.querySelector('.carte h1'), mots = titre.firstElementChild
    for (let taille = 110; mots.getBoundingClientRect().width > 690 && taille > 48; taille -= 4) titre.style.fontSize = taille + 'px'
    await Promise.all([...document.images].map((i) => i.decode().catch(() => {})))
  })
  await new Promise((r) => setTimeout(r, 400))
  await page.screenshot({ path: join(SITE, 'images', 'carte-de-partage.jpg'), type: 'jpeg', quality: 90 })
  console.log('Carte de partage écrite : site/images/carte-de-partage.jpg')
} finally {
  await navigateur.close()
}
