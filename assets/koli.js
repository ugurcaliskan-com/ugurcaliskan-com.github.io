// Ufak hareketler. Betik çalışmazsa her şey son haliyle, duruk görünür.
(function () {
  if (!('IntersectionObserver' in window)) return;
  function girince(secici, sinif, esik) {
    var g = new IntersectionObserver(function (l) {
      l.forEach(function (x) {
        if (!x.isIntersecting) return;
        x.target.classList.remove('bekle'); x.target.classList.add(sinif); g.unobserve(x.target);
      });
    }, { threshold: esik });
    document.querySelectorAll(secici).forEach(function (e) { if (secici !== '.koli') e.classList.add('bekle'); g.observe(e); });
  }
  girince('.soru', 'oyna', 0.4);   // lamba: elektrik gidip gelir, kablosunda sallanır
  girince('.cv h2', 'oyna', 1);    // şerit metre açılır
  // Dokunmatik ekranda fare yok: koli ekrana girince kapağı bir kez açılır.
  if (!matchMedia('(hover: hover)').matches) girince('.koli', 'acik', 0.6);
})();
