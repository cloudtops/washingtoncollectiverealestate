// The Washington Collective
(function () {
  // year
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // mobile nav
  var toggle = document.querySelector(".nav-toggle");
  var mnav = document.getElementById("mobile-nav");
  if (toggle && mnav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      mnav.hidden = open;
    });
  }

  // map finder
  var dataEl = document.getElementById("region-data");
  if (!dataEl) return;
  var regions = JSON.parse(dataEl.textContent);
  var card = document.querySelector(".finder-card");
  var map = document.querySelector(".finder-map .wa-map");
  var phone = document.querySelector(".masthead-call");
  var pins = map.querySelectorAll(".pin");

  function esc(s) { var d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

  function show(id) {
    var r = regions[id];
    if (!r) return;
    pins.forEach(function (p) { p.classList.toggle("is-active", p.dataset.region === id); });
    var who;
    if (r.agents.length) {
      who = r.agents.map(function (a) {
        return '<a href="agents/' + a.id + '.html"' + (a.ph ? ' class="is-placeholder-text"' : "") + ">" + esc(a.name) + "</a>";
      }).join(", ");
    } else {
      who = 'Covered through the network. <a href="' + phone.getAttribute("href") + '">Call ' + esc(phone.textContent) + "</a>";
    }
    card.innerHTML =
      "<h3>" + esc(r.name) + "</h3>" +
      '<p class="coord">' + esc(r.coord) + "</p>" +
      "<p>" + esc(r.line) + "</p>" +
      '<p class="agents">' + who + "</p>" +
      '<p><a class="text-link" href="areas.html#' + id + '">More on ' + esc(r.group) + "</a></p>";
  }

  pins.forEach(function (p) {
    p.addEventListener("click", function () { show(p.dataset.region); });
    p.addEventListener("mouseenter", function () { show(p.dataset.region); });
    p.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); show(p.dataset.region); }
    });
  });

  // open on the first region with a real agent
  var first = Object.keys(regions).find(function (k) { return regions[k].agents.some(function (a) { return !a.ph; }); });
  if (first) show(first);
})();
