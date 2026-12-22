#!/usr/bin/env python3
"""
Generador de demos con estructura variable.

El contenido (textos, fotos, datos del negocio) va en <slug>/contenido.json.
La ESTRUCTURA (menú, portada, orden de secciones, estilo de cada bloque,
paleta, tipografía, formas) la decide este código, no la IA:

  * Cada "ranura" (nav, hero, servicios, galería...) tiene varias variantes.
  * Para cada ranura se elige la variante MENOS usada en los demos más
    recientes (lee los receta.json de las otras carpetas), y los empates se
    rompen con un hash del nombre del negocio. Resultado: dos demos seguidos
    casi nunca comparten estructura, y el mismo negocio siempre da lo mismo.
  * Lo elegido se guarda en <slug>/receta.json. Si se vuelve a generar
    (por ejemplo después de un cambio de texto), se respeta esa receta.

Uso:
  python3 generador/generar.py <slug>                      genera <slug>/index.html
  python3 generador/generar.py <slug> --nueva-estructura   sortea otra estructura
  python3 generador/generar.py <slug> --fijar hero=pantalla,paleta=salvia
  python3 generador/generar.py --variantes                 lista todas las opciones
  python3 generador/generar.py <slug> --salida /tmp/x.html --sin-guardar   (pruebas)

Solo usa la biblioteca estándar de Python 3.
"""
import argparse
import datetime
import glob
import hashlib
import html
import json
import os
import re
import sys
import urllib.parse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECIENTES = 6  # cuántos demos anteriores se miran para no repetir

# ---------------------------------------------------------------- catálogo

RUBROS = {
    "estetica":    {"etq": "Estética",      "servicios": "Tratamientos", "galeria": "Resultados", "cierre": "Agendá tu cita"},
    "salud":       {"etq": "Salud",         "servicios": "Servicios",    "galeria": "Consultorio", "cierre": "Agendá tu consulta"},
    "restaurante": {"etq": "Restaurante",   "servicios": "Menú",         "galeria": "Galería",    "cierre": "Hacé tu pedido"},
    "tienda":      {"etq": "Tienda",        "servicios": "Colección",    "galeria": "Galería",    "cierre": "Pedí el tuyo"},
    "gimnasio":    {"etq": "Gimnasio",      "servicios": "Clases",       "galeria": "El gym",     "cierre": "Empezá hoy"},
    "servicios":   {"etq": "Servicios",     "servicios": "Servicios",    "galeria": "Trabajos",   "cierre": "Cotizá sin compromiso"},
    "ninos":       {"etq": "Para peques",   "servicios": "Lo que hacemos", "galeria": "Galería",  "cierre": "Reservá tu espacio"},
    "turismo":     {"etq": "Turismo",       "servicios": "Experiencias", "galeria": "Galería",    "cierre": "Reservá tu visita"},
    "general":     {"etq": "",              "servicios": "Servicios",    "galeria": "Galería",    "cierre": "Escribinos"},
}

PALETAS = {
    # nombre: (rubros, bg, surface, ink, muted, pri, acc)
    "arena":      ("estetica salud tienda turismo general", "#faf6f1", "#f1e8dd", "#2b2520", "#7a6d62", "#a8724a", "#6f7d5c"),
    "rosa_polvo": ("estetica tienda ninos",                  "#fff8f7", "#f6e4e1", "#3a2a2c", "#866c6f", "#b9707a", "#8c6a8f"),
    "salvia":     ("salud estetica turismo restaurante",    "#f6f8f4", "#e4ece1", "#1f2a22", "#5f6e5b", "#4a7655", "#c4953f"),
    "clinico":    ("salud servicios general",               "#f7fafc", "#e6f0f5", "#13293d", "#56697a", "#1d6a94", "#2aa597"),
    "noche_oro":  ("estetica restaurante tienda servicios", "#141312", "#1f1d1b", "#f3ece2", "#b3a796", "#c9a35b", "#e8d3a8"),
    "terracota":  ("restaurante turismo general tienda",    "#fbf5ef", "#f2e1d0", "#2e1f16", "#7c6252", "#b94e2c", "#d99a2b"),
    "chile":      ("restaurante",                           "#fffaf2", "#ffe8c4", "#2a1a10", "#77594a", "#c93c1b", "#1d8a5b"),
    "acero":      ("gimnasio servicios",                    "#0f1115", "#1a1d24", "#f2f4f7", "#9aa3b2", "#d7f23a", "#ff5a36"),
    "energia":    ("gimnasio tienda ninos",                 "#ffffff", "#f1f1ef", "#121212", "#5c5c5c", "#f0471b", "#1d1d1d"),
    "selva":      ("turismo restaurante salud",             "#f4f7f2", "#dde8d6", "#17271d", "#56685a", "#2d6a3e", "#dc9b26"),
    "crayon":     ("ninos",                                 "#fffdf6", "#fff0c9", "#2b2340", "#686080", "#ef5b5b", "#2fa8d8"),
    "pizarra":    ("servicios tienda general gimnasio",     "#f5f5f3", "#e6e5e1", "#1d1f22", "#64676c", "#2d3e50", "#c8963e"),
    "lavanda":    ("estetica salud ninos",                  "#faf8fd", "#ebe5f5", "#2a2438", "#6c6480", "#76589f", "#cf8fa8"),
    "oceano":     ("turismo salud servicios general",       "#f5f9fa", "#dcecef", "#0f2a33", "#4f6b74", "#0e7c86", "#f2a541"),
}

TIPOGRAFIAS = {
    # nombre: (rubros, fuente títulos, peso títulos, fuente texto, query google)
    "clasica":   ("estetica salud restaurante tienda general", "Playfair Display", 600, "Inter",
                  "Playfair+Display:wght@500;600;700&family=Inter:wght@400;500;600"),
    "editorial": ("estetica restaurante turismo general tienda", "Fraunces", 600, "Manrope",
                  "Fraunces:wght@400;600;700&family=Manrope:wght@400;500;600"),
    "lujo":      ("estetica tienda servicios", "Cormorant Garamond", 600, "Montserrat",
                  "Cormorant+Garamond:wght@500;600;700&family=Montserrat:wght@400;500;600"),
    "serif_dm":  ("salud restaurante servicios general", "DM Serif Display", 400, "DM Sans",
                  "DM+Serif+Display&family=DM+Sans:wght@400;500;700"),
    "moderna":   ("servicios tienda gimnasio general ninos salud", "Bricolage Grotesque", 700, "Inter",
                  "Bricolage+Grotesque:wght@500;700&family=Inter:wght@400;500;600"),
    "tecnica":   ("gimnasio servicios salud", "Space Grotesk", 700, "Work Sans",
                  "Space+Grotesk:wght@500;700&family=Work+Sans:wght@400;500;600"),
    "fuerte":    ("gimnasio restaurante", "Archivo Black", 400, "Archivo",
                  "Archivo+Black&family=Archivo:wght@400;500;600"),
    "redonda":   ("ninos restaurante", "Baloo 2", 700, "Nunito",
                  "Baloo+2:wght@500;700&family=Nunito:wght@400;600;700"),
    "calida":    ("salud turismo general restaurante", "Lora", 600, "Source Sans 3",
                  "Lora:wght@500;600;700&family=Source+Sans+3:wght@400;600"),
    "moda":      ("tienda estetica", "Syne", 700, "Outfit",
                  "Syne:wght@600;700;800&family=Outfit:wght@400;500;600"),
    "geometrica": ("estetica turismo servicios ninos", "Josefin Sans", 600, "Lato",
                  "Josefin+Sans:wght@400;600;700&family=Lato:wght@400;700"),
}

VARIANTES = {
    "nav":         ["barra", "centrado", "flotante", "minimo"],
    "hero":        ["dividido", "pantalla", "tipografico", "mosaico", "tarjeta"],
    "orden":       ["A", "B", "C", "D"],
    "sobre":       ["lado", "cifras", "cita", "columnas"],
    "servicios":   ["tarjetas", "lista", "zigzag", "acordeon", "numerado"],
    "destacado":   ["franja", "dividida", "contorno"],
    "pasos":       ["linea", "tarjetas"],
    "testimonios": ["rejilla", "grande"],
    "galeria":     ["cuadricula", "mosaico", "carrusel", "destacada"],
    "visita":      ["mapa_lado", "tarjetas", "centrado"],
    "cierre":      ["franja", "dividido", "simple"],
    "pie":         ["simple", "columnas", "gigante"],
    "titulos":     ["etiqueta", "numerado", "subrayado", "grande"],
    "ritmo":       ["alterna", "bloques", "limpio"],
    "forma":       ["recto", "suave", "redondo"],
    "marco":       ["normal", "arco", "desfase"],
    "paleta":      list(PALETAS),
    "tipografia":  list(TIPOGRAFIAS),
}

