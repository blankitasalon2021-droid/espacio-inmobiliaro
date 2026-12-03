# Antigua Gardens — Reel de lujo (Espacio Inmobiliario)

Edición por código (ffmpeg + Python), misma línea de marca que Bellavista.
Ejecutar desde esta carpeta con `PYTHONPATH=scripts`.

1. `scripts/transcribe.py` — transcripción con tiempos por palabra (Whisper).
2. `scripts/edl.py` — lista de edición: tomas, entradas, duraciones, cámara lenta, push-in, reencuadres, voz y subtítulos.
3. `scripts/render_segments.py` — corrección de color por toma, reencuadre/zoom (sala: oculta pies), nitidez, cámara lenta interpolada.
4. `scripts/overlay.py` — textos minimalistas, subtítulos palabra por palabra, precio y cierre de marca.
5. `scripts/music.py` — música original (piano + cuerdas), sin derechos de terceros.
6. `scripts/audio.py` — limpieza de voz, ducking, mezcla a -14 LUFS / -1 dBTP.
7. `scripts/assemble.py` — montaje 1080x1920, 30 fps, H.264 + AAC.

Los videos originales y los renders no se incluyen en el repositorio.
