"""
Componentes compartidos del sitio y generador de las páginas de empresas, comunas y 404.

La carpeta _herramientas/ no se publica (GitHub Pages ignora carpetas que empiezan con "_").

Uso, desde la raíz del repositorio:
    python3 _herramientas/sitio.py

Qué hace:
  1. Genera empresas.html, danos-por-temporal.html, constructoras.html, comunas/*.html y 404.html.
  2. Pone el mismo encabezado, pie, botón flotante, barra móvil, tipografías y hoja de
     estilos en todas las páginas.
Para cambiar el menú, el pie o una comuna, edite este archivo y vuelva a ejecutarlo.
"""
import re
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
WA = "56959492372"
TEL = "+56959492372"
TEL_VISIBLE = "+56 9 5949 2372"
EMAIL = "hola@visioninspeccion.cl"
CSS_VER = "19"
JS_VER = "15"
OG_IMG = "https://visioninspeccion.cl/assets/og-aguas-lluvias.png"  # 1200 x 630

def fonts(p, rel=""):
    """La fuente Inter está en assets/fonts/ (se carga desde styles.css). Aquí solo se precargan
    los dos pesos del primer pantallazo: texto (400) y títulos (700).
    La portada usa Schibsted Grotesk (un solo archivo con todos los pesos, en portada.css)."""
    if rel == "index.html":
        return f'<link rel="preload" href="{p}assets/fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin/>'
    return (f'<link rel="preload" href="{p}assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin/>\n'
            f'<link rel="preload" href="{p}assets/fonts/inter-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin/>')

COMUNAS = [
    ("las-condes", "Las Condes"), ("providencia", "Providencia"), ("nunoa", "Ñuñoa"),
    ("vitacura", "Vitacura"), ("lo-barnechea", "Lo Barnechea"), ("la-florida", "La Florida"),
    ("maipu", "Maipú"), ("santiago-centro", "Santiago Centro"), ("san-miguel", "San Miguel"),
]

ICON_WA = ('<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347z"/>'
           '<path d="M12 0C5.373 0 0 5.373 0 12c0 2.123.554 4.116 1.524 5.842L0 24l6.335-1.524A11.943 11.943 0 0012 24c6.627 0 12-5.373 12-12S18.627 0 12 0zm0 21.818a9.796 9.796 0 01-4.994-1.365l-.358-.212-3.76.904.921-3.665-.233-.376A9.797 9.797 0 012.182 12C2.182 6.57 6.57 2.182 12 2.182S21.818 6.57 21.818 12 17.43 21.818 12 21.818z"/></svg>')
# Calendario: el botón "Pedir visita" de la barra del celular
ICON_VISITA = ('<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
               'stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M8 3v4M16 3v4M3 10h18"/></svg>')
ICON_TEL = ('<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07 19.5 19.5 0 01-6-6 19.79 19.79 0 01-3.07-8.67A2 2 0 014.11 2h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L8.09 9.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/></svg>')

# Menú corto: las páginas de cada servicio y las comunas están en el pie.
# NAV es el de las páginas sin formulario (blog, legales, 404, gracias). La portada y las páginas
# con formulario (servicios y comunas) llevan anclas a sus propias secciones.
NAV = [("Cómo funciona", "index.html#proceso", None),
       ("Precio", "index.html#precio", None),
       ("Blog", "blog/index.html", "blog/")]
NAV_INICIO = [("Qué revisamos", "#servicios"), ("Caso real", "#caso"),
              ("Cómo funciona", "#proceso"), ("Preguntas", "#faq")]
NAV_CON_FORMULARIO = [("Qué revisamos", "#deteccion"), ("Cómo funciona", "#proceso"), ("Preguntas", "#faq")]


def prefix_for(rel):
    return "../" if "/" in rel else "./"


def header(rel, has_form):
    p = prefix_for(rel)
    links = []
    propias = NAV_INICIO if rel == "index.html" else NAV_CON_FORMULARIO if has_form else None
    if propias:
        links = [f'      <a class="site-header__nav-link" href="{h}">{t}</a>' for t, h in propias]
        links.append(f'      <a class="site-header__nav-link" href="{p}blog/index.html">Blog</a>')
    for label, href, match in ([] if propias else NAV):
        cur = match and (rel == match or (match.endswith("/") and rel.startswith(match)))
        # Las anclas del inicio (#proceso, #precio) existen también en las páginas con formulario
        en_pagina = href.startswith("index.html#") and (rel == "index.html" or has_form)
        target = href.replace("index.html#", "#") if en_pagina else p + href
        aria = ' aria-current="page"' if cur else ""
        links.append(f'      <a class="site-header__nav-link" href="{target}"{aria}>{label}</a>')
    # La portada lleva el encabezado blanco (portada.css), con el logo de letras oscuras
    logo = "logo-oscuro.png" if rel == "index.html" else "logo-sin-fondo.png"
    cta = "#formulario" if has_form else p + "index.html#formulario"
    return (f'<header class="site-header" data-header>\n'
            f'  <div class="site-header__inner container container--wide">\n'
            + (f'    <a class="site-header__logo" href="/" aria-label="Visión Inspección - Inicio">\n' if rel == "index.html"
               else f'    <a class="site-header__logo" href="{p}index.html">\n') +
            f'      <img alt="Visión Inspección" class="brand-logo" src="{p}assets/{logo}" width="216" height="40"/>\n'
            f'    </a>\n'
            f'    <nav class="site-header__nav" id="mobileNav" aria-label="Navegación principal">\n'
            + "\n".join(links) + "\n"
            f'    </nav>\n'
            f'    <div class="site-header__cta">\n'
            f'      <a class="btn btn--primary" href="{cta}">Pedir visita técnica</a>\n'
            f'    </div>\n'
            f'    <button class="site-header__toggle nav-toggle" type="button" aria-expanded="false" aria-label="Abrir menú">\n'
            f'      <span class="site-header__toggle-icon"></span>\n'
            f'    </button>\n'
            f'  </div>\n'
            f'</header>')


def footer(rel):
    p = prefix_for(rel)
    comunas = ", ".join(f'<a href="{p}comunas/{slug}.html">{name}</a>' for slug, name in COMUNAS)
    # La portada enlaza a "/"; las demás páginas, a index.html
    inicio = "/" if rel == "index.html" else f"{p}index.html"
    servicio = "Videoinspección de aguas lluvias"
    return f'''<footer class="site-footer">
  <div class="container container--wide">
    <div class="site-footer__grid">
      <div>
        <a href="{inicio}" aria-label="Inicio">
          <img alt="Visión Inspección" src="{p}assets/logo-sin-fondo.png" width="238" height="44" style="height: 44px; width: auto; max-width: 100%;"/>
        </a>
        <p class="site-footer__about">Videoinspección de aguas lluvias en Santiago, la V y la VI Región: bajadas, drenes, cámaras decantadoras y sumideros. Vemos el problema antes de romper.</p>
      </div>
      <div>
        <p class="site-footer__title">Servicios</p>
        <ul class="site-footer__list">
          <li><a href="{inicio}">{servicio}</a></li>
          <li><a href="{p}empresas.html">Edificios y condominios</a></li>
          <li><a href="{p}constructoras.html">Constructoras e inmobiliarias</a></li>
          <li><a href="{p}danos-por-temporal.html">Daños por temporal</a></li>
          <li><a href="{p}blog/index.html">Blog</a></li>
        </ul>
      </div>
      <div>
        <p class="site-footer__title">Cobertura</p>
        <ul class="site-footer__list">
          <li>Región Metropolitana</li>
          <li>V Región</li>
          <li>VI Región</li>
        </ul>
      </div>
      <div>
        <p class="site-footer__title">Contacto</p>
        <ul class="site-footer__list">
          <li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp {TEL_VISIBLE}</a></li>
          <li><a href="tel:{TEL}">Llamar {TEL_VISIBLE}</a></li>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        </ul>
      </div>
    </div>
    <p class="site-footer__comunas">Comunas: {comunas}</p>
    <p class="site-footer__legal">&copy; <span id="year">2026</span> Visión Inspección</p>
    <p class="site-footer__links"><a href="{p}privacidad.html">Política de privacidad</a><a href="{p}terminos.html">Términos y condiciones</a><button type="button" data-consent-open>Preferencias de cookies</button></p>
  </div>
</footer>'''


