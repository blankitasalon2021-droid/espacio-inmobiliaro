"""Carrusel de Instagram (1080x1350) — Hacienda del Comendador.

Genera un HTML con todas las diapositivas y las exporta a JPG con Playwright.
Uso: python3 hacienda-comendador/scripts/carrusel.py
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

VINO = "#661E1A"
CHAMPAN = "#E7D3AF"
CREMA = "#F6EFE3"
TINTA = "#2B1A14"

ARROW = ('<svg width="54" height="20" viewBox="0 0 54 20"><path d="M0 10h50M42 2l8 8-8 8" '
         'fill="none" stroke="currentColor" stroke-width="2"/></svg>')

# (foto, encuadre, etiqueta, titular, subtítulo)
INTERIORES = [
    ("doble-altura", "50% 50%", "01 · Sala a doble altura",
     "Entras… y <em>esto</em> es lo primero que ves.",
     "Techo de madera, candelabro monumental y escalera flotante."),
    ("chimenea", "50% 50%", "02 · Sala y comedor",
     "Una chimenea para las <em>noches frescas</em> de Antigua.",
     "Ambientes amplios, cálidos y con excelente iluminación."),
    ("cocina", "50% 50%", "03 · Cocina de lujo",
     "La cocina que todos van a <em>querer fotografiar.</em>",
     "Mármol, gabinetes verde olivo e isla de madera."),
    ("patio-bucaro", "50% 50%", "04 · Patio interior",
     "Tu propio rincón de paz, <em>con búcaro.</em>",
     "Luz natural y el sonido del agua dentro de casa."),
    ("sala-familiar", "50% 50%", "05 · Sala familiar",
     "Para las tardes de <em>película en familia.</em>",
     "Vigas de madera, ladrillo expuesto y piso de barro."),
    ("habitacion", "50% 50%", "06 · Habitaciones",
     "4 habitaciones. <em>4 baños privados.</em>",
     "Cada quien con su propio espacio y privacidad."),
    ("bano", "50% 50%", "07 · Acabados",
     "Cada baño es un <em>pequeño spa.</em>",
     "Detalles en negro mate, ducha de lluvia y piedra natural."),
    ("terraza", "100% 50%", "08 · Terraza",
     "Asados, pizza al horno y <em>esta vista.</em>",
     "Área social con churrasquera y horno de leña."),
]

CARACTERISTICAS = [
    ("325 m²", "de construcción"),
    ("4", "habitaciones, cada una con baño privado"),
    ("Sala y comedor", "con chimenea"),
    ("Cocina", "de lujo"),
    ("Sala", "familiar"),
    ("Patio interior", "con búcaro"),
    ("Terraza", "con vista espectacular"),
    ("Garaje", "bodega y área de lavandería"),
    ("Baño", "de visitas"),
]


def css() -> str:
    return f"""
