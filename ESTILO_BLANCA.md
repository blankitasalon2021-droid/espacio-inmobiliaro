# Memoria de edición — estilo que le gusta a Blanca (aprobado en "Antigua Gardens", dic 2026)

Este estilo complementa la skill `editar-video`. Úsalo como punto de partida en cada video nuevo.
El video aprobado es `antigua-gardens/r1_precio_primero.py`, que usa el motor `antigua-gardens/common.py`.

## Lo que NO le gustó
- Ideas "clásicas" de recorrido con música y textos encima (día/noche, checklist, "lo mejor está arriba"). Rechazó las 3 primeras.
- Tomas feas o con problemas: de esas se usa solo el audio.
- Voz que suene gritada o fuerte en alguna palabra (por ejemplo "Escríbeme").
- Texto detrás de ella que choque con objetos del fondo, como una lámpara.
- Letra script beige sobre paredes blancas, porque no se lee.
- **Su piel amarillenta**: usar siempre `skin_fix=True` en STYLE, que baja los rojos y amarillos de la piel.
- **Música de fondo**: en la última versión pidió quitarla y dejar solo su voz y los efectos (`music_db=None`). Preguntar en cada video nuevo.
- **Cintura más marcada** en las tomas donde ella sale: marcar `sg['waist']=True` en esos segmentos. Usa `waist_warp` (MediaPipe Pose `models/pose_full.task`, fuerza k=0.13, solo para que se vea bien la silueta). NO aplicarla en tomas con barandales, rejas o líneas finas detrás de ella (se doblan y se ve feo).
- Textos gigantes que se quedan encima de una toma donde ella ya no sale: terminarlos en el corte.

## Lo que SÍ le gusta (estilo de sus videos de referencia)
1. **Gancho hablado en los primeros 3 segundos** con un dato fuerte: precio, metros o "casa en venta".
   Formato elegido: **"Precio primero"**. Abre con su voz diciendo los m² y el precio.
2. **Voz continua de principio a fin.** Se arma por "beats": cada frase suya trae su toma. Hay un corte cada 1–2 s y casi no hay silencios.
3. **Ella en cámara diciendo cada frase** siempre que exista esa toma. Ejemplo: en la cocina, usar la toma donde ella aparece diciéndolo.
   - Cuando nombra un detalle (por ejemplo "baño privado" o "ambiente cálido"), se corta justo en esa palabra a la toma de ese espacio. No poner tomas de otro espacio entre frases (por ejemplo, después de "ahora arriba" va directo a las habitaciones).
4. **Palabras o números GIGANTES detrás de ella**, recortada con segmentación de persona. Ejemplos: SALA, ARRIBA, 4, 2.
   - Revisar que no tapen lámparas ni objetos; si chocan, mover el texto a un lado.
5. **Palabras gigantes en Cinzel + una palabra en script** como acento. Ejemplos: "CASA *en* VENTA" y "*precio* $397,000".
   - La palabra script va en blanco o vino, nunca en beige sobre fondo claro.
6. **Números con movimiento**: los contadores suben desde un número menor hasta el valor final (100 → 275 m²).
7. **Subtítulos de una palabra a la vez**, delgados y elegantes. Las palabras clave se resaltan.
8. **Colores vivos**: mucha luz, cielo azul y verdes intensos. En interiores las paredes deben quedar blancas y limpias, no amarillas.
9. **Voz elegante y suave**:
   - EQ cálido y sin agudos ásperos, de-esser, compresión suave y limitador.
   - Un toque muy leve de eco y loudnorm.
   - Si una palabra sale gritada, bajarla solo a ella (unos -6 dB).
10. **Cámara lenta** en momentos descriptivos sin ella, como balcones o terraza: **una sola toma lenta**, sin cortes (velocidad ≈ 0.6).
11. **Música**: piano y cuerdas con batería suave (~92 bpm, -8 dB bajo la voz, con ducking). **Sin efectos de sonido en la parte emocional**: vistas y volcanes.
12. **Firma al final**: "Blanca Oliva" en script y "ESPACIO INMOBILIARIO" en Cinzel. Después va la tarjeta final de la skill, con el logo que entra con fundido.
13. Duración ~55 s. Masterizado a -14 LUFS.

## Las 3 ideas que se le proponen (formato que funcionó)
- **Precio primero** (elegida): gancho con m² y precio → recorrido con su voz → palabras gigantes detrás de ella → firma → tarjeta.
- **House tour rápido**: precio + "pasa", luego un corte por compás con el nombre de cada espacio.
- **3 razones**: números 1-2-3 gigantes detrás de ella, y el precio se revela al final.

## Notas técnicas para el próximo video
- Copiar `antigua-gardens/common.py` y usar `r1_precio_primero.py` como plantilla (`build_beats`, `giant`, `behind`, `Dyn`, `captions_for`, `add_card`).
  - `STYLE.update(grade='airy', voice='elegant', vivid=True)`.
- Transcribir con faster-whisper "medium" (`HF_HUB_DISABLE_XET=1`) para tener tiempos por palabra. Corregir las palabras mal reconocidas en `DISP`.
- Segmentación de persona: MediaPipe `selfie_multiclass_256x256.tflite` (requiere `libegl1` y `libgles2`).
- Revisar fotogramas clave (textos detrás, márgenes, colores) antes de enviar.
