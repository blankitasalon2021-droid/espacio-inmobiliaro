"""Une common.css/common.js y los logos en cada página: python3 src/build.py"""
import pathlib,sys
d=pathlib.Path(__file__).parent
css=(d/'common.css').read_text().replace('LANTERN_B64',(d/'t2.png.b64').read_text()).replace('LOGO_B64',(d/'t3.png.b64').read_text())
js=(d/'common.js').read_text()
for n in sys.argv[1:] or ['llave','esfera','calle']:
    f=d/f'{n}.html'
    if f.exists(): (d.parent/f'{n}.html').write_text(f.read_text().replace('/*COMMON_CSS*/',css).replace('/*COMMON_JS*/',js))