ORDENES = {
    "A": ["sobre", "servicios", "destacado", "galeria", "pasos", "testimonios"],
    "B": ["servicios", "sobre", "galeria", "destacado", "testimonios", "pasos"],
    "C": ["sobre", "galeria", "servicios", "pasos", "destacado", "testimonios"],
    "D": ["servicios", "destacado", "pasos", "sobre", "testimonios", "galeria"],
}

# ---------------------------------------------------------------- utilidades

def esc(t):
    return html.escape(str(t or ""), quote=True)


def h(texto):
    return int(hashlib.sha256(texto.encode("utf-8")).hexdigest()[:8], 16)


def lista(x):
    return [i for i in (x or []) if i]


def fotos_de(c):
    vistas, out = set(), []
    for f in list((c.get("fotos") or {}).values()) + lista(c.get("galeria")) + \
            [i.get("foto") for i in (c.get("servicios") or {}).get("items", [])]:
        if f and f not in vistas:
            vistas.add(f)
            out.append(f)
    return out


def foto(c, clave, indice):
    f = (c.get("fotos") or {}).get(clave)
    if f:
        return f
    todas = fotos_de(c)
    return todas[indice % len(todas)] if todas else ""


def luminancia(hexa):
    hexa = hexa.lstrip("#")
    r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lin = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def wa_link(c, mensaje=None):
    num = re.sub(r"\D", "", str((c.get("contacto") or {}).get("whatsapp", "")))
    if len(num) == 8:
        num = "506" + num
    msg = mensaje or (c.get("contacto") or {}).get("mensaje_whatsapp") or \
        f"Hola, vi la página de {c.get('nombre', '')} y quisiera más información"
    return f"https://wa.me/{num}?text={urllib.parse.quote(msg)}"


def unir(*frases):
    out = []
    for f in frases:
        f = (f or "").strip()
        if f:
            out.append(f if f[-1] in ".!?…" else f + ".")
    return " ".join(out)


def mapa_q(c):
    return c.get("mapa") or c.get("direccion") or c.get("ubicacion") or ""


ICONOS = {
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35M12.05 21.5h-.01a9.4 9.4 0 0 1-4.8-1.32l-.34-.2-3.57.94.95-3.48-.22-.36A9.4 9.4 0 0 1 2.6 12.06C2.6 6.86 6.84 2.62 12.06 2.62a9.4 9.4 0 0 1 9.42 9.44c0 5.2-4.24 9.44-9.43 9.44m8.02-17.46A11.27 11.27 0 0 0 12.05.72C5.8.72.7 5.8.7 12.06c0 2 .52 3.95 1.52 5.67L.6 23.6l6.01-1.58a11.3 11.3 0 0 0 5.43 1.38h.01c6.25 0 11.34-5.09 11.35-11.34 0-3.03-1.18-5.88-3.33-8.02"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" d="M7 2.5h10A4.5 4.5 0 0 1 21.5 7v10a4.5 4.5 0 0 1-4.5 4.5H7A4.5 4.5 0 0 1 2.5 17V7A4.5 4.5 0 0 1 7 2.5Z"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.4" cy="6.6" r="1.1" fill="currentColor"/></svg>',
    "fb": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21.5v-7.6h2.6l.4-3h-3V9c0-.9.3-1.5 1.5-1.5h1.6V4.8c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.8v3h2.6v7.6h3.1Z"/></svg>',
    "tel": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2Z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "reloj": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 7v5l3 2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m3.5 6.5 8.5 6 8.5-6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "tiktok": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.6 2h-3.3v13.2a2.9 2.9 0 1 1-2.9-2.9c.3 0 .6 0 .9.1V9a6.3 6.3 0 1 0 5.3 6.2V8.6a7.8 7.8 0 0 0 4.4 1.4V6.7a4.5 4.5 0 0 1-4.4-4.7Z"/></svg>',
}

# ---------------------------------------------------------------- receta

def recetas_previas(slug):
    previas = []
    for ruta in glob.glob(os.path.join(RAIZ, "*", "receta.json")):
        if os.path.basename(os.path.dirname(ruta)) == slug:
            continue
        try:
            with open(ruta, encoding="utf-8") as f:
                previas.append(json.load(f))
        except (OSError, ValueError):
            pass
    previas.sort(key=lambda r: r.get("creado", ""), reverse=True)
    return [p.get("estructura", {}) for p in previas[:RECIENTES]]


def rubro_de(c):
    r = (c.get("rubro") or "general").lower()
    return r if r in RUBROS else "general"


def elegible(ranura, v, c):
    srv = (c.get("servicios") or {}).get("items", [])
    n_fotos = len(fotos_de(c))
    gal = lista(c.get("galeria"))
    sobre = c.get("sobre") or {}
    rubro = rubro_de(c)
    if ranura in ("paleta", "tipografia"):
        tabla = PALETAS if ranura == "paleta" else TIPOGRAFIAS
        return rubro in tabla[v][0].split() or (rubro == "general")
    if ranura == "hero":
        if v in ("mosaico", "tipografico"):
            return n_fotos >= 3
        return n_fotos >= 1
    if ranura == "sobre":
        if v == "cifras":
            return len(lista(sobre.get("datos"))) >= 2
        if v == "lado":
            return n_fotos >= 2
        return True
    if ranura == "servicios":
        if v == "zigzag":
            return 2 <= len(srv) <= 6 and n_fotos >= 3
        if v == "acordeon":
            return len(srv) >= 3 and n_fotos >= 2
        if v == "lista":
            return len(srv) >= 3
        return True
    if ranura == "galeria":
        if v == "destacada":
            return len(gal) >= 5
        if v == "mosaico":
            return len(gal) >= 5
        return True
    if ranura == "visita" and v == "mapa_lado":
        return bool(mapa_q(c))
    if ranura == "destacado" and v == "dividida":
        return n_fotos >= 3
    if ranura == "cierre" and v == "dividido":
        return n_fotos >= 2
    return True


def elegir_receta(c, slug, fijar, base=None):
    previas = recetas_previas(slug)
    receta = {}
    for ranura, opciones in VARIANTES.items():
        if ranura in fijar:
            receta[ranura] = fijar[ranura]
            continue
        if base and ranura in base and base[ranura] in opciones:
            receta[ranura] = base[ranura]
            continue
        validas = [o for o in opciones if elegible(ranura, o, c)] or opciones[:1]

        def puntaje(o):
            p = sum(RECIENTES - i for i, prev in enumerate(previas) if prev.get(ranura) == o)
            return (p, h(f"{slug}|{ranura}|{o}"))

        receta[ranura] = min(validas, key=puntaje)
    # Combinaciones que no lucen bien juntas
    if receta["nav"] == "flotante" and receta["hero"] in ("tipografico",) and "nav" not in fijar:
        receta["nav"] = "barra" if receta["hero"] != "barra" else "minimo"
    return receta

# ---------------------------------------------------------------- piezas comunes

class Ctx:
    def __init__(self, c, r):
        self.c, self.r = c, r
        self.n = 0          # numeración de títulos
        self.rub = RUBROS[rubro_de(c)]
        self.css = set()


def titulo(ctx, etq, texto, sub="", centro=False):
    ctx.n += 1
    estilo = ctx.r["titulos"]
    cls = "tt" + (" ce" if centro else "")
    partes = []
    if estilo == "etiqueta" and etq:
        partes.append(f'<p class="etq">{esc(etq)}</p>')
    elif estilo == "numerado":
        partes.append(f'<p class="etq"><b>{ctx.n:02d}</b> {esc(etq)}</p>')
    h2cls = {"subrayado": ' class="sb"', "grande": ' class="xl"'}.get(estilo, "")
    partes.append(f"<h2{h2cls}>{esc(texto)}</h2>")
    if sub:
        partes.append(f'<p class="muted lead">{esc(sub)}</p>')
    return f'<div class="{cls}">{"".join(partes)}</div>'


def acciones(c, invertido=False):
    ct = c.get("contacto") or {}
    b = [f'<a class="btn{" inv" if invertido else ""}" href="{esc(wa_link(c))}" target="_blank" rel="noopener">{ICONOS["wa"]} Escribinos</a>']
    if c.get("servicios"):
        b.append(f'<a class="btn alt" href="#servicios">Ver {esc((c["servicios"].get("etiqueta") or RUBROS[rubro_de(c)]["servicios"]).lower())}</a>')
    elif ct.get("instagram"):
        b.append(f'<a class="btn alt" href="{esc(ct["instagram"])}" target="_blank" rel="noopener">Instagram</a>')
    return f'<div class="acc">{"".join(b)}</div>'


def img(src, alt="", cls="f", lazy=True):
    if not src:
        return ""
    return f'<img class="{cls}" src="{esc(src)}" alt="{esc(alt)}"{" loading=\"lazy\"" if lazy else ""}>'


def parrafos(ps):
    return "".join(f"<p>{esc(p)}</p>" for p in lista(ps))


