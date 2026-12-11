"""Carrusel de Instagram (1080x1350) — Residencia en Antigua Gardens.

Mismo estilo que hacienda-comendador/. Genera un HTML con todas las diapositivas
y las exporta a JPG con Playwright (hacienda-comendador/scripts/render.js).
Uso: python3 antigua-gardens/scripts/carrusel.py
"""
from pathlib import Path
import base64
import io
import subprocess
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
FOTOS = ROOT / "fotos"
OUT = ROOT / "carrusel"
FONTS = REPO / "bellavista" / "fonts"
LOGO = REPO / "bellavista" / "logo"
RENDER = REPO / "hacienda-comendador" / "scripts" / "render.js"

VINO = "#661E1A"
CHAMPAN = "#E7D3AF"
CREMA = "#F6EFE3"
TINTA = "#2B1A14"

ARROW = ('<svg width="54" height="20" viewBox="0 0 54 20"><path d="M0 10h50M42 2l8 8-8 8" '
         'fill="none" stroke="currentColor" stroke-width="2"/></svg>')

# (foto, etiqueta, titular, subtítulo). Las fotos son 4:5; se muestra la parte
# inferior (el techo vacío queda bajo el panel de texto).
INTERIORES = [
    ("comedor", "Sala, comedor y cocina",
     "Todo abierto, todo <em>lleno de luz.</em>",
     "Un solo ambiente amplio para convivir y recibir visitas."),
    ("cocina", "Cocina equipada",
     "Lista para estrenar <em>desde el primer día.</em>",
     "Desayunador, gabinetes blancos y electrodomésticos incluidos."),
    ("escalera", "Dos niveles",
     "Una escalera que <em>se ilumina sola.</em>",
     "Luces en cada escalón y excelente iluminación natural."),
    ("terraza-espanola", "Terraza española",
     "Vigas, columnas de madera <em>y sobremesa.</em>",
     "El rincón colonial para los almuerzos en familia."),
    ("jardin", "Áreas verdes",
     "Tu propio jardín, <em>dentro de casa.</em>",
     "Caminamiento de piedra y luz cálida para las noches."),
    ("habitacion-master", "Dormitorio máster",
     "2 dormitorios máster <em>con walk&#8209;in closet.</em>",
     "Techo de dos aguas y salida a balcón."),
    ("habitacion-balcon", "Habitaciones",
     "4 habitaciones, <em>cada una con su baño.</em>",
     "Balcones con herrería y vista a los árboles."),
    ("terraza-caminable", "Terraza caminable",
     "Vista de <em>360°</em> a los volcanes.",
     "El lugar favorito de la casa para ver el atardecer."),
]

CARACTERISTICAS = [
    ("275 m²", "de construcción"),
    ("200 m²", "de terreno (10 × 20 m)"),
    ("4 habitaciones", "cada una con baño privado"),
    ("2 máster", "con walk-in closet"),
    ("Sala, comedor", "y cocina equipada"),
    ("Sala familiar", "y baño de visitas"),
    ("Balcones", "y terraza española"),
    ("Terraza 360°", "caminable, con vista a volcanes"),
    ("Garaje", "y excelente luz natural"),
]


