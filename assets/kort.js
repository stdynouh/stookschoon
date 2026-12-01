// Korte versie: elk onderdeel staat op een eigen pagina. Links naar een onderdeel dat op een andere pagina staat gaan daarheen.
(function () {
  var MAP = {
    top: "kort.html", diensten: "kort.html#diensten",
    dakwerk: "kort-dakwerk.html", haarden: "kort-haarden.html",
    waarom: "kort-over-ons.html", duurzaam: "kort-over-ons.html#duurzaam",
    tarieven: "kort-tarieven.html", vragen: "kort-vragen.html", contact: "kort-contact.html",
  };
  function route(href) {
    var id = (href || "").replace(/^#/, "");
    if (!id || !MAP[id]) return false;
    var el = document.getElementById(id);
    if (el && el.offsetParent !== null) return false;
    location.href = MAP[id];
    return true;
  }
  window.ssgRoute = function (href) { return route(href); };
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href^='#']");
    if (!a || a.getAttribute("href").length < 2) return;
    // Even wachten met doorgaan, zodat de pagina eerst de gekozen dienst kan onthouden.
    var id = a.getAttribute("href").slice(1), el = document.getElementById(id);
    if (MAP[id] && !(el && el.offsetParent !== null)) { e.preventDefault(); setTimeout(function () { route("#" + id); }, 40); }
  }, true);
  // Gekozen dienst meenemen naar de contactpagina.
  window.addEventListener("pick-service", function (e) {
    try { sessionStorage.setItem("ssg-pick", e.detail); } catch (x) {}
  });
  // Op de contactpagina: wacht tot het formulier er staat en kies dan de onthouden dienst.
  var tries = 0;
  (function wait() {
    var c = document.getElementById("contact");
    if (c && c.offsetParent !== null && document.querySelector("#contact form, #contact [role=group], #contact button")) {
      var pick; try { pick = sessionStorage.getItem("ssg-pick"); sessionStorage.removeItem("ssg-pick"); } catch (x) {}
      if (pick) setTimeout(function () { window.dispatchEvent(new CustomEvent("pick-service", { detail: pick })); }, 400);
      return;
    }
    if (++tries < 40) setTimeout(wait, 150);
  })();
})();