def redes(c):
    ct = c.get("contacto") or {}
    out = []
    for clave, ic, nom in (("instagram", "ig", "Instagram"), ("facebook", "fb", "Facebook"), ("tiktok", "tiktok", "TikTok")):
        if ct.get(clave):
            out.append(f'<a href="{esc(ct[clave])}" target="_blank" rel="noopener" aria-label="{nom}">{ICONOS[ic]}</a>')
    return f'<div class="redes">{"".join(out)}</div>' if out else ""


def marca(c, grande=False):
    nombre = esc(c.get("nombre"))
    if c.get("logo"):
        texto = "" if c.get("logo_solo") else f"<span>{nombre}</span>"
        return f'<img class="lg" src="{esc(c["logo"])}" alt="{nombre}">{texto}'
    return f"<span>{nombre}</span>"

# ---------------------------------------------------------------- NAV

def enlaces(ctx, secciones):
    nombres = {"sobre": "Nosotros", "servicios": (ctx.c.get("servicios") or {}).get("etiqueta") or ctx.rub["servicios"],
               "galeria": ctx.rub["galeria"], "visita": "Visitanos", "pasos": "Cómo funciona"}
    out = [f'<a href="#{s}">{esc(nombres[s])}</a>' for s in secciones if s in nombres and s != "pasos"]
    return "".join(out)


def nav(ctx, secciones):
    v = ctx.r["nav"]
    c = ctx.c
    links = enlaces(ctx, secciones)
    wa = f'<a class="btn sm" href="{esc(wa_link(c))}" target="_blank" rel="noopener">{ICONOS["wa"]} WhatsApp</a>'
    hb = '<input id="m" type="checkbox" hidden><label for="m" class="hb" aria-label="Menú"><span></span></label>'
    if v == "barra":
        return f'<header class="nv nv-barra"><div class="w nvi"><a href="#inicio" class="mc">{marca(c)}</a>{hb}<nav class="lk">{links}{wa}</nav></div></header>'
    if v == "centrado":
        return (f'<header class="nv nv-centro"><div class="w nvi"><a href="#inicio" class="mc">{marca(c)}</a>{hb}'
                f'<nav class="lk">{links}<a href="#contacto">Contacto</a></nav></div></header>')
    if v == "flotante":
        return f'<header class="nv nv-flot"><div class="nvi"><a href="#inicio" class="mc">{marca(c)}</a>{hb}<nav class="lk">{links}{wa}</nav></div></header>'
    # minimo
    return (f'<header class="nv nv-min"><div class="w nvi"><a href="#inicio" class="mc">{marca(c)}</a>'
            f'<div class="nvd">{wa}<input id="m" type="checkbox" hidden><label for="m" class="mbtn">Menú</label>'
            f'<nav class="lk">{links}<a href="#contacto">Contacto</a></nav></div></div></header>')

# ---------------------------------------------------------------- HERO

def hero(ctx):
    v, c = ctx.r["hero"], ctx.c
    etq = " · ".join(x for x in (ctx.rub["etq"] if not c.get("etiqueta") else c["etiqueta"], c.get("ubicacion")) if x)
    nombre, lema, desc = esc(c.get("nombre")), esc(c.get("lema")), esc(c.get("descripcion"))
    f0 = foto(c, "hero", 0)
    todas = fotos_de(c)
    if v == "dividido":
        return (f'<section class="hero h-div" id="inicio"><div class="w hg"><div class="ht"><p class="etq">{nombre}{" · " + esc(c.get("ubicacion")) if c.get("ubicacion") else ""}</p>'
                f'<h1>{lema or nombre}</h1><p class="lead muted">{desc}</p>{acciones(c)}</div>'
                f'<div class="hi">{img(f0, c.get("nombre"), "f fm", False)}</div></div></section>')
    if v == "pantalla":
        return (f'<section class="hero h-full" id="inicio">{img(f0, c.get("nombre"), "bgi", False)}<div class="w hc">'
                f'<p class="etq">{esc(etq)}</p><h1>{nombre}</h1><p class="lead">{lema or desc}</p>{acciones(c, True)}</div></section>')
    if v == "tipografico":
        tira = "".join(img(f, "", "f") for f in todas[:3])
        return (f'<section class="hero h-tipo" id="inicio"><div class="w"><p class="etq">{esc(etq)}</p><h1>{nombre}</h1>'
                f'<div class="hb2"><p class="lead muted">{unir(lema, desc)}</p>{acciones(c)}</div></div>'
                f'<div class="w tira">{tira}</div></section>')
    if v == "mosaico":
        fs = [f0] + [f for f in todas if f != f0][:2]
        return (f'<section class="hero h-mos" id="inicio"><div class="w hg"><div class="ht"><p class="etq">{esc(etq)}</p>'
                f'<h1>{nombre}</h1><p class="lead muted">{lema or desc}</p>{acciones(c)}</div>'
                f'<div class="col">{"".join(img(f, "", "f", False) for f in fs)}</div></div></section>')
    # tarjeta
    return (f'<section class="hero h-card" id="inicio">{img(f0, c.get("nombre"), "bgi", False)}<div class="w hcw"><div class="card">'
            f'<p class="etq">{esc(etq)}</p><h1>{lema or nombre}</h1><p class="lead muted">{desc}</p>{acciones(c)}</div></div></section>')

# ---------------------------------------------------------------- SECCIONES

def sec_sobre(ctx):
    c, v = ctx.c, ctx.r["sobre"]
    s = c.get("sobre") or {}
    tit = titulo(ctx, "Nosotros", s.get("titulo") or f"Conocé {c.get('nombre')}")
    datos = lista(s.get("datos"))
    dhtml = "".join(f'<div class="dt"><b>{esc(d.get("valor"))}</b><span>{esc(d.get("etiqueta"))}</span></div>' for d in datos)
    ps = lista(s.get("parrafos"))
    if v == "lado":
        return f'<div class="w so-lado"><div class="soi">{img(foto(c, "sobre", 1), "", "f fm")}</div><div>{tit}{parrafos(ps)}{f"<div class=datos>{dhtml}</div>" if datos else ""}</div></div>'
    if v == "cifras":
        return f'<div class="w so-cif">{titulo_centro(ctx, tit)}<div class="txt">{parrafos(ps)}</div><div class="datos">{dhtml}</div></div>'
    if v == "cita":
        primero = ps[0] if ps else c.get("lema", "")
        return (f'<div class="w so-cita">{img(foto(c, "sobre", 1), "", "f ci")}<blockquote>{esc(primero)}</blockquote>'
                f'<div class="cols">{parrafos(ps[1:])}</div>{f"<div class=datos>{dhtml}</div>" if datos else ""}</div>')
    return f'<div class="w so-col"><div class="pin">{tit}</div><div>{parrafos(ps)}{f"<div class=datos>{dhtml}</div>" if datos else ""}</div></div>'


def titulo_centro(ctx, tit):
    return tit.replace('class="tt"', 'class="tt ce"', 1)


def sec_servicios(ctx):
    c, v = ctx.c, ctx.r["servicios"]
    s = c.get("servicios") or {}
    items = s.get("items", [])
    etq = s.get("etiqueta") or ctx.rub["servicios"]
    tit = titulo(ctx, etq, s.get("titulo") or etq, s.get("intro", ""))
    todas = fotos_de(c)

    def precio(i):
        return f'<span class="pr">{esc(i["precio"])}</span>' if i.get("precio") else ""

    if v == "tarjetas":
        cards = "".join(
            f'<article class="card">{img(i.get("foto"), i.get("nombre"), "f ci")}<div class="cb"><h3>{esc(i.get("nombre"))}</h3>'
            f'<p class="muted">{esc(i.get("descripcion"))}</p>{precio(i)}</div></article>' for i in items)
        return f'<div class="w">{tit}<div class="sv-tar">{cards}</div></div>'
    if v == "lista":
        filas = "".join(
            f'<div class="it"><div class="ln"><h3>{esc(i.get("nombre"))}</h3><i></i>{precio(i)}</div>'
            f'<p class="muted">{esc(i.get("descripcion"))}</p></div>' for i in items)
        return f'<div class="w">{tit}<div class="sv-lista">{filas}</div></div>'
    if v == "zigzag":
        filas = "".join(
            f'<div class="zz">{img(i.get("foto") or todas[(k + 1) % len(todas)], i.get("nombre"), "f fm")}'
            f'<div><p class="num">{k + 1:02d}</p><h3>{esc(i.get("nombre"))}</h3><p class="muted">{esc(i.get("descripcion"))}</p>{precio(i)}</div></div>'
            for k, i in enumerate(items))
        return f'<div class="w">{tit}<div class="sv-zz">{filas}</div></div>'
    if v == "acordeon":
        det = "".join(
            f'<details{" open" if k == 0 else ""}><summary><span>{esc(i.get("nombre"))}</span>{precio(i)}</summary>'
            f'<p class="muted">{esc(i.get("descripcion"))}</p></details>' for k, i in enumerate(items))
        return f'<div class="w sv-acc"><div class="ai">{img(foto(c, "servicios", 2), "", "f fm")}</div><div>{tit}{det}</div></div>'
    cards = "".join(
        f'<article><b class="nm">{k + 1:02d}</b><h3>{esc(i.get("nombre"))}</h3><p class="muted">{esc(i.get("descripcion"))}</p>{precio(i)}</article>'
        for k, i in enumerate(items))
    return f'<div class="w">{tit}<div class="sv-num">{cards}</div></div>'


