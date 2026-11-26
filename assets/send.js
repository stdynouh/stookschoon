// Eén verzendfunctie voor alle formulieren.
// Geeft { mode: "sent" } alleen terug als de aanvraag echt is aangenomen.
// Anders { mode: "mail", href }: een vooraf ingevulde e-mail die de bezoeker zelf verstuurt.
(function () {
  var MAIL = "schoorsteenserviceglobal@gmail.com";

  window.ssgSend = async function (formName, subject, fields, honeypot) {
    if (window.SSG && window.SSG.forms === "netlify") {
      try {
        var data = new URLSearchParams(Object.assign({ "form-name": formName, subject: subject, "bot-field": honeypot || "" }, fields));
        var res = await fetch("/", {
          method: "POST",
          headers: { "Content-Type": "application/x-www-form-urlencoded" },
          body: data.toString(),
        });
        if (res.ok) return { mode: "sent" };
      } catch (e) {}
    }
    var body = Object.keys(fields)
      .filter(function (k) { return fields[k]; })
      .map(function (k) { return k.charAt(0).toUpperCase() + k.slice(1).replace(/_/g, " ") + ": " + fields[k]; })
      .join("\r\n");
    var href = "mailto:" + MAIL + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    return { mode: "mail", href: href };
  };
})();
