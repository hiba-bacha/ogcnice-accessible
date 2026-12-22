# -*- coding: utf-8 -*-
"""
Construit la version accessible de la page d'accueil OGC Nice à partir de la
page originale sauvegardée, sans modifier cette dernière.

Sorties :
  - <parent>/OGC Nice - Accueil accessible.html
  - <files>/383.5a9a967c_eUpt.a11y.css   (copie patchée du CSS vendor : sélecteurs renommés)
"""
import re, sys, io, os

# Chemins relatifs à l'emplacement du script : fonctionne depuis le dépôt cloné.
PARENT = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(PARENT, "OGC Nice _ Site officiel du club _ OGCNICE.COM_files")
SRC_HTML = os.path.join(PARENT, "OGC Nice _ Site officiel du club _ OGCNICE.COM.htm")
OUT_HTML = os.path.join(PARENT, "OGC Nice - Accueil accessible.html")
SRC_CSS = os.path.join(FILES, "383.5a9a967c_eUpt.css")
OUT_CSS = os.path.join(FILES, "383.5a9a967c_eUpt.a11y.css")
P = "OGC%20Nice%20_%20Site%20officiel%20du%20club%20_%20OGCNICE.COM_files/"

def read(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()

def write(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)

def sub(text, pattern, repl, count_expected=None, flags=0, literal=False):
    """Remplacement contrôlé : échoue si le nombre d'occurrences diffère."""
    if literal:
        n = text.count(pattern)
        if count_expected is not None and n != count_expected:
            raise SystemExit("ATTENDU %s occurrences de %r, trouvé %s" % (count_expected, pattern[:80], n))
        return text.replace(pattern, repl)
    rx = re.compile(pattern, flags)
    n = len(rx.findall(text))
    if count_expected is not None and n != count_expected:
        raise SystemExit("ATTENDU %s occurrences de /%s/, trouvé %s" % (count_expected, pattern[:80], n))
    return rx.sub(repl, text)

# ---------------------------------------------------------------------------
# 1. CSS vendor : copie patchée (renommage de sélecteurs uniquement)
# ---------------------------------------------------------------------------
css = read(SRC_CSS)
CSS_PATCHES = [
    # 9.1 Titres : surtitre de carte h3 -> p.article_card_surtitre ; titre h2 -> h3
    (".article_card_content h3", ".article_card_content .article_card_surtitre"),
    (".article_card_content h2", ".article_card_content h3"),
    ("h3.cartouche", ".cartouche"),
    (".content-album h2", ".content-album h3"),
    (".block_home_prochainmatch h3", ".block_home_prochainmatch :is(h3,.block_home_prochainmatch_calendar)"),
    ("h3.block_home_prochainmatch_calendar", ".block_home_prochainmatch_calendar"),
    (".block_home_billetterie h3", ".block_home_billetterie :is(h2,h3)"),
    ("footer .links h3", "footer .links :is(h2,h3)"),
    (".menu h1", ".menu :is(h1,.menu-logo)"),
    # 7.1 / 7.3 Composants interactifs : a sans href -> button
    (".mainmenu li a", ".mainmenu li :is(a,button)"),
    (".bottommenu li a", ".bottommenu li :is(a,button)"),
    (".menu li.menu-fonds a", ".menu li.menu-fonds :is(a,button)"),
    (".submenu_background a.hide-submenu", ".submenu_background .hide-submenu"),
    ("#mobilemenu_accordion p a[", "#mobilemenu_accordion p :is(a,button)["),
    ("#mobilemenu_accordion a{", "#mobilemenu_accordion :is(a,button){"),
    (".burger", ".menu-toggle"),
    ("span#prev-nav", "#prev-nav"),
    ("span#next-nav", "#next-nav"),
    (".agenda-nav span", ".agenda-nav :is(span,button)"),
    # Agenda : dates et suffixes d'équipe générés en CSS -> déplacés sur un enfant aria-hidden
    (".widget-calendrier .date-day:after", ".widget-calendrier .date-day-visual:after"),
    (".widget-calendrier span.equipe-", ".widget-calendrier .event-visual.equipe-"),
    # 8.2 Validité : <picture role="img"> -> <div class="submenu_cover_photo" role="img">
    (".submenu picture", ".submenu .submenu_cover_photo"),
]
for old, new in CSS_PATCHES:
    if old not in css:
        raise SystemExit("Sélecteur introuvable dans le CSS : " + old)
    css = css.replace(old, new)
css = re.sub(r"(\.submenu_inner_\w+) picture", r"\1 .submenu_cover_photo", css)
css = "/* Copie patchée pour la version accessible : seuls des sélecteurs ont été renommés (voir REMEDIATION.md). */\n" + css
write(OUT_CSS, css)
print("CSS patché écrit :", OUT_CSS)

# ---------------------------------------------------------------------------
# 2. HTML
# ---------------------------------------------------------------------------
h = read(SRC_HTML)

# --- 8.2 : suppression des scripts publicitaires / de suivi et du HTML invalide
TRACKING = ["identify_14b81ed9_eUpt.js", "main.MWNmOTJiZGY5MQ_eUpt.js",
            "39b34a7c-6c44-493c-8142-f0cb8b63da76_eUpt.js", "events_eUpt.js", "pixie_eUpt.js",
            "insight.min_eUpt.js", "scevent.min_eUpt.js", "1194498201656829_eUpt.js",
            "fbevents_eUpt.js", "js_eUpt", "destination_eUpt", "sdk_eUpt.js", "gtm_eUpt.js",
            "embed_eUpt.js"]
for name in TRACKING:
    h = sub(h, r'<script[^>]*src="' + re.escape(P + name) + r'"[^>]*></script>', "", 1)
h = sub(h, r'<meta http-equiv="content-type" content="text/html; charset=UTF-8">', "", 1)
# Scripts publicitaires inline (Revive / OpenX), Axeptio, GTM : tout ce qui se trouve entre
# la fin du bloc <head> utile et la balise <body>, puis l'overlay Axeptio et le pixel beacon.
h = sub(h, r'  <script type="text/javascript">\s*if \(window\.innerWidth > 992\).*?<body id="homepage" class="" style="position:relative">.*?<div id="beacon_0b6512878d"[^>]*>.*?</div>\n',
        '</head>\n<body id="homepage" class="">\n', 1, flags=re.S)
h = sub(h, r'\n  <!-- Google Tag Manager -->.*?<!-- End Google Tag Manager \(noscript\) -->\n', "\n", 1, flags=re.S)
h = sub(h, r'<script type="text/javascript" id="" charset="">.*?</script>\s*', "", 3, flags=re.S)
h = sub(h, r'<noscript><img src="https://ib\.adnxs\.com[^>]*></noscript>\s*', "", 1)
h = sub(h, r'<iframe id="snap3024285"[^>]*></iframe>', "", 1)
# Il reste un </head> orphelin ? Vérification : la page originale n'a pas de </head> explicite
# avant <body> (il était dans la portion supprimée). On s'assure qu'il y en a exactement un.
assert h.count("</head>") == 1, h.count("</head>")

# --- Feuilles de style : CSS vendor patché + CSS d'accessibilité
# --- Sprite SVG des pictogrammes : copie locale (la sauvegarde ne l'incluait pas -> 404)
h = sub(h, 'href="/build/images/sprite.8aae3c6e.svg#', 'href="' + P + 'sprite.8aae3c6e.svg#', 15, literal=True)
h = sub(h, '<link rel="stylesheet" href="' + P + '383.5a9a967c_eUpt.css">',
        '<link rel="stylesheet" href="' + P + '383.5a9a967c_eUpt.a11y.css">\n  <link rel="stylesheet" href="' + P + 'accessibilite.css">', 1, literal=True)
# --- Script d'accessibilité après le bundle de la page
h = sub(h, '<script src="' + P + 'homepage.0c284fc5_eUpt.js" defer="defer"></script>',
        '<script src="' + P + 'homepage.0c284fc5_eUpt.js" defer="defer"></script>\n<script src="' + P + 'accessibilite.js" defer></script>', 1, literal=True)

# --- 12.7 : lien d'évitement
h = sub(h, '<body id="homepage" class="">\n',
        '<body id="homepage" class="">\n<a class="skip-link" href="#contenu">Aller au contenu principal</a>\n', 1, literal=True)

# --- En-tête desktop : logo (1.1 / 6.1), H1 déplacé dans <main>, <nav>, boutons de sous-menus (7.1 / 7.3)
h = sub(h, '<header class="menu text-white d-none d-xl-block">\n  <h1><a href="https://www.ogcnice.com/fr/"><img src="' + P + 'logo-ogcnice_eUpt.svg"></a></h1>\n  <ul class="topmenu">',
        '<header class="menu text-white d-none d-xl-block">\n  <div class="menu-logo"><a href="https://www.ogcnice.com/fr/"><img src="' + P + 'logo-ogcnice_eUpt.svg" alt="OGC Nice – Accueil du site officiel"></a></div>\n  <nav aria-label="Menu principal">\n  <ul class="topmenu">', 1, literal=True)
h = sub(h, r'<li><a class="show-submenu show-(\w+)">([^<]+)</a></li>',
        r'<li><button type="button" class="show-submenu show-\1" aria-expanded="false" aria-controls="submenu-\1">\2</button></li>', 7)
h = sub(h, '<li class="menu-fonds show-submenu"><a class="show-submenu show-fdd">Fonds de Dotation</a></li>\n  </ul>\n  <div class="menu_language">',
        '<li class="menu-fonds show-submenu"><button type="button" class="show-submenu show-fdd" aria-expanded="false" aria-controls="submenu-fdd">Fonds de Dotation</button></li>\n  </ul>\n  </nav>\n  <div class="menu_language">', 1, literal=True)
# Lien vers la version anglaise : nom accessible explicite (6.1)
h = sub(h, '<a href="https://www.ogcnice.com/en/" title="English site">',
        '<a href="https://www.ogcnice.com/en/" lang="en" hreflang="en" aria-label="English version">', 2, literal=True)

# --- Menu mobile : panneau identifié, nav nommée, accordéon en <button> (7.1 / 7.3 / 8.2)
h = sub(h, '<div id="mobilemenu" class="d-block d-xl-none">\n  <div class="nav-modal">\n    <nav>',
        '<div id="mobilemenu" class="d-block d-xl-none">\n  <div class="nav-modal" id="mobilemenu_panel">\n    <nav aria-label="Menu principal">', 1, literal=True)
h = sub(h, r'<a id="(mobilemenu_titre\w+)" class="([^"]*)" role="button" data-toggle="collapse" href="#(\w+)" aria-expanded="false" aria-controls="\w+">([^<]+)</a>',
        r'<button type="button" id="\1" class="\2" data-toggle="collapse" data-target="#\3" aria-expanded="false" aria-controls="\3">\4</button>', 30)
# aria-labelledby sur des <div> sans rôle : interdit (ARIA in HTML) ; la relation est déjà portée par aria-controls
h = sub(h, r'(<div id="mobilemenu_titre\w+" class="collapse" data-parent="#\w+") aria-labelledby="\w+">', r'\1>', 30)
# Landmarks en double (versions desktop / mobile, exclusives selon la largeur d'écran) : noms distincts
h = sub(h, '<header class="menu text-white d-none d-xl-block">', '<header class="menu text-white d-none d-xl-block" aria-label="En-tête">', 1, literal=True)
h = sub(h, '<div class="nav-modal" id="mobilemenu_panel">\n    <nav aria-label="Menu principal">', '<div class="nav-modal" id="mobilemenu_panel">\n    <nav aria-label="Menu principal mobile">', 1, literal=True)
# Réseaux sociaux (menu mobile + pied de page) : nom accessible (6.1 / 6.2)
SOCIAL = {"fa-facebook-f": "Facebook", "fa-twitter-x": "X (ex-Twitter)", "fa-instagram": "Instagram",
          "fa-youtube": "YouTube", "fa-snapchat-ghost": "Snapchat", "fa-tiktok": "TikTok",
          "fa-linkedin-in": "LinkedIn", "fa-apple": "Application iOS sur l'App Store",
          "fa-android": "Application Android sur Google Play"}
def social_repl(m):
    return '<a href="%s" target="_blank"><i class="%s %s" aria-hidden="true"></i><span class="sr-only">%s</span></a>' % (
        m.group(1), m.group(2), m.group(3), SOCIAL[m.group(3)])
h = sub(h, r'<a href="([^"]+)" target="_blank"><i class="(fa[bk]) (fa-[\w-]+)"(?: aria-hidden="true")?></i></a>', social_repl, 18)

# --- Bouton hamburger (7.1 / 7.3 / 12.8) et logo mobile (1.1)
h = sub(h, '''    <div class="mobilemenu-container">
      <div class="head header-hamburger">
        <div class="tile burger">
          <div class="meat">
            <div class="line one"></div>
            <div class="line two"></div>
            <div class="line three"></div>
          </div>
        </div>
      </div>
      <div class="header-mobilelogo">
        <a href="https://www.ogcnice.com/fr/"><img src="''' + P + '''logo-ogcnice_eUpt.svg"></a>
      </div>
    </div>''',
'''    <div class="mobilemenu-container" role="banner" aria-label="En-tête mobile">
      <div class="head header-hamburger">
        <button type="button" class="tile menu-toggle" aria-expanded="false" aria-controls="mobilemenu_panel" aria-label="Ouvrir le menu">
          <span class="meat">
            <span class="line one"></span>
            <span class="line two"></span>
            <span class="line three"></span>
          </span>
        </button>
      </div>
      <div class="header-mobilelogo">
        <a href="https://www.ogcnice.com/fr/"><img src="''' + P + '''logo-ogcnice_eUpt.svg" alt="OGC Nice – Accueil du site officiel"></a>
      </div>
    </div>''', 1, literal=True)

# --- Sous-menus desktop : nav nommées, images décoratives valides, bouton « fermer »
SUBMENU_LABELS = {"actualites": "Actualités", "equipes": "Équipes", "club": "Club", "stade": "Supporters",
                  "formation": "Formation", "partenaires": "Partenaires", "vip": "Membres VIP", "fdd": "Fonds de dotation"}
h = sub(h, r'<nav role="navigation" class="submenu" id="submenu-(\w+)">',
        lambda m: '<nav class="submenu" id="submenu-%s" aria-label="Sous-menu %s" tabindex="-1">' % (m.group(1), SUBMENU_LABELS[m.group(1)]), 8)
h = sub(h, r'<picture class="submenu_cover_photo([^"]*)" ([^>]*?)></picture>', r'<div class="submenu_cover_photo\1" \2></div>', 18)
h = sub(h, 'data-bg-xl="https://www.ogcnice-assets.com/images/cms/menus/bg-menu-equipepro.jpg" role="img"></div>',
        'data-bg-xl="https://www.ogcnice-assets.com/images/cms/menus/bg-menu-equipepro.jpg" role="img" aria-label="Équipe professionnelle"></div>', 1, literal=True)
h = sub(h, '<a class="hide-submenu"><i class="fas fa-times" aria-hidden="true"></i> fermer</a>',
        '<button type="button" class="hide-submenu"><i class="fas fa-times" aria-hidden="true"></i> fermer<span class="sr-only">&nbsp;le sous-menu</span></button>', 8, literal=True)

# --- <main> : cible du lien d'évitement + H1 de page (9.1 / 12.7)
h = sub(h, '    <main>\n            <div class="grid-une grid-container">',
        '    <main id="contenu" tabindex="-1">\n    <h1 class="sr-only">OGC Nice – Site officiel du club</h1>\n    <h2 class="sr-only">À la une</h2>\n            <div class="grid-une grid-container">', 1, literal=True)

# --- Cartes d'articles : surtitre h3 -> p, titre h2 -> h3 (9.1) ; images décoratives (1.1)
h = sub(h, r'<h3>([^<]*)</h3>(\s*)<h2>([^<]*)</h2>', r'<p class="article_card_surtitre">\1</p>\2<h3>\3</h3>', 21)
# Le lien « plein bloc » (texte masqué par text-indent) doublonnait le titre à la lecture : le H3 devient
# le lien accessible, le lien plein bloc reste pour la souris mais sort de l'arbre d'accessibilité.
h = sub(h, r'(<a href="([^"]+)" class="article_card_lien")>([^<]+)</a>(.*?)<h3>\3</h3>',
        r'\1 aria-hidden="true" tabindex="-1">\3</a>\4<h3><a href="\2">\3</a></h3>', 21, flags=re.S)
# Date des cartes : le site l'affichait uniquement via CSS (content:attr) -> texte réel dans la balise
h = sub(h, r'<span class="date" data-datelong="([^"]*)" data-datearchives="([^"]*)"></span>',
        r'<span class="date" data-datelong="\1" data-datearchives="\2">\1</span>', 20)
# Bloc « Prochain match » (x2 : desktop + mobile)
h = sub(h, '<h3 class="block_home_prochainmatch_calendar">Prochain match</h3>', '<h2 class="block_home_prochainmatch_calendar">Prochain match</h2>', 2, literal=True)
# Compte à rebours : les chiffres et leurs libellés sont dans deux paragraphes distincts (illisible à la
# synthèse vocale) -> masqués aux technologies d'assistance, remplacés par une phrase mise à jour en JS.
h = sub(h, '<p class="countdown-wrapper">', '<p class="countdown-texte sr-only"></p>\n        <p class="countdown-wrapper" aria-hidden="true">', 2, literal=True)
h = sub(h, '<p class="countdown">\n', '<p class="countdown" aria-hidden="true">\n', 2, literal=True)
h = sub(h, 'class="calendrier_bloc_diffuseur_lien" target="_blank"><img src="' + P + 'diffuseur-40_eUpt.png" alt="Ligue 1+" loading="lazy">',
        'class="calendrier_bloc_diffuseur_lien" target="_blank"><img src="' + P + 'diffuseur-40_eUpt.png" alt="Match diffusé sur Ligue 1+" loading="lazy">', 2, literal=True)
# Bloc « Billetterie » (x2)
h = sub(h, 'target="_blank" class="mx-auto"><h3><svg width="33" height="33" aria-hidden="true"><use href="' + P + 'sprite.8aae3c6e.svg#billetterie"></use></svg>\n           Billetterie</h3></a>',
        'target="_blank" class="mx-auto"><h2><svg width="33" height="33" aria-hidden="true"><use href="' + P + 'sprite.8aae3c6e.svg#billetterie"></use></svg>\n           Billetterie</h2></a>', 2, literal=True)
h = sub(h, "je m'abonne <i class=\"fas fa-chevron-right\" aria-hidden=\"true\"></i>",
        "je m'abonne<span class=\"sr-only\">&nbsp;au Pass mi-saison 2026/27</span> <i class=\"fas fa-chevron-right\" aria-hidden=\"true\"></i>", 2, literal=True)
h = sub(h, "je réserve <i class=\"fas fa-chevron-right\" aria-hidden=\"true\"></i>",
        "je réserve<span class=\"sr-only\">&nbsp;pour Nice – Le Havre, le 16/01 à 20h45</span> <i class=\"fas fa-chevron-right\" aria-hidden=\"true\"></i>", 2, literal=True)
h = sub(h, "m'alerter <i class=\"fas fa-bell\" aria-hidden=\"true\"></i>",
        "m'alerter<span class=\"sr-only\">&nbsp;de l'ouverture de la billetterie pour Nice – Brest</span> <i class=\"fas fa-bell\" aria-hidden=\"true\"></i>", 2, literal=True)

# --- Agenda (10.4 / 6.2 / 7.1 / 13.8) : état cycle2 sauvegardé nettoyé, boutons, lien vide corrigé
h = sub(h, '<a class="widget-calendrier-full-link d-flex d-lg-none" href="https://www.ogcnice.com/fr/agenda.html"></a>\n                <span class="btn btn-red d-flex d-md-none">',
        '<h2 class="sr-only">Agenda du club</h2>\n                <a class="widget-calendrier-full-link d-flex d-lg-none" href="https://www.ogcnice.com/fr/agenda.html"><span class="sr-only">Voir l\'agenda complet du club</span></a>\n                <span class="btn btn-red d-flex d-md-none" aria-hidden="true">', 1, literal=True)
m = re.search(r'<ul class="cycle-slideshow"[^>]*>(.*?)</ul>', h, re.S)
assert m
slides = re.findall(r'<li[^>]*>(.*?)</li>', m.group(1), re.S)
# Libellés d'équipe que le CSS du site ajoute en ::after (non fiable pour un lecteur d'écran)
EQUIPES = {"equipe-504": "R1", "equipe-522": "Elite", "equipe-24": "U19", "equipe-63": "U17",
           "equipe-87": "U15", "equipe-515": "U16", "equipe-99": "U14", "equipe-67": "Fém."}
raw = []
for s in slides:
    date = re.search(r'<span class="date-day" data-dateshort="([^"]*)" data-datemedium="([^"]*)" data-datelong="([^"]*)"', s)
    ev = re.search(r'<span class="flex-grow-1 event\s+([\w\- ]+?)"[^>]*>(.*?)</span>', s, re.S)
    raw.append((date.group(1), date.group(2), " ".join(date.group(3).split()), " ".join(ev.group(1).split()), " ".join(ev.group(2).split())))
# la sauvegarde contient une « sentinelle » cycle2 (copie du 1er slide) : on la retire
assert raw[0][2:] == raw[1][2:]
raw = raw[1:]
assert len(raw) == 5, len(raw)
clean = []
for i, (dshort, dmed, dlong, classes, text) in enumerate(raw, 1):
    suffix = [EQUIPES[c] for c in classes.split() if c in EQUIPES]
    sr_text = text + (" (%s)" % suffix[0] if suffix else "")
    # Texte réel (masqué visuellement) pour les lecteurs d'écran ; rendu visuel d'origine (dates et
    # suffixes générés en CSS) marqué aria-hidden pour éviter la double lecture.
    clean.append('                    <li><span class="sr-only">Événement %d sur 5 : %s,&nbsp;</span>'
                 '<span class="date-day"><span class="date-day-visual" aria-hidden="true" data-dateshort="%s" data-datemedium="%s" data-datelong="%s"></span></span>\n'
                 '                        <span class="flex-grow-1 event"><span class="event-visual %s" aria-hidden="true">%s</span><span class="sr-only">%s</span></span></li>'
                 % (i, dlong, dshort, dmed, dlong, classes, text, sr_text))
new_ul = ('<ul class="cycle-slideshow" aria-roledescription="carrousel" data-cycle-log="false" data-cycle-slides="li" data-cycle-fx="fade" data-cycle-prev="#prev-nav" data-cycle-next="#next-nav" data-cycle-paused="false" data-cycle-pause-on-hover="true" data-cycle-swipe="true" data-cycle-swipe-fx="scrollHorz">\n'
          + "\n".join(clean) + '\n                </ul>')
h = h[:m.start()] + new_ul + h[m.end():]
h = sub(h, '<h2 class="sr-only">Agenda du club</h2>', '<h2 class="sr-only" id="agenda-titre">Agenda du club : 5 prochains événements</h2>', 1, literal=True)
h = sub(h, '''                <div class="agenda-nav">
                    <span id="prev-nav"><i class="fas fa-angle-left" aria-hidden="true"></i></span>
                    <span id="next-nav"><i class="fas fa-angle-right" aria-hidden="true"></i></span>
                </div>''',
'''                <div class="agenda-nav">
                    <button type="button" id="prev-nav"><i class="fas fa-angle-left" aria-hidden="true"></i><span class="sr-only">Événement précédent</span></button>
                    <button type="button" id="next-nav"><i class="fas fa-angle-right" aria-hidden="true"></i><span class="sr-only">Événement suivant</span></button>
                </div>
                <button type="button" id="agenda-pause" class="agenda-pause" aria-pressed="false">
                    <svg class="icon-pause" aria-hidden="true" viewBox="0 0 16 16" width="12" height="12" focusable="false"><rect x="3" y="2" width="3.5" height="12"></rect><rect x="9.5" y="2" width="3.5" height="12"></rect></svg>
                    <svg class="icon-play" aria-hidden="true" viewBox="0 0 16 16" width="12" height="12" focusable="false"><path d="M4 2l10 6-10 6z"></path></svg>
                    <span class="sr-only">Mettre en pause le défilement de l'agenda</span>
                </button>''', 1, literal=True)

# --- Bannières publicitaires Revive : liens vides + pixels de suivi -> bannières statiques nommées (6.1 / 8.2)
h = sub(h, r'<ins data-revive-zoneid="13".*?</ins>',
        '<a href="https://boutique.ogcnice.com/fr/tenues-de-match.html" target="_blank"><img src="' + P + '3907ad12e9c632ccb7997f8550b2b76d_eUpt.jpg" width="960" height="240" alt="Boutique : nos maillots 2026/27 sont dispo\', j\'achète"></a>', 1, flags=re.S)
h = sub(h, r'<ins data-revive-zoneid="1".*?</ins>',
        '<a href="https://www.allianz.fr/" target="_blank"><img src="' + P + '4ab97189bff27dc0575edd466c9936d1_eUpt.jpg" width="647" height="844" alt="Publicité Allianz : « On a tous besoin de quelqu\'un sur qui s\'appuyer », en savoir plus"></a>', 1, flags=re.S)
h = sub(h, r'<ins data-revive-zoneid="3".*?</ins>',
        '<a href="https://billetterie.ogcnice.com/fr/catalogue/match-ogc-nice-havre-ac-1" target="_blank"><img src="' + P + '0e0e5737116294ec507a618317862dfb_eUpt.png" width="720" height="450" alt="Billetterie : OGC Nice – Le Havre AC, samedi 16 janvier à 20h45 à l\'Allianz Riviera"></a>', 1, flags=re.S)

# --- Filtres d'actualités : titre de section, nav nommée, état courant
h = sub(h, '<div class="tag-container">\n            <ul class="tags-filtre tags-home">\n                <li class="active"><a href="https://www.ogcnice.com/fr/rubrique">Toute l\'actu</a></li>',
        '<h2 class="sr-only">Actualités</h2>\n        <nav class="tag-container" aria-label="Rubriques d\'actualités">\n            <ul class="tags-filtre tags-home">\n                <li class="active"><a href="https://www.ogcnice.com/fr/rubrique" aria-current="true">Toute l\'actu</a></li>', 1, literal=True)
h = sub(h, r'(<li><a href="https://www\.ogcnice\.com/fr/rubrique/fdd\?contentType=all">Citoyen</a></li>\s*</ul>)\s*</div>', r'\1\n        </nav>', 1)
# « + de news » : lien sans href -> bouton (7.1)
h = sub(h, '<a class="btn btn-red">+ de news</a>', '<button type="button" class="btn btn-red">+ de news</button>', 1, literal=True)

# --- Album photos : cartouche h3 -> p, titre h2 -> h3, titre de section (9.1)
h = sub(h, '<div class="container-fluid album-container album_home">\n    <div class="row">\n        <a href="https://www.ogcnice.com/fr/album/131087/la-vie-en-rose-a-lallianz-riviera-nice-5-2-rennes.html" class="">',
        '<div class="container-fluid album-container album_home">\n    <h2 class="sr-only">Albums photos</h2>\n    <div class="row">\n        <a href="https://www.ogcnice.com/fr/album/131087/la-vie-en-rose-a-lallianz-riviera-nice-5-2-rennes.html">', 1, literal=True)
h = sub(h, '<h3 class="cartouche">28 photos</h3>\n                <h2>La vie en rose à l\'Allianz Riviera (Nice 5-2 Rennes)</h2>',
        '<p class="cartouche">28 photos</p>\n                <h3>La vie en rose à l\'Allianz Riviera (Nice 5-2 Rennes)</h3>', 1, literal=True)

# --- Blocs images-liens : alternatives pertinentes (1.1 / 1.3) + titre de section
h = sub(h, '<div class="container">\n    <div class="row">\n        <div class="grid-container grid-fullwidth grid-blocks" id="blocks_home">',
        '<div class="container">\n    <h2 class="sr-only">À découvrir</h2>\n    <div class="row">\n        <div class="grid-container grid-fullwidth grid-blocks" id="blocks_home">', 1, literal=True)
h = sub(h, 'alt="Ils ont fait le Gym"', 'alt="Ils ont fait le Gym – Les anciens joueurs de l\'OGC Nice, accéder à la page"', 1, literal=True)
h = sub(h, 'alt="Mèfi Club"', 'alt="Mèfi Club – Le club des jeunes supporters de l\'OGC Nice (meficlub.com)"', 1, literal=True)
h = sub(h, 'alt="Fonds de dotation"', 'alt="Fonds de dotation de l\'OGC Nice"', 1, literal=True)
h = sub(h, 'alt="OGC Nice Business Club"', 'alt="OGC Nice Business Club – Prenez votre envol avec les Aiglons"', 1, literal=True)

# --- Pied de page : sorti de <main>, logo nommé, titres de colonnes en h2, lien cookies
h = sub(h, '\n\n\n        <footer class="container-fluid">', '\n    </main>\n\n        <footer class="container-fluid">', 1, literal=True)
h = sub(h, '</footer>\n    </main>\n', '</footer>\n', 1, literal=True)
h = sub(h, '<img src="' + P + 'logo-ogcnice_eUpt.svg" class="logo-footer">',
        '<img src="' + P + 'logo-ogcnice_eUpt.svg" class="logo-footer" alt="OGC Nice">', 1, literal=True)
fs, fe = h.index('<footer class="container-fluid">'), h.index('</footer>')
footer = h[fs:fe]
footer = sub(footer, r'<h3>(Saison 2026-27|Club|Allianz Riviera|Services)</h3>', r'<h2>\1</h2>', 4)
h = h[:fs] + footer + h[fe:]
h = sub(h, '<a href="#" class="ch2-open-settings-btn">Gestion des cookies</a>',
        '<a href="https://www.ogcnice.com/fr/club/politique-de-confidentialite.html" class="ch2-open-settings-btn">Gestion des cookies</a>', 1, literal=True)

# --- 1.1 : toutes les images restantes sans alt sont décoratives (visuels d'articles, logos de clubs
#     accompagnés de leur nom, vignettes d'album) -> alt=""
def alt_repl(m):
    tag = m.group(0)
    return tag if ' alt=' in tag else tag[:-1] + ' alt="">'
h = re.sub(r'<img [^>]*>', alt_repl, h)
assert not re.search(r'<img (?![^>]*\balt=)[^>]*>', h)

# Vérifications finales
assert h.count('<h1') == 1
assert 'cycle-sentinel' not in h and 'axeptio' not in h and 'googletagmanager' not in h
assert 'role="navigation"' not in h and '<picture class="submenu_cover_photo' not in h
assert '<ins ' not in h and 'beacon_' not in h
ids = re.findall(r'\bid="([^"]+)"', h)
dups = sorted({i for i in ids if ids.count(i) > 1})
assert not dups, dups
write(OUT_HTML, h)
print("HTML accessible écrit :", OUT_HTML, len(h), "caractères")
