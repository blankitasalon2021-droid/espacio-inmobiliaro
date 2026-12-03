# Residencia Antigua Gardens — 3 versiones de reel (Espacio Inmobiliario)

Edición por código (ffmpeg + Python/OpenCV/PIL), vertical 1080×1920 a 30 fps, audio a -14 LUFS.

- `common.py` — motor compartido: gradación, movimiento de cámara, transiciones (barrido, zoom blur, flash, giro, fundido),
  textos animados, subtítulos palabra por palabra, efectos de sonido sintetizados, mezcla y tarjeta final de marca.
- `v1_dia_noche.py` — Idea 1: gancho día→noche, EXCLUSIVIDAD letra por letra, logo que se dibuja.
- `v2_checklist.py` — Idea 2: título apilado, checklist con palomitas, tarjetas de foto flotantes, escena de precio con pin, logo que se arma.
- `v3_lo_mejor_arriba.py` — Idea 3: abre en la terraza con el volcán, rebobinado a la puerta, gráfica que sube, logo con fundido.
- `music.py` — música original sintetizada (piano + cuerdas; con percusión suave en la versión 2).
- `transcribe.py` — tiempos palabra por palabra de la voz (faster-whisper).

Fuentes: Cinzel, Great Vibes y Montserrat (SIL Open Font License). Las tomas originales y los videos no se incluyen.
Uso: `python3 v1_dia_noche.py` (renderiza `out/…mp4`); con tiempos como argumentos solo guarda cuadros de revisión.
