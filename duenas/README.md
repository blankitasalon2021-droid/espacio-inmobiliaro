# Casa en venta — San Miguel Dueñas, Portal de Las Rosas 2 (Espacio Inmobiliario)

Edición por código (ffmpeg + Python) de 3 versiones del reel 9:16 con Dani Alvarez:

- `scripts/idea1.py`: Colonial elegante. Título apilado, pin de ubicación, checklist, escena de precio y logo que se dibuja.
- `scripts/idea2.py`: Recorrido rápido. Barridos y flashes, subtítulos palabra por palabra, contadores, tarjetas de foto flotantes y logo que se arma.
- `scripts/idea3.py`: De día a noche. Ritmo pausado, letras que aparecen una a una, portada de revista, terraza de día a noche y logo con fundido.

`scripts/engine.py` es el motor compartido: segmentos, transiciones, gráficos animados, efectos de sonido, mezcla a -14 LUFS y montaje.
`scripts/music.py` (piano y cuerdas) y `scripts/beat.py` (ritmo) componen música original por código.
`transcripts.json` guarda la voz de Dani transcrita con Whisper.

Uso: `python3 scripts/ideaN.py [plan|seg|audio|video|all]`. Los videos originales no se incluyen en el repositorio.