def contact_bits(msg, visita):
    """Botón flotante de WhatsApp (escritorio) y barra del celular: llamar o pedir la visita en el formulario."""
    return f'''<div class="floating-whatsapp">
  <button class="btn btn--primary floating-whatsapp__btn" type="button" data-whatsapp data-placement="floating" data-message="{msg}">
    {ICON_WA} Escribir por WhatsApp
  </button>
</div>

<nav class="sticky-mobile-bar" aria-label="Contacto rápido">
  <a href="tel:{TEL}" class="sticky-mobile-bar__btn sticky-mobile-bar__btn--call" data-call data-placement="sticky_bar">
    {ICON_TEL} Llamar
  </a>
  <a href="{visita}" class="sticky-mobile-bar__btn sticky-mobile-bar__btn--visita" data-placement="sticky_bar">
    {ICON_VISITA} Pedir visita
  </a>
</nav>'''


MSG_DEFAULT = "Hola, quiero pedir una visita técnica para revisar las aguas lluvias."
MSG = {
    "index.html": MSG_DEFAULT,
    "constructoras.html": "Hola, soy de una constructora o inmobiliaria y quiero pedir una visita técnica para revisar las aguas lluvias.",
    "danos-por-temporal.html": "Hola, tuvimos daños por lluvia y quiero pedir una visita técnica para revisar las aguas lluvias.",
    "empresas.html": "Hola, administro un edificio o condominio y quiero pedir una visita técnica para revisar las aguas lluvias.",
}


def read(rel):
    b = (ROOT / rel).read_bytes()
    return (b[3:] if b[:3] == b"\xef\xbb\xbf" else b).decode()


def write(rel, s):
    (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / rel).write_text(s, encoding="utf-8")


def apply_chrome(rel):
    """Encabezado, pie, botón flotante, barra móvil, fuentes y CSS iguales en una página."""
    s = read(rel)
    p = prefix_for(rel)
    has_form = 'id="formulario"' in s
    # la barra del navegador, del color de la cabecera
    barra = "#FFFFFF" if rel == "index.html" else "#0B1A2E"
    s = re.sub(r'<meta content="#[0-9A-Fa-f]{6}" name="theme-color"/>', f'<meta content="{barra}" name="theme-color"/>', s)
    # fuentes y hoja de estilos
    s = re.sub(r'\n?[ \t]*<link rel="preload" href="[^"]*assets/fonts/[^"]*"[^>]*>', '', s)
    s = re.sub(r'<link href="(?:\./|\.\./)?styles\.css(?:\?v=\d+)?" rel="stylesheet"/?>',
               fonts(p, rel) + f'\n<link href="{p}styles.css?v={CSS_VER}" rel="stylesheet"/>', s, count=1)
    s = re.sub(r'src="(\./|\.\./)?app\.js(\?v=\d+)?"', f'src="{p}app.js?v={JS_VER}"', s)
    # enlace para saltar al contenido (teclado y lectores de pantalla) y destino en <main>
    s = re.sub(r'\n?<a class="saltar"[^>]*>[^<]*</a>', '', s)
    s = re.sub(r'(<body[^>]*>)', r'\1\n<a class="saltar" href="#contenido">Saltar al contenido</a>', s, count=1)
    s = re.sub(r'<main(?![^>]*\bid=)', '<main id="contenido"', s, count=1)
    # encabezado y pie
    s, n1 = re.subn(r'(?s)<header class="site-header".*?</header>', lambda m: header(rel, has_form), s, count=1)
    s, n2 = re.subn(r'(?s)<footer[^>]*>.*?</footer>', lambda m: footer(rel), s, count=1)
    assert n1 == 1 and n2 == 1, (rel, n1, n2)
    # flotante y barra móvil: se quitan las versiones antiguas y se pone la estándar tras el pie
    s = re.sub(r'(?s)\n?<div class="floating-whatsapp".*?</button>\s*</div>', '', s)
    # la barra tiene enlaces (antes un botón): se quitan todas las copias, también las que quedaron repetidas
    s = re.sub(r'(?s)\n*<(?:div|nav) class="sticky-mobile-bar"[^>]*>.*?</(?:a|button)>\s*</(?:div|nav)>', '', s)
    msg = MSG.get(rel, MSG_DEFAULT)
    if rel.startswith("comunas/"):
        name = dict(COMUNAS)[pathlib.Path(rel).stem]
        msg = f"Hola, quiero pedir una visita técnica para revisar las aguas lluvias en {name}."
    visita = "#formulario" if 'id="formulario"' in s else f"{p}index.html#formulario"
    s = s.replace("</footer>", "</footer>\n\n" + contact_bits(msg, visita), 1)
    # sin líneas en blanco acumuladas entre la barra móvil y lo que sigue (antes crecían en cada ejecución)
    s = re.sub(r'(?s)(<nav class="sticky-mobile-bar"[^>]*>.*?</(?:a|button)>\s*</nav>)\s*', lambda m: m.group(1) + "\n\n", s, count=1)
    # esquema de aguas lluvias y datos del equipo: la misma versión en todas las páginas
    s = re.sub(r'(?s)(<figure class="esquema"[^>]*>\s*)<svg\b.*?</svg>', lambda m: m.group(1) + ESQUEMA_SVG, s)
    s = re.sub(r'(?s)<ul class="ed-hero__datos".*?</ul>', lambda m: HERO_DATOS, s)
    s = sync_faq_schema(s)
    write(rel, s)


def sync_faq_schema(s):
    """El JSON-LD de preguntas frecuentes se arma con las preguntas que se ven en la página."""
    items = []
    for m in re.finditer(r'(?s)<details class="(?:faq__item|article-faq)"[^>]*>\s*<summary[^>]*>(.*?)</summary>\s*'
                         r'<div class="(?:faq__content|article-faq__body)">(.*?)</div>\s*</details>', s):
        q = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1)))).strip()
        a = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
        a = re.sub(r"\s+([.,;:])", r"\1", a)
        items.append((q, a))

    def repl(m):
        body = m.group(1).strip()
        if body != "<!--FAQ_SCHEMA-->":
            try:
                if json.loads(body).get("@type") != "FAQPage":
                    return m.group(0)
            except ValueError:
                return m.group(0)
        if not items:
            return ""
        data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, indent=2) + '</script>'
    return re.sub(r'(?s)<script type="application/ld\+json">(.*?)</script>', repl, s)


