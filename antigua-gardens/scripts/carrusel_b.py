"""Opción B — fotos a pantalla completa (sin recorte) con titular sobre el techo.

Reutiliza la portada, el resumen y el cierre de carrusel.py.
Uso: python3 antigua-gardens/scripts/carrusel_b.py
"""
import subprocess

import carrusel as A

OUT = A.ROOT / "carrusel-opcion-b"

# Tema por foto: "claro" (degradado crema, texto vino) u "oscuro" (cielo: degradado oscuro, texto blanco)
TEMA = {"terraza-caminable": "oscuro"}

EXTRA_CSS = f"""
.full .shade {{ position: absolute; inset: 0; }}
.full.claro .shade {{ background: linear-gradient(180deg, rgba(246,239,227,.96) 0%, rgba(246,239,227,.82) 17%, rgba(246,239,227,0) 33%); }}
.full.oscuro .shade {{ background: linear-gradient(180deg, rgba(25,14,10,.72) 0%, rgba(25,14,10,.45) 20%, rgba(25,14,10,0) 36%); }}
.full .text {{ position: absolute; top: 60px; left: 64px; right: 140px; }}
.full .kicker {{ color: {A.VINO}; }}
.full h2 {{ font-size: 70px; margin-top: 18px; }}
.full.oscuro .kicker, .full.oscuro h2, .full.oscuro .next {{ color: #fff; }}
.full.oscuro h2 em {{ color: {A.CHAMPAN}; }}
.full .next {{ top: 62px; }}
"""


def room(foto: str, kicker: str, titulo: str) -> str:
    tema = TEMA.get(foto, "claro")
    return f"""
<section class="slide full {tema}">
  <div class="photo" style="{A.bg(foto)}"></div>
  <div class="shade"></div>
  <div class="text">
    <div class="kicker">{kicker}</div>
    <h2>{titulo}</h2>
  </div>
  <div class="next">{A.ARROW}</div>
</section>"""


def main() -> None:
    base = A.slides()
    rooms = [room(f, k, t) for f, k, t, _ in A.INTERIORES]
    body = [base[0], *rooms, *base[-2:]]
    html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{A.css()}{EXTRA_CSS}</style>"
            f"</head><body>{''.join(body)}</body></html>")
    page_file = A.ROOT / "scripts" / "carrusel_b.html"
    page_file.write_text(html, encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    subprocess.run(["node", str(A.RENDER), page_file.as_uri(), str(OUT)], check=True)
    print("ok", len(list(OUT.glob("*.jpg"))))


if __name__ == "__main__":
    main()
