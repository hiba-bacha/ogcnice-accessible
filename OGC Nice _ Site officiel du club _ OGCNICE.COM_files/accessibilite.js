/* =============================================================================
   accessibilite.js — Comportements accessibles (RGAA 4.1.2) pour la page
   d'accueil OGC Nice.

   - 7.1 / 7.3 / 12.8 : menu hamburger = vrai <button> (aria-expanded,
     aria-controls), ouverture/fermeture clavier (Entrée, Espace, Échap),
     focus déplacé dans le menu à l'ouverture et restitué au bouton à la
     fermeture, arrière-plan neutralisé (inert) tant que le menu est ouvert.
   - 7.1 / 7.3 / 12.8 : sous-menus desktop pilotés par des <button>.
   - 13.8 : bouton pause / lecture du défilement automatique de l'agenda.
   - 13.2 : mention « (nouvelle fenêtre) » sur les liens target="_blank".
   - 10.7 / 12.8 : gestion du focus après « + de news ».

   Aucune dépendance : le jQuery du site n'est pas exposé globalement.
   ========================================================================== */
(function () {
  'use strict';

  var FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), ' +
                  'textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

  function $all(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }

  /** Éléments focalisables réellement affichés (display:none exclu). */
  function focusables(root) {
    return $all(FOCUSABLE, root).filter(function (el) {
      return el.getClientRects().length > 0;
    });
  }

  /**
   * Neutralise (ou réactive) des régions : plus focalisables, retirées de
   * l'arbre d'accessibilité. `inert` est natif ; aria-hidden sert de repli.
   */
  function setInert(elements, on) {
    elements.forEach(function (el) {
      if (!el) { return; }
      if (on) {
        el.setAttribute('inert', '');
        el.setAttribute('aria-hidden', 'true');
      } else {
        el.removeAttribute('inert');
        el.removeAttribute('aria-hidden');
      }
    });
  }

  var main = document.getElementById('contenu');
  var footer = document.querySelector('body > footer');
  var skipLink = document.querySelector('.skip-link');

  /* ------------------------------------------------------------------------
     Menu hamburger (mobile / tablette)
     ---------------------------------------------------------------------- */
  var mobilemenu = document.getElementById('mobilemenu');
  var toggle = mobilemenu ? mobilemenu.querySelector('.menu-toggle') : null;
  var panel = document.getElementById('mobilemenu_panel');

  if (mobilemenu && toggle && panel) {
    var outsideMobile = [main, footer, skipLink, mobilemenu.querySelector('.header-mobilelogo')];

    var isOpen = function () { return mobilemenu.classList.contains('clicked'); };

    var openMenu = function () {
      // Mêmes classes que le script d'origine : l'habillage CSS est inchangé.
      mobilemenu.classList.add('clicked');
      document.body.classList.add('overflow-hidden');
      toggle.setAttribute('aria-expanded', 'true');
      toggle.setAttribute('aria-label', 'Fermer le menu');
      setInert(outsideMobile, true);
      // La transition CSS du panneau garde visibility:hidden pendant la 1re frame :
      // on focalise dès que le premier lien est réellement focalisable.
      var attempts = 0;
      var focusFirst = function () {
        var first = focusables(panel)[0];
        if (first) { first.focus(); }
        if (document.activeElement !== first && attempts++ < 60 && isOpen()) {
          window.requestAnimationFrame(focusFirst);
        }
      };
      focusFirst();
    };

    var closeMenu = function (restoreFocus) {
      mobilemenu.classList.remove('clicked');
      document.body.classList.remove('overflow-hidden');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-label', 'Ouvrir le menu');
      setInert(outsideMobile, false);
      // Léger différé : le navigateur propage aria-expanded / aria-label avant l'événement de focus,
      // sinon le lecteur d'écran annonce encore « Fermer le menu, développé ».
      if (restoreFocus !== false) { setTimeout(function () { toggle.focus(); }, 60); }
    };

    // Un <button> réagit nativement à Entrée et Espace via l'événement click.
    toggle.addEventListener('click', function () {
      if (isOpen()) { closeMenu(); } else { openMenu(); }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && isOpen()) {
        e.preventDefault();
        closeMenu();
      }
    });

    // Repli pour les navigateurs sans `inert` : le focus ne peut pas quitter le menu.
    document.addEventListener('focusin', function (e) {
      if (!isOpen()) { return; }
      var t = e.target;
      if (t === toggle || panel.contains(t)) { return; }
      (focusables(panel)[0] || toggle).focus();
    });

    // Passage en affichage desktop (menu mobile masqué) : on referme proprement.
    var mqDesktop = window.matchMedia('(min-width: 1200px)');
    var onMq = function () { if (mqDesktop.matches && isOpen()) { closeMenu(false); } };
    if (mqDesktop.addEventListener) { mqDesktop.addEventListener('change', onMq); }
    else if (mqDesktop.addListener) { mqDesktop.addListener(onMq); }
  }

  /* ------------------------------------------------------------------------
     Sous-menus desktop (colonne de gauche)
     ---------------------------------------------------------------------- */
  var subButtons = $all('header.menu button.show-submenu');
  var submenus = $all('nav.submenu');

  if (subButtons.length && submenus.length) {
    var outsideDesktop = [main, footer, skipLink, mobilemenu];
    var activeButton = null;

    var closeSubmenus = function (restoreFocus) {
      submenus.forEach(function (s) { s.style.display = 'none'; });
      subButtons.forEach(function (b) {
        b.classList.remove('is-active');
        b.setAttribute('aria-expanded', 'false');
      });
      document.body.style.overflow = 'auto';
      setInert(outsideDesktop, false);
      var back = activeButton;
      activeButton = null;
      if (restoreFocus && back) { setTimeout(function () { back.focus(); }, 60); }
    };

    var openSubmenu = function (btn) {
      var target = document.getElementById(btn.getAttribute('aria-controls'));
      if (!target) { return; }
      submenus.forEach(function (s) { s.style.display = (s === target) ? 'block' : 'none'; });
      subButtons.forEach(function (b) {
        var on = (b === btn);
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-expanded', on ? 'true' : 'false');
      });
      document.body.style.overflow = 'hidden';
      setInert(outsideDesktop, true);
      activeButton = btn;
      target.focus(); // le <nav> porte tabindex="-1" et un aria-label explicite
    };

    subButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        if (btn.getAttribute('aria-expanded') === 'true') { closeSubmenus(true); }
        else { openSubmenu(btn); }
      });
    });

    $all('.submenu .hide-submenu').forEach(function (b) {
      b.addEventListener('click', function () { closeSubmenus(true); });
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && activeButton) {
        e.preventDefault();
        closeSubmenus(true);
      }
    });
  }

  /* ------------------------------------------------------------------------
     Agenda : pause / lecture du défilement automatique (cycle2)
     ---------------------------------------------------------------------- */
  var slideshow = document.querySelector('.widget-calendrier .cycle-slideshow');
  var pauseBtn = document.getElementById('agenda-pause');

  if (slideshow && pauseBtn) {
    // cycle2 range ses options dans le cache de données jQuery de l'élément.
    var cycleApi = function () {
      var keys = Object.keys(slideshow).filter(function (k) { return k.indexOf('jQuery') === 0; });
      for (var i = 0; i < keys.length; i++) {
        var data = slideshow[keys[i]];
        if (data && data['cycle.opts'] && data['cycle.opts'].API) { return data['cycle.opts'].API; }
      }
      return null;
    };

    var label = pauseBtn.querySelector('.sr-only');
    var setPaused = function (paused) {
      var api = cycleApi();
      if (!api) { return false; }
      if (paused) { api.pause(); } else { api.resume(); }
      pauseBtn.setAttribute('aria-pressed', paused ? 'true' : 'false');
      label.textContent = paused ? 'Reprendre le défilement de l\'agenda'
                                 : 'Mettre en pause le défilement de l\'agenda';
      return true;
    };

    pauseBtn.addEventListener('click', function () {
      var wantPause = pauseBtn.getAttribute('aria-pressed') !== 'true';
      if (!setPaused(wantPause)) { pauseBtn.hidden = true; }
    });

    // Si le carrousel n'est pas initialisé (script absent), le bouton est inutile.
    window.addEventListener('load', function () {
      setTimeout(function () { if (!cycleApi()) { pauseBtn.hidden = true; } }, 500);
    });

    // WAI-ARIA APG « carousel » : la rotation s'arrête quand le clavier entre dans le
    // composant et les changements de diapositive sont alors annoncés. L'annonce passe par
    // une zone dédiée dont le TEXTE change (cycle2 ne modifie que la visibilité des slides,
    // ce que tous les lecteurs d'écran ne détectent pas dans une région live).
    var widget = slideshow.closest('.widget-calendrier');
    var status = document.createElement('div');
    status.className = 'sr-only agenda-status';
    status.setAttribute('aria-atomic', 'true');
    widget.appendChild(status);
    var announce = function () {
      if (!status.hasAttribute('aria-live')) { return; } // vide hors interaction : pas de doublon en mode lecture
      var active = slideshow.querySelector('li.cycle-slide-active:not(.cycle-sentinel)');
      if (!active) { return; }
      var txt = $all('.sr-only', active).map(function (s) { return s.textContent; }).join(' ').replace(/\s+/g, ' ').trim();
      if (txt && txt !== status.textContent) { status.textContent = txt; }
    };
    new MutationObserver(function () { window.requestAnimationFrame(announce); })
      .observe(slideshow, { attributes: true, attributeFilter: ['class'], subtree: true });
    widget.addEventListener('focusin', function () {
      var api = cycleApi();
      if (api) { api.pause(true); }
      status.setAttribute('aria-live', 'polite');
    });
    widget.addEventListener('focusout', function (e) {
      if (widget.contains(e.relatedTarget)) { return; }
      status.removeAttribute('aria-live');
      status.textContent = '';
      var api = cycleApi();
      if (api && pauseBtn.getAttribute('aria-pressed') !== 'true') { api.resume(true); }
    });
  }

  /* ------------------------------------------------------------------------
     Bloc « Prochain match » : phrase lisible à la place des chiffres épars
     (les paragraphes visuels sont aria-hidden). Mise à jour chaque minute.
     ---------------------------------------------------------------------- */
  $all('.block_home_prochainmatch').forEach(function (bloc) {
    var out = bloc.querySelector('.countdown-texte');
    var src = bloc.querySelector('[data-date]');
    if (!out || !src) { return; }
    var target = new Date(src.getAttribute('data-date').replace(/-/g, '/'));
    if (isNaN(target)) { return; }
    var plural = function (n, w) { return n + ' ' + w + (n > 1 ? 's' : ''); };
    var update = function () {
      var s = Math.max(0, Math.floor((target - Date.now()) / 1000));
      var d = Math.floor(s / 86400), hh = Math.floor(s / 3600) % 24, mm = Math.floor(s / 60) % 60;
      out.textContent = s === 0 ? 'Le match a commencé.'
        : 'Coup d\'envoi dans ' + plural(d, 'jour') + ', ' + plural(hh, 'heure') + ' et ' + plural(mm, 'minute') + '.';
    };
    update();
    setInterval(update, 60000);
  });

  /* ------------------------------------------------------------------------
     13.2 — Liens ouvrant une nouvelle fenêtre : information vocalisée
     ---------------------------------------------------------------------- */
  $all('a[target="_blank"]').forEach(function (a) {
    if (a.querySelector('.new-window')) { return; }
    var s = document.createElement('span');
    s.className = 'sr-only new-window';
    s.textContent = '\u00a0(nouvelle fenêtre)'; // espace insécable : évite « Boutique(nouvelle fenêtre) » à la synthèse vocale
    a.appendChild(s);
    var rel = (a.getAttribute('rel') || '').split(/\s+/).filter(Boolean);
    if (rel.indexOf('noopener') === -1) { rel.push('noopener'); }
    a.setAttribute('rel', rel.join(' '));
  });

  /* ------------------------------------------------------------------------
     « + de news » : le bouton disparaît après usage, le focus est déplacé
     vers le premier article révélé plutôt que perdu.
     ---------------------------------------------------------------------- */
  var moreBtn = document.querySelector('#news-home-button button');
  if (moreBtn) {
    moreBtn.addEventListener('click', function () {
      var hiddenBefore = $all('#newslist .article_card_more').filter(function (c) {
        return c.getClientRects().length === 0;
      });
      setTimeout(function () {
        var revealed = hiddenBefore.filter(function (c) { return c.getClientRects().length > 0; });
        var link = revealed.length ? revealed[0].querySelector('.article_card_content h3 a') : null;
        if (link) { link.focus(); }
        else if (moreBtn.getClientRects().length === 0) {
          var suite = document.querySelector('#news-home-suite a');
          if (suite) { suite.focus(); }
        }
      }, 450);
    });
  }
})();
