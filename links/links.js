/* La página de la bio (atlas-64.com/links/): muestra los links que Marketing carga en
   WoloCenter y mide a cuál va cada persona. */
(function () {
  "use strict";

  // Datos públicos: con esta clave sólo se pueden leer los links visibles (lo controla
  // la base, en la migración 0012 de WoloCenter).
  // En local, ?api=http://localhost:8098 prueba contra otra base; sin eso, en local no se cuentan clics.
  var local = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
  var testApi = local && new URLSearchParams(location.search).get("api");
  var API = (testApi || "https://idvhdouistiqsrwmmwzf.supabase.co") + "/rest/v1/";
  var counts = !local || !!testApi;
  var KEY = "sb_publishable_DI1svg45mTjBclheoJm3_w_Gk0jzpad";
  var TIMEOUT = 5000;

  var list = document.querySelector("[data-bio]");

  if (document.documentElement.lang === "es") {
    document.querySelectorAll("[data-es]").forEach(function (el) {
      el.textContent = el.getAttribute("data-es");
    });
    document.querySelectorAll("[data-es-href]").forEach(function (el) {
      el.href = el.getAttribute("data-es-href");
    });
  }

  // Los textos los escribe una persona: van siempre con textContent, nunca como HTML
  function item(link) {
    if (!/^https?:\/\//i.test(link.url)) return null;
    var a = document.createElement("a");
    a.className = "bio__link";
    a.href = link.url;
    a.target = "_blank";
    a.rel = "noopener";
    a.setAttribute("data-id", link.id);
    var title = document.createElement("strong");
    title.textContent = link.title;
    a.appendChild(title);
    if (link.note) {
      var note = document.createElement("span");
      note.textContent = link.note;
      a.appendChild(note);
    }
    var li = document.createElement("li");
    li.appendChild(a);
    return li;
  }

  var abort = new AbortController();
  var timer = setTimeout(function () {
    abort.abort();
  }, TIMEOUT);
  fetch(API + "bio_links?select=id,title,note,url&visible=eq.true&order=position", {
    headers: { apikey: KEY },
    cache: "no-store",
    signal: abort.signal,
  })
    .then(function (res) {
      if (!res.ok) throw new Error("HTTP " + res.status);
      return res.json();
    })
    .then(function (links) {
      var items = links.map(item).filter(Boolean);
      if (items.length) list.replaceChildren.apply(list, items);
    })
    .catch(function (e) {
      console.warn("No se pudieron leer los links; quedan los de respaldo.", e);
    })
    .then(function () {
      clearTimeout(timer);
      list.removeAttribute("aria-busy");
    });

  // El contador propio: suma uno al link, sin cookies ni datos de la persona.
  // keepalive: llega aunque el navegador de Instagram cierre esta página al abrir el link.
  function count(id) {
    if (!counts || id.indexOf("respaldo-") === 0) return;
    fetch(API + "rpc/bio_click", {
      method: "POST",
      headers: { apikey: KEY, "Content-Type": "application/json" },
      body: JSON.stringify({ link: id }),
      keepalive: true,
    }).catch(function () {});
  }

  // Cada clic va a GA4, Clarity y Meta (analytics.js). El id no cambia aunque se
  // cambie el texto del link. auxclick: el botón del medio también abre el link.
  function onClick(event) {
    if (event.type === "auxclick" && event.button !== 1) return;
    var a = event.target.closest("a[data-id]");
    if (!a) return;
    count(a.getAttribute("data-id"));
    if (!window.atlasTrack) return;
    var text = a.querySelector("strong").textContent;
    window.atlasTrack("click_bio", {
      content_name: text,
      content_ids: [a.getAttribute("data-id")],
      content_category: "bio",
      link_id: a.getAttribute("data-id"),
      link_text: text,
      link_url: a.href,
    });
    // Igual que en el resto del sitio: ir a la campaña cuenta además como SignUpClick
    if (a.hostname === "presale.atlas-64.com") {
      window.atlasTrack("click_registro", { link_text: text, page: location.pathname });
    }
  }
  list.addEventListener("click", onClick);
  list.addEventListener("auxclick", onClick);
})();
