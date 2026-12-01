/* =========================================================
   Code autoradio Renault — logique de la page
   ---------------------------------------------------------
   Le code à 4 chiffres est calculé à partir du précode
   (1 lettre + 3 chiffres) par l'algorithme public Renault/VDO.
   Ce portage JavaScript reproduit à l'identique les 23 400
   lignes de assets/data/codes_autoradio_renault.csv
   (vérifié par outils/verifier_coherence.py).

   Tout est calculé dans le navigateur : aucune donnée n'est
   envoyée, et la page fonctionne hors ligne.
   ========================================================= */
(function () {
  'use strict';

  /* ---------- Algorithme ---------- */
  function codeRadio(precode) {
    var p = String(precode || '').trim().toUpperCase();
    if (!/^[A-Z][0-9]{3}$/.test(p)) return null;
    if (p.slice(0, 2) === 'A0') return null;      // x vaudrait 0 : non calculable

    var c0 = p.charCodeAt(0),
        c1 = p.charCodeAt(1),
        c2 = p.charCodeAt(2),
        c3 = p.charCodeAt(3);

    var x = c1 + c0 * 10 - 698;
    var y = c3 + c2 * 10 + x - 528;
    var z = (y * 7) % 100;
    var code = Math.floor(z / 10) + (z % 10) * 10 + ((259 % x) % 100) * 100;

    return String(code).padStart(4, '0');
  }

  /* ---------- Recherche ---------- */
  var inp    = document.getElementById('pc'),
      msg    = document.getElementById('msg'),
      res    = document.getElementById('res'),
      elCode = document.getElementById('code'),
      elPrec = document.getElementById('prec'),
      btnCp  = document.getElementById('copier');

  function afficher(texte, type) {
    msg.textContent = texte || ' ';
    msg.className = 'msg' + (type ? ' ' + type : '');
    inp.classList.toggle('is-error', type === 'err');
  }

  function masquer() {
    res.hidden = true;
    btnCp.textContent = 'Copier le code';
    btnCp.classList.remove('done');
  }

  function chercher() {
    var v = inp.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 4);
    if (v !== inp.value) inp.value = v;

    if (v.length < 4) {
      masquer();
      afficher(v.length ? 'Continuez la saisie…' : '', null);
      return;
    }
    if (!/^[A-Z][0-9]{3}$/.test(v)) {
      masquer();
      afficher('Format attendu : 1 lettre puis 3 chiffres (ex. A583).', 'err');
      return;
    }
    if (v.slice(0, 2) === 'A0') {
      masquer();
      afficher('Les précodes A0xx ne sont pas calculables par l’algorithme.', 'err');
      return;
    }

    var c = codeRadio(v);
    if (!c) {
      masquer();
      afficher('Précode introuvable.', 'err');
      return;
    }

    afficher('', null);
    elCode.textContent = c;
    elPrec.textContent = 'Précode ' + v;
    btnCp.textContent = 'Copier le code';
    btnCp.classList.remove('done');
    res.hidden = false;
  }

  inp.addEventListener('input', chercher);
  inp.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { e.preventDefault(); chercher(); }
  });

  /* ---------- Copie ---------- */
  btnCp.addEventListener('click', function () {
    var txt = elCode.textContent;

    function ok() {
      btnCp.textContent = 'Code copié ✓';
      btnCp.classList.add('done');
      afficher('Code copié dans le presse-papiers : ' + txt, 'ok');
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(ok, repli);
    } else {
      repli();
    }

    function repli() {
      try {
        var t = document.createElement('textarea');
        t.value = txt;
        t.setAttribute('readonly', '');
        t.style.position = 'fixed';
        t.style.opacity = '0';
        document.body.appendChild(t);
        t.select();
        document.execCommand('copy');
        document.body.removeChild(t);
        ok();
      } catch (e) {
        afficher('Copie impossible : notez le code ' + txt, 'err');
      }
    }
  });

  /* =========================================================
     Popup AIDE
     ========================================================= */
  var modal   = document.getElementById('aide'),
      fab     = document.getElementById('btn-aide'),
      carte   = modal.querySelector('.modal-card'),
      dernier = null;

  function ouvrirAide() {
    dernier = document.activeElement;
    modal.hidden = false;
    document.body.classList.add('modal-open');
    fab.setAttribute('aria-expanded', 'true');
    carte.scrollTop = 0;
    modal.querySelector('.modal-body').scrollTop = 0;
    modal.querySelector('.modal-close').focus();
    document.addEventListener('keydown', surTouche);
  }

  function fermerAide() {
    modal.hidden = true;
    document.body.classList.remove('modal-open');
    fab.setAttribute('aria-expanded', 'false');
    document.removeEventListener('keydown', surTouche);
    if (dernier && dernier.focus) dernier.focus();
  }

  function surTouche(e) {
    if (e.key === 'Escape') { fermerAide(); return; }

    /* piège à focus : on reste dans le popup en navigant au clavier */
    if (e.key !== 'Tab') return;
    var cibles = carte.querySelectorAll('a[href], button, [tabindex]:not([tabindex="-1"])');
    if (!cibles.length) return;
    var premier = cibles[0], dern = cibles[cibles.length - 1];
    if (e.shiftKey && document.activeElement === premier) { e.preventDefault(); dern.focus(); }
    else if (!e.shiftKey && document.activeElement === dern) { e.preventDefault(); premier.focus(); }
  }

  fab.addEventListener('click', ouvrirAide);

  Array.prototype.forEach.call(
    document.querySelectorAll('[data-open-aide]'),
    function (b) { b.addEventListener('click', ouvrirAide); }
  );
  Array.prototype.forEach.call(
    document.querySelectorAll('[data-close-aide]'),
    function (b) { b.addEventListener('click', fermerAide); }
  );

  /* ---------- Précode passé dans l'URL : …/?p=A583 ---------- */
  var q = new URLSearchParams(location.search).get('p');
  if (q) { inp.value = q; chercher(); }

})();
