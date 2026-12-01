// Pauzeer de draaiende afbeeldingen bovenaan zodra de bezoeker er voorbij is gescrold, dat spaart de telefoon.
(function () {
  if (!("IntersectionObserver" in window)) return;
  var tries = 0;
  (function find() {
    var hero = document.getElementById("top");
    if (!hero) { if (++tries < 40) setTimeout(find, 150); return; }
    new IntersectionObserver(function (entries) {
      document.documentElement.classList.toggle("ssg-away", !entries[0].isIntersecting);
    }, { rootMargin: "100px" }).observe(hero);
  })();
})();
