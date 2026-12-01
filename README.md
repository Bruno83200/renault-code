# Code autoradio Renault — site statique gratuit

Outil web **gratuit** qui retrouve le code de sécurité à 4 chiffres d'un autoradio
Renault à partir de son **précode** (1 lettre + 3 chiffres, ex. `A583`).

Tout le calcul se fait **dans le navigateur** : aucune donnée n'est envoyée,
aucun serveur, aucun traqueur. La page fonctionne même hors ligne une fois chargée.

👉 **Démo** : `https://<votre-compte>.github.io/<votre-dépôt>/`

---

## Contenu du dépôt

```
.
├── index.html                      Le site (page unique)
├── .nojekyll                       Désactive Jekyll sur GitHub Pages
├── assets/
│   ├── css/style.css               Styles : fond plein écran, carte, popup d'aide
│   ├── js/app.js                   Calcul du code + bouton rond « OUVREZ AIDE »
│   ├── img/
│   │   ├── fond_page.webp          Image de fond plein écran
│   │   ├── 01.webp                 Notice — étiquette d'identification (précode)
│   │   ├── 02.webp                 Notice — exemple de recherche
│   │   └── favicon.svg
│   └── data/
│       ├── codes_autoradio_renault.csv    23 400 codes (precode,code)
│       └── codes_autoradio_renault.xlsx   même base + feuille RECHERCHEV
└── outils/
    ├── generer_base.py             Régénère le CSV et le XLSX
    ├── verifier_coherence.py       Compare Python ↔ JavaScript ↔ CSV
    └── legacy/
        ├── creer_outil_html.py     Générateur historique du fichier unique
        └── recherche_code_autoradio.html   Version hors ligne d'origine (~330 Ko)
```

---

## Mise en ligne sur GitHub Pages

1. Créez un dépôt sur GitHub (par exemple `code-autoradio-renault`), **public**.
2. Envoyez le contenu de ce dossier à la racine du dépôt :

   ```bash
   cd renault-code-autoradio
   git init
   git add .
   git commit -m "Site de recherche du code autoradio Renault"
   git branch -M main
   git remote add origin https://github.com/<votre-compte>/<votre-dépôt>.git
   git push -u origin main
   ```

3. Sur GitHub : **Settings → Pages**
   * *Source* : **Deploy from a branch**
   * *Branch* : **main** · dossier **/ (root)** → **Save**
4. Au bout d'une minute, le site est en ligne sur
   `https://<votre-compte>.github.io/<votre-dépôt>/`.

Aucune compilation n'est nécessaire : ce sont des fichiers statiques.
`index.html` doit rester **à la racine** du dépôt.

### Tester en local

```bash
python3 -m http.server 8000
# puis ouvrir http://localhost:8000
```

---

## Fonctionnement

Le code n'est pas « deviné » : il est calculé à partir du précode par l'algorithme
public Renault/VDO, largement diffusé en open source (implémentation d'origine : lucasg).

```
x    = ord(c1) + ord(c0) * 10 - 698
y    = ord(c3) + ord(c2) * 10 + x - 528
z    = (y * 7) % 100
code = z // 10 + (z % 10) * 10 + ((259 % x) % 100) * 100
```

Les précodes commençant par `A0` ne sont **pas calculables** (`x` vaudrait 0) : ils
sont refusés par la page, comme dans toutes les implémentations publiques.

La base complète (26 lettres × 900 nombres = **23 400 codes**) reste fournie dans
`assets/data/` pour consultation ou usage hors ligne, mais le site ne la télécharge
pas : il applique directement la formule, ce qui rend l'affichage instantané et la
page très légère.

### Vérifier que tout concorde

```bash
python3 outils/verifier_coherence.py
```

Le script compare les 23 400 lignes du CSV avec l'algorithme Python **et** avec le
portage JavaScript extrait de `assets/js/app.js` (Node.js requis pour cette seconde
partie, sinon elle est ignorée).

### Régénérer la base

```bash
pip install openpyxl          # uniquement pour le fichier XLSX
python3 outils/generer_base.py
```

---

## Personnalisation rapide

| Pour changer…              | Fichier                                         |
|----------------------------|-------------------------------------------------|
| l'image de fond            | `assets/img/fond_page.webp` (même nom)          |
| les couleurs               | variables `:root` en haut de `assets/css/style.css` |
| le texte du popup d'aide   | bloc `<div id="aide">` dans `index.html`        |
| les photos de la notice    | `assets/img/01.webp` et `02.webp`               |
| le texte du bouton rond    | `<span class="fab-txt">` dans `index.html`      |

Astuce : la page accepte un précode dans l'URL —
`…/index.html?p=A583` affiche directement le résultat.

---

## Avertissement

Site **indépendant**, sans aucun lien avec Renault SAS ; les marques citées le sont
à titre d'information. Cet outil est destiné au propriétaire légitime du véhicule
qui a perdu le code de son autoradio. Vérifiez toujours le précode relevé sur
l'appareil : après trois saisies erronées, l'autoradio se bloque temporairement.

## Licence

[MIT](LICENSE) — faites-en bon usage, et gardez-le gratuit.
