# Generador de demos (estructura por código)

La IA **ya no escribe el HTML** de los demos. Hace solo dos cosas:

1. Baja las fotos del perfil a `<slug>/img/`.
2. Escribe los textos y datos del negocio en `<slug>/contenido.json`.

Luego se corre:

```
python3 generador/generar.py <slug>
```

El script arma `<slug>/index.html`. Además decide **por código** el menú, la portada, el orden de las secciones, el estilo de cada bloque, la paleta, la tipografía y las formas. También guarda lo elegido en `<slug>/receta.json`.

## Cómo evita que los sitios se parezcan

- Cada pieza tiene de 2 a 14 variantes. Se ven todas con `python3 generador/generar.py --variantes`.
- Para cada pieza se toma la variante **menos usada en los últimos 6 demos**, según los `receta.json` de las otras carpetas. Si hay empate, decide un hash del nombre de la carpeta. Así dos demos seguidos casi nunca comparten estructura.
- La paleta y la tipografía se escogen solo entre las que le quedan bien al rubro.
- Algunas variantes se descartan si el contenido no alcanza. Por ejemplo, la portada "mosaico" pide 3 fotos o más y la galería "destacada" pide 5 o más.
- Al volver a generar el mismo demo se respeta su `receta.json`, así que corregir un texto no le cambia el diseño.

## contenido.json

Solo `nombre`, `rubro` y `contacto.whatsapp` son obligatorios. **Las secciones sin datos simplemente no aparecen.** No hay que inventar testimonios, precios ni cifras. Si no hay datos reales, se omiten.

```json
{
  "nombre": "Nombre del negocio",
  "rubro": "estetica | salud | restaurante | tienda | gimnasio | servicios | ninos | turismo | general",
  "ubicacion": "Pérez Zeledón",
  "lema": "Frase corta (máx. ~9 palabras)",
  "descripcion": "1 o 2 frases sobre qué hacen.",
  "logo": "img/logo.jpg",
  "logo_solo": false,
  "fotos": { "hero": "img/01.jpg", "sobre": "img/02.jpg", "destacado": "img/03.jpg", "cierre": "img/04.jpg" },
  "galeria": ["img/05.jpg", "img/06.jpg", "..."],
  "colores": { "primario": "#b07a4f", "acento": "#6f7d5c" },

  "sobre": {
    "titulo": "Conocé a ...",
    "parrafos": ["...", "..."],
    "datos": [ { "valor": "10 años", "etiqueta": "de experiencia" } ]
  },
  "servicios": {
    "etiqueta": "Menú",
    "titulo": "Lo que preparamos",
    "intro": "Frase corta",
    "items": [ { "nombre": "...", "descripcion": "...", "precio": "₡4.500", "foto": "img/07.jpg" } ]
  },
  "destacado": { "etiqueta": "Promo", "titulo": "...", "texto": "...", "boton": "Pedir", "mensaje_whatsapp": "Hola, quiero la promo" },
  "pasos": { "titulo": "Así de fácil", "items": [ { "titulo": "...", "texto": "..." } ] },
  "testimonios": { "titulo": "...", "items": [ { "texto": "...", "autor": "..." } ] },
  "galeria_titulo": "Nuestro trabajo",
  "horario": [ { "dias": "Lunes a viernes", "horas": "8:00 a. m. – 5:00 p. m." } ],
  "direccion": "Texto de la dirección",
  "mapa": "Búsqueda para Google Maps (ej. 'Nombre, San Isidro de El General, Costa Rica')",
  "visita_titulo": "¿Dónde estamos?",
  "cierre": { "titulo": "Hacé tu pedido", "texto": "Respondemos rápido por WhatsApp." },
  "contacto": {
    "whatsapp": "8888-8888",
    "mensaje_whatsapp": "Hola, vi su página y quisiera información",
    "telefono": "2771-0000",
    "correo": "...",
    "instagram": "https://instagram.com/...",
    "facebook": "https://facebook.com/...",
    "tiktok": "https://tiktok.com/@..."
  }
}
```

Notas:

- `colores` es opcional. Si el logo tiene un color de marca claro, ponelo en `primario`. Si no, el código elige la paleta.
- Si falta `fotos.hero`, `fotos.sobre`, etc., el script usa fotos de la galería.
- Escribí con voseo tico, como en los demos anteriores ("Escribinos", "Conocé").

## Pedidos de cambio (después de creado el demo)

| Lo que piden | Qué hacer |
|---|---|
| Cambiar textos, precios, fotos | Editar `contenido.json` y volver a correr el script |
| Otro color | `contenido.json` → `colores.primario` (y `acento`) **o** `--fijar paleta=salvia` |
| Otra letra | `--fijar tipografia=moderna` |
| Cambiar una sección concreta | `--fijar hero=pantalla` / `servicios=lista` / `galeria=carrusel` ... |
| "Que se vea totalmente distinto" | `--nueva-estructura` (sortea todo de nuevo, evitando la anterior) |

`--fijar` se puede combinar: `--fijar hero=tarjeta,ritmo=bloques,forma=redondo`. Lo fijado queda guardado en `receta.json`.

## Instrucción para CLAUDE.md / comando /demo

Reemplazar el paso "armar sitio" por:

> Armar el sitio con el generador: guardar textos y datos en `<slug>/contenido.json` siguiendo `generador/LEEME.md` y correr `python3 generador/generar.py <slug>`. **No escribir ni editar `index.html` a mano.** Para cambios, editar `contenido.json` o usar `--fijar` / `--nueva-estructura` y volver a correr. Subir también `contenido.json` y `receta.json`.

Los demos viejos (sin `receta.json`) no se tocan. Se pueden pasar al generador creando su `contenido.json`.