# ----------------------------------------------------------------------------------------
# Páginas generadas: empresas, comunas y 404
# ----------------------------------------------------------------------------------------
def _esquema_svg():
    """Esquema de un sistema de aguas lluvias. Se inserta en cada <figure class="esquema">."""
    lluvia = "".join(f"M{x} {y}l-6 12" for x, y in
                     [(40, 2), (84, 6), (128, 0), (166, 8), (262, 4), (306, 0), (350, 6), (394, 2), (438, 8)])
    pisos = "".join(f"M70 {y}H230" for y in range(60, 330, 30))
    ventanas = "".join(f"M{x} {y + 10}h18v9h-18z" for y in range(30, 300, 30) for x in (86, 121, 156, 191))
    ventanas += "M86 310h18v9h-18zM191 310h18v9h-18zM136 306h28v24h-28z"
    abrazaderas = "".join(f"M240 {y}h12" for y in (72, 132, 192, 252))
    tierra_x = list(range(8, 233, 14)) + [284, 298] + list(range(372, 403, 14)) + list(range(446, 477, 14))
    tierra = "".join(f"M{x} 331l-6 8" for x in tierra_x)

    def num(n, x, y, r=10):
        return f'<g class="e-num"><circle cx="{x}" cy="{y}" r="{r}"/><text x="{x}" y="{y}">{n}</text></g>'

    items = [("Embudo y canaleta", 12, 432), ("Bajada", 12, 454), ("Registro", 12, 476),
             ("Cámara decantadora", 250, 432), ("Dren", 250, 454), ("Sumidero", 250, 476)]
    leyenda = "".join(num(i, x + 9, y - 4.5, 9) + f'<text x="{x + 26}" y="{y}">{t}</text>'
                      for i, (t, x, y) in enumerate(items, 1))
    return ('<svg class="esquema__svg" viewBox="0 0 480 488" role="img" aria-labelledby="esquemaT esquemaD">'
            '<title id="esquemaT">Esquema de un sistema de aguas lluvias</title>'
            '<desc id="esquemaD">Edificio con embudo en la cubierta, bajada con registro, cámara decantadora, dren y sumidero. '
            'El punto representa la cámara que recorre la bajada; la marca a 14 m señala una unión abierta.</desc>'
            '<defs>'
            '<pattern id="eGrava" width="8" height="8" patternUnits="userSpaceOnUse"><rect class="e-fondo" width="8" height="8"/>'
            '<circle class="e-relleno" cx="2" cy="2" r="1.1"/><circle class="e-relleno" cx="6" cy="6" r="1.1"/></pattern>'
            '<pattern id="eSedimento" width="5" height="5" patternUnits="userSpaceOnUse">'
            '<circle class="e-relleno" cx="2.5" cy="2.5" r="1"/></pattern>'
            '</defs>'
            f'<path class="e-lluvia" d="{lluvia}"/>'
            '<rect class="e-edificio" x="70" y="30" width="160" height="300"/>'
            f'<path class="e-pisos" d="{pisos}"/>'
            f'<path class="e-ventanas" d="{ventanas}"/>'
            '<path class="e-cubierta" d="M64 30H236"/>'
            f'<path class="e-tierra" d="{tierra}"/>'
            '<path class="e-suelo" d="M0 330H480"/>'
            # recorrido del agua: embudo, bajada, pie de bajada y cámara decantadora
            '<path class="e-agua" d="M222 33V40H246V316Q246 346 276 346H300"/>'
            '<path class="e-pieza" d="M213 24h18l-6 9h-6z"/>'
            f'<path class="e-abrazadera" d="{abrazaderas}"/>'
            '<rect class="e-pieza" x="240" y="290" width="12" height="16" rx="1"/>'
            '<path class="e-escala" d="M256 40h7M256 140h7M256 240h7"/>'
            '<text class="e-escala-txt" x="267" y="44">0 m</text>'
            '<text class="e-escala-txt" x="267" y="144">10 m</text>'
            '<text class="e-escala-txt" x="267" y="244">20 m</text>'
            # hallazgo: unión abierta a 14 m del embudo (10 px por metro desde y=40)
            '<g class="e-hallazgo"><path d="M237 180h18M257 180h39"/><text x="300" y="184">Unión abierta a 14 m</text></g>'
            '<g class="e-cam"><circle class="e-cam__halo" cx="246" cy="150" r="11"/>'
            '<circle class="e-cam__ojo" cx="246" cy="150" r="4.5"/></g>'
            # cámara decantadora con sedimento
            '<rect class="e-pieza" x="300" y="336" width="54" height="58" rx="1"/>'
            '<rect class="e-sedimento" x="301.5" y="377" width="51" height="15.5"/>'
            '<path class="e-agua" d="M354 353H368"/>'
            # dren en zanja de grava
            '<rect class="e-zanja" x="366" y="340" width="108" height="26"/>'
            '<path class="e-agua e-agua--dren" d="M368 353H472"/>'
            # sumidero
            '<path class="e-agua" d="M420 333V340"/>'
            '<rect class="e-pieza" x="406" y="325" width="28" height="8" rx="1"/>'
            '<path class="e-rejilla" d="M412 325v8M418 325v8M424 325v8M430 325v8"/>'
            + num(1, 196, 18) + num(2, 284, 100) + num(3, 276, 298)
            + num(4, 286, 382) + num(5, 420, 386) + num(6, 420, 306)
            + '<g class="e-leyenda">' + leyenda + '</g>'
            '</svg>')


ESQUEMA_SVG = _esquema_svg()

# Equipo y respaldo, al pie del inicio de la portada y de las páginas de servicio
HERO_DATOS = ('<ul class="ed-hero__datos">\n'
              + "".join(f'      <li>{x}</li>\n' for x in ("12 años en construcción",
                                                         "Cámara HD 1080p con 30 m de cable",
                                                         "Informe elaborado por un ingeniero en construcción",
                                                         "Región Metropolitana, V y VI Región"))
              + '    </ul>')


def esquema_figure(caption):
    return (f'<figure class="esquema">\n          {ESQUEMA_SVG}\n'
            f'          <figcaption>{caption}</figcaption>\n        </figure>')


def visor(caption):
    """Inicio de todas las páginas de venta: el esquema dentro del visor de la cámara.
    La barra y el pie del visor son decorativos (aria-hidden); el esquema tiene su título y descripción."""
    return (f'<div class="ed-hero__visual ed-hero__visual--visor">\n'
            f'      <div class="ed-hud">\n'
            f'        <div class="ed-hud__bar" aria-hidden="true">\n'
            f'          <span class="ed-hud__rec"><span class="ed-hud__dot"></span>REC · CAM_01</span>\n'
            f'          <span>HD 1080p · <span class="ed-hud__depth">14.2 m</span></span>\n'
            f'        </div>\n'
            f'        <div class="ed-hud__visor">\n'
            f'          <div class="ed-hud__scanline" aria-hidden="true"></div>\n'
            f'        {esquema_figure(caption)}\n'
            f'        </div>\n'
            f'        <div class="ed-hud__footer" aria-hidden="true">\n'
            f'          <span>Tecnología de videoinspección de empuje</span>\n'
            f'          <span class="ed-hud__badge">30 m de cable</span>\n'
            f'        </div>\n'
            f'      </div>\n'
            f'    </div>')


def faq_html(items):
    return "\n".join(
        f'''      <details class="faq__item">
        <summary class="faq__summary">{q}</summary>
        <div class="faq__content">{a}</div>
      </details>''' for q, a in items)


def faq_schema(items):
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
        for q, a in items]}, ensure_ascii=False, indent=2)


# Un solo negocio en todo el sitio: la portada lo describe completo (index.html) y las demás
# páginas lo citan con el mismo @id, para que Google entienda que es la misma empresa.
NEGOCIO_ID = "https://visioninspeccion.cl/#negocio"
DESC_SERVICIO = "Videoinspección de sistemas de aguas lluvias: bajadas, drenes, cámaras decantadoras y sumideros. Informe técnico con fotos y video."


def proveedor():
    return {"@type": "LocalBusiness", "@id": NEGOCIO_ID, "name": "Visión Inspección",
            "url": "https://visioninspeccion.cl/", "telephone": TEL, "email": EMAIL,
            "image": "https://visioninspeccion.cl/assets/logo-con-foto.png", "priceRange": "$$",
            "address": {"@type": "PostalAddress", "addressLocality": "Santiago",
                        "addressRegion": "Región Metropolitana", "addressCountry": "CL"}}


def business_schema(area, nombre="Videoinspección de aguas lluvias", url="https://visioninspeccion.cl/"):
    """Páginas de servicio y de comuna: el servicio, dónde se presta y quién lo presta."""
    return json.dumps({
        "@context": "https://schema.org", "@type": "Service", "name": nombre,
        "serviceType": "Videoinspección de aguas lluvias", "url": url,
        "description": DESC_SERVICIO, "areaServed": area, "provider": proveedor(),
        "offers": {"@type": "Offer", "name": "Visita técnica", "price": "35000", "priceCurrency": "CLP",
                   "description": "Se descuenta completo del valor de la inspección si la contrata."},
        }, ensure_ascii=False, indent=2)


def form_section(heading, sub=None, p="./", preset=None):
    """El mismo formulario por pasos del inicio. preset: opciones ya elegidas, p. ej. {"recinto": "Edificio o condominio"}."""
    idx = read("index.html")
    m = re.search(r'(?s)<section class="section[^"]*" id="formulario".*?</section>', idx)
    sec = m.group(0).replace('href="./', f'href="{p}')
    sec = re.sub(r'(<h2[^>]*>)[^<]*(</h2>)', lambda m: m.group(1) + heading + m.group(2), sec, count=1)
    if sub:
        sec = re.sub(r'(<h2[^>]*>.*?</h2>\s*<p[^>]*>)[^<]*(</p>)', lambda m: m.group(1) + sub + m.group(2), sec, count=1, flags=re.S)
    attrs = "".join(f' data-preset-{k}="{html.escape(v, quote=True)}"' for k, v in (preset or {}).items())
    sec = sec.replace('<form id="leadForm"', '<form id="leadForm"' + attrs, 1)
    return sec


COMMON_FAQ = [
    ("¿Qué incluye la inspección?", "Recorrido con cámara de las bajadas, drenes o tramos acordados, video completo, fotos de cada hallazgo, en qué tramo y a cuántos metros está cada problema, y la recomendación. Todo va en un informe elaborado por un ingeniero en construcción."),
    ("¿Cuándo conviene revisar?", "Lo ideal es en primavera o verano, con tiempo para limpiar o reparar antes de las lluvias. También después de un temporal, si aparecieron filtraciones o anegamientos."),
    ("¿Pueden indicar dónde está el problema?", "Indicamos en qué tramo está y a cuántos metros del punto de acceso, según las marcas del cable. Con eso la reparación se hace solo en esa zona."),
    ("¿Cuánto cuesta la visita técnica?", "$35.000, y se descuenta completo del valor de la inspección si la contrata. En la visita, un ingeniero en construcción revisa el caso en terreno y, con lo que ve, le entregamos el valor de la inspección."),
    ("¿Me pueden dar un valor por WhatsApp?", "No. El valor de la inspección depende de los accesos, de los metros por recorrer y del estado de la red, y eso se ve en terreno; por eso partimos con la visita técnica. Si quiere, envíenos por WhatsApp fotos o un video corto de la mancha, el embudo, la bajada o el sumidero, e intentaremos orientarle sobre qué revisar."),
    ("¿Qué necesitan para la visita?", "Acceso a la cubierta, los embudos, los registros, los sumideros o las cámaras que haya que revisar, y coordinación con la conserjería si es un edificio."),
    ("¿Qué documento emiten?", "Por ahora emitimos boleta de honorarios."),
    ("¿En qué comunas trabajan?", "En toda la Región Metropolitana, la V Región y la VI Región. Escríbanos su comuna y confirmamos disponibilidad."),
    ("¿Qué sistemas revisan?", "Por ahora, solo sistemas de aguas lluvias: canaletas y embudos, bajadas, cámaras decantadoras, drenes, sumideros y las tuberías que los conectan. Si su caso es de otro tipo, se lo decimos antes de agendar."),
]