def css() -> str:
    return f"""
@font-face {{ font-family: Cormorant; src: url('{(FONTS / 'Cormorant.ttf').as_uri()}'); font-weight: 300 700; }}
@font-face {{ font-family: Cormorant; font-style: italic; src: url('{(FONTS / 'CormorantItalic.ttf').as_uri()}'); font-weight: 300 700; }}
@font-face {{ font-family: Montserrat; src: url('{(FONTS / 'Montserrat.ttf').as_uri()}'); font-weight: 100 900; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ background: #111; }}
.slide {{ width: 1080px; height: 1350px; position: relative; overflow: hidden; background: {CREMA}; color: {TINTA}; font-family: Montserrat; }}
.photo {{ position: absolute; inset: 0; background-size: cover; background-position: 50% 100%; }}
.logo {{ background: currentColor; -webkit-mask: var(--src) center/contain no-repeat; mask: var(--src) center/contain no-repeat; }}
.next {{ position: absolute; right: 64px; color: {VINO}; display: flex; }}
.kicker {{ font: 600 22px Montserrat; letter-spacing: 6px; text-transform: uppercase; }}
h1, h2 {{ font-family: Cormorant; font-weight: 500; line-height: 1.02; }}
em {{ font-style: italic; color: {VINO}; }}

/* Portada: texto sobre el techo de la foto */
.cover .shade {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(246,239,227,.97) 0%, rgba(246,239,227,.95) 33%, rgba(246,239,227,.55) 39%, rgba(246,239,227,0) 46%); }}
.cover .top {{ position: absolute; top: 72px; left: 64px; right: 64px; }}
.cover .pill {{ display: inline-block; background: {VINO}; color: {CHAMPAN}; padding: 14px 26px; border-radius: 40px; }}
.cover h1 {{ font-size: 96px; margin-top: 30px; }}
.cover .q {{ display: inline-block; margin-top: 26px; font: 600 30px Montserrat; color: #fff; background: {TINTA}; padding: 14px 24px; border-radius: 14px; }}
.cover .swipe {{ position: absolute; bottom: 34px; right: 64px; font: 600 26px Montserrat; letter-spacing: 2px; display: flex; gap: 18px; align-items: center; color: #fff;
  background: rgba(102,30,26,.92); padding: 16px 26px; border-radius: 40px; }}

/* Interiores: texto arriba, foto abajo */
.room .text {{ position: absolute; top: 0; left: 0; right: 0; height: 445px; padding: 64px 64px 0; }}
.room .kicker {{ color: {VINO}; }}
.room h2 {{ font-size: 82px; margin-top: 26px; }}
.room p {{ font: 400 27px/1.4 Montserrat; color: #6b5a50; margin-top: 22px; }}
.room .photo {{ top: 445px; }}
.room .next {{ top: 66px; }}

/* Resumen */
.specs {{ background: {CREMA}; padding: 72px 64px; }}
.specs h2 {{ font-size: 92px; margin-top: 24px; }}
.specs .kicker {{ color: {VINO}; }}
.specs .next {{ top: 74px; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 18px; margin-top: 48px; }}
.cell {{ background: #fff; border: 1px solid #e6d9c4; border-radius: 22px; padding: 34px 28px; min-height: 250px; }}
.cell b {{ display: block; font: 600 46px/1.02 Cormorant; color: {VINO}; }}
.cell span {{ display: block; font: 500 22px/1.35 Montserrat; color: #6b5a50; margin-top: 12px; }}
.cell.hl {{ background: {VINO}; border-color: {VINO}; }}
.cell.hl b {{ color: {CHAMPAN}; font-size: 62px; }}
.cell.hl span {{ color: #f3e6d0; }}
.specs .loc {{ margin-top: 40px; font: 500 25px/1.5 Montserrat; color: #6b5a50; }}
.specs .loc strong {{ color: {TINTA}; }}

/* Cierre */
.close {{ background: {VINO}; color: {CHAMPAN}; text-align: center; }}
.close .photo {{ height: 470px; bottom: auto; background-position: 50% 78%; }}
.close .fade {{ position: absolute; left: 0; right: 0; top: 270px; height: 202px; background: linear-gradient(180deg, rgba(102,30,26,0), {VINO}); }}
.close .body {{ position: absolute; top: 430px; left: 64px; right: 64px; }}
.close .kicker {{ color: #f3e6d0; }}
.close .price {{ font: 500 150px/1 Cormorant; color: #fff; margin-top: 20px; }}
.close .price small {{ font-size: 70px; vertical-align: 46px; margin-right: 6px; color: {CHAMPAN}; }}
.close .where {{ font: 500 26px/1.5 Montserrat; color: #f3e6d0; margin-top: 18px; }}
.close .cta {{ display: inline-block; margin-top: 44px; background: {CHAMPAN}; color: {VINO}; font: 700 28px Montserrat; letter-spacing: 4px; padding: 24px 46px; border-radius: 60px; }}
.close .phones {{ font: 600 48px Montserrat; color: #fff; margin-top: 34px; letter-spacing: 1px; }}
.close .phones span {{ color: {CHAMPAN}; margin: 0 22px; font-weight: 300; }}
.close .save {{ font: italic 500 38px Cormorant; color: #f3e6d0; margin-top: 34px; }}
.close .brand {{ position: absolute; bottom: 64px; left: 0; right: 0; display: flex; flex-direction: column; align-items: center; gap: 22px; }}
.close .brand .tag {{ font: 500 20px Montserrat; letter-spacing: 2px; color: #e9d7bb; }}
"""