def sec_destacado(ctx):
    c, v = ctx.c, ctx.r["destacado"]
    d = c.get("destacado") or {}
    boton = f'<a class="btn{" inv" if v != "contorno" else ""}" href="{esc(wa_link(c, d.get("mensaje_whatsapp")))}" target="_blank" rel="noopener">{ICONOS["wa"]} {esc(d.get("boton") or "Consultar")}</a>'
    etq = f'<p class="etq">{esc(d.get("etiqueta"))}</p>' if d.get("etiqueta") else ""
    if v == "franja":
        return f'<div class="w de-fr">{etq}<h2>{esc(d.get("titulo"))}</h2><p class="lead">{esc(d.get("texto"))}</p>{boton}</div>'
    if v == "dividida":
        return f'<div class="de-div">{img(foto(c, "destacado", 3), "", "f")}<div class="dp">{etq}<h2>{esc(d.get("titulo"))}</h2><p class="lead">{esc(d.get("texto"))}</p>{boton}</div></div>'
    return f'<div class="w"><div class="de-con"><div>{etq}<h2>{esc(d.get("titulo"))}</h2><p class="muted">{esc(d.get("texto"))}</p></div>{boton}</div></div>'


def sec_pasos(ctx):
    c, v = ctx.c, ctx.r["pasos"]
    p = c.get("pasos") or {}
    tit = titulo(ctx, "Cómo funciona", p.get("titulo") or "Así de fácil", "", centro=(v == "linea"))
    items = "".join(f'<div class="ps"><b>{k + 1}</b><h3>{esc(i.get("titulo"))}</h3><p class="muted">{esc(i.get("texto"))}</p></div>'
                    for k, i in enumerate(p.get("items", [])))
    return f'<div class="w">{tit}<div class="pa-{v}">{items}</div></div>'


def sec_testimonios(ctx):
    c, v = ctx.c, ctx.r["testimonios"]
    t = c.get("testimonios") or {}
    items = t.get("items", [])
    tit = titulo(ctx, "Opiniones", t.get("titulo") or "Lo que dicen nuestros clientes", "", centro=(v == "grande"))
    if v == "grande" and items:
        prim = items[0]
        resto = "".join(f'<figure><blockquote>“{esc(i.get("texto"))}”</blockquote><figcaption>{esc(i.get("autor"))}</figcaption></figure>' for i in items[1:4])
        return (f'<div class="w te-gr">{tit}<figure class="big"><blockquote>“{esc(prim.get("texto"))}”</blockquote>'
                f'<figcaption>{esc(prim.get("autor"))}</figcaption></figure><div class="rs">{resto}</div></div>')
    cards = "".join(f'<figure class="card"><blockquote>“{esc(i.get("texto"))}”</blockquote><figcaption>{esc(i.get("autor"))}</figcaption></figure>' for i in items)
    return f'<div class="w">{tit}<div class="te-rej">{cards}</div></div>'


def sec_galeria(ctx):
    c, v = ctx.c, ctx.r["galeria"]
    g = lista(c.get("galeria"))[:12]
    if v == "destacada":  # la grande ocupa 4 casillas: 5 o 9 fotos llenan filas completas
        g = g[:9] if len(g) >= 9 else g[:5]
    tit = titulo(ctx, ctx.rub["galeria"], c.get("galeria_titulo") or ctx.rub["galeria"])
    imgs = "".join(img(f, "", "f") for f in g)
    if v == "carrusel":
        return (f'<div class="w ga-head">{tit}<div class="flechas"><button data-d="-1" aria-label="Anterior">←</button>'
                f'<button data-d="1" aria-label="Siguiente">→</button></div></div><div class="ga-car">{imgs}</div>')
    return f'<div class="w">{tit}<div class="ga-{v}">{imgs}</div></div>'


def horario_html(c):
    hs = lista(c.get("horario"))
    return "".join(f'<li><span>{esc(x.get("dias"))}</span><b>{esc(x.get("horas"))}</b></li>' for x in hs)


def contacto_items(c):
    ct = c.get("contacto") or {}
    out = []
    if ct.get("whatsapp"):
        out.append(f'<li>{ICONOS["wa"]}<a href="{esc(wa_link(c))}" target="_blank" rel="noopener">WhatsApp {esc(ct["whatsapp"])}</a></li>')
    if ct.get("telefono"):
        out.append(f'<li>{ICONOS["tel"]}<a href="tel:{esc(re.sub(r"[^0-9+]", "", ct["telefono"]))}">{esc(ct["telefono"])}</a></li>')
    if ct.get("correo"):
        out.append(f'<li>{ICONOS["mail"]}<a href="mailto:{esc(ct["correo"])}">{esc(ct["correo"])}</a></li>')
    return "".join(out)


def sec_visita(ctx):
    c, v = ctx.c, ctx.r["visita"]
    q = mapa_q(c)
    tit = titulo(ctx, "Visitanos", c.get("visita_titulo") or "¿Dónde estamos?", "", centro=(v == "centrado"))
    mapa = (f'<iframe src="https://www.google.com/maps?q={urllib.parse.quote(q)}&output=embed" loading="lazy" title="Mapa"></iframe>' if q else "")
    llegar = f'<a class="btn alt" href="https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(q)}" target="_blank" rel="noopener">{ICONOS["pin"]} Cómo llegar</a>' if q else ""
    dire = esc(c.get("direccion") or c.get("ubicacion"))
    hor = horario_html(c)
    if v == "mapa_lado":
        return (f'<div class="w vi-lado"><div>{tit}<p class="dir">{ICONOS["pin"]}{dire}</p>'
                f'{f"<ul class=hor>{hor}</ul>" if hor else ""}<ul class="cto">{contacto_items(c)}</ul>{redes(c)}</div><div class="mapa">{mapa}</div></div>')
    if v == "tarjetas":
        cards = []
        if hor:
            cards.append(f'<div class="card"><span class="ic">{ICONOS["reloj"]}</span><h3>Horario</h3><ul class="hor">{hor}</ul></div>')
        if dire:
            cards.append(f'<div class="card"><span class="ic">{ICONOS["pin"]}</span><h3>Ubicación</h3><p class="muted">{dire}</p>{llegar}</div>')
        cards.append(f'<div class="card"><span class="ic">{ICONOS["tel"]}</span><h3>Contacto</h3><ul class="cto">{contacto_items(c)}</ul>{redes(c)}</div>')
        return f'<div class="w">{tit}<div class="vi-tar">{"".join(cards)}</div>{f"<div class=mapa>{mapa}</div>" if mapa else ""}</div>'
    chips = "".join(f'<span class="chip">{esc(x.get("dias"))} · {esc(x.get("horas"))}</span>' for x in lista(c.get("horario")))
    return f'<div class="w vi-cen">{tit}<p class="dirg">{dire}</p><div class="chips">{chips}</div><div class="acc ce">{llegar}</div></div>'


def sec_cierre(ctx):
    c, v = ctx.c, ctx.r["cierre"]
    ci = c.get("cierre") or {}
    t = esc(ci.get("titulo") or ctx.rub["cierre"])
    x = esc(ci.get("texto") or "Respondemos rápido por WhatsApp.")
    boton = f'<a class="btn{" inv" if v == "franja" else ""} lg" href="{esc(wa_link(c))}" target="_blank" rel="noopener">{ICONOS["wa"]} Escribinos por WhatsApp</a>'
    if v == "franja":
        return f'<div class="w ci-fr"><h2>{t}</h2><p class="lead">{x}</p>{boton}{redes(c)}</div>'
    if v == "dividido":
        return f'<div class="w ci-div">{img(foto(c, "cierre", 4), "", "f fm")}<div><h2>{t}</h2><p class="lead muted">{x}</p>{boton}{redes(c)}</div></div>'
    return f'<div class="w ci-sim"><h2>{t}</h2><p class="lead muted">{x}</p>{boton}{redes(c)}</div>'