def items_html(items):
    return "\n".join(f"""      <div class="ed-item">
        <h3>{t}</h3>
        <p>{x}</p>
      </div>""" for t, x in items)


def recorrido_html(items):
    """Qué revisamos, de arriba abajo: una tubería al costado por la que baja la cámara al avanzar la página (app.js)."""
    lis = "\n".join(f"""          <li class="ed-recorrido__punto">
            <span class="ed-recorrido__nodo" aria-hidden="true"></span>
            <h3>{t}</h3>
            <p>{x}</p>
          </li>""" for t, x in items)
    return f"""      <div class="ed-recorrido" data-recorrido>
        <span class="ed-recorrido__cam" aria-hidden="true"></span>
        <ol class="ed-recorrido__lista">
{lis}
        </ol>
      </div>"""


# Dibujos de "Qué recibe", con el mismo trazo del esquema del inicio. Se animan una vez al aparecer
# (app.js agrega .is-vivo a la lista y .is-visto a cada columna); sin JavaScript o con movimiento
# reducido se ven completos y quietos. Cada dibujo aparece una sola vez por página (ids únicos).
DIBUJOS = {
    # La cámara avanza por la tubería con su cable y encuentra una fisura
    "camara": """<svg class="dibujo dibujo--camara" viewBox="0 0 240 150" aria-hidden="true" focusable="false"><defs><linearGradient id="dLuzCamara"><stop offset="0" class="d-luz-ini"/><stop offset="1" class="d-luz-fin"/></linearGradient></defs><rect class="d-tubo" x="0" y="36" width="240" height="78"/><rect class="d-agua-capa" x="0" y="104" width="240" height="10"/><path class="d-agua-fina" d="M0 104H240"/><path class="d-trazo" d="M0 36H240M0 114H240"/><path class="d-tenue" d="M76 29v7M76 114v7M156 29v7M156 114v7"/><path class="d-cable" d="M0 75H136"/><g class="d-cam"><path class="d-luz" fill="url(#dLuzCamara)" d="M172 70L206 37H238V113H206L172 80Z"/><rect class="d-cuerpo" x="136" y="66" width="34" height="18" rx="9"/><circle class="d-lente" cx="162" cy="75" r="6.5"/><circle class="d-ojo" cx="162" cy="75" r="3.2"/></g><path class="d-fisura" pathLength="1" d="M209 36l2 8 4-3 2 9"/><circle class="d-pulso" cx="213" cy="46" r="12"/></svg>""",
    # La pantalla en terreno: el interior de la tubería y el video que se graba
    "pantalla": """<svg class="dibujo dibujo--pantalla" viewBox="0 0 240 150" aria-hidden="true" focusable="false"><rect class="d-pantalla" x="34" y="10" width="172" height="108" rx="4"/><path class="d-agua-sup" d="M86 82L112.7 63.1H127.3L154 82Z"/><circle class="d-anillo d-i1" cx="120" cy="58" r="42"/><circle class="d-anillo d-i2" cx="120" cy="58" r="28"/><circle class="d-anillo d-i3" cx="120" cy="58" r="17"/><circle class="d-anillo d-i4" cx="120" cy="58" r="9"/><circle class="d-hueco" cx="120" cy="58" r="4.5"/><circle class="d-rec" cx="48" cy="24" r="3.5"/><path class="d-tenue" d="M48 108H192"/><path class="d-progreso" d="M48 108H150"/><path class="d-trazo" d="M120 118v12M98 132h44"/></svg>""",
    # El informe: líneas, una foto, la firma y el visto bueno
    "informe": """<svg class="dibujo dibujo--informe" viewBox="0 0 240 150" aria-hidden="true" focusable="false"><rect class="d-hoja" x="68" y="8" width="104" height="134" rx="3"/><path class="d-titulo d-linea d-i1" pathLength="1" d="M82 24H134"/><g class="d-foto-g"><rect class="d-foto" x="82" y="34" width="38" height="26" rx="1.5"/><circle class="d-anillo-mini" cx="101" cy="47" r="8.5"/><circle class="d-anillo-mini" cx="101" cy="47" r="3.5"/></g><path class="d-tenue d-linea d-i2" pathLength="1" d="M128 38H158"/><path class="d-tenue d-linea d-i3" pathLength="1" d="M128 46H152"/><path class="d-tenue d-linea d-i4" pathLength="1" d="M128 54H156"/><path class="d-tenue d-linea d-i5" pathLength="1" d="M82 72H158"/><path class="d-tenue d-linea d-i6" pathLength="1" d="M82 80H150"/><path class="d-tenue d-linea d-i7" pathLength="1" d="M82 88H156"/><path class="d-tenue d-linea d-i8" pathLength="1" d="M82 96H136"/><path class="d-firma d-linea d-i9" pathLength="1" d="M82 124c4-9 8 4 12-3s6-6 10-1 4 3 8-3"/><path class="d-sello d-linea d-i10" pathLength="1" d="M158 121a10 10 0 1 1-20 0a10 10 0 1 1 20 0"/><path class="d-visto d-linea d-i11" pathLength="1" d="M143.5 121l4 4 6.5-7.5"/></svg>""",
    # Una foto y el estado de cada tramo; el del medio tiene un hallazgo
    "fotos": """<svg class="dibujo dibujo--fotos" viewBox="0 0 240 150" aria-hidden="true" focusable="false"><g class="d-fila d-i1"><rect class="d-foto" x="30" y="14" width="48" height="32" rx="1.5"/><circle class="d-anillo-mini" cx="54" cy="30" r="10"/><circle class="d-anillo-mini" cx="54" cy="30" r="4"/><path class="d-titulo" d="M90 23H148"/><path class="d-tenue" d="M90 36H180"/><circle class="d-estado" cx="204" cy="30" r="5"/></g><g class="d-fila d-i2"><rect class="d-foto" x="30" y="59" width="48" height="32" rx="1.5"/><circle class="d-anillo-mini" cx="54" cy="75" r="10"/><circle class="d-anillo-mini" cx="54" cy="75" r="4"/><path class="d-titulo" d="M90 68H140"/><path class="d-tenue" d="M90 81H176"/><circle class="d-estado d-estado--hallazgo" cx="204" cy="75" r="5"/></g><g class="d-fila d-i3"><rect class="d-foto" x="30" y="104" width="48" height="32" rx="1.5"/><circle class="d-anillo-mini" cx="54" cy="120" r="10"/><circle class="d-anillo-mini" cx="54" cy="120" r="4"/><path class="d-titulo" d="M90 113H152"/><path class="d-tenue" d="M90 126H170"/><circle class="d-estado" cx="204" cy="120" r="5"/></g><circle class="d-pulso" cx="204" cy="75" r="10"/></svg>""",
    # Qué hacer primero: tres prioridades ordenadas
    "prioridades": """<svg class="dibujo dibujo--prioridades" viewBox="0 0 240 150" aria-hidden="true" focusable="false"><g class="d-num"><circle cx="46" cy="36" r="10"/><text x="46" y="36">1</text></g><rect class="d-pista" x="68" y="31" width="140" height="10" rx="5"/><rect class="d-barra d-barra--1 d-i1" x="68" y="31" width="140" height="10" rx="5"/><g class="d-num"><circle cx="46" cy="75" r="10"/><text x="46" y="75">2</text></g><rect class="d-pista" x="68" y="70" width="140" height="10" rx="5"/><rect class="d-barra d-barra--2 d-i2" x="68" y="70" width="94" height="10" rx="5"/><g class="d-num"><circle cx="46" cy="114" r="10"/><text x="46" y="114">3</text></g><rect class="d-pista" x="68" y="109" width="140" height="10" rx="5"/><rect class="d-barra d-barra--3 d-i3" x="68" y="109" width="52" height="10" rx="5"/></svg>""",
    # La cámara se detiene en el hallazgo y la marca baja a la escala de metros
    "ubicacion": """<svg class="dibujo dibujo--ubicacion" viewBox="0 0 240 150" aria-hidden="true" focusable="false"><rect class="d-tubo" x="0" y="30" width="240" height="44"/><rect class="d-agua-capa" x="0" y="67" width="240" height="7"/><path class="d-agua-fina" d="M0 67H240"/><path class="d-trazo" d="M0 30H240M0 74H240"/><path class="d-tenue" d="M20 104H220M20 99v10M86.7 99v10M153.3 99v10M220 99v10"/><text class="d-txt" x="20" y="126">0 m</text><text class="d-txt" x="86.7" y="126">10 m</text><text class="d-txt" x="153.3" y="126">20 m</text><text class="d-txt" x="220" y="126">30 m</text><path class="d-cable" d="M0 52H119"/><g class="d-cam"><circle class="d-halo" cx="128" cy="52" r="9"/><circle class="d-ojo" cx="128" cy="52" r="3.5"/></g><path class="d-fisura" pathLength="1" d="M124 30l2 7 4-3 2 8"/><path class="d-marca" pathLength="1" d="M128 77V95"/><path class="d-punta" d="M128 101l-5-7h10z"/><circle class="d-pulso" cx="128" cy="40" r="11"/></svg>""",
}

