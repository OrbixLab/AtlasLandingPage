"""Lo que comparten todas las páginas en los dos idiomas.

- RUTAS: la dirección de cada página en inglés y en español. El inglés es el
  idioma principal: vive en la raíz y es el x-default. El español vive en /es/.
- La barra de navegación (con el selector de idioma) y el pie, en cada idioma.
- El bloque de enlaces hreflang del <head>.
- REDIRECCIONES: las direcciones viejas (antes del sitio bilingüe) y a dónde van.

Lo usan tools/build_idiomas.py, tools/build_juegos.py y tools/build_seo.py.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://atlas-64.com"  # sin www: www redirige acá
GAMES = json.loads((ROOT / "tools" / "juegos.json").read_text(encoding="utf-8"))
E = html.escape

IDIOMAS = ("en", "es")  # el primero es el principal (raíz y x-default)
LOCALE = {"en": "en_US", "es": "es_AR"}  # og:locale

RUTAS = {
    "inicio": {"en": "/", "es": "/es/"},
    "juegos": {"en": "/games/", "es": "/es/juegos/"},
    **{f"juego:{g['slug']}": {"en": f"/games/{g['slug']}/", "es": f"/es/juegos/{g['slug']}/"} for g in GAMES},
    "ecosistema": {"en": "/ecosystem/", "es": "/es/ecosistema/"},
    "nosotros": {"en": "/about-us/", "es": "/es/sobre-nosotros/"},
    "manual": {"en": "/user-manual/", "es": "/es/manual-de-usuario/"},
    "privacidad": {"en": "/privacy-policy/", "es": "/es/politica-de-privacidad/"},
    "terminos": {"en": "/terms-of-service/", "es": "/es/terminos-de-servicio/"},
    "baja": {"en": "/delete-account-guide/", "es": "/es/eliminar-cuenta/"},
    # La puerta del link que da la app para bajar un modelo 3D en la computadora (models.js).
    "modelos": {"en": "/models/", "es": "/es/modelos/"},
}

# Páginas que no van al sitemap ni se indexan (llevan `noindex`): no tienen nada que buscar.
SIN_INDEXAR = {"modelos"}

# Archivo viejo → dirección nueva. Las páginas en español que vivían en la raíz
# pasaron a /es/; las que ya tenían nombre en inglés siguen en su lugar, ahora en
# inglés, y su copia .html redirige a la carpeta.
REDIRECCIONES = {
    "juegos.html": "/es/juegos/",
    "juegos/index.html": "/es/juegos/",
    **{f"juegos/{g['slug']}/index.html": f"/es/juegos/{g['slug']}/" for g in GAMES},
    "ecosistema.html": "/es/ecosistema/",
    "ecosistema/index.html": "/es/ecosistema/",
    "sobre-nosotros.html": "/es/sobre-nosotros/",
    "sobre-nosotros/index.html": "/es/sobre-nosotros/",
    "user-manual.html": "/user-manual/",
    "privacy-policy.html": "/privacy-policy/",
    "delete-account-guide.html": "/delete-account-guide/",
    # La vieja página de descarga del APK: la llevan códigos QR impresos
    "descargar/index.html": "/ecosystem/#app",
}


def archivo(ruta):
    """El index.html que sirve una ruta («/games/» → games/index.html)."""
    return ROOT / ruta.strip("/") / "index.html" if ruta != "/" else ROOT / "index.html"


def paginas():
    """(clave, idioma, archivo) de cada página publicada."""
    return [(k, lang, archivo(r[lang])) for k, r in RUTAS.items() for lang in IDIOMAS]


# ---------------------------------------------------------------- textos

T = {
    "en": {
        "saltar": "Skip to content",
        "inicio": "Atlas — home",
        "menu": "Menu",
        "nav": "Main navigation",
        "producto": "Product",
        "juegos": "Games",
        "ecosistema": "Ecosystem",
        "nosotros": "About us",
        "lema": "The map of worlds",
        "redes": "Social",
        "soporte": "Support",
        "manual": "User manual",
        "contacto": "Contact",
        "app": "Download the app",
        "privacidad": "Privacy policy",
        "terminos": "Terms of service",
        "baja": "Delete your account",
        "legal": "© Atlas — Developed by WOLO Labs.<br />Made in Argentina.",
        # El selector lleva a la misma página en el otro idioma, escrito en ese idioma
        "otro": ("es", "ES", "Español", "Ver esta página en español"),
    },
    "es": {
        "saltar": "Saltar al contenido",
        "inicio": "Atlas — inicio",
        "menu": "Menú",
        "nav": "Navegación principal",
        "producto": "Producto",
        "juegos": "Juegos",
        "ecosistema": "Ecosistema",
        "nosotros": "Sobre nosotros",
        "lema": "El mapa de mundos",
        "redes": "Redes",
        "soporte": "Soporte",
        "manual": "Manual de usuario",
        "contacto": "Contacto",
        "app": "Descargar la app",
        "privacidad": "Política de privacidad",
        "terminos": "Términos de servicio",
        "baja": "Eliminar la cuenta",
        "legal": "© Atlas — Desarrollado por WOLO Labs.<br />Made in Argentina.",
        "otro": ("en", "EN", "English", "View this page in English"),
    },
}


def url(clave, lang):
    return RUTAS[clave][lang]


def barra(clave, lang):
    t = T[lang]
    otro, sigla, nombre, accion = t["otro"]
    # Las fichas de juego marcan «Juegos» en la barra
    actual = "juegos" if clave.startswith("juego:") else clave

    def link(k, texto):
        cur = ' aria-current="page"' if k == actual else ""
        return f'          <a href="{url(k, lang)}"{cur}>{texto}</a>\n'

    return (
        f'    <a class="visually-hidden" href="#contenido">{t["saltar"]}</a>\n\n'
        '    <header class="topbar">\n'
        '      <div class="wrap topbar__inner">\n'
        f'        <a class="brand" href="{url("inicio", lang)}" aria-label="{t["inicio"]}">\n'
        '          <img class="brand-logo" src="/assets/logo-lockup-dark.png" alt="" width="900" height="185" />\n'
        '        </a>\n'
        '        <button class="nav-toggle" type="button" data-nav-toggle aria-expanded="false" aria-controls="nav-principal">\n'
        f'          {t["menu"]}\n'
        '        </button>\n'
        f'        <nav class="topbar__nav" id="nav-principal" data-nav aria-label="{t["nav"]}">\n'
        + link("inicio", t["producto"]) + link("juegos", t["juegos"])
        + link("ecosistema", t["ecosistema"]) + link("nosotros", t["nosotros"]) +
        '        </nav>\n'
        f'        <a class="lang-switch" href="{url(clave, otro)}" hreflang="{otro}" lang="{otro}" title="{nombre}" data-lang-switch>'
        f'<span aria-hidden="true">{sigla}</span><span class="visually-hidden">{accion}</span></a>\n'
        '      </div>\n'
        '    </header>\n'
    )


DECO = (ROOT / "tools" / "pie_deco.html").read_text(encoding="utf-8").rstrip("\n")


# Redes del pie: nombre, enlace y el trazo del ícono de la marca (Simple Icons, CC0,
# viewBox 0 0 24 24).
REDES = [
    ("Instagram", "https://www.instagram.com/atlas64_/",
     "M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"),
    ("YouTube", "https://www.youtube.com/@WoloLabs",
     "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"),
    ("TikTok", "https://www.tiktok.com/@wololabs",
     "M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"),
    ("LinkedIn", "https://www.linkedin.com/in/wolo-labs-61b414437/",
     "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"),
    ("Discord", "https://discord.gg/shCFQZnz2",
     "M20.317 4.3698a19.7913 19.7913 0 00-4.8851-1.5152.0741.0741 0 00-.0785.0371c-.211.3753-.4447.8648-.6083 1.2495-1.8447-.2762-3.68-.2762-5.4868 0-.1636-.3933-.4058-.8742-.6177-1.2495a.077.077 0 00-.0785-.037 19.7363 19.7363 0 00-4.8852 1.515.0699.0699 0 00-.0321.0277C.5334 9.0458-.319 13.5799.0992 18.0578a.0824.0824 0 00.0312.0561c2.0528 1.5076 4.0413 2.4228 5.9929 3.0294a.0777.0777 0 00.0842-.0276c.4616-.6304.8731-1.2952 1.226-1.9942a.076.076 0 00-.0416-.1057c-.6528-.2476-1.2743-.5495-1.8722-.8923a.077.077 0 01-.0076-.1277c.1258-.0943.2517-.1923.3718-.2914a.0743.0743 0 01.0776-.0105c3.9278 1.7933 8.18 1.7933 12.0614 0a.0739.0739 0 01.0785.0095c.1202.099.246.1981.3728.2924a.077.077 0 01-.0066.1276 12.2986 12.2986 0 01-1.873.8914.0766.0766 0 00-.0407.1067c.3604.698.7719 1.3628 1.225 1.9932a.076.076 0 00.0842.0286c1.961-.6067 3.9495-1.5219 6.0023-3.0294a.077.077 0 00.0313-.0552c.5004-5.177-.8382-9.6739-3.5485-13.6604a.061.061 0 00-.0312-.0286zM8.02 15.3312c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9555-2.4189 2.157-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.9555 2.4189-2.1569 2.4189zm7.9748 0c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9554-2.4189 2.1569-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.946 2.4189-2.1568 2.4189Z"),
]


def redes_html():
    return "\n".join(
        f'                <li><a class="social-link" href="{enlace}" target="_blank" rel="noopener">'
        f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{trazo}" /></svg>{nombre}</a></li>'
        for nombre, enlace, trazo in REDES
    )


def pie(lang):
    t = T[lang]
    return f'''    <footer class="site-footer site-footer--compact">
{DECO}

      <div class="wrap-wide site-footer__inner">
        <span class="site-footer__rule" aria-hidden="true"></span>

        <div class="site-footer__brand">
          <img src="/assets/wordmark-atlas-dark.png" alt="Atlas" width="1200" height="326" loading="lazy" />
          <p class="footer-tagline">{t["lema"]}</p>
        </div>

        <div class="site-footer__links">
          <div class="site-footer__cols">
            <div>
              <h3>{t["redes"]}</h3>
              <ul class="social-list">
{redes_html()}
              </ul>
            </div>
            <div>
              <h3>{t["soporte"]}</h3>
              <ul>
                <li><a href="{url("manual", lang)}">{t["manual"]}</a></li>
                <li><a href="{url("inicio", lang)}#faq">FAQ</a></li>
                <li><a href="mailto:admin@wololabs.com">{t["contacto"]}</a></li>
                <li><a href="{url("ecosistema", lang)}#app">{t["app"]}</a></li>
              </ul>
            </div>
          </div>

          <p class="site-footer__legal-links">
            <a href="{url("privacidad", lang)}">{t["privacidad"]}</a>
            <a href="{url("terminos", lang)}">{t["terminos"]}</a>
            <a href="{url("baja", lang)}">{t["baja"]}</a>
          </p>

          <p class="site-footer__legal">
            {t["legal"]}
          </p>
        </div>
      </div>
    </footer>
'''


def idiomas(clave, lang):
    """hreflang de la página en cada idioma (más x-default) y su og:locale."""
    links = "".join(f'    <link rel="alternate" hreflang="{l}" href="{SITE}{url(clave, l)}" />\n' for l in IDIOMAS)
    links += f'    <link rel="alternate" hreflang="x-default" href="{SITE}{url(clave, IDIOMAS[0])}" />\n'
    locales = f'    <meta property="og:locale" content="{LOCALE[lang]}" />\n'
    locales += "".join(f'    <meta property="og:locale:alternate" content="{LOCALE[l]}" />\n' for l in IDIOMAS if l != lang)
    return links + locales


# ---------------------------------------------------------------- aplicar

MARCAS = {
    "idiomas": ("    <!-- idiomas:inicio -->\n", "    <!-- idiomas:fin -->\n"),
    "barra": ("    <!-- barra:inicio -->\n", "    <!-- barra:fin -->\n"),
    "pie": ("    <!-- pie:inicio -->\n", "    <!-- pie:fin -->\n"),
}


def _rellenar(doc, nombre, contenido):
    ini, fin = MARCAS[nombre]
    return re.sub(re.escape(ini) + ".*?" + re.escape(fin), lambda m: ini + contenido + fin, doc, count=1, flags=re.S)


def aplicar(doc, clave, lang):
    """Pone el idioma, los hreflang, la barra y el pie de la página.

    La primera vez reemplaza la barra y el pie escritos a mano por las marcas
    <!-- barra:inicio --> … <!-- pie:fin -->; después sólo rellena las marcas."""
    doc = re.sub(r'<html lang="[^"]*">', f'<html lang="{lang}">', doc, count=1)
    if MARCAS["idiomas"][0] not in doc:
        doc = re.sub(r'    <meta property="og:locale[^>]*>\n', "", doc)
        doc = re.sub(r'(    <link rel="canonical"[^>]*>\n)', lambda m: m.group(1) + "".join(MARCAS["idiomas"]), doc, count=1)
    if MARCAS["barra"][0] not in doc:
        doc = re.sub(r'    <a class="visually-hidden".*?</header>\n', lambda m: "".join(MARCAS["barra"]), doc, count=1, flags=re.S)
    if MARCAS["pie"][0] not in doc:
        doc = re.sub(r'(    <!-- =+ FOOTER =+ -->\n)?    <footer .*?</footer>\n', lambda m: "".join(MARCAS["pie"]), doc, count=1, flags=re.S)
    for nombre in MARCAS:
        if MARCAS[nombre][0] not in doc:
            raise SystemExit(f"falta la marca «{nombre}» (¿la página no tiene canonical, barra o pie?)")
    doc = _rellenar(doc, "idiomas", idiomas(clave, lang))
    doc = _rellenar(doc, "barra", barra(clave, lang))
    return _rellenar(doc, "pie", pie(lang))


def redireccion(destino):
    """Página que lleva a otra dirección. GitHub Pages no permite redirecciones
    301: un meta refresh inmediato con canonical es lo que Google trata como
    una redirección permanente."""
    d = E(destino)
    ruta, _, ancla = destino.partition("#")
    ancla = "#" + ancla if ancla else ""
    lang = next((l for l in IDIOMAS[1:] if destino.startswith(f"/{l}/")), IDIOMAS[0])
    return f'''<!DOCTYPE html>
<html lang="{lang}">
  <head>
    <meta charset="UTF-8" />
    <!-- Dirección vieja: la genera tools/build_idiomas.py (REDIRECCIONES en tools/sitio.py). -->
    <title>Atlas 64</title>
    <link rel="canonical" href="{SITE}{d}" />
    <meta http-equiv="refresh" content="0; url={d}" />
    <script>location.replace("{ruta}" + location.search + (location.hash || "{ancla}"))</script>
  </head>
  <body>
    <p><a href="{d}">Atlas 64</a></p>
  </body>
</html>
'''