def pie(ctx, secciones):
    c, v = ctx.c, ctx.r["pie"]
    nota = "Sitio demo · Propuesta de diseño"
    nombre = esc(c.get("nombre"))
    if v == "columnas":
        return (f'<footer class="pi-col"><div class="w cols"><div><p class="mc">{marca(c)}</p><p class="muted">{esc(c.get("descripcion"))}</p></div>'
                f'<nav>{enlaces(ctx, secciones)}<a href="#contacto">Contacto</a></nav><ul class="cto">{contacto_items(c)}</ul></div>'
                f'<div class="w nota">{nota}</div></footer>')
    if v == "gigante":
        return (f'<footer class="pi-gig"><div class="w fila"><nav>{enlaces(ctx, secciones)}</nav>{redes(c)}</div>'
                f'<p class="gig">{nombre}</p><div class="w nota">{nota}</div></footer>')
    return f'<footer class="pi-sim"><p class="mc">{marca(c)}</p><p>{esc(c.get("ubicacion"))}</p><p class="nota">{nota}</p></footer>'

# ---------------------------------------------------------------- CSS

CSS_BASE = """
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;scroll-padding-top:90px}
body{font-family:var(--fb);background:var(--bg);color:var(--ink);line-height:1.65;font-size:17px;-webkit-font-smoothing:antialiased;overflow-x:hidden}
img{max-width:100%;display:block}
a{color:inherit;text-decoration:none}
ul{list-style:none}
.w{width:min(1160px,90%);margin-inline:auto}
h1,h2,h3{font-family:var(--fh);font-weight:var(--hw);line-height:1.08;letter-spacing:-.01em}
h1{font-size:clamp(2.6rem,5.8vw,4.8rem)}
h2{font-size:clamp(2rem,4vw,3rem);margin-bottom:.5em}
h3{font-size:1.28rem;line-height:1.25;margin-bottom:.35em}
p+p{margin-top:1em}
.muted{color:var(--muted)}
.lead{font-size:1.15rem;max-width:58ch}
.hero h1+.lead{margin-top:20px}
.etq{font-size:.78rem;letter-spacing:.18em;text-transform:uppercase;font-weight:600;color:var(--pri);margin-bottom:14px}
.etq b{font-family:var(--fh);font-size:1rem;margin-right:6px}
.tt{margin-bottom:clamp(32px,5vw,56px)}
.tt.ce{text-align:center}.tt.ce .lead{margin-inline:auto}
h2.sb::after{content:"";display:block;width:64px;height:4px;background:var(--pri);margin-top:18px;border-radius:4px}
.tt.ce h2.sb::after{margin-inline:auto}
h2.xl{font-size:clamp(2.6rem,6.4vw,5rem);padding-bottom:.35em;border-bottom:1px solid var(--line)}
.s{padding:clamp(70px,9vw,124px) 0}
.t2{background:var(--surface)}
.t3{background:var(--ink);color:var(--bg)}.t3 .muted{color:color-mix(in srgb,var(--bg) 72%,transparent)}.t3 .etq{color:var(--acc)}
.limpio .s+.s{border-top:1px solid var(--line)}
.tp{background:var(--pri);color:var(--pri-ink)}.tp .etq{color:inherit;opacity:.8}
.btn{display:inline-flex;align-items:center;gap:.55em;padding:.9em 1.5em;background:var(--pri);color:var(--pri-ink);border:2px solid var(--pri);border-radius:var(--rb);font-weight:600;font-size:.97rem;line-height:1.1;transition:transform .2s,box-shadow .2s;cursor:pointer}
.btn:hover{transform:translateY(-2px);box-shadow:0 12px 26px -12px var(--pri)}
.btn.alt{background:transparent;color:inherit;border-color:color-mix(in srgb,currentColor 35%,transparent)}
.btn.inv{background:var(--pri-ink);color:var(--pri);border-color:var(--pri-ink)}
.btn.sm{padding:.6em 1.05em;font-size:.88rem}
.btn.lg{padding:1.05em 1.9em;font-size:1.05rem}
.btn svg{width:1.2em;height:1.2em;flex:none}
.acc{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}.acc.ce{justify-content:center}
.f{width:100%;height:100%;object-fit:cover;border-radius:var(--r)}
.card{background:color-mix(in srgb,currentColor 4%,transparent);border:1px solid var(--line);border-radius:var(--r);overflow:hidden}
.datos{display:flex;flex-wrap:wrap;gap:16px 40px;margin-top:32px}
.dt b{display:block;font-family:var(--fh);font-size:2.4rem;line-height:1;color:var(--pri)}
.dt span{font-size:.9rem;color:var(--muted)}
.redes{display:flex;gap:10px;margin-top:22px}
.redes a{width:42px;height:42px;display:grid;place-items:center;border:1px solid color-mix(in srgb,currentColor 25%,transparent);border-radius:999px;transition:background .2s}
.redes a:hover{background:color-mix(in srgb,currentColor 10%,transparent)}
.redes svg{width:20px;height:20px}
.mc{display:inline-flex;align-items:center;gap:10px;font-family:var(--fh);font-weight:var(--hw);font-size:1.35rem;line-height:1}
.mc .lg{height:44px;width:auto;border-radius:6px}
.wa-f{position:fixed;right:18px;bottom:18px;z-index:60;width:58px;height:58px;border-radius:50%;background:#25d366;color:#fff;display:grid;place-items:center;box-shadow:0 10px 30px -8px rgba(0,0,0,.45);transition:transform .2s}
.wa-f:hover{transform:scale(1.07)}.wa-f svg{width:30px;height:30px}
.rv{opacity:0;transform:translateY(22px);transition:opacity .7s ease,transform .7s ease}.rv.on{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.rv{opacity:1;transform:none;transition:none}html{scroll-behavior:auto}}
.hb{display:none;width:44px;height:44px;cursor:pointer;position:relative}
.hb span,.hb span::before,.hb span::after{position:absolute;left:11px;width:22px;height:2px;background:currentColor;content:"";transition:transform .25s}
.hb span{top:21px}.hb span::before{top:-7px;left:0}.hb span::after{top:7px;left:0}
#m:checked+.hb span{background:transparent}#m:checked+.hb span::before{transform:translateY(7px) rotate(45deg)}#m:checked+.hb span::after{transform:translateY(-7px) rotate(-45deg)}
@media (max-width:860px){
 .hb{display:block}
 .nv .lk{position:fixed;left:0;right:0;top:var(--nvh,72px);flex-direction:column;align-items:flex-start;background:var(--bg);color:var(--ink);padding:26px 5%;gap:20px;font-size:1.1rem;border-bottom:1px solid var(--line);transform:translateY(-140%);transition:transform .3s;z-index:-1}
 #m:checked~.lk{transform:none}
}
"""