# Qué dibujo va con cada cosa que se entrega
RECIBE_DIBUJO = {
    "Inspección con cámara": "camara",
    "Video del recorrido": "pantalla",
    "Video HD del recorrido": "pantalla",
    "Informe elaborado por un ingeniero": "informe",
    "Informe técnico": "informe",
    "Fotos y estado de cada tramo": "fotos",
    "Prioridades para la mantención": "prioridades",
    "Ubicación por tramo": "ubicacion",
}


def recibe_section(sid, title, sub, items):
    """Qué recibe: el título arriba y tres columnas, cada una con su dibujo."""
    cols = "\n".join(f"""      <li class="ed-recibe__item">
        <div class="ed-recibe__dibujo">{DIBUJOS[RECIBE_DIBUJO[t]]}</div>
        <h3>{t}</h3>
        <p>{x}</p>
      </li>""" for t, x in items)
    sub_html = f"\n      <p>{sub}</p>" if sub else ""
    return f"""<section class="ed-sec ed-recibe-sec" id="{sid}" aria-labelledby="{sid}-t">
  <div class="ed-wrap">
    <div class="ed-sec__head ed-recibe__head">
      <h2 id="{sid}-t">{title}</h2>{sub_html}
    </div>
    <ul class="ed-recibe" data-recibe>
{cols}
    </ul>
  </div>
</section>"""


VISITA_PRECIO = '<p class="ed-pasos__precio"><strong>$35.000</strong>, que se descuenta completo del valor de la inspección si la contrata.</p>'

# El informe no incluye reparar en el momento; la cotización de reparación va solo si la piden
REPARACION = ("No reparamos durante la inspección, para que el diagnóstico sea independiente; si lo pide, junto al informe "
              "le enviamos una cotización para reparar lo encontrado.")

# Por qué no hay valores por WhatsApp, bajo los pasos de las páginas de servicio y comuna
NOTA_VALOR = ('El valor de la inspección depende de los accesos, de los metros de bajadas y drenes por recorrer y del estado de la red, '
              'y eso se ve en terreno: por eso no lo damos por WhatsApp ni con fotos. El informe y el video se los enviamos cuando '
              'terminamos de revisar las imágenes, y las fechas se coordinan con usted. Más detalle en '
              '<a href="{p}blog/cuanto-cuesta-videoinspeccion-tuberias.html">qué determina el valor de la inspección</a>.')


def pasos_html(items):
    """Pasos del servicio. El primero es siempre la visita técnica, con su precio en una línea."""
    lis = []
    for i, (t, x) in enumerate(items):
        ident, precio = (' id="precio"', f"\n          {VISITA_PRECIO}") if i == 0 else ("", "")
        lis.append(f"""        <li{ident}>
          <h3>{t}</h3>{precio}
          <p>{x}</p>
        </li>""")
    return '      <ol class="ed-pasos">\n' + "\n".join(lis) + '\n      </ol>'


def ed_section(sid, title, sub, body, extra_class=""):
    """Sección editorial: título a la izquierda, contenido a la derecha."""
    cls = "ed-sec" + (f" {extra_class}" if extra_class else "")
    sub_html = f"\n      <p>{sub}</p>" if sub else ""
    return f"""<section class="{cls}" id="{sid}" aria-labelledby="{sid}-t">
  <div class="ed-wrap ed-sec__grid">
    <div class="ed-sec__head">
      <h2 id="{sid}-t">{title}</h2>{sub_html}
    </div>
    <div class="ed-sec__body">
{body}
    </div>
  </div>
</section>"""


# Después del inicio oscuro las secciones alternan turquesa, blanco y oscuro, sin repetir color seguido.
# Qué revisamos va en turquesa, Qué recibe en oscuro (sus dibujos son claros) y las preguntas en blanco;
# las del medio toman el siguiente color del ciclo que no choque con sus vecinas. El pie es oscuro.
COLOR_FIJO = {"deteccion": "banda", "servicio": "oscuro", "faq": "blanco"}
CICLO = ("blanco", "banda", "oscuro")


def colores(ids):
    out, prev, k = [], "oscuro", 0
    for n, sid in enumerate(ids):
        if sid in COLOR_FIJO:
            c = COLOR_FIJO[sid]
        else:
            sig = COLOR_FIJO.get(ids[n + 1]) if n + 1 < len(ids) else "oscuro"
            while CICLO[k % 3] in (prev, sig):
                k += 1
            c = CICLO[k % 3]
            k += 1
        assert c != prev, ("dos secciones seguidas del mismo color", ids)
        out.append(c)
        prev = c
    assert out[-1] != "oscuro", ("la última sección quedaría igual que el pie", ids)
    return out


def banda(sec, tema):
    """Pone la clase de color (ed-sec--banda, --blanco u --oscuro) en la sección."""
    def poner(m):
        clases = [c for c in m.group(1).split() if not c.startswith("ed-sec--")]
        clases.insert(1, f"ed-sec--{tema}")
        return f'<section class="{" ".join(clases)}"'
    return re.sub(r'<section class="([^"]*)"', poner, sec, count=1)


def nota(x):
    return f'\n      <p class="ed-sec__nota">{x}</p>' if x else ""


def landing(rel, d):
    """Páginas de servicio y de comuna, con el diseño editorial de la portada."""
    p = prefix_for(rel)
    url = "https://visioninspeccion.cl/" + rel
    faq = d["faq"]
    h1 = (d.get("h1_full") or f'{d["h1"]} {d["h1_accent"]}').rstrip(".")
    lead = "\n      ".join(f'<p class="ed-hero__lead">{x}</p>' for x in d["hero_desc"])
    intro = f'      <p class="ed-sec__intro">{d["intro"]}</p>\n' if d.get("intro") else ""
    extra = "\n\n".join(ed_section(x["id"], x["title"], x.get("sub"), items_html(x["items"]) + nota(x.get("nota")))
                        for x in d.get("extra", []))
    schema = d.get("schema") or business_schema(d["area"], d.get("servicio", "Videoinspección de aguas lluvias"), url)
    secciones = [
        ed_section("deteccion", d["revisamos_titulo"], d.get("revisamos_sub"),
                   intro + (recorrido_html if d.get("recorrido") else items_html)(d["revisamos"]) + nota(d.get("nota_revisamos"))),
        recibe_section("servicio", d.get("recibe_titulo", "Qué recibe"), d.get("recibe_sub", "Lo mismo en cada inspección."), d["recibe"]),
        extra,
        ed_section("proceso", d.get("pasos_titulo", "Cómo trabajamos"), d.get("pasos_sub", "Del primer mensaje al informe."),
                   pasos_html(d["pasos"]) + nota(d.get("nota_pasos", NOTA_VALOR.format(p=p)))),
        form_section(d["form_h"], None, p, d.get("preset")),
        ed_section("faq", d.get("faq_titulo", "Preguntas frecuentes"),
                   f'Más respuestas en nuestras <a href="{p}blog/index.html">guías de aguas lluvias</a>.', faq_html(faq), "ed-faq"),
    ]
    bloques = [x for x in secciones if x]
    ids = [re.search(r'<section[^>]* id="([^"]+)"', x).group(1) for x in bloques]
    cuerpo = "\n\n".join(banda(x, c) for x, c in zip(bloques, colores(ids)))
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8"/>
  <meta content="width=device-width,initial-scale=1" name="viewport"/>
  <title>{d["title"]}</title>
  <meta name="description" content="{d["meta"]}"/>
  <meta content="index,follow" name="robots"/>
  <link href="{url}" rel="canonical"/>
  <link rel="alternate" hreflang="es-cl" href="{url}" />
  <meta content="website" property="og:type"/>
  <meta content="{d.get("og_title", d["title"])}" property="og:title"/>
  <meta content="{d.get("og_desc", d["meta"])}" property="og:description"/>
  <meta content="{url}" property="og:url"/>
  <meta content="{OG_IMG}" property="og:image"/>
  <meta content="1200" property="og:image:width"/>
  <meta content="630" property="og:image:height"/>
  <meta content="summary_large_image" name="twitter:card"/>
  <meta content="#0B1A2E" name="theme-color"/>
  <link href="{p}assets/solo-icono.png" rel="icon" type="image/png"/>
  <link href="{p}assets/solo-icono.png" rel="apple-touch-icon"/>
  <link href="{p}styles.css?v={CSS_VER}" rel="stylesheet"/>
  <script type="application/ld+json">{schema}</script>
  <script type="application/ld+json">{faq_schema(faq)}</script>
