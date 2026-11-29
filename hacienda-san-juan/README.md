# Hacienda San Juan — Video inmobiliario (Espacio Inmobiliario)

Edición por código (ffmpeg + Python), 3 versiones de estilo sobre el mismo corte. Narración: Dani Alvarez. Sin música: voz + efectos.

1. `scripts/edl.py` — lista de edición compartida: tomas, tiempos, voz y subtítulos corregidos.
2. `scripts/render_segments.py` — encuadre 9:16, corrección de color, segmentos con colas para transiciones.
3. `scripts/voice.py` — limpieza y nivelación de la voz de Dani.
4. `scripts/gfx.py` — tipografía de marca (Cinzel + Great Vibes), capas animadas, íconos, logo y tarjeta final.
5. `scripts/versions.py` — v1 elegante (logo con fundido), v2 checklist dinámica (logo se arma), v3 historia con Dani (texto detrás de Dani, tarjetas flotantes, logo se dibuja).
6. `scripts/compose.py v1|v2|v3` — composición cuadro a cuadro con transiciones (disolvencia, barrido, zoom blur, flash).
7. `scripts/sfx.py v1|v2|v3` — un efecto por elemento en movimiento, ninguno en el momento emocional, -14 LUFS.

Los videos originales y el modelo de recorte de persona no se incluyen en el repositorio.
