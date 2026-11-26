// Assortiment: alleen bekijken en contact opnemen. Er wordt niets via de website verkocht.
(function () {
  var products = window.PRODUCTS || [];
  var $ = function (id) { return document.getElementById(id); };
  var category = "Alle";
  var about = "";

  var GROUPS = [
    { name: "Houtkachels", text: "Vrijstaande houtkachels, ook in EcoDesign-uitvoering.", image: "photo/h-kachel.webp" },
    { name: "Pelletkachels", text: "Stoken op houtpellets.", image: "photo/d-aansluiten.webp" },
    { name: "Haarden en inzethaarden", text: "Ook om een bestaande open haard te moderniseren.", image: "photo/b-vlam.webp" },
    { name: "Onderdelen en rookkanalen", text: "Rookkanaal, schoorsteenkap en andere onderdelen.", image: "photo/h-doorvoer.webp" },
  ];

  function el(tag, props, children) {
    var node = document.createElement(tag);
    Object.keys(props || {}).forEach(function (k) { node[k] = props[k]; });
    (children || []).forEach(function (c) { if (c) node.appendChild(c); });
    return node;
  }
  function price(p) {
    return typeof p.price === "number" ? "€ " + p.price.toLocaleString("nl-NL", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : "Prijs op aanvraag";
  }
  function card(item, label, priceText, subject) {
    return el("li", { className: "w-item" }, [
      el("div", { className: "w-media" }, [
        item.image ? el("img", { src: item.image, alt: item.name, loading: "lazy" }) : el("span", { textContent: "Foto op aanvraag" }),
      ]),
      el("div", { className: "w-body" }, [
        label ? el("small", { textContent: label }) : null,
        el("h3", { textContent: item.name }),
        el("p", { textContent: item.text || "" }),
        el("div", { className: "w-row" }, [
          priceText ? el("strong", { textContent: priceText }) : null,
          el("button", { type: "button", className: "btn btn-dark btn-sm", textContent: "Neem contact op", onclick: function () { openAsk(subject); } }),
        ]),
      ]),
    ]);
  }

  function renderCategories() {
    var names = ["Alle"];
    products.forEach(function (p) { if (names.indexOf(p.category) < 0) names.push(p.category); });
    $("cats").replaceChildren.apply($("cats"), names.map(function (name) {
      var b = el("button", { type: "button", textContent: name, onclick: function () { category = name; renderCategories(); renderGrid(); } });
      b.setAttribute("aria-pressed", String(name === category));
      return b;
    }));
  }

  function renderGrid() {
    var q = $("q").value.trim().toLowerCase();
    var list = products.filter(function (p) {
      return (category === "Alle" || p.category === category) &&
        (!q || (p.name + " " + (p.text || "") + " " + p.category).toLowerCase().indexOf(q) > -1);
    });
    $("total").textContent = list.length + (list.length === 1 ? " product" : " producten");
    $("empty").hidden = list.length > 0;
    $("grid").replaceChildren.apply($("grid"), list.map(function (p) { return card(p, p.category, price(p), p.name); }));
  }

  function openAsk(subject) {
    about = subject || "";
    var form = $("ask-form");
    $("ask-title").textContent = about ? "Vraag over: " + about : "Stel uw vraag";
    form.vraag.value = about ? "Ik heb interesse in: " + about + ". Kunt u mij meer vertellen over het aanbod en de prijs?" : "";
    $("error").hidden = true;
    $("done").hidden = true;
    $("done-mail").hidden = true;
    if (!$("ask").open) $("ask").showModal();
  }

  $("close-ask").onclick = function () { $("ask").close(); };
  Array.prototype.forEach.call(document.querySelectorAll("[data-ask]"), function (b) {
    b.onclick = function () { openAsk(b.getAttribute("data-ask")); };
  });

  $("ask-form").onsubmit = function (event) {
    event.preventDefault();
    var form = event.target;
    var mail = form.email.value.trim();
    var phone = form.telefoon.value.trim();
    var message = "";
    if (form.naam.value.trim().length < 2) message = "Vul nog uw naam in.";
    else if (!mail && !phone) message = "Vul een e-mailadres of telefoonnummer in.";
    else if (mail && !/\S+@\S+\.\S+/.test(mail)) message = "Vul een geldig e-mailadres in.";
    else if (!form.vraag.value.trim()) message = "Vul nog uw vraag in.";
    $("error").textContent = message;
    $("error").hidden = !message;
    $("done").hidden = true;
    $("done-mail").hidden = true;
    if (message) return;

    var button = form.querySelector("button[type=submit]");
    button.disabled = true;
    window.ssgSend("productvraag", "Vraag via de website" + (about ? ": " + about : ""), {
      naam: form.naam.value.trim(), email: mail, telefoon: phone, product: about, vraag: form.vraag.value.trim(),
    }, form.elements["bot-field"].value).then(function (result) {
      button.disabled = false;
      $("done").hidden = false;
      if (result.mode === "sent") {
        $("done").textContent = "Bedankt, uw vraag is ontvangen. Wij nemen contact met u op.";
        form.reset();
      } else {
        $("done").textContent = "Nog één stap: open de e-mail en verstuur hem. Pas dan ontvangen wij uw vraag.";
        $("done-mail").href = result.href;
        $("done-mail").hidden = false;
      }
    });
  };

  var s = window.SSG || {};
  [s.adres, s.kvk && "KvK " + s.kvk, s.btw && "Btw-id " + s.btw].filter(Boolean).forEach(function (t) { $("company").textContent += " · " + t; });

  if (products.length) {
    $("catalog").hidden = false;
    $("q").oninput = renderGrid;
    renderCategories();
    renderGrid();
  } else {
    $("groups").hidden = false;
    $("group-grid").replaceChildren.apply($("group-grid"), GROUPS.map(function (g) { return card(g, "", "", g.name); }));
  }
})();