</head>
<body>

<header class="site-header" data-header></header>

<main>

<section class="ed-hero" id="top" aria-labelledby="heroHeading">
  <div class="ed-wrap ed-hero__grid">
    <div class="ed-hero__text">
      <h1 class="ed-hero__title" id="heroHeading">{h1}</h1>
      {lead}
      <div class="ed-hero__actions">
        <a class="ed-btn ed-btn--primary" href="#formulario">Pedir visita técnica</a>
        <a class="ed-btn ed-btn--line" href="tel:{TEL}" data-call data-placement="hero">Llamar al {TEL_VISIBLE}</a>
      </div>
      <p class="ed-hero__note"><strong>Visita técnica: $35.000</strong>, que se descuenta completo del valor de la inspección si la contrata.</p>
    </div>
    {visor(d["caption"])}
  </div>
  <div class="ed-wrap">
    {HERO_DATOS}
  </div>
</section>

{cuerpo}

</main>

<footer></footer>

<script src="{p}app.js?v={JS_VER}"></script>
</body>
</html>
"""


EMPRESAS = dict(
    title="Aguas lluvias en edificios y condominios | Visión Inspección",
    meta="Videoinspección de bajadas de aguas lluvias, drenes, cámaras decantadoras y sumideros en edificios y condominios. Informe con fotos y video para el comité o la asamblea.",
    area="Región Metropolitana, V Región y VI Región, Chile",
    tag="Para administradores de edificios y condominios",
    h1="Aguas lluvias revisadas por dentro", h1_accent="para edificios y condominios.",
    hero_desc=["Revisamos con cámara las bajadas, los drenes, las cámaras decantadoras y los sumideros del edificio. Le entregamos un informe con fotos y video que puede presentar al comité o a la asamblea."],
    caption="Esquema de un sistema de aguas lluvias: los puntos que revisamos en un edificio.",
    msg=MSG["empresas.html"],
    revisamos_titulo="Qué revisamos en un edificio",
    recorrido=True,
    revisamos_sub="Los puntos donde suelen empezar los problemas con la lluvia.",
    revisamos=[("Cubiertas y terrazas", "Embudos y canaletas obstruidos que hacen que el agua se acumule y busque otro camino."),
               ("Bajadas", "Obstrucciones, uniones abiertas y fisuras en bajadas exteriores o embutidas en muros y shafts."),
               ("Pie de bajada y registros", "Codos quebrados y sedimento acumulado donde la bajada cambia de dirección."),
               ("Estacionamientos y rampas", "Sumideros y canales de rejilla obstruidos que dejan entrar agua a los subterráneos."),
               ("Drenes y muros de contención", "Drenes con sedimento o aplastados que dejan humedad en los muros del subterráneo."),
               ("Cámaras decantadoras", "Nivel de sedimento y estado de las tuberías que entran y salen.")],
    recibe=[("Inspección con cámara", "Recorremos bajadas y drenes por dentro desde embudos, registros, sumideros o cámaras, sin picar."),
            ("Informe elaborado por un ingeniero", "Fotos y video de cada tramo, a cuántos metros del acceso está cada problema y qué se recomienda. Sirve para el comité o la asamblea."),
            ("Prioridades para la mantención", "Qué conviene limpiar o reparar primero y qué puede esperar, para llegar al invierno con el sistema revisado.")],
    pasos=[("Visita técnica", "Un ingeniero en construcción revisa en terreno el caso y los accesos, coordinado con la administración o la conserjería, y evalúa si la cámara puede entrar o si antes hay que sacar sedimento. Con lo que ve, le entregamos el valor de la inspección; si no es viable, se lo decimos."),
           ("Inspeccionamos", "Entramos con la cámara y recorremos los tramos acordados. Usted puede ver la pantalla en terreno."),
           ("Informamos", "Le enviamos el informe con fotos, el video del recorrido y las recomendaciones. " + REPARACION)],
    faq=[("¿Sirve el informe para la asamblea?", "Sí. Incluye fotos, video y la ubicación de cada hallazgo por tramo, para que el comité decida con evidencia."),
         ("¿Pueden saber si una filtración viene de una bajada común o de una terraza?", "En muchos casos sí: recorremos la bajada y la conexión del embudo de la terraza, y vemos en qué tramo está el daño. Queda en el informe para conversarlo con la administración."),
         ("¿Tienen una lista para revisar el edificio antes del invierno?", 'Sí. Descargue la <a href="./assets/lista-revision-aguas-lluvias.pdf" download>lista de revisión para administradores</a> (PDF de 2 páginas) y úsela para recorrer cubiertas, bajadas, estacionamientos y drenes con el personal del edificio.')] + COMMON_FAQ,
    form_h="Pida su visita técnica",
    preset={"recinto": "Edificio o condominio"},
)


DANOS = dict(
    title="Daños por lluvia: revisión con cámara | Visión Inspección",
    meta="Después de un temporal, revisamos con cámara bajadas, drenes y sumideros para ver en qué punto falló el sistema. Informe con fotos, video y ubicación por tramo.",
    area="Región Metropolitana, V Región y VI Región, Chile",
    tag="Para administraciones, comités y empresas",
    h1="Después de un temporal,", h1_accent="vea en qué punto falló el sistema.",
    hero_desc=["Revisamos con cámara bajadas, drenes y sumideros para encontrar el tramo donde empezó el problema. El informe trae fotos, video y la ubicación de cada hallazgo, elaborado por un ingeniero en construcción, para decidir qué reparar."],
    caption="Esquema de un sistema de aguas lluvias: los puntos que revisamos después de un temporal.",
    revisamos_titulo="Dónde suele empezar el daño",
    recorrido=True,
    revisamos_sub="Lo que más vemos cuando el agua de una lluvia fuerte termina dentro del edificio.",
    revisamos=[("Filtraciones en el último piso", "Embudos obstruidos, canaletas que rebalsan o uniones de bajada abiertas cerca de la cubierta."),
               ("Manchas junto a shafts o bajadas", "Una unión abierta en un tramo embutido deja escapar agua con cada lluvia, a veces varios pisos más abajo."),
               ("Agua en estacionamientos o bodegas", "Sumideros, canales de rejilla o drenes que no alcanzaron a evacuar el agua."),
               ("Patios o jardines anegados", "Un dren con sedimento, raíces o aplastado deja de evacuar el agua del terreno."),
               ("Humedad en muros del subterráneo", "El dren del muro de contención está colapsado o con sedimento, y el agua queda contra el muro."),
               ("Cámaras decantadoras llenas", "El sedimento pasa al sistema y termina obstruyendo los drenes que vienen después.")],
    recibe=[("Video del recorrido", "El recorrido completo de la cámara por los tramos revisados, en formato digital."),
            ("Fotos y estado de cada tramo", "Una foto de cada hallazgo, con su descripción y lo que conviene reparar primero."),
            ("Ubicación por tramo", "En qué tramo está cada hallazgo y a cuántos metros del punto de acceso, según las marcas del cable.")],
    pasos=[("Visita técnica", "Un ingeniero en construcción revisa los daños y los accesos, y evalúa si la cámara puede entrar o si antes hay que sacar sedimento. Con lo que ve, le entregamos el valor de la inspección; si no es viable, se lo decimos."),
           ("Inspeccionamos", "Recorremos con la cámara los tramos relacionados con el daño y grabamos todo el recorrido."),
           ("Informamos", "Le enviamos el informe en PDF y el video, con lo que conviene reparar y en qué tramo. " + REPARACION)],
    faq=[("¿Pueden revisar si ya se limpió o se reparó?", "Sí, pero conviene revisar antes de intervenir: así queda registro de cómo estaba el sistema cuando ocurrió el daño."),
         ("¿El informe dice quién debe pagar la reparación?", "No. Muestra qué se encontró y en qué tramo. Quién asume la reparación lo definen las partes.")] + COMMON_FAQ,
    form_h="Pida una visita técnica",
    preset={"necesidad": "Daños después de una lluvia"},
    nota_revisamos="Revise antes de reparar: con la primera intervención se pierde el registro de cómo estaba el sistema.",
)


CONSTRUCTORAS = dict(
    title="Inspección de aguas lluvias para constructoras | Visión Inspección",
    meta="Videoinspección de bajadas de aguas lluvias, drenes y sumideros para recepción de obra, pre-entrega y postventa. Informe técnico con video y ubicación por tramo.",
    og_desc="Bajadas, drenes y sumideros revisados con cámara para recepción de obra, pre-entrega y postventa. Informe técnico con video.",
    area="Región Metropolitana, V Región y VI Región, Chile",
    schema=json.dumps({"@context": "https://schema.org", "@type": "Service",
                       "name": "Inspección de aguas lluvias para constructoras e inmobiliarias",
                       "description": "Videoinspección de bajadas de aguas lluvias, drenes, cámaras decantadoras y sumideros para recepción de obra, pre-entrega y postventa.",
                       "url": "https://visioninspeccion.cl/constructoras.html",
                       "provider": proveedor(),
                       "areaServed": "Región Metropolitana, V Región y VI Región, Chile"},
                      ensure_ascii=False, indent=2),
    h1_full="Aguas lluvias documentadas antes, durante y después de la obra",
    hero_desc=["Revisamos con cámara bajadas, drenes, cámaras decantadoras y sumideros, y entregamos un informe técnico con video para la recepción de obra, el respaldo ante propietarios y la gestión de postventa."],
    caption="Esquema de un sistema de aguas lluvias: los puntos que conviene revisar antes de la entrega.",
    revisamos_titulo="¿Por qué revisar las aguas lluvias de una obra?",
    intro="Una bajada embutida o un dren bajo el relleno son de los sistemas más caros de reparar cuando el edificio ya está terminado. Documentar su estado en cada etapa protege a la empresa y reduce los reclamos después del primer invierno.",
    revisamos=[("Recepción de obra", "Documente el estado de bajadas, drenes y sumideros antes de la recepción. El informe visual complementa la carpeta técnica y deja registro del estado real del sistema al momento de la entrega."),
               ("Postventa y garantía", "Cuando un propietario reclama por una filtración o un anegamiento, la inspección muestra si el origen está en el sistema de aguas lluvias y en qué tramo. Con video y la ubicación de cada hallazgo, el diagnóstico es objetivo."),
               ("Pre-entrega al comprador", "Inspeccionar antes de entregar las llaves deja registro del estado del sistema al momento de la transferencia. Si hay un reclamo después de las primeras lluvias, la evidencia ya existe."),
               ("Después de un temporal", "Si un temporal deja filtraciones o anegamientos en la obra o en un edificio ya entregado, la inspección muestra en qué punto falló el sistema y en qué tramo."),
               ("Control de calidad en obra", "Inspecciones durante la obra permiten detectar defectos antes de cerrar shafts, cielos y rellenos: uniones mal selladas, pendientes incorrectas o restos de material dentro de bajadas y drenes."),
               ("Volumen y proyectos", "Para proyectos con varios edificios, etapas o lotes, programamos las inspecciones por etapa y con tarifas por volumen. Un solo proveedor y un mismo formato de informe.")],
    recibe_titulo="Qué entregamos",
    recibe_sub="Cada inspección genera documentación técnica pensada para las reuniones de obra, los informes de ITO y la comunicación con propietarios.",
    recibe=[("Video HD del recorrido", "Registro visual completo del interior de bajadas y drenes, en formato digital para archivo y consulta."),
            ("Informe técnico", "Elaborado por un ingeniero en construcción: fotos, estado de cada tramo, hallazgos y recomendaciones. En PDF."),
            ("Ubicación por tramo", "Cada hallazgo queda registrado con su tramo y la distancia desde el punto de acceso, para que el equipo de obra sepa dónde intervenir.")],
    extra=[dict(id="obras-nuevas", title="Lo que conviene revisar en obras nuevas",
                sub="Defectos que se detectan con cámara antes de la entrega y que, si no se ven, aparecen con las primeras lluvias.",
                items=[("Restos de material de construcción", "Mortero, gravilla, trozos de tubo o plumavit que quedan dentro de bajadas y drenes durante la obra. Reducen el paso del agua y el problema aparece con la primera lluvia fuerte."),
                       ("Uniones mal selladas o desalineadas", "Conexiones que no calzan o que quedan separadas. En tramos embutidos, el agua escapa con cada lluvia y aparece como humedad en muros o cielos."),
                       ("Pendiente insuficiente o contrapendiente", "Tramos horizontales donde el agua no escurre y se acumula sedimento, por ejemplo en cielos de estacionamientos o bajo patios."),
                       ("Drenes aplastados por el relleno", "Tubos deformados por compactación o tránsito de maquinaria. Se detectan antes de que el sistema entre en servicio.")],
                nota="Detectar un defecto antes de la entrega cuesta una fracción de repararlo después.")],
    pasos_titulo="Cómo trabajamos con constructoras", pasos_sub="De la visita técnica al informe para la carpeta de obra.",
    pasos=[("Visita técnica", "Un ingeniero en construcción revisa el proyecto, los accesos y el alcance, y evalúa si la cámara puede entrar. Con eso le entregamos el valor de la inspección; si no es viable, se lo decimos."),
           ("Coordinación", "Agendamos la inspección según el calendario de obra. Nos adaptamos a los horarios de faena y a los accesos disponibles."),
           ("Inspección", "Recorremos bajadas y drenes con cámara HD sumergible (IP68) y grabamos el recorrido completo."),
           ("Informe", "Informe técnico en PDF y video del recorrido, listos para la carpeta de obra o la postventa. " + REPARACION)],
    faq_titulo="Preguntas frecuentes de constructoras",
    faq=[("¿El informe sirve para la recepción municipal?", "El informe documenta con video y fotografías el estado interno de bajadas y drenes. Es un respaldo técnico de referencia que puede complementar la documentación de recepción. Consulte con su ITO o con la DOM los requisitos específicos de su proyecto."),
         ("¿Pueden inspeccionar antes de la entrega a los propietarios?", "Sí. La inspección pre-entrega documenta el estado del sistema de aguas lluvias antes de transferir la responsabilidad al comprador. Esto protege a la constructora ante reclamos posteriores por vicios ocultos."),
         ("¿Trabajan con volumen de unidades?", "Sí. Para proyectos con varios edificios, etapas o lotes, ofrecemos tarifas por volumen y programación de inspecciones por etapa. Después de la visita técnica le enviamos una propuesta para su proyecto."),
         ("¿Qué documento emiten?", "Por ahora emitimos boleta de honorarios."),
         ("¿Cuánto toma inspeccionar un edificio completo?", "Depende de la cantidad de bajadas, de los metros de dren y de los accesos. Después de la visita técnica le proponemos un calendario de inspección según su proyecto."),
         ("¿Qué pasa si encuentran un problema?", "El informe documenta en qué tramo está, qué se encontró y una recomendación técnica. La decisión de intervenir es siempre del cliente."),
         ("¿Cuánto cuesta la visita técnica?", "$35.000, y se descuenta completo del valor de la inspección si la contrata. En la visita, un ingeniero en construcción revisa el proyecto en terreno y, con lo que ve, le entregamos el valor de la inspección."),
         ("¿Me pueden dar un valor por WhatsApp?", "No. El valor de la inspección depende de los accesos, de los metros por recorrer y del estado de la red, y eso se ve en terreno; por eso partimos con la visita técnica. Si quiere, envíenos por WhatsApp fotos o un video corto del embudo, la bajada, el sumidero o la zona con problemas, e intentaremos orientarle sobre qué revisar.")],
    form_h="Pida una visita técnica para su proyecto",
    preset={"recinto": "Obra o inmobiliaria"},
)


COMUNA_TXT = {
    "las-condes": ("Edificios de altura con bajadas largas y estacionamientos subterráneos.",
                   "En Las Condes abundan los edificios de altura con varios niveles de estacionamientos subterráneos. Una bajada obstruida o una unión abierta puede terminar en filtraciones en varios pisos o en agua en los subterráneos.",
                   "Revisamos bajadas, drenes y sumideros con cámara y le decimos en qué tramo está el problema, antes de abrir muros o cielos."),
    "providencia": ("Edificios de distintas épocas, con terrazas y bajadas embutidas.",
                    "En Providencia conviven edificios recientes con construcciones de varias décadas, muchas con terrazas, canaletas y bajadas embutidas en muros. Con los años, las uniones se abren y las bajadas acumulan hojas y sedimento.",
                    "Antes de cambiar una bajada completa, la cámara muestra si basta con reparar un tramo."),
    "nunoa": ("Calles arboladas: hojas en canaletas y raíces en los drenes.",
              "Ñuñoa tiene muchas calles arboladas y casas y edificios con patios y jardines. Las hojas llegan a canaletas y sumideros, y las raíces pueden entrar a los drenes.",
              "Con la cámara vemos en qué tramo está la obstrucción o el daño y a cuántos metros del acceso, para no romper todo el patio."),
    "vitacura": ("Revisión preventiva en propiedades con terminaciones de alto valor.",
                 "En Vitacura, una filtración por aguas lluvias puede significar reponer cielos, revestimientos y pisos de alto costo. Por eso conviene revisar bajadas y drenes antes del invierno, cuando todavía hay tiempo para reparar.",
                 "La inspección deja un informe con fotos y video para decidir qué hacer y cuándo."),
    "lo-barnechea": ("Terrenos en pendiente, muros de contención y drenes largos.",
                     "En Lo Barnechea hay muchos terrenos en pendiente, con muros de contención y drenes largos que evacúan el agua de laderas y jardines. Un dren aplastado o lleno de sedimento puede terminar en anegamientos o en humedad en los muros.",
                     "Con 30 m de cable recorremos tramos largos desde un solo acceso y le decimos en qué tramo está el problema, para excavar solo ahí."),
    "la-florida": ("Patios, jardines y raíces en los drenes.",
                   "En La Florida muchos condominios y casas tienen jardines, patios y árboles cerca de los drenes. Las raíces entran por las uniones y el sedimento se acumula hasta que el agua deja de escurrir.",
                   "La cámara muestra dónde entraron las raíces o dónde se acumula el sedimento, para no excavar todo el patio."),
    "maipu": ("Condominios nuevos: revisión dentro de la garantía.",
              "En Maipú hay muchos condominios de construcción reciente. En obras nuevas pueden quedar restos de material dentro de bajadas y drenes, uniones mal selladas o tramos con contrapendiente.",
              "Una inspección dentro del plazo de garantía deja un informe con fotos y video para presentar el reclamo a la inmobiliaria."),
    "santiago-centro": ("Edificios antiguos y de uso mixto, con techos planos y patios interiores.",
                        "En Santiago Centro hay muchos edificios antiguos y de uso mixto, con techos planos, patios interiores y bajadas que llevan décadas en servicio. Una cubierta que no evacúa o una bajada quebrada termina en filtraciones en los pisos de abajo.",
                        "Revisamos el tramo con cámara y le decimos dónde está el problema, antes de que afecte a otros pisos o locales."),
    "san-miguel": ("Edificios nuevos de altura junto a casas antiguas.",
                   "En San Miguel se construyeron muchos edificios de altura en barrios de casas antiguas. Los edificios tienen estacionamientos subterráneos y rampas con canales de rejilla; las casas, canaletas y bajadas con años de uso.",
                   "Con la cámara vemos el estado de cada tramo y en cuál está la falla, antes de romper."),
}


def comuna_data(slug, name):
    angle, p1, p2 = COMUNA_TXT[slug]
    return dict(
        title=f"Videoinspección de aguas lluvias en {name} | Visión Inspección",
        meta=f"Inspección con cámara de bajadas de aguas lluvias, drenes y sumideros en {name}. {angle} Informe con fotos y video.",
        area=f"{name}, Región Metropolitana, Chile",
        servicio=f"Videoinspección de aguas lluvias en {name}",
        tag=f"Aguas lluvias en {name}",
        h1_full=f"Videoinspección de aguas lluvias en {name}, con cámara y sin romper",
        hero_desc=[p1, p2],
        caption="Esquema de un sistema de aguas lluvias: los puntos que revisamos con la cámara.",
        msg=f"Hola, quiero pedir una visita técnica para revisar las aguas lluvias en {name}.",
        revisamos_titulo="Qué detectamos",
        revisamos_sub="Lo que aparece cuando se miran bajadas y drenes por dentro.",
        revisamos=[("Obstrucciones", "Hojas, barro, nidos o restos de obra que reducen el paso del agua."),
                   ("Raíces", "Raíces que entran a los drenes por uniones y perforaciones."),
                   ("Fisuras y quiebres", "Grietas por donde el agua escapa hacia muros, losas y cielos."),
                   ("Uniones abiertas", "Uniones desplazadas o mal selladas en codos y cambios de dirección."),
                   ("Tubos aplastados", "Drenes deformados por carga, raíces o mala instalación."),
                   ("Contrapendientes", "Tramos donde el agua no escurre y se acumula sedimento.")],
        recibe=[("Inspección con cámara", "Entramos por un embudo, un registro, un sumidero o una cámara, y recorremos la tubería por dentro, sin picar."),
                ("Informe elaborado por un ingeniero", "Fotos y video de cada tramo, a cuántos metros del acceso está cada problema y qué se recomienda."),
                ("Prioridades para la mantención", "Qué conviene limpiar o reparar primero, para llegar al invierno con el sistema revisado.")],
        pasos=[("Visita técnica", f"Coordinamos una visita en {name}: un ingeniero en construcción revisa el caso y los accesos, y evalúa si la cámara puede entrar o si antes hay que sacar sedimento. Con lo que ve, le entregamos el valor de la inspección; si no es viable, se lo decimos."),
               ("Inspeccionamos", "Entramos con la cámara y recorremos bajadas y drenes. Usted ve en la pantalla lo mismo que nosotros."),
               ("Informamos", "Le enviamos el informe con fotos, el video del recorrido y las recomendaciones. " + REPARACION)],
        faq=COMMON_FAQ,
        form_h=f"Pida su visita técnica en {name}",
    )


def page_404():
    return '''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8"/>
  <meta content="width=device-width,initial-scale=1" name="viewport"/>
  <title>Página no encontrada | Visión Inspección</title>
  <base href="/"/>
  <meta content="noindex,follow" name="robots"/>
  <meta content="#0B1A2E" name="theme-color"/>
  <link href="./assets/solo-icono.png" rel="icon" type="image/png"/>
  <link href="./styles.css?v=''' + CSS_VER + '''" rel="stylesheet"/>
</head>
<body>

<header class="site-header" data-header></header>

<main>
<section class="ed-banda" aria-labelledby="errorTitulo">
  <div class="ed-wrap">
    <h1 class="ed-banda__titulo" id="errorTitulo">No encontramos esta página</h1>
    <p class="ed-banda__lead">Error 404: puede que el enlace esté mal escrito o que la página ya no exista.</p>
  </div>
</section>
<section class="ed-simple" aria-label="Qué hacer ahora">
  <div class="ed-wrap">
    <div class="ed-acciones">
      <a class="ed-btn ed-btn--primary" href="./index.html">Ir al inicio</a>
      <button class="ed-btn ed-btn--line" type="button" data-whatsapp data-placement="404" data-message="Hola, quiero pedir una visita técnica para revisar las aguas lluvias.">Escribir por WhatsApp</button>
    </div>
  </div>
</section>
</main>

<footer></footer>

<script src="./app.js?v=''' + JS_VER + '''"></script>
</body>
</html>
'''


def main():
    write("empresas.html", landing("empresas.html", EMPRESAS))
    write("danos-por-temporal.html", landing("danos-por-temporal.html", DANOS))
    write("constructoras.html", landing("constructoras.html", CONSTRUCTORAS))
    for slug, name in COMUNAS:
        write(f"comunas/{slug}.html", landing(f"comunas/{slug}.html", comuna_data(slug, name)))
    write("404.html", page_404())
    pages = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.glob("**/*.html")
                   if not any(part.startswith(("_", ".")) for part in p.relative_to(ROOT).parts))
    # Las páginas que solo redirigen a otra dirección no llevan encabezado ni pie
    pages = [rel for rel in pages if 'http-equiv="refresh"' not in read(rel)]
    for rel in pages:
        apply_chrome(rel)
    print(f"Listo: {len(pages)} páginas")


if __name__ == "__main__":
    main()