@font-face {{ font-family: Cormorant; src: url('{(FONTS / 'Cormorant.ttf').as_uri()}'); font-weight: 300 700; }}
@font-face {{ font-family: Cormorant; font-style: italic; src: url('{(FONTS / 'CormorantItalic.ttf').as_uri()}'); font-weight: 300 700; }}
@font-face {{ font-family: Montserrat; src: url('{(FONTS / 'Montserrat.ttf').as_uri()}'); font-weight: 100 900; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ background: #111; }}
.slide {{ width: 1080px; height: 1350px; position: relative; overflow: hidden; background: {CREMA}; color: {TINTA}; font-family: Montserrat; }}
.photo {{ position: absolute; inset: 0; background-size: cover; }}
.logo {{ background: currentColor; -webkit-mask: var(--src) center/contain no-repeat; mask: var(--src) center/contain no-repeat; }}
.page {{ position: absolute; right: 64px; font: 600 22px Montserrat; letter-spacing: 3px; display: flex; gap: 18px; align-items: center; }}
.kicker {{ font: 600 22px Montserrat; letter-spacing: 6px; text-transform: uppercase; }}
h1, h2 {{ font-family: Cormorant; font-weight: 500; line-height: 1.02; }}
em {{ font-style: italic; color: {VINO}; }}

/* Portada */
.cover .photo {{ background-position: 22% 50%; }}
.cover .shade {{ position: absolute; inset: 0; background:
  linear-gradient(180deg, rgba(20,10,6,.78) 0%, rgba(20,10,6,.35) 34%, rgba(20,10,6,0) 52%),
  linear-gradient(0deg, rgba(20,10,6,.75) 0%, rgba(20,10,6,0) 22%); }}
.cover .top {{ position: absolute; top: 72px; left: 64px; right: 64px; color: #fff; }}
.cover .pill {{ display: inline-block; background: {VINO}; color: {CHAMPAN}; padding: 14px 26px; border-radius: 40px; }}
.cover h1 {{ font-size: 118px; margin-top: 34px; text-shadow: 0 4px 30px rgba(0,0,0,.35); }}
.cover h1 em {{ color: {CHAMPAN}; }}
.cover .bottom {{ position: absolute; bottom: 60px; left: 64px; right: 64px; color: #fff; display: flex; justify-content: space-between; align-items: center; }}
.cover .swipe {{ font: 600 26px Montserrat; letter-spacing: 2px; display: flex; gap: 18px; align-items: center; color: {CHAMPAN}; }}

/* Interiores: texto arriba, foto abajo */
.room .text {{ position: absolute; top: 0; left: 0; right: 0; height: 445px; padding: 64px 64px 0; }}
.room .kicker {{ color: {VINO}; }}
.room h2 {{ font-size: 82px; margin-top: 26px; }}
.room p {{ font: 400 27px/1.4 Montserrat; color: #6b5a50; margin-top: 22px; }}
.room .photo {{ top: 445px; }}
.room .page {{ top: 66px; color: {VINO}; }}
.room .rule {{ position: absolute; left: 64px; top: 120px; width: 60px; height: 2px; background: {VINO}; display: none; }}

/* Resumen */
.specs {{ background: {CREMA}; padding: 72px 64px; }}
.specs h2 {{ font-size: 92px; margin-top: 24px; }}
.specs .kicker {{ color: {VINO}; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 18px; margin-top: 48px; }}
.cell {{ background: #fff; border: 1px solid #e6d9c4; border-radius: 22px; padding: 34px 28px; min-height: 250px; }}
.cell b {{ display: block; font: 600 46px/1.02 Cormorant; color: {VINO}; }}
.cell span {{ display: block; font: 500 22px/1.35 Montserrat; color: #6b5a50; margin-top: 12px; }}
.cell.hl {{ background: {VINO}; border-color: {VINO}; }}
.cell.hl b {{ color: {CHAMPAN}; font-size: 66px; }}
.cell.hl span {{ color: #f3e6d0; }}
.specs .loc {{ margin-top: 40px; font: 500 25px/1.5 Montserrat; color: #6b5a50; }}
.specs .loc strong {{ color: {TINTA}; }}
.specs .page {{ top: 76px; color: {VINO}; }}

/* Cierre */
.close {{ background: {VINO}; color: {CHAMPAN}; text-align: center; }}
.close .photo {{ height: 470px; bottom: auto; background-position: 50% 62%; }}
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
.close .brand {{ position: absolute; bottom: 64px; gap: 22px !important; left: 0; right: 0; display: flex; flex-direction: column; align-items: center; gap: 6px; }}
.close .brand .tag {{ font: 500 20px Montserrat; letter-spacing: 2px; color: #e9d7bb; }}
"""


def bg(name: str, pos: str = "50% 50%") -> str:
    return f"background-image:url('{(FOTOS / (name + '.jpg')).as_uri()}');background-position:{pos};"


def logo(file: str, w: int, h: int, color: str) -> str:
    im = Image.open(LOGO / file)
    buf = io.BytesIO()
    im.crop(im.getbbox()).save(buf, "PNG")
    data = base64.b64encode(buf.getvalue()).decode()
    return (f'<div class="logo" style="--src:url(data:image/png;base64,{data});'
            f'width:{w}px;height:{h}px;color:{color}"></div>')


def page(n: int, total: int, arrow: bool = True) -> str:
    return f'<div class="page">{n:02d} / {total:02d}{ARROW if arrow else ""}</div>'


def slides() -> list[str]:
    total = len(INTERIORES) + 3
    out = [f"""
<section class="slide cover">
  <div class="photo" style="{bg('terraza', '22% 50%')}"></div>
  <div class="shade"></div>
  <div class="top">
    <span class="pill kicker">En venta · Antigua Guatemala</span>
    <h1>¿Te imaginas despertar con <em>esta vista?</em></h1>
  </div>
  <div class="bottom">
    <div class="swipe" style="margin-left:auto">Desliza y entra {ARROW}</div>
  </div>
</section>"""]

    for i, (foto, pos, kicker, titulo, sub) in enumerate(INTERIORES, start=2):
        out.append(f"""
<section class="slide room">
  <div class="text">
    <div class="kicker">{kicker}</div>
    <h2>{titulo}</h2>
    <p>{sub}</p>
  </div>
  {page(i, total)}
  <div class="photo" style="{bg(foto, pos)}"></div>
</section>""")

    cells = "".join(
        f'<div class="cell{" hl" if k < 2 else ""}"><b>{a}</b><span>{b}</span></div>'
        for k, (a, b) in enumerate(CARACTERISTICAS))
    out.append(f"""
<section class="slide specs">
  <div class="kicker">Todo lo que incluye</div>
  {page(total - 1, total)}
  <h2>Una casa pensada para <em>disfrutar cada espacio.</em></h2>
  <div class="grid">{cells}</div>
  <div class="loc"><strong>Hacienda del Comendador</strong> · camino a San Miguel Dueñas, Sacatepéquez.
  Fácil acceso a Antigua Guatemala, plazas comerciales, colegios y áreas de recreación.</div>
</section>""")

    out.append(f"""
<section class="slide close">
  <div class="photo" style="{bg('patio-bucaro', '50% 62%')}"></div>
  <div class="fade"></div>
  <div class="body">
    <div class="kicker">Hacienda del Comendador · Precio de venta</div>
    <div class="price"><small>US$</small>705,000</div>
    <div class="where">Camino a San Miguel Dueñas, Sacatepéquez</div>
    <div class="cta">AGENDA TU VISITA</div>
    <div class="phones">5952-8514<span>|</span>5565-4621</div>
    <div class="save">Guárdalo y compártelo con quien sueña vivir cerca de Antigua.</div>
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
    subprocess.run(["node", str(ROOT / "scripts" / "render.js"), page_file.as_uri(), str(OUT)], check=True)
    print("ok", len(list(OUT.glob("*.jpg"))))


if __name__ == "__main__":
    main()
