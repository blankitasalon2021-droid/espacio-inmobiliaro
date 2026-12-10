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