CSS = {
"forma": {
 "recto": ":root{--r:0px;--rb:0px}",
 "suave": ":root{--r:12px;--rb:8px}",
 "redondo": ":root{--r:26px;--rb:999px}",
},
"marco": {
 "normal": "",
 "arco": ".fm{border-radius:999px 999px var(--r) var(--r)}",
 "desfase": ".fm{box-shadow:18px 18px 0 0 var(--acc)}@media(max-width:700px){.fm{box-shadow:10px 10px 0 0 var(--acc)}}",
},
"nav": {
 "barra": """.nv{position:sticky;top:0;z-index:50;background:color-mix(in srgb,var(--bg) 90%,transparent);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.nvi{display:flex;align-items:center;justify-content:space-between;height:72px}
.lk{display:flex;align-items:center;gap:30px;font-size:.95rem;font-weight:500}.lk a:not(.btn):hover{color:var(--pri)}""",
 "centrado": """.nv{border-bottom:1px solid var(--line);background:var(--bg);position:relative;z-index:50}
.nvi{display:flex;flex-direction:column;align-items:center;padding:26px 0 0}
.nv-centro .mc{font-size:2rem;margin-bottom:18px}
.lk{display:flex;gap:36px;padding:14px 0;border-top:1px solid var(--line);width:100%;justify-content:center;font-size:.82rem;letter-spacing:.14em;text-transform:uppercase;font-weight:600}
.lk a:hover{color:var(--pri)}
@media(max-width:860px){.nvi{flex-direction:row;justify-content:space-between;padding:14px 0;height:72px}.nv-centro .mc{font-size:1.4rem;margin:0}.lk{border:0}}""",
 "flotante": """.nv{position:fixed;top:14px;left:0;right:0;z-index:50;display:flex;justify-content:center;pointer-events:none;--nvh:86px}
.nvi{pointer-events:auto;width:min(1120px,94%);display:flex;align-items:center;justify-content:space-between;height:62px;padding:0 10px 0 22px;background:color-mix(in srgb,var(--bg) 86%,transparent);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid var(--line);border-radius:calc(var(--rb) + 8px);box-shadow:0 12px 34px -18px rgba(0,0,0,.35)}
.nvi .mc{font-size:1.15rem}.nvi .mc .lg{height:36px}
.lk{display:flex;align-items:center;gap:26px;font-size:.93rem;font-weight:500}.lk a:not(.btn):hover{color:var(--pri)}
.hero:not(.h-full):not(.h-card){padding-top:96px}""",
 "minimo": """.nv{position:sticky;top:0;z-index:50;background:var(--bg);border-bottom:1px solid var(--line)}
.nvi{display:flex;align-items:center;justify-content:space-between;height:72px}
.nvd{display:flex;align-items:center;gap:10px}
.mbtn{cursor:pointer;padding:.6em 1.1em;border:1px solid color-mix(in srgb,currentColor 30%,transparent);border-radius:var(--rb);font-size:.88rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.nv-min .lk{position:fixed;inset:72px 0 0 0;background:var(--bg);display:flex;flex-direction:column;justify-content:center;align-items:center;gap:18px;font-family:var(--fh);font-weight:var(--hw);font-size:clamp(2rem,6vw,3.4rem);opacity:0;visibility:hidden;transition:opacity .3s,visibility .3s;transform:none;z-index:1}
.nv-min #m:checked~.lk{opacity:1;visibility:visible}.nv-min .lk a:hover{color:var(--pri)}
@media(max-width:520px){.nvd .btn.sm{display:none}}""",
},
"hero": {
 "dividido": """.h-div .hg{display:grid;grid-template-columns:1.05fr 1fr;gap:clamp(32px,6vw,80px);align-items:center;padding:clamp(48px,7vw,100px) 0}
.h-div .hi{aspect-ratio:4/5;max-height:640px}
@media(max-width:860px){.h-div .hg{grid-template-columns:1fr}.h-div .hi{aspect-ratio:4/3}}""",
 "pantalla": """.h-full{position:relative;min-height:max(600px,calc(100svh - 72px));display:flex;align-items:flex-end;color:#fff;overflow:hidden}
.h-full .bgi{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.h-full::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15) 0%,rgba(0,0,0,.25) 40%,rgba(0,0,0,.72) 100%)}
.h-full .hc{position:relative;z-index:1;padding:140px 0 clamp(56px,8vw,96px)}
.h-full .etq{color:#fff;opacity:.85}.h-full h1{font-size:clamp(3rem,8vw,6.4rem);max-width:14ch}
.h-full .btn.alt{color:#fff;border-color:rgba(255,255,255,.6)}""",
 "tipografico": """.h-tipo{padding:clamp(56px,8vw,110px) 0 0;overflow:hidden}
.h-tipo h1{font-size:clamp(3.2rem,11vw,9rem);line-height:.95;letter-spacing:-.03em;max-width:12ch}
.h-tipo .hb2{display:flex;justify-content:space-between;align-items:flex-end;gap:32px;margin-top:28px;flex-wrap:wrap}
.h-tipo .hb2 .acc{margin-top:0}
.h-tipo .tira{display:grid;grid-template-columns:1fr 1.3fr 1fr;gap:16px;margin-top:clamp(40px,6vw,72px);padding-bottom:clamp(56px,7vw,90px)}
.h-tipo .tira .f{aspect-ratio:3/4;height:auto}.h-tipo .tira .f:nth-child(2){aspect-ratio:auto;transform:translateY(36px)}
@media(max-width:700px){.h-tipo .tira{grid-template-columns:1fr 1fr}.h-tipo .tira .f:nth-child(3){display:none}.h-tipo .tira .f:nth-child(2){transform:none;aspect-ratio:3/4}}""",
 "mosaico": """.h-mos .hg{display:grid;grid-template-columns:1fr 1.15fr;gap:clamp(32px,5vw,64px);align-items:center;padding:clamp(48px,6vw,90px) 0}
.h-mos .col{display:grid;grid-template-columns:1.2fr 1fr;grid-template-rows:240px 240px;gap:14px}
.h-mos .col .f:first-child{grid-row:span 2}
@media(max-width:860px){.h-mos .hg{grid-template-columns:1fr}.h-mos .col{grid-template-rows:170px 170px}}""",
 "tarjeta": """.h-card{position:relative;min-height:max(620px,calc(100svh - 72px));display:flex;align-items:flex-end;overflow:hidden}
.h-card .bgi{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.h-card .hcw{position:relative;z-index:1;padding:140px 0 clamp(40px,6vw,72px)}
.h-card .card{background:var(--bg);max-width:580px;padding:clamp(28px,4vw,52px);box-shadow:0 30px 60px -30px rgba(0,0,0,.5);border:0}
.h-card h1{font-size:clamp(2.2rem,4.6vw,3.8rem)}""",
},
"sobre": {
 "lado": """.so-lado{display:grid;grid-template-columns:.9fr 1.1fr;gap:clamp(32px,6vw,88px);align-items:center}
.so-lado .soi{aspect-ratio:4/5}
@media(max-width:860px){.so-lado{grid-template-columns:1fr}.so-lado .soi{aspect-ratio:16/11}}""",
 "cifras": """.so-cif{text-align:center}.so-cif .txt{max-width:720px;margin:0 auto;font-size:1.1rem}
.so-cif .datos{justify-content:center;gap:24px;margin-top:56px;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}
.so-cif .dt{padding:28px 16px;border-top:2px solid var(--pri)}.so-cif .dt b{font-size:3.2rem}""",
 "cita": """.so-cita{display:grid;grid-template-columns:auto 1fr;gap:16px 48px;align-items:center}
.so-cita .ci{width:clamp(140px,20vw,240px);height:clamp(140px,20vw,240px);border-radius:50%;grid-row:span 1}
.so-cita blockquote{font-family:var(--fh);font-size:clamp(1.6rem,3.2vw,2.5rem);line-height:1.25;position:relative}
.so-cita blockquote::before{content:"“";position:absolute;left:-.15em;top:-.55em;font-size:3.4em;color:var(--pri);opacity:.35;line-height:1}
.so-cita .cols{grid-column:1/-1;columns:2 320px;column-gap:56px;margin-top:40px}.so-cita .cols p{break-inside:avoid}
.so-cita .datos{grid-column:1/-1}
@media(max-width:700px){.so-cita{grid-template-columns:1fr}}""",
 "columnas": """.so-col{display:grid;grid-template-columns:1fr 1.35fr;gap:clamp(32px,6vw,96px);align-items:start}
.so-col .pin{position:sticky;top:110px}.so-col p{font-size:1.08rem}
@media(max-width:860px){.so-col{grid-template-columns:1fr}.so-col .pin{position:static}}""",
},
"servicios": {
 "tarjetas": """.sv-tar{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px}
.sv-tar .ci{aspect-ratio:4/3;border-radius:0;height:auto}.sv-tar .cb{padding:24px}
.pr{display:inline-block;margin-top:12px;font-weight:700;color:var(--pri)}""",
 "lista": """.sv-lista{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:30px 64px}
.sv-lista .ln{display:flex;align-items:baseline;gap:12px}.sv-lista .ln h3{margin:0}
.sv-lista .ln i{flex:1;border-bottom:2px dotted color-mix(in srgb,currentColor 30%,transparent);transform:translateY(-5px)}
.sv-lista .it>p{margin-top:6px;font-size:.96rem}
.pr{font-weight:700;color:var(--pri);white-space:nowrap}
@media(max-width:420px){.sv-lista{grid-template-columns:1fr}}""",
 "zigzag": """.sv-zz{display:flex;flex-direction:column;gap:clamp(48px,7vw,96px)}
.zz{display:grid;grid-template-columns:1fr 1fr;gap:clamp(28px,6vw,80px);align-items:center}
.zz .f{aspect-ratio:5/4;height:auto}.zz:nth-child(even) .f{order:2}
.zz .num{font-family:var(--fh);font-size:3.2rem;line-height:1;color:var(--pri);opacity:.5;margin-bottom:10px}
.zz h3{font-size:clamp(1.5rem,2.6vw,2.1rem)}.pr{display:inline-block;margin-top:14px;font-weight:700;color:var(--pri)}
@media(max-width:760px){.zz{grid-template-columns:1fr}.zz:nth-child(even) .f{order:0}}""",
 "acordeon": """.sv-acc{display:grid;grid-template-columns:.85fr 1.15fr;gap:clamp(32px,6vw,80px);align-items:start}
.sv-acc .ai{position:sticky;top:110px;aspect-ratio:3/4}
.sv-acc details{border-bottom:1px solid var(--line);padding:20px 0}
.sv-acc summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;gap:16px;font-family:var(--fh);font-weight:var(--hw);font-size:1.3rem;align-items:center}
.sv-acc summary::-webkit-details-marker{display:none}
.sv-acc summary::after{content:"+";font-family:var(--fb);font-weight:400;font-size:1.6rem;color:var(--pri);transition:transform .25s}
.sv-acc details[open] summary::after{transform:rotate(45deg)}
.sv-acc summary .pr{margin-left:auto;font-family:var(--fb);font-size:1rem;font-weight:700;color:var(--pri)}
.sv-acc details p{margin-top:10px;max-width:60ch}
@media(max-width:860px){.sv-acc{grid-template-columns:1fr}.sv-acc .ai{position:static;aspect-ratio:16/10}}""",
 "numerado": """.sv-num{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:48px 40px}
.sv-num article{border-top:1px solid var(--line);padding-top:22px}
.sv-num .nm{display:block;font-family:var(--fh);font-size:3.6rem;line-height:1;color:transparent;-webkit-text-stroke:1.5px var(--pri);margin-bottom:16px}
.pr{display:inline-block;margin-top:12px;font-weight:700;color:var(--pri)}""",
},
"destacado": {
 "franja": ".de-fr{text-align:center;max-width:820px}.de-fr .lead{margin:0 auto 30px}.de-fr h2{font-size:clamp(2.2rem,5vw,3.8rem)}",
 "dividida": """.de-div{display:grid;grid-template-columns:1fr 1fr;min-height:520px}
.de-div .f{border-radius:0;min-height:320px}
.de-div .dp{background:var(--pri);color:var(--pri-ink);padding:clamp(40px,7vw,100px);display:flex;flex-direction:column;justify-content:center;align-items:flex-start}
.de-div .dp .etq{color:inherit;opacity:.8}.de-div .dp .lead{margin-bottom:30px}
@media(max-width:760px){.de-div{grid-template-columns:1fr}}""",
 "contorno": """.de-con{border:2px dashed var(--pri);border-radius:var(--r);padding:clamp(28px,5vw,60px);display:flex;justify-content:space-between;align-items:center;gap:32px;flex-wrap:wrap}
.de-con>div{max-width:640px}.de-con h2{margin-bottom:.3em}""",
},
"pasos": {
 "linea": """.pa-linea{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:32px;position:relative;text-align:center}
.pa-linea .ps{position:relative}
.pa-linea .ps b{display:grid;place-items:center;width:60px;height:60px;margin:0 auto 20px;border-radius:50%;background:var(--pri);color:var(--pri-ink);font-family:var(--fh);font-size:1.5rem;position:relative;z-index:1}
.pa-linea .ps:not(:last-child)::after{content:"";position:absolute;top:30px;left:calc(50% + 40px);right:calc(-50% + 24px);height:2px;background:var(--line)}
@media(max-width:700px){.pa-linea .ps::after{display:none}}""",
 "tarjetas": """.pa-tarjetas{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:20px}
.pa-tarjetas .ps{background:color-mix(in srgb,currentColor 4%,transparent);border:1px solid var(--line);border-radius:var(--r);padding:30px}
.pa-tarjetas .ps b{display:inline-block;font-family:var(--fh);font-size:.85rem;padding:.35em .8em;border-radius:var(--rb);background:var(--acc);color:var(--bg);margin-bottom:18px}""",
},
"testimonios": {
 "rejilla": """.te-rej{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px}
.te-rej .card{padding:30px}blockquote{font-size:1.05rem}figcaption{margin-top:16px;font-weight:600;color:var(--pri)}""",
 "grande": """.te-gr .big{text-align:center;max-width:900px;margin:0 auto}
.te-gr .big blockquote{font-family:var(--fh);font-size:clamp(1.6rem,3.4vw,2.6rem);line-height:1.25}
figcaption{margin-top:18px;font-weight:600;color:var(--pri)}
.te-gr .rs{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:32px;margin-top:64px;border-top:1px solid var(--line);padding-top:40px}""",
},
"galeria": {
 "cuadricula": ".ga-cuadricula{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}.ga-cuadricula .f{aspect-ratio:1;height:auto}",
 "mosaico": ".ga-mosaico{columns:3 240px;column-gap:14px}.ga-mosaico .f{height:auto;margin-bottom:14px;break-inside:avoid}",
 "carrusel": """.ga-head{display:flex;justify-content:space-between;align-items:flex-end;gap:20px}
.flechas{display:flex;gap:8px;margin-bottom:clamp(32px,5vw,56px)}
.flechas button{width:50px;height:50px;border-radius:var(--rb);border:1px solid color-mix(in srgb,currentColor 30%,transparent);background:transparent;color:inherit;font-size:1.2rem;cursor:pointer}
.flechas button:hover{background:var(--pri);color:var(--pri-ink);border-color:var(--pri)}
.ga-car{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding:0 max(5vw,calc((100vw - 1160px)/2)) 12px;scrollbar-width:none}
.ga-car::-webkit-scrollbar{display:none}
.ga-car .f{flex:0 0 clamp(240px,30vw,360px);aspect-ratio:3/4;height:auto;scroll-snap-align:start}""",
 "destacada": """.ga-destacada{display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:clamp(150px,18vw,230px);gap:12px}
.ga-destacada .f:first-child{grid-column:span 2;grid-row:span 2}
@media(max-width:700px){.ga-destacada{grid-template-columns:repeat(2,1fr)}}""",
},
"visita": {
 "mapa_lado": """.vi-lado{display:grid;grid-template-columns:1fr 1.15fr;gap:clamp(32px,5vw,72px);align-items:stretch}
.dir{display:flex;gap:10px;align-items:flex-start;font-size:1.08rem}.dir svg,.cto svg{width:20px;height:20px;flex:none;color:var(--pri);margin-top:4px}
.hor{margin:24px 0;border-top:1px solid var(--line)}.hor li{display:flex;justify-content:space-between;gap:16px;padding:12px 0;border-bottom:1px solid var(--line)}
.cto li{display:flex;gap:10px;margin:10px 0}.cto a:hover{color:var(--pri)}
.vi-lado .mapa iframe{width:100%;height:100%;min-height:400px;border:0;border-radius:var(--r)}
@media(max-width:860px){.vi-lado{grid-template-columns:1fr}}""",
 "tarjetas": """.vi-tar{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}
.vi-tar .card{padding:30px}.vi-tar .ic{display:grid;place-items:center;width:52px;height:52px;border-radius:var(--rb);background:var(--pri);color:var(--pri-ink);margin-bottom:18px}.vi-tar .ic svg{width:24px;height:24px}
.vi-tar .btn{margin-top:18px}
.hor li{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px solid var(--line)}
.cto li{display:flex;gap:10px;margin:10px 0}.cto svg{width:20px;height:20px;flex:none;color:var(--pri);margin-top:3px}
.mapa iframe{width:100%;height:380px;border:0;border-radius:var(--r);margin-top:20px}""",
 "centrado": """.vi-cen{text-align:center}.vi-cen .dirg{font-family:var(--fh);font-size:clamp(1.5rem,3vw,2.2rem);max-width:30ch;margin:0 auto}
.chips{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:28px}
.chip{padding:.6em 1.1em;border-radius:var(--rb);border:1px solid var(--line);font-size:.95rem}""",
},
"cierre": {
 "franja": ".ci-fr{text-align:center}.ci-fr h2{font-size:clamp(2.6rem,7vw,5.4rem)}.ci-fr .lead{margin:0 auto 32px}.ci-fr .redes{justify-content:center;margin-top:30px}",
 "dividido": """.ci-div{display:grid;grid-template-columns:1fr 1fr;gap:clamp(32px,6vw,80px);align-items:center}
.ci-div .f{aspect-ratio:1;height:auto}.ci-div h2{font-size:clamp(2.2rem,5vw,3.8rem)}.ci-div .lead{margin-bottom:28px}
@media(max-width:760px){.ci-div{grid-template-columns:1fr}}""",
 "simple": ".ci-sim{text-align:center;max-width:760px}.ci-sim h2{font-size:clamp(2.2rem,5vw,3.6rem)}.ci-sim .lead{margin:0 auto 30px}.ci-sim .redes{justify-content:center;margin-top:28px}",
},
"pie": {
 "simple": "footer{padding:48px 0;text-align:center;border-top:1px solid var(--line);font-size:.92rem}.pi-sim .mc{margin-bottom:8px}.nota{color:var(--muted);font-size:.82rem;margin-top:8px}",
 "columnas": """footer{background:var(--ink);color:var(--bg);padding:64px 0 28px;font-size:.95rem}
footer .muted{color:color-mix(in srgb,var(--bg) 65%,transparent);margin-top:14px;max-width:36ch}
.pi-col .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:40px}
.pi-col nav{display:flex;flex-direction:column;gap:10px}.pi-col nav a:hover{color:var(--acc)}
.cto li{display:flex;gap:10px;margin:0 0 10px}.cto svg{width:18px;height:18px;flex:none;margin-top:3px}
.nota{margin-top:48px;padding-top:20px;border-top:1px solid color-mix(in srgb,var(--bg) 18%,transparent);font-size:.8rem;opacity:.65}
@media(max-width:760px){.pi-col .cols{grid-template-columns:1fr}}""",
 "gigante": """footer{padding:56px 0 24px;overflow:hidden;border-top:1px solid var(--line)}
.pi-gig .fila{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:20px}
.pi-gig nav{display:flex;gap:24px;flex-wrap:wrap}.pi-gig nav a:hover{color:var(--pri)}.pi-gig .redes{margin:0}
.gig{font-family:var(--fh);font-weight:var(--hw);font-size:clamp(3rem,13vw,11rem);line-height:.9;letter-spacing:-.04em;text-align:center;margin:40px 0 24px;color:var(--pri);white-space:nowrap;overflow:hidden;text-overflow:clip}
.nota{color:var(--muted);font-size:.8rem;text-align:center}""",
},
}

