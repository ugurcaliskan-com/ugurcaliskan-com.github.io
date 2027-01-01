// Dokunmatik ekranda fare yok: koli ekrana girince kapağı bir kez açılır.
(function () {
  if (matchMedia('(hover: hover)').matches) return;
  var k = document.querySelectorAll('.koli');
  if (!('IntersectionObserver' in window)) { k.forEach(function (e) { e.classList.add('acik'); }); return; }
  var g = new IntersectionObserver(function (l) {
    l.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('acik'); g.unobserve(x.target); } });
  }, { threshold: 0.6 });
  k.forEach(function (e) { g.observe(e); });
})();
