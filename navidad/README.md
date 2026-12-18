# Felices Fiestas 2026 / 2027 — Espacio Inmobiliario

Pieza vertical animada (1080x1920, 30 fps, 12 s) para Reels, TikTok, Stories y estados de WhatsApp,
inspirada en el video de marca "Tu aliado en Antigua Guatemala".

**Guion visual**
- 0–3 s: aparece el logo, se dibuja una guirnalda dorada y caen tres esferas navideñas con los servicios
  (Compra · Venta con el farol de la marca · Renta). "Les desea una *Feliz Navidad*" se escribe a mano.
- 3–6 s: "Gracias por confiar en nosotros este 2026" + WhatsApp.
- 6–12 s: transición con destello a "y un *Próspero Año Nuevo*", **2027** dorado con brillo, fuegos
  dorados y el deseo "Que este nuevo año te encuentre en el hogar de tus sueños".

**Archivos**
- `scripts/render.py` — animación cuadro a cuadro (Pillow + numpy). Vista previa: `python3 scripts/render.py f.png 4.5`.
- `scripts/music.py` — música original (celesta, cascabeles, pizzicato y cuerdas), sintetizada por código, libre de derechos.
- `scripts/assemble.sh` — genera todo y mezcla a -14 LUFS.
- Fuentes: Cormorant y Montserrat (de `bellavista/fonts`), Great Vibes (OFL) para el texto manuscrito.

Colores de marca: vino #661E1A, crema #E7D3AF, dorado #D6B266.

## Variantes (mismo formato: 1080x1920, 12 s, música original a -14 LUFS)

| Variante | Concepto | Script | Música |
|---|---|---|---|
| **A · La luz de tu hogar** | Fondo casi negro; el farol de la marca se enciende y brilla. "Felices Fiestas" → "Feliz Año Nuevo 2027" | `variante_a_luz.py` | Piano eléctrico, cuerdas y celesta, 72 bpm |
| **B · Cuenta regresiva 2027** | 3-2-1 con círculos (como el video de marca), fuegos artificiales, confeti, servicios Compra/Venta/Renta | `variante_b_cuenta.py` | Festiva 120 bpm: reloj, explosión, percusión, cascabeles |
| **C · El mejor regalo es un hogar** | Versión clara (crema y vino); la casa se dibuja y se convierte en regalo con moño | `variante_c_regalo.py` | Vals de caja de música 3/4 |

Generar (desde `navidad/`):
```
python3 scripts/musica_variantes.py a audio/musica_a.wav
python3 scripts/variante_a_luz.py /tmp/a.mp4
ffmpeg -i /tmp/a.mp4 -i audio/musica_a.wav -af loudnorm=I=-14:TP=-1 -c:v copy -c:a aac -b:a 192k -shortest Navidad_A.mp4
```
`common.py` y `synth.py` contienen las utilidades gráficas e instrumentos compartidos.

## Pieza de marca (no navideña) — "¿Buscas tu lugar en Antigua Guatemala?"
Arco de Santa Catalina y Volcán de Agua dibujados en trazos, servicios (Compra/Venta/Renta), valores
(confianza, claridad, acompañamiento personalizado) y llamado a la acción "Escríbenos hoy".
`scripts/marca_antigua.py` + `scripts/musica_variantes.py m` (música moderna, 100 bpm).
