#!/usr/bin/env python3
"""Génère un outil HTML autonome (hors-ligne) de recherche de code autoradio Renault.

VERSION HISTORIQUE — conservée telle quelle.
Elle produit le fichier unique `recherche_code_autoradio.html` (~330 Ko, base
embarquée en JSON), qui a précédé le site statique de ce dépôt. Le site
(`index.html` à la racine) calcule désormais le code à la volée et ne contient
plus la base en dur.

Seuls les chemins d'accès, qui étaient absolus, ont été rendus relatifs au dépôt.
"""
import csv, json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent.parent
CSV_IN = RACINE / "assets" / "data" / "codes_autoradio_renault.csv"
HTML_OUT = Path(__file__).resolve().parent / "recherche_code_autoradio.html"

lignes = list(csv.DictReader(open(CSV_IN, encoding="utf-8")))
data = {r["precode"]: r["code"] for r in lignes}

html = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trouver le code de son autoradio Renault</title>
</head>
<body style="margin:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#f3f4f8;color:#1f2340;min-height:100vh">
<div style="max-width:560px;margin:0 auto;padding:32px 18px 60px">
  <div style="background:linear-gradient(135deg,#292789,#5451d6);border-radius:18px;padding:28px 26px;color:#fff;box-shadow:0 10px 30px rgba(41,39,137,.25)">
    <div style="font-size:13px;letter-spacing:.12em;text-transform:uppercase;opacity:.75;font-weight:600">Renault · VDO · Update List · Cabasse</div>
    <h1 style="margin:8px 0 6px;font-size:26px;line-height:1.2">Trouver le code de son autoradio</h1>
    <p style="margin:0;opacity:.85;font-size:14px">Base de 23 400 codes — recherche 100 % locale, aucune donnée envoyée.</p>
  </div>

  <div style="background:#fff;border-radius:16px;padding:26px;margin-top:-18px;position:relative;box-shadow:0 6px 24px rgba(31,35,64,.10)">
    <label for="pc" style="display:block;font-size:13px;font-weight:700;color:#545a7a;margin-bottom:8px">Numéro SECURITY / précode (1 lettre + 3 chiffres, ex. <b>W417</b>)</label>
    <input id="pc" maxlength="4" autocomplete="off" spellcheck="false" placeholder="A123"
      style="width:100%;box-sizing:border-box;font-size:30px;letter-spacing:.28em;text-align:center;text-transform:uppercase;padding:14px 10px;border:2px solid #dcdfec;border-radius:12px;outline:none;font-weight:700;color:#292789;background:#fbfbfe">
    <div id="msg" style="margin-top:10px;min-height:22px;font-size:13px;color:#8a8fae;text-align:center">&nbsp;</div>

    <div id="res" style="display:none;margin-top:18px;background:#eef0ff;border:2px solid #c9ccf2;border-radius:14px;padding:22px;text-align:center">
      <div style="font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#545a7a;font-weight:700">Votre code</div>
      <div id="code" style="font-size:52px;font-weight:800;letter-spacing:.18em;color:#c00000;margin:6px 0 2px;font-variant-numeric:tabular-nums"></div>
      <div id="prec" style="font-size:13px;color:#545a7a"></div>
      <button onclick="copier()" style="margin-top:14px;border:0;background:#292789;color:#fff;font-weight:700;font-size:14px;padding:10px 22px;border-radius:10px;cursor:pointer">Copier le code</button>
    </div>

    <div style="margin-top:26px;border-top:1px solid #eceef5;padding-top:20px">
      <details style="font-size:14px;color:#3c4162;line-height:1.55">
        <summary style="cursor:pointer;font-weight:700;color:#292789">Comment saisir le code dans l'autoradio ?</summary>
        <p style="margin:12px 0 6px"><b>Avec la commande au volant :</b> tournez la molette pour chaque chiffre, appuyez sur « ¬ » pour confirmer, puis maintenez « ¬ » jusqu'au bip.</p>
        <p style="margin:6px 0"><b>Sans commande au volant :</b> touches 1, 2, 3 et 4 pour les quatre chiffres, puis maintenez la touche <b>6</b> (ou 5) pour valider.</p>
      </details>
      <details style="font-size:14px;color:#3c4162;line-height:1.55;margin-top:10px">
        <summary style="cursor:pointer;font-weight:700;color:#292789">Où trouver le précode ?</summary>
        <p style="margin:12px 0 6px">Maintenez <b>1 + 6</b> enfoncés quelques secondes : le précode peut s'afficher. Sinon, sur l'étiquette du boîtier, champ <b>SECURITY</b> / <b>Precode</b> (ex. W417), souvent à côté du long numéro de série (à ne pas confondre).</p>
      </details>
    </div>
  </div>

  <p style="font-size:11.5px;color:#8a8fae;text-align:center;margin-top:22px;line-height:1.5">
    Les précodes commençant par <b>A0</b> ne sont pas pris en charge par cette base.<br>
    Données calculées à partir du précode — vérifiez toujours le précode relevé sur l'appareil.
  </p>
</div>

<script>
var DB = __DATA__;
var inp = document.getElementById('pc'), msg = document.getElementById('msg'),
    res = document.getElementById('res'), code = document.getElementById('code'), prec = document.getElementById('prec');

function chercher(){
  var v = inp.value.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,4);
  inp.value = v;
  if(v.length < 4){ res.style.display='none'; msg.textContent = v.length ? 'Continuez…' : '\\u00a0'; return; }
  if(!/^[A-Z]\\d{3}$/.test(v)){ res.style.display='none'; msg.textContent='Format attendu : 1 lettre puis 3 chiffres.'; return; }
  if(v.slice(0,2) === 'A0'){ res.style.display='none'; msg.textContent='Les précodes A0xx ne sont pas couverts par cette base.'; return; }
  var c = DB[v];
  if(!c){ res.style.display='none'; msg.textContent='Précode introuvable.'; return; }
  msg.innerHTML = '\\u00a0'; res.style.display='block'; code.textContent = c; prec.textContent = 'Précode ' + v;
}
inp.addEventListener('input', chercher);
function copier(){
  navigator.clipboard && navigator.clipboard.writeText(code.textContent);
  msg.textContent = 'Code copié : ' + code.textContent;
}
</script>
</body>
</html>
"""

html = html.replace("__DATA__", json.dumps(data, separators=(",", ":")))
HTML_OUT.write_text(html, encoding="utf-8")
print("HTML écrit :", HTML_OUT, "—", len(html), "octets")
