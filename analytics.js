/* Atlas — medición: Google Analytics 4 (visitas, origen y eventos), Microsoft
   Clarity (mapas de calor y grabación de sesiones) y el pixel de Meta (medir y
   optimizar los anuncios de Facebook e Instagram), con aviso de cookies.

   Los IDs se cargan acá y en ningún otro lado. Mientras sigan los valores de
   ejemplo no se carga nada. Los eventos propios (clic en «Comprar Atlas», FAQ,
   secciones vistas, etc.) los manda script.js con window.atlasTrack.

   Consentimiento: hasta que la persona acepta, GA4 funciona sin cookies (sólo
   cuenta visitas de forma anónima, el «modo de consentimiento» de Google) y ni
   Clarity ni el pixel de Meta se cargan. Al aceptar se activan los tres. La elección
   se guarda en el navegador; cualquier elemento con [data-cookie-settings]
   vuelve a mostrar el aviso (hay un botón en la política de privacidad). */
(function () {
  "use strict";

  var GA4_ID = "G-YFG4QV9DRH"; // ANALYTICS_ID: Google Analytics → Administrar → Flujos de datos
  var CLARITY_ID = "z27du9ics3"; // ANALYTICS_ID: Clarity → Settings → Overview → Project ID
  var META_ID = "28212955118387025"; // ANALYTICS_ID: Meta → Administrador de eventos → Conjunto de datos

  var KEY = "atlas-cookies"; // "granted" o "denied"
  // El permiso de publicidad va aparte: quien aceptó cuando el aviso decía que no
  // había publicidad no aceptó el pixel, así que se le vuelve a preguntar.
  var ADS_KEY = "atlas-cookies-ads"; // "granted" o "denied"

  // Sólo se mide el sitio publicado, no las pruebas en local.
  var live = /(^|\.)atlas-64\.com$/.test(location.hostname);
  var hasGa = GA4_ID.indexOf("XXXX") === -1;
  var hasClarity = CLARITY_ID.indexOf("XXXX") === -1;
  var ga = live && hasGa;
  var clarityOn = false;
  var metaOn = false;

  function stored(key) {
    try {
      return localStorage.getItem(key);
    } catch (e) {
      return null;
    }
  }
  function store(value) {
    try {
      localStorage.setItem(KEY, value);
      localStorage.setItem(ADS_KEY, value);
    } catch (e) {
      // Sin almacenamiento (modo privado estricto): la elección dura esta visita
    }
  }

  function load(src) {
    var s = document.createElement("script");
    s.async = true;
    s.src = src;
    document.head.appendChild(s);
  }

  var choice = stored(KEY);
  var adsChoice = stored(ADS_KEY);

  if (ga) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };
    // Google no se usa para publicidad: sus permisos de anuncios quedan siempre denegados
    window.gtag("consent", "default", {
      analytics_storage: choice === "granted" ? "granted" : "denied",
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied",
    });
    window.gtag("js", new Date());
    window.gtag("config", GA4_ID);
    load("https://www.googletagmanager.com/gtag/js?id=" + GA4_ID);
  }

  function startClarity() {
    if (clarityOn || !live || !hasClarity) return;
    clarityOn = true;
    window.clarity = window.clarity || function () {
      (window.clarity.q = window.clarity.q || []).push(arguments);
    };
    load("https://www.clarity.ms/tag/" + CLARITY_ID);
    window.clarity("consent");
  }

  // ---------- Pixel de Meta ----------

  // Los eventos del sitio que sirven para los anuncios, con su nombre en Meta. Los
  // demás (FAQ, secciones vistas, redes) quedan sólo en GA4 y Clarity.
  // «SignUpClick» es el clic, no el registro: el registro (Lead) ocurre en el funnel.
  var META_EVENTS = {
    click_registro: "SignUpClick",
    click_studio: "StudioInterest",
    descargar_studio: "StudioDownload",
    video_play: "VideoPlay",
    descargar_stl: "DownloadSTL",
    click_bio: "BioLinkClick", // links/: a qué link va cada persona desde la bio
  };

  // Lo que se cuenta con sólo entrar: el catálogo y cada juego. El slug es el mismo
  // en los dos idiomas, así que un juego suma junto en Meta. No se usa ViewContent
  // porque ya lo manda presale.atlas-64.com con este mismo pixel.
  function metaPageEvents() {
    var match = location.pathname.match(/^\/(?:es\/juegos|games)\/(?:([^/]+)\/)?(?:index\.html)?$/);
    if (!match) return;
    if (match[1]) {
      window.fbq("trackCustom", "ViewGame", {
        content_name: match[1],
        content_ids: [match[1]],
        content_type: "product",
        content_category: "game",
      });
    } else {
      window.fbq("trackCustom", "ViewGames");
    }
  }

  function startMeta() {
    if (!live) return;
    if (metaOn) {
      window.fbq("consent", "grant");
      return;
    }
    metaOn = true;
    if (!window.fbq) {
      // El arranque estándar de Meta: una cola hasta que carga fbevents.js
      var n = (window.fbq = function () {
        if (n.callMethod) n.callMethod.apply(n, arguments);
        else n.queue.push(arguments);
      });
      if (!window._fbq) window._fbq = n;
      n.push = n;
      n.loaded = true;
      n.version = "2.0";
      n.queue = [];
      load("https://connect.facebook.net/en_US/fbevents.js");
    }
    window.fbq("init", META_ID);
    window.fbq("track", "PageView");
    metaPageEvents();
  }

  function grant() {
    store("granted");
    if (ga) window.gtag("consent", "update", { analytics_storage: "granted" });
    startClarity();
    startMeta();
  }
  function deny() {
    store("denied");
    if (ga) window.gtag("consent", "update", { analytics_storage: "denied" });
    if (metaOn) window.fbq("consent", "revoke");
    // Si Clarity ya estaba corriendo, deja de grabar en la próxima página
  }

  if (choice === "granted") startClarity();
  if (adsChoice === "granted") startMeta();

  // ---------- Aviso de cookies ----------

  var banner = null;
  function showBanner() {
    if (banner) {
      banner.hidden = false;
      return;
    }
    // El aviso sale en el idioma de la página (<html lang>)
    var t = document.documentElement.lang === "es" ? {
      label: "Aviso de cookies",
      text: "Usamos cookies para entender cómo se usa el sitio y para medir y mostrar anuncios de Atlas en Facebook e Instagram.",
      more: '<a href="/es/politica-de-privacidad/#sitio-web">Más información</a>',
      deny: "Rechazar",
      accept: "Aceptar",
    } : {
      label: "Cookie notice",
      text: "We use cookies to understand how the site is used and to measure and show Atlas ads on Facebook and Instagram.",
      more: '<a href="/privacy-policy/#website">Learn more</a>',
      deny: "Reject",
      accept: "Accept",
    };
    banner = document.createElement("section");
    banner.className = "cookie-bar";
    banner.setAttribute("aria-label", t.label);
    banner.innerHTML =
      '<p class="cookie-bar__text">' + t.text + " " + t.more + "</p>" +
      '<div class="cookie-bar__actions">' +
      '<button class="cookie-bar__btn" type="button" data-cookie="denied">' + t.deny + "</button>" +
      '<button class="cookie-bar__btn cookie-bar__btn--accept" type="button" data-cookie="granted">' + t.accept + "</button>" +
      "</div>";
    banner.addEventListener("click", function (event) {
      var btn = event.target.closest("[data-cookie]");
      if (!btn) return;
      if (btn.getAttribute("data-cookie") === "granted") grant();
      else deny();
      banner.hidden = true;
    });
    document.body.appendChild(banner);
  }

  function ready(fn) {
    if (document.body) fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  // Sólo hace falta preguntar si hay algo que mida
  if (hasGa || hasClarity) {
    ready(function () {
      if (!choice || (choice === "granted" && !adsChoice)) showBanner();
      document.addEventListener("click", function (event) {
        if (event.target.closest && event.target.closest("[data-cookie-settings]")) {
          event.preventDefault();
          showBanner();
        }
      });
    });
  }

  // Un evento con nombre y datos opcionales: va a GA4, queda marcado en Clarity para
  // poder filtrar las grabaciones (p. ej. «sesiones que hicieron clic en Comprar») y,
  // si está en META_EVENTS, va también al pixel.
  window.atlasTrack = function (name, params) {
    if (ga) window.gtag("event", name, params || {});
    if (clarityOn) window.clarity("event", name);
    if (metaOn && META_EVENTS[name]) window.fbq("trackCustom", META_EVENTS[name], params || {});
  };
})();
