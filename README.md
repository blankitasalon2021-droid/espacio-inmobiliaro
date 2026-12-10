
### San Miguel Dueñas — versión final (`IDEA=5`)
Basada en la idea 4 (combinación). Sin música: el fondo es el sonido ambiente de las tomas, más la voz y los efectos. Sin franjas oscuras detrás del texto (se usa una sombra fuerte). Texto "Área de lavandería" sobre esa toma. Se quitó "pero espera…". Se quitó la toma repetida de las gradas. El logo se dibuja al final. −14 LUFS.

### San Miguel Dueñas — versión final v2 (`IDEA=6`)
Igual que la final. Audio: solo la voz de Dani y los efectos, sin el sonido ambiente. La voz se limpia con RNNoise (`models/bd.rnnn`, de richardpl/arnndn-models) más una compuerta que quita el ruido entre frases. Imagen con look de cámara premium: menos ruido, tono fílmico, vibrance, nitidez adaptativa (CAS) y codificación a mayor bitrate (CRF 17). −14 LUFS.

### San Miguel Dueñas — final v3 (`IDEA=6`)
- Subtítulos también en el cierre de Dani.
- La toma de la cocina entra justo cuando Dani dice "cocina" (≈32.1 s); se acortaron las tomas del corredor y la sala, y los cortes posteriores quedan igual.
- La piel de Dani se ve un poco más clara. Se ajustó solo la cara y las manos: MediaPipe (`models/selfie_multiclass_256x256.tflite`) sigue a Dani en cada toma (`scripts/skin.py`), y una compuerta de color evita tocar paredes, madera o ropa.

### San Miguel Dueñas — final v4 (`IDEA=6`)
- Dani sigue en cámara (IMG_2393 completo) hasta terminar "…188 metros cuadrados de construcción". Se quitó la toma de apoyo `f`.
- Subtítulos y bloque de cifras sin cambios.
- Piel natural otra vez: `SKIN = False` en `render_segments.py`. `skin.py` queda disponible.
