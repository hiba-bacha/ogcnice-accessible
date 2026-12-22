# OGC Nice — Page d'accueil accessible (RGAA 4.1.2)

Projet universitaire — Master 2 Informatique, parcours Interaction Homme-Machine, Polytech Nice Sophia.

Ce dépôt contient **deux versions de la page d'accueil du site officiel de l'OGC Nice** :

| Page | Fichier | Rôle |
|---|---|---|
| 🔴 **Originale** | `OGC Nice _ Site officiel du club _ OGCNICE.COM.htm` | Sauvegarde du site telle qu'auditée (non modifiée) |
| 🟢 **Accessible** | `OGC Nice - Accueil accessible.html` | Même page, corrigée sur les critères RGAA relevés par l'audit |

Les deux pages partagent le même dossier de ressources (images, polices, scripts), ce qui permet de les comparer côte à côte.
Le détail de chaque correction, avec les preuves, est dans **[REMEDIATION.md](REMEDIATION.md)**.

---

## 🚀 Lancer le site

### Option 1 — sans rien installer
Ouvrir `index.html` (double-clic), puis choisir la version. Tout fonctionne en `file://`.

### Option 2 — serveur local (recommandé pour un lecteur d'écran)
```bash
git clone https://github.com/hiba-bacha/ogcnice-accessible.git
cd ogcnice-accessible
python -m http.server 8765        # Windows : py -m http.server 8765
```
puis ouvrir <http://127.0.0.1:8765/> (page de choix) ou directement :
- version accessible : <http://127.0.0.1:8765/OGC%20Nice%20-%20Accueil%20accessible.html>
- version originale : <http://127.0.0.1:8765/OGC%20Nice%20_%20Site%20officiel%20du%20club%20_%20OGCNICE.COM.htm>

> Pas de Python ? `npx serve .` (Node.js) ou l'extension VS Code *Live Server* font la même chose.

### Option 3 — en ligne (GitHub Pages)
Si la propriétaire du dépôt active *Settings → Pages → Branch: main / root*, le site est disponible sur
<https://hiba-bacha.github.io/ogcnice-accessible/> sans rien installer.

---

## 🧪 Guide de test (pour un testeur, voyant ou non)

### Au clavier uniquement (sans souris)
1. Première touche **Tab** → le lien « Aller au contenu principal » apparaît en haut ; **Entrée** saute au contenu.
2. Réduire la fenêtre (ou ouvrir sur mobile) pour voir le **menu hamburger** : **Tab** jusqu'au bouton, **Entrée** ou **Espace** l'ouvre, le focus entre dans le menu, **Tab** parcourt les rubriques, **Entrée** déplie une rubrique, **Échap** referme et rend le focus au bouton. Pendant l'ouverture, impossible de tabuler dans la page derrière.
3. En largeur desktop : **Tab** jusqu'à « Actualités » dans la colonne de gauche, **Entrée** ouvre le sous-menu, **Échap** le referme.
4. **Agenda** (bandeau blanc sous la une) : boutons « précédent / suivant », bouton pause ; le défilement s'arrête tout seul quand le clavier entre dans le composant.
5. Vérifier que l'**indicateur de focus** (anneau blanc + rouge) est visible sur chaque élément.
6. **Zoom 200 %** (Ctrl +) : rien ne se chevauche, l'agenda passe sur plusieurs lignes.

### Avec un lecteur d'écran (NVDA, JAWS, VoiceOver)
- **H** / **Maj+H** : naviguer de titre en titre → H1 « OGC Nice – Site officiel du club », H2 par section (À la une, Prochain match, Billetterie, Agenda, Actualités, Albums photos, À découvrir), H3 par article.
- **D** : naviguer de région en région (En-tête, Menu principal, Contenu principal, Pied de page).
- Le bouton menu annonce « Ouvrir le menu, bouton, réduit » puis « Fermer le menu, développé ».
- L'agenda annonce « Événement *n* sur 5 : date, match » et chaque changement après « suivant ».
- Tous les liens ont un nom (réseaux sociaux : « Facebook », « X (ex-Twitter) »…) ; les liens externes annoncent « (nouvelle fenêtre) ».
- Comparer avec la **page originale** : le logo y est annoncé « Image sans libellé », les réseaux sociaux sont des liens vides, le menu hamburger n'est pas atteignable.

Un script de ce qu'un lecteur d'écran doit prononcer, mot à mot, est dans [REMEDIATION.md § 4 bis](REMEDIATION.md) (test réel NVDA 2026.3 + Edge).

---

## 📁 Contenu du dépôt

```
index.html                                   page de choix (originale / accessible)
OGC Nice - Accueil accessible.html           ← la page corrigée
OGC Nice _ Site officiel du club _ OGCNICE.COM.htm   page originale sauvegardée
OGC Nice _ Site officiel du club _ OGCNICE.COM_files/
  ├─ 383.5a9a967c_eUpt.css                   CSS d'origine du site (inchangé)
  ├─ 383.5a9a967c_eUpt.a11y.css              copie du CSS d'origine : seuls des sélecteurs renommés
  ├─ accessibilite.css                       correctifs : lien d'évitement, focus visible, contrastes, agenda fluide
  ├─ accessibilite.js                        menu hamburger / sous-menus accessibles, agenda (pause, annonces), « nouvelle fenêtre »
  ├─ sprite.8aae3c6e.svg                     pictogrammes du site (absents de la sauvegarde d'origine)
  └─ … images, polices, scripts du site
REMEDIATION.md                               tableau critère → anomalie → correction → fichier → vérification → résultat → limites
build_accessible.py                          régénère la page accessible depuis l'originale (py build_accessible.py)
htmlvalidate.json                            configuration de validation HTML (npx html-validate -c htmlvalidate.json "OGC Nice - Accueil accessible.html")
Audit_OGC_Nice_final.xlsx                    grille d'audit RGAA initiale
```

## ✅ Résultats des vérifications

| Outil | Originale | Accessible |
|---|---|---|
| axe-core 4.10 (WCAG 2.1 A/AA) | 36 violations | **0** (desktop, mobile, menus ouverts) |
| html-validate | 97 erreurs | **0** |
| Parcours clavier scripté (Playwright) | hamburger non focalisable, focus qui fuit derrière le menu | conforme |
| NVDA 2026.3 + Edge (test réel) | « Image sans libellé, lien » | voir transcription dans REMEDIATION.md |

Périmètre : les critères relevés par l'audit flash (1.1, 1.3, 3.2, 6.1/6.2, 7.1, 7.3, 8.2, 9.1, 10.4, 10.7, 12.7, 12.8) + améliorations 10.2, 13.2, 13.8. Ce n'est pas un audit RGAA complet des 106 critères.

## Remarques
- Les scripts publicitaires et de suivi (GTM, pixels Facebook/TikTok/Snapchat, Revive, Axeptio) ont été retirés de la version accessible ; ils restent dans la page originale, qui peut donc afficher des erreurs réseau hors ligne — c'est normal.
- Les liens pointent vers le vrai site `ogcnice.com` : cliquer dessus quitte le prototype.