JS = """
(function(){
var m=document.getElementById('m');
document.querySelectorAll('.lk a').forEach(function(a){a.addEventListener('click',function(){if(m)m.checked=false})});
var el=document.querySelectorAll('section.s .w>*,section.s .ga-car');
if('IntersectionObserver' in window){
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}})},{threshold:.12});
 el.forEach(function(x){x.classList.add('rv');io.observe(x)});
}
var car=document.querySelector('.ga-car');
document.querySelectorAll('.flechas button').forEach(function(b){b.addEventListener('click',function(){
 car.scrollBy({left:(+b.dataset.d)*car.clientWidth*0.8,behavior:'smooth'})})});
})();
"""

# ---------------------------------------------------------------- armado

def armar(c, r):
    ctx = Ctx(c, r)
    pal = PALETAS[r["paleta"]]
    _, bg, surface, ink, muted, pri, acc = pal
    colores = c.get("colores") or {}
    pri = colores.get("primario") or pri
    acc = colores.get("acento") or acc
    pri_ink = "#141414" if luminancia(pri) > 0.42 else "#ffffff"
    tip = TIPOGRAFIAS[r["tipografia"]]

    disponibles = {
        "sobre": bool(c.get("sobre")),
        "servicios": bool((c.get("servicios") or {}).get("items")),
        "destacado": bool(c.get("destacado")),
        "pasos": bool((c.get("pasos") or {}).get("items")),
        "testimonios": bool((c.get("testimonios") or {}).get("items")),
        "galeria": len(lista(c.get("galeria"))) >= 3,
    }
    medio = [s for s in ORDENES[r["orden"]] if disponibles.get(s)]
    tiene_visita = bool(c.get("horario") or mapa_q(c))
    secciones = medio + (["visita"] if tiene_visita else [])

    constructores = {"sobre": sec_sobre, "servicios": sec_servicios, "destacado": sec_destacado,
                     "pasos": sec_pasos, "testimonios": sec_testimonios, "galeria": sec_galeria, "visita": sec_visita}

    # tonos de fondo según el ritmo
    propias = {"destacado": {"franja": "tp", "dividida": "nopad"}.get(r["destacado"], "")}
    cuerpo, k = [], 0
    bloque_oscuro = "servicios" if "servicios" in secciones else (secciones[0] if secciones else "")
    for s in secciones:
        tono = propias.get(s, None)
        if tono is None or tono == "":
            if r["ritmo"] == "alterna":
                tono = "t2" if k % 2 == 0 else ""
            elif r["ritmo"] == "bloques":
                tono = "t3" if s == bloque_oscuro else ""
            else:
                tono = ""
            k += 1
        cls = "s " + tono if tono != "nopad" else ""
        cuerpo.append(f'<section class="{cls.strip()}" id="{s}">{constructores[s](ctx)}</section>')

    cierre_cls = {"franja": "s tp", "dividido": "s t2", "simple": "s"}[r["cierre"]]
    if r["cierre"] == "simple" and r["ritmo"] == "alterna" and k % 2 == 0:
        cierre_cls = "s t2"
    cuerpo.append(f'<section class="{cierre_cls}" id="contacto">{sec_cierre(ctx)}</section>')

    css = [CSS_BASE]
    for ranura in ("forma", "marco", "nav", "hero"):
        css.append(CSS[ranura][r[ranura]])
    for s in secciones:
        css.append(CSS[s][r[s]])
    css.append(CSS["cierre"][r["cierre"]])
    css.append(CSS["pie"][r["pie"]])
    raiz = (f":root{{--bg:{bg};--surface:{surface};--ink:{ink};--muted:{muted};--pri:{pri};--acc:{acc};--pri-ink:{pri_ink};"
            f"--line:color-mix(in srgb,{ink} 13%,transparent);--fh:'{tip[1]}',Georgia,serif;--hw:{tip[2]};--fb:'{tip[3]}',system-ui,sans-serif}}")
    if tip[1] in ("Bricolage Grotesque", "Space Grotesk", "Archivo Black", "Baloo 2", "Syne", "Josefin Sans"):
        raiz = raiz.replace("Georgia,serif", "system-ui,sans-serif")

    titulo_pag = f"{c.get('nombre')}" + (f" · {c.get('lema')}" if c.get("lema") else "") + \
        (f" | {c.get('ubicacion')}" if c.get("ubicacion") else "")
    estilos = raiz + "\n" + "\n".join(x for x in css if x)
    body_cls = r["ritmo"]
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>{esc(titulo_pag)}</title>
<meta name="description" content="{esc(c.get('descripcion'))}">
<meta name="generator" content="generador-demos · {esc(' '.join(f'{k}={v}' for k, v in r.items()))}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={tip[4]}&display=swap" rel="stylesheet">
<style>
{estilos}
</style>
</head>
<body class="{body_cls}">
{nav(ctx, secciones)}
<main>
{hero(ctx)}
{chr(10).join(cuerpo)}
</main>
{pie(ctx, secciones)}
<a class="wa-f" href="{esc(wa_link(c))}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">{ICONOS['wa']}</a>
<script>{JS}</script>
</body>
</html>
"""

# ---------------------------------------------------------------- CLI

def parse_fijar(texto):
    out = {}
    for par in filter(None, (texto or "").split(",")):
        if "=" not in par:
            sys.exit(f"--fijar: '{par}' no tiene la forma ranura=variante")
        k, v = (x.strip() for x in par.split("=", 1))
        if k not in VARIANTES:
            sys.exit(f"--fijar: ranura desconocida '{k}'. Opciones: {', '.join(VARIANTES)}")
        if v not in VARIANTES[k]:
            sys.exit(f"--fijar: '{v}' no es variante de {k}. Opciones: {', '.join(VARIANTES[k])}")
        out[k] = v
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--nueva-estructura", action="store_true", help="ignora la receta guardada y elige otra")
    ap.add_argument("--fijar", default="", help="ranura=variante,... para forzar piezas")
    ap.add_argument("--variantes", action="store_true", help="lista ranuras y variantes")
    ap.add_argument("--salida", help="ruta del HTML (por defecto <slug>/index.html)")
    ap.add_argument("--sin-guardar", action="store_true", help="no escribe receta.json")
    a = ap.parse_args()

    if a.variantes:
        for k, v in VARIANTES.items():
            print(f"{k:12} {', '.join(v)}")
        return
    if not a.slug:
        ap.error("falta el slug (nombre de la carpeta del demo)")

    carpeta = os.path.join(RAIZ, a.slug)
    with open(os.path.join(carpeta, "contenido.json"), encoding="utf-8") as f:
        c = json.load(f)
    fijar = parse_fijar(a.fijar)

    ruta_receta = os.path.join(carpeta, "receta.json")
    guardada = None
    if os.path.exists(ruta_receta) and not a.nueva_estructura:
        with open(ruta_receta, encoding="utf-8") as f:
            guardada = json.load(f)
    if a.nueva_estructura and os.path.exists(ruta_receta):
        with open(ruta_receta, encoding="utf-8") as f:
            vieja = json.load(f).get("estructura", {})
        semilla = vieja  # se cuenta como la más reciente para no repetirla
    else:
        semilla = None

    if guardada:
        receta = elegir_receta(c, a.slug, fijar, base=guardada.get("estructura"))
        creado = guardada.get("creado")
    else:
        receta = elegir_receta_evitando(c, a.slug, fijar, semilla)
        creado = datetime.datetime.now().isoformat(timespec="seconds")

    pagina = armar(c, receta)
    salida = a.salida or os.path.join(carpeta, "index.html")
    with open(salida, "w", encoding="utf-8") as f:
        f.write(pagina)
    if not a.sin_guardar:
        with open(ruta_receta, "w", encoding="utf-8") as f:
            json.dump({"creado": creado, "estructura": receta}, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(f"Listo: {os.path.relpath(salida, RAIZ) if salida.startswith(RAIZ) else salida}")
    for k, v in receta.items():
        print(f"  {k:12} {v}")


def elegir_receta_evitando(c, slug, fijar, vieja):
    if not vieja:
        return elegir_receta(c, slug, fijar)
    global recetas_previas
    original = recetas_previas
    recetas_previas = lambda s: [vieja] * 2 + original(s)[: RECIENTES - 2]
    try:
        return elegir_receta(c, slug, fijar)
    finally:
        recetas_previas = original


if __name__ == "__main__":
    main()
