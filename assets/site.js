// Ziyaret sayacı yalnızca "Kabul" denirse yüklenir.
(function () {
  var kutu = document.getElementById('cerez');
  if (!kutu) return;
  var id = kutu.dataset.olcum, anahtar = 'cerez-tercihi';
  function oku() { try { return localStorage.getItem(anahtar); } catch (e) { return null; } }
  function yaz(d) { try { localStorage.setItem(anahtar, d); } catch (e) {} }
  function say() {
    if (window.gtag) return;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date()); gtag('config', id);
    var s = document.createElement('script');
    s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.appendChild(s);
  }
  function sil() {
    window['ga-disable-' + id] = true;
    var alan = location.hostname.replace(/^www\./, '');
    document.cookie.split(';').forEach(function (c) {
      var ad = c.split('=')[0].trim();
      if (ad.indexOf('_ga') !== 0) return;
      ['', ';domain=' + alan, ';domain=.' + alan].forEach(function (d) {
        document.cookie = ad + '=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/' + d;
      });
    });
  }
  var t = oku();
  if (t === 'kabul') say(); else if (t !== 'red') kutu.hidden = false;
  document.getElementById('cerez-kabul').onclick = function () { yaz('kabul'); window['ga-disable-' + id] = false; kutu.hidden = true; say(); };
  document.getElementById('cerez-red').onclick = function () { yaz('red'); kutu.hidden = true; sil(); };
  var d = document.getElementById('cerez-degistir');
  if (d) d.onclick = function () { kutu.hidden = false; document.getElementById('cerez-kabul').focus(); };
})();