def bg(name: str, pos: str | None = None) -> str:
    s = f"background-image:url('{(FOTOS / (name + '.jpg')).as_uri()}');"
    return s + (f"background-position:{pos};" if pos else "")


def logo(file: str, w: int, h: int, color: str) -> str:
    im = Image.open(LOGO / file)
    buf = io.BytesIO()
    im.crop(im.getbbox()).save(buf, "PNG")
    data = base64.b64encode(buf.getvalue()).decode()
    return (f'<div class="logo" style="--src:url(data:image/png;base64,{data});'
            f'width:{w}px;height:{h}px;color:{color}"></div>')


def slides() -> list[str]:
    nxt = f'<div class="next">{ARROW}</div>'
    out = [f"""
<section class="slide cover">
  <div class="photo" style="{bg('sala-cocina')}"></div>
  <div class="shade"></div>
  <div class="top">
    <span class="pill kicker">En venta · Antigua Gardens</span>
    <h1>4 habitaciones, terraza 360° <em>y vista a los volcanes.</em></h1>
    <div class="q">¿Cuánto crees que cuesta?</div>
  </div>
  <div class="swipe">Desliza y adivina {ARROW}</div>
</section>"""]

    for foto, kicker, titulo, sub in INTERIORES:
        out.append(f"""
<section class="slide room">
  <div class="text">
    <div class="kicker">{kicker}</div>
    <h2>{titulo}</h2>
    <p>{sub}</p>
  </div>
  {nxt}
  <div class="photo" style="{bg(foto)}"></div>
</section>""")

    cells = "".join(
        f'<div class="cell{" hl" if k < 2 else ""}"><b>{a}</b><span>{b}</span></div>'
        for k, (a, b) in enumerate(CARACTERISTICAS))
    out.append(f"""
<section class="slide specs">
  <div class="kicker">Todo lo que incluye</div>
  {nxt}
  <h2>Exclusividad, amplitud y <em>vistas que enamoran.</em></h2>
  <div class="grid">{cells}</div>
  <div class="loc"><strong>Antigua Gardens</strong> · residencia de dos niveles con
  arquitectura colonial moderna y detalles en madera.</div>
</section>""")

    out.append(f"""
<section class="slide close">
  <div class="photo" style="{bg('terraza-caminable', '50% 30%')}"></div>
  <div class="fade"></div>
  <div class="body">
    <div class="kicker">¿Acertaste? · Precio de venta</div>
    <div class="price"><small>US$</small>397,000</div>
    <div class="where">Residencia en Antigua Gardens</div>
    <div class="cta">AGENDA TU VISITA</div>
    <div class="phones">5952-8514<span>|</span>5565-4621</div>
    <div class="save">Comenta cuánto le habías calculado.</div>
  </div>
  <div class="brand">
    {logo('t1.png', 400, 110, CHAMPAN)}
    <div class="tag">Tu próximo hogar comienza con una buena asesoría.</div>
  </div>
</section>""")
    return out


def main() -> None:
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{css()}</style></head><body>{''.join(slides())}</body></html>"
    page_file = ROOT / "scripts" / "carrusel.html"
    page_file.write_text(html, encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    subprocess.run(["node", str(RENDER), page_file.as_uri(), str(OUT)], check=True)
    print("ok", len(list(OUT.glob("*.jpg"))))


if __name__ == "__main__":
    main()
