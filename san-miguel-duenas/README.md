# Casa en venta — San Miguel Dueñas, Portal de Las Rosas 2 (Espacio Inmobiliario)

Reel vertical 1080×1920, 30 fps, 65.8 s, narrado por Dani con subtítulos palabra por palabra.
Mismo sistema visual que Bellavista (Cormorant Garamond + Montserrat, #E7D3AF / #661E1A, logo y cierre de marca).
Fuentes y logo se toman de `../bellavista/`.

Estructura: gancho con precio (US$285,000 ≈ Q2.2 M) → ubicación y medidas (8 × 15 m, 188 m²) →
3 habitaciones con baño privado → jardín, corredor tipo español, sala, comedor, cocina → lavandería →
"Espera a ver la terraza" → segundo nivel, terraza con vista, habitación principal → contacto → precio y marca.

Pipeline (se ejecuta desde una carpeta con `src/` = clips originales, `fonts/` y `logo/` enlazados):
1. `scripts/normalize.py` — autorrotación iPhone, encuadre 9:16 a 1080×1920, 60 fps.
2. Transcripción con faster-whisper (medium) → `transcripts.json`.
3. `scripts/edl.py` — lista de edición, voz sincronizada y subtítulos.
4. `scripts/render_segments.py` — corrección de color y cámara lenta nativa (60→30 fps).
5. `scripts/overlay.py` — títulos, datos, píldoras, subtítulos, gradientes de legibilidad y cierre.
6. `scripts/audio.py` + `scripts/music.py` — limpieza de voz, música original, ducking, −14 LUFS / −1 dBTP.
7. `scripts/assemble.py` — montaje final H.264 + AAC.

Los videos originales y renders no se incluyen en el repositorio.

## Versión 2: tres ideas basadas en videos de referencia (dic 2026)
Análisis en `referencias/ficha_referencias.md`. Marca Espacio: Cinzel (+ Great Vibes como acento manuscrito,
licencias OFL en `fonts/`), #E7D3AF / #661E1A / blanco, @espacioinmobiliarioantigua, tarjeta final de `editar-video`.

- `IDEA=1` Precio que sube (~62 s): contador de precio, pin de ubicación, etiquetas de ambiente con línea, logo que se dibuja.
- `IDEA=2` Pero espera… (~66 s): subtítulos grande/chico, pausas de suspenso con flash, acercamientos a Dani, burbuja "ESCRÍBENOS CASA", logo con fundido.
- `IDEA=3` Tour editorial (~64 s): subtítulos finos, tarjetas de foto flotantes ("un adelanto", "spoiler"), disolvencias, logo que se arma.

Uso: `IDEA=n python3 render_segments.py && IDEA=n python3 audio.py && IDEA=n python3 assemble.py`.
`common.py` contiene la tipografía, las animaciones, la tarjeta final y los subtítulos; `audio.py` sintetiza un efecto de sonido por elemento.

## Versión 3 (cambios pedidos)
- Inicio: Dani habla en una sola toma, sin cortes, hasta "Acompáñame".
- "En San Miguel Dueñas, precisamente…": se quitó la toma lenta de la fachada; queda la toma original de Dani.
- "Esta hermosa casa…": entra la habitación con la frase y luego Dani saliendo de la habitación.
- `IDEA=4` Combinación: contador de precio de la idea 1 + letras, estilo, colores y pausas "pero espera…" de la idea 2;
  sin tarjetas ni letras sobre Dani en su toma final.
