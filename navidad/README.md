# Navidad — "Esta Navidad, regálate un nuevo comienzo" (Espacio Inmobiliario)

Reel vertical 1080x1920, 23 s, 30 fps. Resultado: `out/navidad_espacio_inmobiliario.mp4`.

1. `img/s1..s3.png` — escenas generadas con IA en Canva (puerta colonial con moño, llave dorada en el árbol, puerta abierta a un hogar navideño).
2. `scripts/music_navidad.py` — música original sintetizada por código (celesta, cascabeles, piano, cuerdas): `python3 scripts/music_navidad.py 23 audio/musica.wav`.
3. `scripts/sfx_mix.py` — brillos y whoosh en las transiciones + mezcla; luego `loudnorm` a −14 LUFS → `audio/mix.wav`.
4. `scripts/render.py` — push-in de cámara, fundidos con destello cálido, partículas doradas, textos y cierre de marca.

## v2 (30 s) — `out/navidad_espacio_inmobiliario_v2.mp4`
- Música: arreglo original de **"Noche de Paz"** (F. X. Gruber, 1818, dominio público) — `scripts/music_nochedepaz.py 30 audio/nochedepaz.wav`, efectos con `scripts/sfx_mix_v2.py`.
- Cierre estilo "A la luz de tu hogar": fondo vino, farol dorado que se dibuja y se enciende, "Felices Fiestas" → "Feliz Año Nuevo 2027", logo y WhatsApp — `scripts/render_v2.py`.
- Tipografía caligráfica: Great Vibes (SIL OFL), en `fonts/`.
