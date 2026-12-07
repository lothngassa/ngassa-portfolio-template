/* Modèle Ngassa Portfolio : les comportements de la page.
   Thème, navigation, mots qui montent, manifeste, éventail, inclinaison, halo,
   puis les rangées que l'on fait glisser, l'image ouverte en grand, les stories et leurs films,
   et, sur téléphone, la barre du bas, le sommaire et le bouton « retour » qui referme ce qui est ouvert.
   Sans JavaScript, tout le contenu reste lisible. */
(function () {
  'use strict';
  var root = document.documentElement;
  var EN = root.lang === 'en';
  var L = EN
    ? { clair: 'Switch to light theme', sombre: 'Switch to dark theme', ouvrir: 'Open menu', fermer: 'Close menu',
        fermerStories: 'Close stories', precedente: 'Previous', suivante: 'Next', glisser: 'Swipe',
        avant: 'Scroll back', apres: 'Scroll forward', image: 'Image, full screen', fermerImage: 'Close the image',
        imageAvant: 'Previous image', imageApres: 'Next image', haut: 'Back to top', suite: 'Next section' }
    : { clair: 'Passer en thème clair', sombre: 'Passer en thème sombre', ouvrir: 'Ouvrir le menu', fermer: 'Fermer le menu',
        fermerStories: 'Fermer les stories', precedente: 'Précédent', suivante: 'Suivant', glisser: 'Faire glisser',
        avant: 'Revenir en arrière', apres: 'Voir la suite', image: 'Image en plein écran', fermerImage: "Fermer l'image",
        imageAvant: 'Image précédente', imageApres: 'Image suivante', haut: 'Revenir en haut', suite: 'Section suivante' };
  var reduce = matchMedia('(prefers-reduced-motion: reduce)');
  var fine = matchMedia('(hover: hover) and (pointer: fine)');
  var desk = matchMedia('(min-width: 901px)');
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function read(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function moving() { return !reduce.matches; }
  /* une fonction appelée à chaque défilement ne tourne qu'une fois par image affichée */
  function parImage(fn) {
    var attente = false;
    return function () { if (!attente) { attente = true; requestAnimationFrame(function () { attente = false; fn(); }); } };
  }
  function trace(d) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>';
  }
  var GAUCHE = 'M15 18l-6-6 6-6', DROITE = 'M9 18l6-6-6-6', CROIX = 'M18 6L6 18M6 6l12 12';
  function jouer(v) { var l = v.play(); if (l && l.catch) l.catch(function () {}); }
  /* aller à une section sans allonger l'historique : « retour » doit quitter le site, pas remonter la page */
  function aller(cible) {
    var el = document.querySelector(cible);
    if (!el) return;
    el.scrollIntoView({ behavior: moving() ? 'smooth' : 'auto', block: 'start' });
    try { history.replaceState(history.state, '', cible); } catch (e) {}
  }

  /* ---------- Couches plein écran : sommaire, story, image ----------
     Ouvrir une couche ajoute une entrée à l'historique. La fermer, c'est revenir en arrière. Ainsi le bouton
     « retour » du téléphone referme la story ou l'image au lieu de quitter le site. Tant qu'une couche est
     ouverte, la page derrière ne défile plus. */
  var couches = [], suite = null, bouclier = 0;
  function ouvrirCouche(fermer) {
    couches.push(fermer);
    var barre = innerWidth - root.clientWidth;
    if (barre > 0) root.style.paddingRight = barre + 'px';
    root.classList.add('fige');
    document.dispatchEvent(new Event('couche-ouverte'));
    try { history.pushState({ couche: couches.length }, ''); } catch (e) {}
  }
  function depiler() {
    var fermer = couches.pop();
    if (fermer) { fermer(); bouclier = performance.now() + 400; }
    if (!couches.length) { root.classList.remove('fige'); root.style.paddingRight = ''; document.dispatchEvent(new Event('couches-fermees')); }
    if (suite) { var s = suite; suite = null; setTimeout(s, 60); }
  }
  function quitterCouche(apres) {
    if (!couches.length) { if (apres) apres(); return; }
    suite = apres || null;
    if (history.state && history.state.couche) history.back(); else depiler();
  }
  addEventListener('popstate', depiler);
  /* le toucher qui referme une couche est suivi d'un « clic » au même endroit : il ne doit pas atteindre la page dessous */
  addEventListener('click', function (e) { if (performance.now() < bouclier) { e.preventDefault(); e.stopPropagation(); } }, true);
  addEventListener('keydown', function (e) { if (e.key === 'Escape' && couches.length) quitterCouche(); });
  /* la touche Tab reste dans la couche ouverte */
  function garderFocus(e, boite) {
    if (e.key !== 'Tab') return;
    var f = boite.querySelectorAll('a[href],button:not([disabled])'), visibles = [];
    for (var i = 0; i < f.length; i++) if (f[i].offsetParent !== null) visibles.push(f[i]);
    if (!visibles.length) { e.preventDefault(); return; }
    var premier = visibles[0], dernier = visibles[visibles.length - 1];
    if (e.shiftKey && document.activeElement === premier) { e.preventDefault(); dernier.focus(); }
    else if (!e.shiftKey && document.activeElement === dernier) { e.preventDefault(); premier.focus(); }
  }

  /* ---------- Thème : bascule en cercle depuis le bouton ---------- */
  var toggle = document.querySelector('[data-theme-toggle]');
  var meta = document.querySelector('meta[name="theme-color"]');
  function label() {
    if (toggle) toggle.setAttribute('aria-label', root.getAttribute('data-theme') === 'dark' ? L.clair : L.sombre);
  }
  function apply(t) {
    root.setAttribute('data-theme', t);
    if (meta) meta.content = t === 'dark' ? '#08080B' : '#FBFBFD';
    label();
  }
  function setTheme(t, x, y) {
    store('pf-theme', t);
    if (!document.startViewTransition || reduce.matches) { apply(t); return; }
    root.classList.add('theme-swap');
    var vt = document.startViewTransition(function () { apply(t); });
    vt.ready.then(function () {
      var r = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      root.animate(
        { clipPath: ['circle(0px at ' + x + 'px ' + y + 'px)', 'circle(' + r + 'px at ' + x + 'px ' + y + 'px)'] },
        { duration: 800, easing: 'cubic-bezier(.16,1,.3,1)', pseudoElement: '::view-transition-new(root)' }
      );
    }).catch(function () {});
    vt.finished.finally(function () { root.classList.remove('theme-swap'); });
  }
  label();
  if (toggle) toggle.addEventListener('click', function () {
    var r = toggle.getBoundingClientRect();
    setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', r.left + r.width / 2, r.top + r.height / 2);
  });
  matchMedia('(prefers-color-scheme: light)').addEventListener('change', function (e) {
    if (!read('pf-theme')) apply(e.matches ? 'light' : 'dark');
  });

  /* ---------- Navigation : pilule au défilement, sommaire en plein écran sur téléphone ---------- */
  var nav = document.querySelector('[data-nav]'), cue = document.querySelector('[data-cue]');
  var burger = document.querySelector('[data-burger]'), menu = document.getElementById('menu'), dernierY = scrollY;
  function onScroll() {
    var y = scrollY;
    nav.classList.toggle('is-scrolled', y > 24);
    if (cue) cue.classList.toggle('is-gone', y > 40);
    /* sur téléphone, la barre du haut s'efface quand on descend et revient dès qu'on remonte */
    if (!desk.matches && !nav.classList.contains('is-open')) {
      if (y > dernierY + 4 && y > 260) nav.classList.add('is-cachee');
      else if (y < dernierY - 4 || y < 260) nav.classList.remove('is-cachee');
    }
    dernierY = y;
  }
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  function setMenu(open) {
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? L.fermer : L.ouvrir);
    menu.hidden = !open;
    nav.classList.toggle('is-open', open);
    if (open) { nav.classList.remove('is-cachee'); nav.scrollTop = 0; }
  }
  function ouvrirMenu() {
    if (!menu || !menu.hidden) return;
    setMenu(true);
    ouvrirCouche(function () { setMenu(false); });
  }
  if (burger) {
    burger.addEventListener('click', function () { if (menu.hidden) ouvrirMenu(); else quitterCouche(); });
    /* un lien du sommaire : on referme d'abord, puis on y va */
    menu.addEventListener('click', function (e) {
      var a = e.target.closest('a');
      if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      var href = a.getAttribute('href');
      quitterCouche(function () { if (href.charAt(0) === '#') aller(href); else location.href = a.href; });
    });
    nav.addEventListener('keydown', function (e) { if (!menu.hidden) garderFocus(e, nav); });
    desk.addEventListener('change', function (e) { if (e.matches && !menu.hidden) quitterCouche(); });
  }

  /* ---------- Barre du bas (téléphone) : la section où l'on est, l'avancée dans la page, le sommaire, la suite ---------- */
  var quai = document.querySelector('[data-quai]');
  if (quai && menu) (function () {
    var liens = [].slice.call(menu.querySelectorAll('[data-section]'));
    var sections = liens.map(function (a) { return document.getElementById(a.getAttribute('data-section')); });
    var nom = quai.querySelector('[data-quai-nom]'), num = quai.querySelector('[data-quai-n]');
    var trait = quai.querySelector('.quai__trait'), suivant = quai.querySelector('[data-quai-suite]');
    var courant = -2, sommaire = nom.textContent;
    function maj() {
      if (desk.matches) return;
      var vh = innerHeight, k = -1, total = document.documentElement.scrollHeight - vh;
      for (var i = 0; i < sections.length; i++) if (sections[i] && sections[i].getBoundingClientRect().top <= vh * .5) k = i;
      quai.classList.toggle('est-la', scrollY > vh * .55);
      trait.style.strokeDashoffset = (100 - clamp(scrollY / total, 0, 1) * 100).toFixed(1);
      if (k === courant) return;
      courant = k;
      nom.textContent = k < 0 ? sommaire : liens[k].getAttribute('data-court');
      num.textContent = (k + 1 < 10 ? '0' : '') + (k + 1);
      nom.classList.remove('change'); void nom.offsetWidth; nom.classList.add('change');
      liens.forEach(function (a, i) { a.setAttribute('aria-current', String(i === k)); });
      var fin = k >= sections.length - 1;
      suivant.setAttribute('href', fin ? '#top' : '#' + liens[k + 1].getAttribute('data-section'));
      suivant.setAttribute('aria-label', fin ? L.haut : L.suite);
      suivant.classList.toggle('haut', fin);
    }
    addEventListener('scroll', parImage(maj), { passive: true });
    addEventListener('resize', parImage(maj));
    maj();
    quai.querySelector('[data-quai-menu]').addEventListener('click', ouvrirMenu);
    suivant.addEventListener('click', function (e) { e.preventDefault(); aller(suivant.getAttribute('href')); });
  })();

  /* ---------- Découpe du texte en mots ou en lettres ---------- */
  function split(el, mode) {
    var text = el.textContent.replace(/[ \t\r\n]+/g, ' ').trim(), out = [], i = 0;
    el.textContent = '';
    var parts = mode === 'letters' ? text.split('') : text.split(' ');
    parts.forEach(function (p, k) {
      if (mode !== 'letters' && k > 0) el.appendChild(document.createTextNode(' '));
      if (mode === 'lit') {
        var s = document.createElement('span'); s.className = 'lw'; s.textContent = p; el.appendChild(s); out.push(s); return;
      }
      var w = document.createElement('span'); w.className = 'w';
      var wi = document.createElement('span'); wi.className = 'wi'; wi.style.setProperty('--wi', i++); wi.textContent = p;
      w.appendChild(wi); el.appendChild(w); out.push(wi);
    });
    return out;
  }
  document.querySelectorAll('[data-split]').forEach(function (el) { split(el, 'words'); });
  document.querySelectorAll('[data-letters]').forEach(function (el) { split(el, 'letters'); });

  /* ---------- Apparitions au défilement ---------- */
  var revealed = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window) {
    var onSeen = function (es, obs) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); obs.unobserve(e.target); } });
    };
    var io = new IntersectionObserver(onSeen, { rootMargin: '0px 0px -10% 0px', threshold: .12 });
    /* le dernier élément de la page ne peut pas dépasser la marge basse : observateur sans marge */
    var ioEnd = new IntersectionObserver(onSeen, { threshold: .25 });
    revealed.forEach(function (el) { (el.classList.contains('wordmark') ? ioEnd : io).observe(el); });
  } else { revealed.forEach(function (el) { el.classList.add('in'); }); }

  /* ---------- Moteur de défilement : lectures groupées, puis écritures ---------- */
  var scrubs = [], ticking = false;
  function scrub(el, fn) { if (el) scrubs.push({ el: el, fn: fn, r: null }); }
  function frame() {
    ticking = false;
    var vh = innerHeight, i;
    for (i = 0; i < scrubs.length; i++) scrubs[i].r = scrubs[i].el.getBoundingClientRect();
    for (i = 0; i < scrubs.length; i++) scrubs[i].fn(scrubs[i].r, vh);
  }
  function request() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  addEventListener('scroll', request, { passive: true });
  addEventListener('resize', request);

  /* Hero : le texte s'éloigne, le téléphone recule doucement */
  var heroCopy = document.querySelector('.hero__copy'), heroVis = document.querySelector('.hero__visual');
  scrub(document.querySelector('.hero'), function (r) {
    if (!moving()) return;
    var p = clamp(-r.top / (r.height * .8), 0, 1);
    heroCopy.style.transform = 'translate3d(0,' + (-p * 80).toFixed(1) + 'px,0)';
    heroCopy.style.opacity = (1 - p * 1.1).toFixed(3);
    heroVis.style.transform = 'translate3d(0,' + (-p * 40).toFixed(1) + 'px,0) scale(' + (1 - p * .08).toFixed(4) + ')';
  });

  /* Manifeste : chaque mot s'allume à son tour */
  var lit = document.querySelector('[data-lit]'), words = [], lastLit = [];
  if (lit) {
    words = split(lit, 'lit');
    if (!moving()) words.forEach(function (w) { w.style.opacity = '1'; });
    scrub(lit, function (r, vh) {
      if (!moving()) return;
      var p = clamp((vh * .9 - r.top) / (vh * .45 + r.height * .5), 0, 1), x = p * (words.length + 1.5);
      for (var i = 0; i < words.length; i++) {
        var a = clamp(x - i, 0, 1);
        if (a !== lastLit[i]) { lastLit[i] = a; words[i].style.opacity = (.14 + .86 * a).toFixed(3); }
      }
    });
  }

  /* ---------- Défilés : les rangées que l'on fait glisser ----------
     Au doigt, la rangée glisse et s'arrête sur une carte. À la souris, on la tire ou on clique les flèches ;
     le clavier marche aussi. Une barre montre où l'on est. La rangée des écrans du produit avance en plus toute
     seule pendant qu'on défile la page, tant qu'on n'y a pas touché. */
  document.querySelectorAll('[data-defile]').forEach(function (piste) {
    var premier = piste.firstElementChild;
    var rang = premier && premier.classList.contains('rail__in') ? premier : piste, cartes = rang.children;
    var manuel = false, x0 = 0, s0 = 0, tire = false, bouge = false, elan = 0, dernierX = 0, glisse = 0;
    var bas = document.createElement('div');
    bas.className = 'defile__bas' + (piste.classList.contains('rail') ? ' wrap' : '');
    bas.innerHTML = '<span class="defile__geste" aria-hidden="true">' + trace('M13 6l-6 6 6 6M19 6l-6 6 6 6') + '<span>' + L.glisser + '</span></span>' +
      '<span class="defile__barre" aria-hidden="true"><i></i></span><span class="defile__compte" aria-hidden="true"></span>' +
      '<button class="defile__fleche" type="button" aria-label="' + L.avant + '">' + trace(GAUCHE) + '</button>' +
      '<button class="defile__fleche" type="button" aria-label="' + L.apres + '">' + trace(DROITE) + '</button>';
    piste.insertAdjacentElement('afterend', bas);
    var barre = bas.querySelector('i'), compte = bas.querySelector('.defile__compte'), fleches = bas.querySelectorAll('button');
    function reste() { return piste.scrollWidth - piste.clientWidth; }
    function maj() {
      var m = reste(), x = piste.scrollLeft, large = m > 8;
      bas.hidden = !large;
      piste.classList.toggle('est-defile', large);
      if (!large) return;
      var part = piste.clientWidth / piste.scrollWidth, p = clamp(x / m, 0, 1);
      barre.style.width = (part * 100).toFixed(2) + '%';
      barre.style.transform = 'translateX(' + (p * (1 - part) / part * 100).toFixed(2) + '%)';
      fleches[0].disabled = x < 4;
      fleches[1].disabled = x > m - 4;
      if (x > 24) bas.classList.add('a-glisse');
      /* la carte la plus proche du bord gauche donne le compte ; tout au bout, c'est la dernière */
      var bord = piste.getBoundingClientRect().left + parseFloat(getComputedStyle(rang).paddingLeft || 0), mieux = 0, ecart = 1e9;
      for (var i = 0; i < cartes.length; i++) {
        var d = Math.abs(cartes[i].getBoundingClientRect().left - bord);
        if (d < ecart) { ecart = d; mieux = i; }
      }
      if (x > m - 4) mieux = cartes.length - 1;
      compte.textContent = (mieux + 1) + ' / ' + cartes.length;
    }
    function pas(sens) {
      manuel = true;
      var un = cartes[1] ? cartes[1].getBoundingClientRect().left - cartes[0].getBoundingClientRect().left : piste.clientWidth;
      piste.scrollBy({ left: sens * un * (piste.clientWidth > un * 3.2 ? 2 : 1), behavior: moving() ? 'smooth' : 'auto' });
    }
    fleches[0].addEventListener('click', function () { pas(-1); });
    fleches[1].addEventListener('click', function () { pas(1); });
    piste.addEventListener('keydown', function (e) {
      if (e.target !== piste) return;
      if (e.key === 'ArrowRight') { e.preventDefault(); pas(1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); pas(-1); }
    });
    piste.addEventListener('scroll', parImage(maj), { passive: true });
    addEventListener('resize', parImage(maj));
    piste.addEventListener('touchstart', function () { manuel = true; }, { passive: true });
    piste.addEventListener('wheel', function (e) { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) manuel = true; }, { passive: true });
    /* à la souris : on attrape la rangée et on la tire ; en la lâchant, elle garde un peu d'élan */
    piste.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0 || reste() <= 8) return;
      tire = true; bouge = false; x0 = dernierX = e.clientX; s0 = piste.scrollLeft; elan = 0;
      cancelAnimationFrame(glisse);
    });
    addEventListener('pointermove', function (e) {
      if (!tire) return;
      var dx = e.clientX - x0;
      if (!bouge && Math.abs(dx) > 5) { bouge = true; manuel = true; piste.classList.add('se-tire'); }
      if (!bouge) return;
      elan = e.clientX - dernierX; dernierX = e.clientX;
      piste.scrollLeft = s0 - dx;
    });
    addEventListener('pointerup', function () {
      if (!tire) return;
      tire = false;
      piste.classList.remove('se-tire');
      if (!bouge || !moving()) return;
      (function suivre() {
        elan *= .93;
        piste.scrollLeft -= elan;
        if (Math.abs(elan) > .5) glisse = requestAnimationFrame(suivre);
      })();
    });
    /* tirer la rangée ne doit pas ouvrir l'image qui se trouvait sous le curseur */
    piste.addEventListener('click', function (e) { if (bouge) { e.preventDefault(); e.stopPropagation(); bouge = false; } }, true);
    piste.addEventListener('dragstart', function (e) { e.preventDefault(); });
    if (piste.hasAttribute('data-defile-pilote') && fine.matches && moving()) {
      scrub(piste, function (r, vh) {
        var m = reste();
        if (manuel || m <= 0) return;
        piste.scrollLeft = m * easeOut(clamp((vh - r.top) / (vh + r.height), 0, 1));
      });
    }
    maj();
    /* les images arrivent après : la largeur de la rangée change, on recompte */
    addEventListener('load', maj);
  });

  /* ---------- Trois téléphones qui se déploient en éventail ---------- */
  var fan = document.querySelector('[data-fan]'), ctaCard = document.querySelector('[data-cta]');
  if (fan) (function () {
    var ph = [0, 1, 2].map(function (i) { return fan.querySelector('[data-fan-i="' + i + '"]'); });
    var t = moving() ? 0 : 1, tx = 0, ty = 0, cx = 0, cy = 0, raf = 0;
    function paint() {
      var w = ph[2].offsetWidth, h = ph[2].offsetHeight, e = easeOut(t), k = 1 - e, spread = desk.matches ? .62 : .5;
      ph[2].style.transform = 'translate3d(' + (cx * 6).toFixed(1) + 'px,' + (h * .3 * k + cy * 4).toFixed(1) + 'px,0) scale(' + (.92 + .08 * e).toFixed(4) + ')';
      [-1, 1].forEach(function (sd, i) {
        ph[i].style.transform = 'translate3d(' + (sd * w * spread * e + cx * 16).toFixed(1) + 'px,' + (h * (.42 * k + .09 * e) + cy * 9).toFixed(1) + 'px,0) rotate(' + (sd * 9 * e + cx * 1.4).toFixed(2) + 'deg) scale(' + (.84 + .06 * e).toFixed(4) + ')';
      });
      ctaCard.style.setProperty('--fan-glow', (.25 + .75 * e).toFixed(3));
    }
    scrub(fan, function (r, vh) { if (!moving()) return; t = clamp((vh - r.top) / (vh * .8), 0, 1); paint(); });
    if (fine.matches && moving()) {
      var loop = function () {
        cx += (tx - cx) * .08; cy += (ty - cy) * .08; paint();
        raf = (Math.abs(tx - cx) > .002 || Math.abs(ty - cy) > .002) ? requestAnimationFrame(loop) : 0;
      };
      ctaCard.addEventListener('pointermove', function (e) {
        var r = ctaCard.getBoundingClientRect();
        tx = clamp((e.clientX - r.left) / r.width * 2 - 1, -1, 1);
        ty = clamp((e.clientY - r.top) / r.height * 2 - 1, -1, 1);
        if (!raf) raf = requestAnimationFrame(loop);
      });
      ctaCard.addEventListener('pointerleave', function () { tx = 0; ty = 0; if (!raf) raf = requestAnimationFrame(loop); });
    }
    addEventListener('resize', paint);
    paint();
  })();
  request();

  /* ---------- Téléphone du hero : suit doucement le pointeur ---------- */
  var hero = document.querySelector('.hero'), tilt = document.querySelector('[data-tilt]');
  if (hero && tilt && fine.matches && moving()) {
    var tx = 0, ty = 0, cx = 0, cy = 0, raf = 0;
    var loop = function () {
      cx += (tx - cx) * .07; cy += (ty - cy) * .07;
      tilt.style.transform = 'perspective(1600px) rotateX(' + cy.toFixed(3) + 'deg) rotateY(' + cx.toFixed(3) + 'deg)';
      raf = (Math.abs(tx - cx) > .005 || Math.abs(ty - cy) > .005) ? requestAnimationFrame(loop) : 0;
    };
    hero.addEventListener('pointermove', function (e) {
      var r = tilt.getBoundingClientRect();
      tx = clamp((e.clientX - (r.left + r.width / 2)) / r.width * 7, -6, 6);
      ty = clamp(-(e.clientY - (r.top + r.height / 2)) / r.height * 7, -5, 5);
      if (!raf) raf = requestAnimationFrame(loop);
    });
    hero.addEventListener('pointerleave', function () { tx = 0; ty = 0; if (!raf) raf = requestAnimationFrame(loop); });
  }

  /* Sur téléphone, le téléphone dessiné suit l'inclinaison du vrai : on penche l'appareil, il tourne un peu.
     Android le permet sans rien demander. iOS exige une autorisation : on s'en passe plutôt que d'ouvrir une fenêtre. */
  if (tilt && !fine.matches && moving() && window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission !== 'function') {
    var beta0 = null, ox = 0, oy = 0, vx = 0, vy = 0, orf = 0;
    var pencher = function () {
      vx += (ox - vx) * .09; vy += (oy - vy) * .09;
      tilt.style.transform = 'perspective(1100px) rotateX(' + vy.toFixed(2) + 'deg) rotateY(' + vx.toFixed(2) + 'deg)';
      orf = (Math.abs(ox - vx) > .02 || Math.abs(oy - vy) > .02) ? requestAnimationFrame(pencher) : 0;
    };
    addEventListener('deviceorientation', function (e) {
      if (e.gamma == null || e.beta == null || scrollY > innerHeight * 1.5) return;
      if (beta0 == null) beta0 = e.beta;
      ox = clamp(e.gamma / 3.5, -9, 9);
      oy = clamp(-(e.beta - beta0) / 4.5, -7, 7);
      if (!orf) orf = requestAnimationFrame(pencher);
    }, { passive: true });
  }

  /* ---------- Cartes : halo qui suit le curseur ---------- */
  if (fine.matches) document.querySelectorAll('[data-spot]').forEach(function (c) {
    c.addEventListener('pointermove', function (e) {
      var r = c.getBoundingClientRect();
      c.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      c.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  /* ---------- Image en grand ----------
     Un toucher ouvre l'image en plein écran. On passe à la suivante de la même série en glissant (ou avec les
     flèches), on zoome en écartant deux doigts, par double toucher, d'un clic ou à la molette, on se déplace
     dans l'image zoomée, et on referme en la tirant vers le bas, en touchant le fond ou avec « retour ». */
  var zooms = [].slice.call(document.querySelectorAll('[data-zoom]'));
  if (zooms.length) (function () {
    var vz = document.createElement('div');
    vz.className = 'vz';
    vz.hidden = true;
    vz.setAttribute('role', 'dialog');
    vz.setAttribute('aria-modal', 'true');
    vz.setAttribute('aria-label', L.image);
    vz.innerHTML = '<div class="vz__scene"><img class="vz__img" alt="" draggable="false"></div>' +
      '<div class="vz__haut"><span class="vz__compte"></span><button class="vz__fermer" type="button" aria-label="' + L.fermerImage + '">' + trace(CROIX) + '</button></div>' +
      '<p class="vz__legende"></p>' +
      '<button class="vz__fleche vz__fleche--g" type="button" aria-label="' + L.imageAvant + '">' + trace(GAUCHE) + '</button>' +
      '<button class="vz__fleche vz__fleche--d" type="button" aria-label="' + L.imageApres + '">' + trace(DROITE) + '</button>';
    document.body.appendChild(vz);
    var scene = vz.querySelector('.vz__scene'), img = vz.querySelector('.vz__img');
    var compte = vz.querySelector('.vz__compte'), legende = vz.querySelector('.vz__legende');
    var groupe = [], k = 0, ouvert = false, origine = null, cache = 0;
    var s = 1, x = 0, y = 0;                 /* zoom et position de l'image */
    var doigts = {}, n = 0, mode = '', g = null, dernierTap = 0;

    function poser(doux) {
      img.style.transition = doux ? 'transform .38s cubic-bezier(.16,1,.3,1)' : 'none';
      img.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0) scale(' + s.toFixed(3) + ')';
      vz.classList.toggle('vz--zoom', s > 1.02);
    }
    /* l'image zoomée ne sort pas de l'écran */
    function borner() {
      var mx = Math.max(0, (img.offsetWidth * s - scene.clientWidth) / 2), my = Math.max(0, (img.offsetHeight * s - scene.clientHeight) / 2);
      x = clamp(x, -mx, mx); y = clamp(y, -my, my);
    }
    /* changer de zoom en gardant sous le doigt (ou le curseur) le point de l'image qui s'y trouvait */
    function zoomer(cx, cy, vers) {
      var r = scene.getBoundingClientRect(), px = cx - r.left - r.width / 2, py = cy - r.top - r.height / 2;
      x = px - (px - x) * vers / s; y = py - (py - y) * vers / s; s = vers;
      if (s <= 1.02) { s = 1; x = 0; y = 0; }
      borner();
    }
    function montrer(i, sens) {
      k = (i + groupe.length) % groupe.length;
      var lien = groupe[k], petite = lien.querySelector('img');
      s = 1; x = 0; y = 0; poser(false);
      img.className = 'vz__img vz__img--attend';
      img.onload = function () { img.className = 'vz__img' + (sens ? (sens > 0 ? ' vz__img--d' : ' vz__img--g') : ' vz__img--la'); };
      img.src = lien.href;
      img.alt = petite ? petite.alt : '';
      legende.textContent = img.alt;
      compte.textContent = groupe.length > 1 ? (k + 1) + ' / ' + groupe.length : '';
      vz.classList.toggle('vz--seule', groupe.length < 2);
      if (groupe.length > 1) {
        new Image().src = groupe[(k + 1) % groupe.length].href;
        new Image().src = groupe[(k - 1 + groupe.length) % groupe.length].href;
      }
    }
    function fermer() {
      ouvert = false;
      vz.classList.add('vz--part');
      cache = setTimeout(function () { vz.hidden = true; img.removeAttribute('src'); }, 240);
      if (origine) origine.focus({ preventScroll: true });
    }
    function ouvrir(lien) {
      var boite = lien.closest('[data-galerie]');
      groupe = boite ? [].slice.call(boite.querySelectorAll('[data-zoom]')) : [lien];
      origine = lien; ouvert = true;
      clearTimeout(cache);
      vz.hidden = false;
      vz.classList.remove('vz--part');
      vz.style.setProperty('--voile', 1);
      montrer(groupe.indexOf(lien), 0);
      ouvrirCouche(fermer);
      vz.querySelector('.vz__fermer').focus({ preventScroll: true });
    }
    zooms.forEach(function (lien) {
      lien.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault();
        ouvrir(lien);
      });
    });
    vz.querySelector('.vz__fermer').addEventListener('click', function () { quitterCouche(); });
    vz.querySelector('.vz__fleche--g').addEventListener('click', function () { montrer(k - 1, -1); });
    vz.querySelector('.vz__fleche--d').addEventListener('click', function () { montrer(k + 1, 1); });
    addEventListener('keydown', function (e) {
      if (!ouvert) return;
      if (e.key === 'ArrowRight' && groupe.length > 1) montrer(k + 1, 1);
      if (e.key === 'ArrowLeft' && groupe.length > 1) montrer(k - 1, -1);
      garderFocus(e, vz);
    });
    scene.addEventListener('wheel', function (e) {
      e.preventDefault();
      zoomer(e.clientX, e.clientY, clamp(s * (e.deltaY < 0 ? 1.25 : .8), 1, 5));
      poser(false);
    }, { passive: false });

    function points() { var p = []; for (var id in doigts) p.push(doigts[id]); return p; }
    function ecart(p) { return Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y); }
    scene.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      scene.setPointerCapture(e.pointerId);
      doigts[e.pointerId] = { x: e.clientX, y: e.clientY };
      n++;
      if (n === 1) { g = { x: e.clientX, y: e.clientY, x0: x, y0: y, t: e.timeStamp, bouge: false, image: e.target === img }; mode = ''; }
      else if (n === 2) { var p = points(); g = { d: ecart(p) || 1, s0: s, bouge: true }; mode = 'pince'; }
    });
    scene.addEventListener('pointermove', function (e) {
      if (!doigts[e.pointerId] || !g) return;
      doigts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (mode === 'pince') {
        if (n < 2) return;
        var p = points();
        zoomer((p[0].x + p[1].x) / 2, (p[0].y + p[1].y) / 2, clamp(g.s0 * ecart(p) / g.d, 1, 5));
        poser(false);
        return;
      }
      var dx = e.clientX - g.x, dy = e.clientY - g.y;
      if (!mode && Math.abs(dx) + Math.abs(dy) > 8) {
        g.bouge = true;
        mode = s > 1 ? 'deplace' : (Math.abs(dx) > Math.abs(dy) ? 'tourne' : 'ferme');
      }
      if (mode === 'deplace') { x = g.x0 + dx; y = g.y0 + dy; borner(); poser(false); }
      else if (mode === 'tourne') { x = groupe.length > 1 ? dx : dx * .25; poser(false); }
      else if (mode === 'ferme') { y = dy; poser(false); vz.style.setProperty('--voile', clamp(1 - Math.abs(dy) / 380, .25, 1)); }
    });
    function lever(e) {
      if (!doigts[e.pointerId]) return;
      delete doigts[e.pointerId];
      n--;
      if (n > 0) {
        /* il reste un doigt après un pincement : il reprend la main pour déplacer l'image, sans à-coup */
        var p = points()[0];
        g = { x: p.x, y: p.y, x0: x, y0: y, t: e.timeStamp, bouge: true, image: true };
        mode = s > 1 ? 'deplace' : 'rien';
        return;
      }
      var dx = e.clientX - g.x, dy = e.clientY - g.y, vif = e.timeStamp - g.t < 280;
      if (mode === 'tourne') {
        if (groupe.length > 1 && (Math.abs(dx) > 70 || (vif && Math.abs(dx) > 26))) montrer(k + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
        else { x = 0; poser(true); }
      } else if (mode === 'ferme') {
        if (Math.abs(dy) > 110 || (vif && Math.abs(dy) > 44)) quitterCouche();
        else { y = 0; poser(true); vz.style.setProperty('--voile', 1); }
      } else if (mode === 'pince' || mode === 'deplace' || mode === 'rien') {
        if (s <= 1.02) { s = 1; x = 0; y = 0; }
        borner(); poser(true);
      } else if (!g.bouge && e.type === 'pointerup') {
        /* un simple toucher : sur le fond, on referme ; sur l'image, un clic ou un double toucher zoome */
        if (!g.image) quitterCouche();
        else if (e.pointerType === 'mouse' || e.timeStamp - dernierTap < 320) { zoomer(e.clientX, e.clientY, s > 1 ? 1 : 2.6); poser(true); dernierTap = 0; }
        else dernierTap = e.timeStamp;
      }
      mode = '';
    }
    scene.addEventListener('pointerup', lever);
    scene.addEventListener('pointercancel', lever);
  })();

  /* ---------- Stories : bulles, plein écran, barres de progression ----------
     Toucher à droite avance, à gauche recule, maintenir met en pause. Glisser de côté change de story,
     tirer vers le bas referme, comme le bouton « retour ». Flèches du clavier et Échap marchent aussi.
     Une page peut porter un film : sa barre suit alors le film, et la pause l'arrête aussi. */
  var donnees = document.getElementById('stories-donnees'), bulles = [].slice.call(document.querySelectorAll('[data-story]'));
  if (donnees && bulles.length) (function () {
    var stories = JSON.parse(donnees.textContent), DUREE = 5000;
    var si = 0, pi = 0, ecoule = 0, dernier = 0, pause = false, raf = 0, remplissages = [], enFilm = false, duree = DUREE;
    var ouvert = false, cache = 0, g = null, tenue = 0;
    var st = document.createElement('div');
    st.className = 'st';
    st.hidden = true;
    st.setAttribute('role', 'dialog');
    st.setAttribute('aria-modal', 'true');
    st.setAttribute('aria-label', 'Stories');
    st.innerHTML = '<div class="st__voile"></div>' +
      '<button class="st__fleche" type="button" data-sens="-1" aria-label="' + L.precedente + '">' + trace(GAUCHE) + '</button>' +
      '<div class="st__carte"><img class="st__fond" alt=""><img class="st__img" alt="">' +
      '<video class="st__video" muted playsinline preload="auto"></video>' +
      '<div class="st__barres"></div>' +
      '<div class="st__tete"><span class="st__pastille"><img alt=""></span><span class="st__nom"></span><span class="st__date"></span>' +
      '<button class="st__fermer" type="button" aria-label="' + L.fermerStories + '">' + trace(CROIX) + '</button></div>' +
      '<div class="st__bas"><a class="st__lien" rel="noopener" target="_blank" hidden><span></span>' +
      '<svg aria-hidden="true"><use href="#i-arrow"/></svg></a><p class="st__ligne" aria-live="polite"></p></div></div>' +
      '<button class="st__fleche" type="button" data-sens="1" aria-label="' + L.suivante + '">' + trace(DROITE) + '</button>';
    document.body.appendChild(st);
    var carte = st.querySelector('.st__carte'), voile = st.querySelector('.st__voile');
    var img = st.querySelector('.st__img'), fond = st.querySelector('.st__fond'), video = st.querySelector('.st__video');
    var barres = st.querySelector('.st__barres'), nom = st.querySelector('.st__nom'), date = st.querySelector('.st__date');
    var pastille = st.querySelector('.st__pastille img'), ligne = st.querySelector('.st__ligne'), lien = st.querySelector('.st__lien');

    function quitterFilm() {
      enFilm = false; duree = DUREE;
      carte.classList.remove('st__carte--film');
      video.pause();
      if (video.getAttribute('src')) { video.removeAttribute('src'); video.load(); }
    }
    /* un film qui ne se lit pas laisse la place à son affiche : la page se comporte alors comme une photo */
    video.addEventListener('error', function () { if (enFilm) { quitterFilm(); ecoule = 0; } });

    function montrer() {
      var s = stories[si], p = s.pages[pi];
      img.className = 'st__img' + (p.forme ? ' st__img--' + p.forme : ''); void img.offsetWidth; img.classList.add('change');
      img.src = p.src; img.alt = p.alt; fond.src = p.src;
      pastille.src = s.pages[0].src;
      nom.textContent = s.nom; date.textContent = p.date || ''; ligne.textContent = p.ligne;
      lien.hidden = !p.lien;
      if (p.lien) { lien.href = p.lien.url; lien.firstChild.textContent = p.lien.nom; }
      quitterFilm();
      /* sans animation demandée par le visiteur, on montre l'affiche du film, pas le film */
      if (p.video && moving() && video.canPlayType('video/mp4')) {
        enFilm = true; duree = p.duree * 1000;
        carte.classList.add('st__carte--film');
        video.poster = p.src; video.src = p.video;
        jouer(video);
      }
      barres.textContent = ''; remplissages = [];
      s.pages.forEach(function (_, k) {
        var barre = document.createElement('span'), plein = document.createElement('i');
        plein.style.transform = 'scaleX(' + (k < pi ? 1 : 0) + ')';
        barre.appendChild(plein); barres.appendChild(barre); remplissages.push(plein);
      });
      ecoule = 0;
      bulles[si].classList.add('vue');
      /* précharge la photo suivante pour qu'elle arrive sans attente */
      var apres = s.pages[pi + 1] || (stories[si + 1] && stories[si + 1].pages[0]);
      if (apres) { new Image().src = apres.src; }
    }
    function suivante() {
      if (pi + 1 < stories[si].pages.length) { pi++; montrer(); }
      else changerStory(1);
    }
    function precedente() {
      if (pi > 0) { pi--; montrer(); }
      else if (si > 0) { si--; pi = stories[si].pages.length - 1; montrer(); entrer(-1); }
      else montrer();
    }
    /* la carte de la story voisine arrive par le côté */
    function entrer(sens) {
      if (!carte.animate || !moving()) return;
      carte.animate([{ transform: 'translate3d(' + (sens * 34) + '%,0,0) scale(.94)', opacity: .35 }, { transform: 'none', opacity: 1 }],
        { duration: 420, easing: 'cubic-bezier(.16,1,.3,1)' });
    }
    function changerStory(sens) {
      if (si + sens >= stories.length) { quitterCouche(); return; }
      if (si + sens < 0) return;
      si += sens; pi = 0;
      montrer(); entrer(sens);
    }
    function tourner(maintenant) {
      if (!ouvert) return;
      var part;
      if (enFilm) {
        /* la barre suit le film lui-même : s'il attend le réseau, elle attend aussi */
        var arret = pause || document.hidden;
        if (arret && !video.paused) video.pause();
        if (!arret && video.paused && !video.ended) jouer(video);
        part = video.ended ? 1 : Math.min(video.currentTime * 1000 / duree, 1);
      } else {
        /* sans animation demandée par le visiteur, la story n'avance que quand il touche */
        if (!pause && moving() && !document.hidden) ecoule += maintenant - dernier;
        part = Math.min(ecoule / DUREE, 1);
      }
      dernier = maintenant;
      if (remplissages[pi]) remplissages[pi].style.transform = 'scaleX(' + part.toFixed(4) + ')';
      if (part >= 1) suivante();
      if (ouvert) raf = requestAnimationFrame(tourner);
    }
    function remettre() {
      carte.style.transition = 'transform .42s cubic-bezier(.16,1,.3,1),border-radius .42s';
      carte.style.transform = ''; carte.style.borderRadius = ''; voile.style.opacity = '';
    }
    function fermer() {
      ouvert = false; pause = false;
      cancelAnimationFrame(raf);
      quitterFilm();
      st.classList.add('st--part');
      cache = setTimeout(function () { st.hidden = true; st.classList.remove('st--part'); carte.style.cssText = ''; voile.style.opacity = ''; }, 260);
      bulles[si].focus({ preventScroll: true });
    }
    function ouvrir(k, bulle) {
      si = k; pi = 0; pause = false; ouvert = true;
      clearTimeout(cache);
      st.classList.remove('st--part', 'st--tenu');
      carte.style.cssText = ''; voile.style.opacity = '';
      st.hidden = false;
      montrer();
      /* la story s'ouvre en cercle depuis sa bulle, comme le thème s'ouvre depuis son bouton */
      if (bulle && carte.animate && moving()) {
        var b = bulle.querySelector('.bulle__img').getBoundingClientRect(), c = carte.getBoundingClientRect();
        var cx = b.left + b.width / 2 - c.left, cy = b.top + b.height / 2 - c.top;
        var rayon = Math.hypot(Math.max(cx, c.width - cx), Math.max(cy, c.height - cy));
        carte.animate({ clipPath: ['circle(' + (b.width / 2) + 'px at ' + cx + 'px ' + cy + 'px)', 'circle(' + rayon + 'px at ' + cx + 'px ' + cy + 'px)'] },
          { duration: 560, easing: 'cubic-bezier(.16,1,.3,1)' });
      }
      ouvrirCouche(fermer);
      st.querySelector('.st__fermer').focus({ preventScroll: true });
      dernier = performance.now();
      raf = requestAnimationFrame(tourner);
    }
    bulles.forEach(function (bulle, k) {
      bulle.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault();
        ouvrir(k, bulle);
      });
    });
    st.querySelector('.st__fermer').addEventListener('click', function () { quitterCouche(); });
    [].forEach.call(st.querySelectorAll('.st__fleche'), function (f) {
      f.addEventListener('click', function () { if (f.getAttribute('data-sens') === '1') suivante(); else precedente(); });
    });
    voile.addEventListener('click', function () { quitterCouche(); });
    addEventListener('keydown', function (e) {
      if (!ouvert) return;
      if (e.key === 'ArrowRight') suivante();
      if (e.key === 'ArrowLeft') precedente();
      garderFocus(e, st);
    });

    /* les gestes sur la carte */
    function lacher() { clearTimeout(tenue); st.classList.remove('st--tenu'); pause = false; }
    carte.addEventListener('pointerdown', function (e) {
      if (e.target.closest('button,a') || (e.pointerType === 'mouse' && e.button !== 0)) return;
      carte.setPointerCapture(e.pointerId);
      g = { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp, mode: '' };
      /* un doigt qui reste posé met en pause et efface les textes, pour bien voir l'image */
      tenue = setTimeout(function () { if (g && !g.mode) { g.mode = 'tenu'; pause = true; st.classList.add('st--tenu'); } }, 190);
    });
    carte.addEventListener('pointermove', function (e) {
      if (!g || e.pointerId !== g.id) return;
      var dx = e.clientX - g.x, dy = e.clientY - g.y;
      if ((!g.mode || g.mode === 'tenu') && Math.abs(dx) + Math.abs(dy) > 14) {
        clearTimeout(tenue); st.classList.remove('st--tenu'); pause = true;
        g.mode = Math.abs(dx) > Math.abs(dy) ? 'cote' : (dy > 0 ? 'bas' : 'haut');
        carte.style.transition = 'none';
      }
      if (g.mode === 'bas') {
        carte.style.transform = 'translate3d(0,' + dy.toFixed(1) + 'px,0) scale(' + (1 - Math.min(dy, 420) / 2400).toFixed(4) + ')';
        carte.style.borderRadius = '26px';
        voile.style.opacity = clamp(1 - dy / 440, .2, 1);
      } else if (g.mode === 'cote') {
        carte.style.transform = 'translate3d(' + (dx * .55).toFixed(1) + 'px,0,0)';
      }
    });
    function finir(e) {
      if (!g || e.pointerId !== g.id) return;
      var dx = e.clientX - g.x, dy = e.clientY - g.y, vif = e.timeStamp - g.t < 300, mode = g.mode, annule = e.type === 'pointercancel';
      g = null;
      lacher();
      if (mode === 'bas' && !annule && (dy > 120 || (vif && dy > 46))) { quitterCouche(); return; }
      if (mode === 'bas' || mode === 'cote') remettre();
      if (annule) return;
      if (mode === 'cote' && (Math.abs(dx) > 60 || (vif && Math.abs(dx) > 24))) changerStory(dx < 0 ? 1 : -1);
      else if (!mode) {
        /* un toucher court : le tiers gauche recule, le reste avance */
        var r = carte.getBoundingClientRect();
        if (e.clientX - r.left < r.width * .32) precedente(); else suivante();
      }
    }
    carte.addEventListener('pointerup', finir);
    carte.addEventListener('pointercancel', finir);

    /* une adresse qui finit par #story-0 ouvre directement la première story : pratique pour partager */
    var demandee = /^#story-(\d+)$/.exec(location.hash);
    if (demandee && stories[+demandee[1]]) ouvrir(+demandee[1], null);

    /* un élément de la page peut ouvrir une story par son nom (le film du projet en vedette ouvre sa story) */
    document.querySelectorAll('[data-ouvre-story]').forEach(function (el) {
      var k = stories.findIndex(function (s) { return s.nom === el.getAttribute('data-ouvre-story'); });
      if (k < 0) return;
      el.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault();
        ouvrir(k, null);
      });
    });
  })();

  /* ---------- Film dans la page : il se lance quand il arrive à l'écran, s'arrête quand il en sort ----------
     Il reste sur son affiche si le visiteur a demandé moins d'animations ou d'économiser ses données.
     Pendant qu'une story ou une image est ouverte, il se tait ; il reprend à la fermeture. */
  var films = document.querySelectorAll('[data-film] video');
  var econome = navigator.connection && navigator.connection.saveData;
  if (films.length && 'IntersectionObserver' in window && moving() && !econome) {
    var voirFilm = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target;
        v.dataset.visible = e.isIntersecting ? '1' : '';
        if (e.isIntersecting && !couches.length) jouer(v); else v.pause();
      });
    }, { threshold: .4 });
    films.forEach(function (v) { voirFilm.observe(v); });
    document.addEventListener('couche-ouverte', function () { films.forEach(function (v) { v.pause(); }); });
    document.addEventListener('couches-fermees', function () { films.forEach(function (v) { if (v.dataset.visible) jouer(v); }); });
  }
})();
