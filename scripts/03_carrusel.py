"""PARALELO SUR #04 · Vivir donde se inunda · carrusel de Instagram en dos placas de 1080 x 1350.
Placa 1: el mapa grande con la leyenda adentro. Placa 2: los números. SVG con capas para Inkscape."""
import sys, json, base64
import numpy as np, geopandas as gpd
from pyproj import Transformer
sys.path.insert(0, 'scripts')
from texto_svg import texto_trazo, ancho, filtros

TINTA = '#141414'; PAPEL = '#EDE6D6'; AMA = '#F2B705'; GRAF = '#8A847A'; GRIS = '#6E685F'; CARTA = '#F7F2E7'; CLARO = '#C9C1AE'
AN = 'Anton-Regular.ttf'; FR = 'FiraSans-Regular.ttf'; FM = 'FiraSans-Medium.ttf'; CP = 'CourierPrime-Bold.ttf'; ST = 'SairaStencilOne-Regular.ttf'
W, H = 1080, 1350
EX = json.load(open('capas/extension.json')); E = EX['riesgo']
tr = Transformer.from_crs(4326, 5347, always_xy=True)
res = json.load(open('datos/resumen.json'))
bar = gpd.read_file('datos/barrios_populares_gran_santa_fe.geojson').to_crs(5347)
def b64(f): return 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
def T(t, x, y, s, f, fill, anchor='start', track=0, halo=None, rot=None):
    w = ancho(t, s, f, track)
    x0 = x - w / 2 if anchor == 'middle' else (x - w if anchor == 'end' else x)
    d, _ = texto_trazo(t, x0, y, s, f, track)
    h = f'<path d="{d}" fill="none" stroke="{halo}" stroke-width="{s*0.34:.1f}" stroke-linejoin="round" opacity="0.92"/>' if halo else ''
    g = h + f'<path d="{d}" fill="{fill}"/>'
    return f'<g transform="rotate({rot:.1f} {x:.1f} {y:.1f})">{g}</g>' if rot is not None else g
def lineas(t, s, f, wmax):
    out, cur = [], ''
    for p in t.split():
        q = (cur + ' ' + p).strip()
        if ancho(q, s, f) <= wmax: cur = q
        else: out.append(cur); cur = p
    return out + [cur]
def parrafo(t, x, y, s, f, fill, wmax, lh):
    ls = lineas(t, s, f, wmax)
    return ''.join(T(l, x, y + i * lh, s, f, fill) for i, l in enumerate(ls)), y + (len(ls) - 1) * lh
def miles(v): return f'{v:,.0f}'.replace(',', '.')
def inicio(seed):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{filtros(seed)}</defs>',
            f'<g inkscape:groupmode="layer" inkscape:label="Papel"><rect width="{W}" height="{H}" fill="{PAPEL}"/><rect width="{W}" height="{H}" filter="url(#manchado)" opacity="0.5"/><rect width="{W}" height="{H}" filter="url(#papel)" opacity="0.55"/></g>']
def cabecera(o, kicker, n):
    o.append('<g inkscape:groupmode="layer" inkscape:label="Cabecera">')
    o.append(T(kicker, 42, 60, 19, CP, TINTA, track=0.5))
    o.append(f'<image x="{W-40-250}" y="30" width="250" height="48" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/>')
    o.append(T(f'{n}/2', W - 42, 1322, 19, CP, TINTA, 'end', track=1))
    o.append('</g>')

fr = res['familias_mitad_en_riesgo']; br = res['barrios_mitad_en_riesgo']
fd = res['familias_ciudad_defendida']; bd = res['barrios_ciudad_defendida']
fo = res['familias'] - fr - fd; bo = res['barrios'] - br - bd

# =================================================================== PLACA 1: MAPA
o = inicio(41)
cabecera(o, 'PARALELO SUR #04  ·  GRAN SANTA FE  ·  INFORME SOCIAL', 1)
o.append('<g inkscape:groupmode="layer" inkscape:label="Título">')
s = 100; yt = 104 + s * 0.80
wv = ancho('VIVIR DONDE ', s, AN); ws = ancho('SE INUNDA', s, AN)
o.append(f'<rect x="{40 + wv - 10:.1f}" y="{yt - s*0.80 - 8:.1f}" width="{ws + 20:.1f}" height="{s*0.80 + 16:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste)">' + T('VIVIR DONDE SE INUNDA', 40, yt, s, AN, TINTA) + '</g>')
o.append('</g>')

MX, MY, MW = 40, 214, 1000; MH = MW * E['h'] / E['w']
def P(x, y): return MX + (x - E['xmin']) / (E['xmax'] - E['xmin']) * MW, MY + (E['ymax'] - y) / (E['ymax'] - E['ymin']) * MH
def G(lon, lat): return P(*tr.transform(lon, lat))
o.append('<g inkscape:groupmode="layer" inkscape:label="Mapa (QGIS)">')
o.append(f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" xlink:href="{b64("capas/riesgo.png")}" filter="url(#desgaste_suave)"/>')
o.append(f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" xlink:href="{b64("capas/defensas.png")}"/>')
o.append(f'<rect x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" fill="none" stroke="{TINTA}" stroke-width="3"/>')
o.append('</g>')

K = 38 / np.sqrt(3300)
o.append('<g inkscape:groupmode="layer" inkscape:label="Barrios populares">')
pts = bar.representative_point()
for i in np.argsort(-bar.cantidad_familias_aproximada.values):
    b = bar.iloc[i]; x, y = P(pts.iloc[i].x, pts.iloc[i].y); r = max(3.2, K * np.sqrt(b.cantidad_familias_aproximada))
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{AMA if b.en_riesgo else CARTA}" stroke="{TINTA}" stroke-width="2"/>')
o.append('</g>')

o.append('<g inkscape:groupmode="layer" inkscape:label="Rótulos">')
for t, lon, lat, sz, rot in (('RÍO SALADO', -60.789, -31.538, 19, -72), ('LAGUNA SETÚBAL', -60.637, -31.566, 19, -48)):
    x, y = G(lon, lat); o.append(T(t, x, y, sz, CP, TINTA, 'middle', track=2, halo=PAPEL, rot=rot))
for t, lon, lat in (('SANTA FE', -60.703, -31.617), ('SANTO TOMÉ', -60.793, -31.677), ('RECREO', -60.73, -31.477),
                    ('SAN JOSÉ', -60.572, -31.585), ('DEL RINCÓN', -60.572, -31.585)):
    x, y = G(lon, lat); y += 26 if t == 'DEL RINCÓN' else 0
    o.append(T(t, x, y, 23, CP, TINTA, 'middle', track=1, halo=PAPEL))
ab = bar[bar.nombre_barrio == 'Alto Verde']; p = ab.representative_point().iloc[0]; ax, ay = P(p.x, p.y)
lx, ly = ax - 14, ay + 176
o.append(f'<path d="M{ax-8:.1f},{ay+40:.1f} L{lx-30:.1f},{ly-26:.1f}" stroke="{TINTA}" stroke-width="2.4" fill="none"/>')
o.append(T('ALTO VERDE', lx, ly, 23, CP, TINTA, 'end', halo=PAPEL) + T('3.300 familias', lx, ly + 27, 21, FM, TINTA, 'end', halo=PAPEL))
o.append('</g>')

def caja(x, y, w, h):
    return (f'<rect x="{x+6}" y="{y+6}" width="{w}" height="{h}" fill="{TINTA}" opacity="0.85"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{CARTA}" stroke="{TINTA}" stroke-width="3"/>')
# leyenda de barrios, arriba a la derecha (sobre las islas; deja ver Villa Juana y el barrio de arriba)
o.append('<g inkscape:groupmode="layer" inkscape:label="Leyenda barrios">')
bx, by, bw, bh = 752, 238, 274, 222
o.append(caja(bx, by, bw, bh))
o.append(T('CADA CÍRCULO, UN BARRIO', bx + 16, by + 28, 17, CP, TINTA))
o.append(f'<circle cx="{bx+28}" cy="{by+52}" r="12" fill="{AMA}" stroke="{TINTA}" stroke-width="2"/>' + T('En zona inundable', bx + 50, by + 59, 20, FM, TINTA))
o.append(f'<circle cx="{bx+28}" cy="{by+84}" r="12" fill="{CARTA}" stroke="{TINTA}" stroke-width="2"/>' + T('Fuera de esas zonas', bx + 50, by + 91, 20, FM, TINTA))
base = by + 194
for v, xx, t in ((100, bx + 30, '100'), (1000, bx + 84, '1.000'), (3000, bx + 178, '3.000 familias')):
    r = K * np.sqrt(v)
    o.append(f'<circle cx="{xx}" cy="{base - r:.1f}" r="{r:.1f}" fill="none" stroke="{TINTA}" stroke-width="1.8"/>' + T(t, xx, base + 20, 16, FM, TINTA, 'middle'))
o.append('</g>')
# nota sobre los círculos blancos, a la izquierda del casco de Santa Fe
o.append('<g inkscape:groupmode="layer" inkscape:label="Nota círculos blancos">')
nx, ny, nw, nh = 52, 636, 214, 206
o.append(caja(nx, ny, nw, nh))
o.append(f'<circle cx="{nx+26}" cy="{ny+27}" r="12" fill="{CARTA}" stroke="{TINTA}" stroke-width="2"/>' + T('LOS BLANCOS', nx + 46, ny + 34, 19, CP, TINTA))
txt, _ = parrafo('Barrios del casco de Santa Fe, rodeado por defensas. La ley no marca esa zona como inundable.', nx + 16, ny + 66, 19, FM, TINTA, nw - 28, 24)
o.append(txt)
o.append(f'<path d="M{nx+nw+4},{ny+60} C{nx+nw+30},{ny+60} 290,{ny+30} 312,{ny+4}" fill="none" stroke="{TINTA}" stroke-width="2.6"/><circle cx="312" cy="{ny+4}" r="5" fill="{TINTA}"/>')
o.append('</g>')
# leyenda de las áreas, abajo a la derecha (sobre Entre Ríos)
o.append('<g inkscape:groupmode="layer" inkscape:label="Leyenda áreas">')
lx0, ly0, lw, lh = MX + MW - 418, 968, 396, 266
o.append(caja(lx0, ly0, lw, lh))
o.append(T('ÁREAS DE RIESGO · LEY 11.730', lx0 + 18, ly0 + 34, 20, CP, TINTA))
for i, (sw, t) in enumerate(((TINTA, 'Área I · cauces y agua'), (GRAF, 'Área II · evacuación de crecidas'),
                             (CLARO, 'Área III · otras con riesgo'), (PAPEL, 'Sin zonificar'))):
    yy = ly0 + 50 + i * 34
    o.append(f'<rect x="{lx0+18}" y="{yy}" width="36" height="24" fill="{sw}" stroke="{TINTA}" stroke-width="2"/>' + T(t, lx0 + 66, yy + 20, 21, FM, TINTA))
yy = ly0 + 50 + 4 * 34
o.append(f'<rect x="{lx0+18}" y="{yy+7}" width="36" height="11" fill="{CARTA}" stroke="{TINTA}" stroke-width="2"/>' + T('Defensa', lx0 + 66, yy + 20, 21, FM, TINTA))
km = 5000 / (E['xmax'] - E['xmin']) * MW; sx0 = lx0 + 18; sy0 = ly0 + 50 + 5 * 34 + 12
for i in range(5):
    o.append(f'<rect x="{sx0 + i*km/5:.1f}" y="{sy0}" width="{km/5:.1f}" height="8" fill="{TINTA if i % 2 == 0 else PAPEL}" stroke="{TINTA}" stroke-width="1.2"/>')
o.append(T('5 km', sx0 + km + 12, sy0 + 9, 18, FM, TINTA))
o.append('</g>')

o.append('<g inkscape:groupmode="layer" inkscape:label="Pie">')
o.append(T('Datos: RENABAP 2023 · Ley 11.730 e IDESF, Gobierno de Santa Fe', 40, 1292, 18, FR, TINTA))
o.append(T('Los números, en la siguiente', 40, 1322, 19, FM, TINTA) + f'<path d="M{40 + ancho("Los números, en la siguiente", 19, FM) + 14:.1f},1316 h34 m-12,-9 l12,9 l-12,9" fill="none" stroke="{TINTA}" stroke-width="3"/>')
o.append('</g></svg>')
open('diseno/paralelosur_04_1_mapa.svg', 'w').write('\n'.join(o))
print('mapa: abajo del mapa', round(MY + MH))

# =================================================================== PLACA 2: LOS NÚMEROS
o = inicio(53)
cabecera(o, 'PARALELO SUR #04  ·  VIVIR DONDE SE INUNDA', 2)
o.append('<g inkscape:groupmode="layer" inkscape:label="Título">')
s = 100; yt = 104 + s * 0.80
o.append('<g filter="url(#desgaste)">' + T('LOS NÚMEROS', 40, yt, s, AN, TINTA) + '</g>')
txt, y = parrafo(f'{res["barrios"]} barrios populares del Gran Santa Fe, unas {miles(res["familias"])} familias, según dónde están:', 40, yt + 52, 26, FM, TINTA, 1000, 33)
o.append(txt + '</g>')

# barra con las familias
o.append('<g inkscape:groupmode="layer" inkscape:label="Barra">')
yb = y + 30; hb = 46; x = 40; tot = res['familias']
for v, c in ((fr, AMA), (fd, CARTA), (fo, CLARO)):
    w = v / tot * 1000
    o.append(f'<rect x="{x:.1f}" y="{yb}" width="{w:.1f}" height="{hb}" fill="{c}" stroke="{TINTA}" stroke-width="2.5"/>')
    x += w
o.append(T(f'{round(fr/tot*100)} %', 52, yb + 33, 26, CP, TINTA) + T(f'{round(fd/tot*100)} %', 40 + fr / tot * 1000 + 12, yb + 33, 26, CP, TINTA))
o.append(T('en riesgo', 40, yb + hb + 30, 21, FM, TINTA) + T('casco defendido', 40 + fr / tot * 1000 + 12, yb + hb + 30, 21, FM, TINTA)
         + T('Santo Tomé', 1040, yb + hb + 30, 21, FM, TINTA, 'end'))
o.append('</g>')

o.append('<g inkscape:groupmode="layer" inkscape:label="Cifras">')
def bloque(y, rotulo, cifra, texto, color, resalte):
    g = [f'<rect x="40" y="{y}" width="1000" height="5" fill="{TINTA}"/>',
         f'<rect x="40" y="{y+20}" width="28" height="20" fill="{color}" stroke="{TINTA}" stroke-width="2"/>' if color else '',
         T(rotulo, 80 if color else 40, y + 39, 24, ST, TINTA, track=1)]
    sc = 136; yc = y + 58 + sc * 0.80
    if resalte:
        wc = ancho(cifra, sc, AN)
        g.append(f'<rect x="34" y="{yc - sc*0.80 - 8:.1f}" width="{wc + 16:.1f}" height="{sc*0.80 + 16:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
    g.append('<g filter="url(#desgaste_suave)">' + T(cifra, 40, yc, sc, AN, TINTA) + '</g>')
    xt = 40 + ancho(cifra, sc, AN) + 36
    txt, yf = parrafo(texto, xt, yc - sc * 0.80 + 28, 28, FM, TINTA, 1040 - xt, 36)
    g.append(txt)
    return ''.join(g), max(yc, yf)
y = yb + hb + 70
g, y = bloque(y, 'EN ÁREAS DE RIESGO HÍDRICO', miles(fr), f'familias de {br} barrios viven en zonas que la Ley 11.730 marca como inundables. El barrio más grande es Alto Verde, con 3.300.', AMA, True); o.append(g)
g, y = bloque(y + 46, 'DETRÁS DE LAS DEFENSAS', miles(fd), f'familias de {bd} barrios del casco de Santa Fe dependen de terraplenes y bombas. En 2003 el Salado entró por un tramo sin terminar de la defensa oeste.', CARTA, False); o.append(g)
g, y = bloque(y + 46, 'SIN CLOACA', '0 DE 99', 'barrios desagotan sobre todo a la red cloacal: en 94 es solo pozo ciego, en 3 cámara séptica y pozo, y en 2, a la intemperie.', None, False); o.append(g)
o.append('</g>')
print('números: cifras hasta', round(y))

o.append('<g inkscape:groupmode="layer" inkscape:label="Método y fuentes">')
my = y + 56
o.append(f'<rect x="40" y="{my}" width="1000" height="2.5" fill="{TINTA}"/>' + T('CÓMO SE CONTÓ', 40, my + 32, 20, CP, TINTA, track=0.5))
txt, yy = parrafo(f'Un barrio cuenta como en riesgo si la mitad o más de su superficie cae en las Áreas I, II o III. Que la ley no zonifique un lugar no quiere decir que no se inunde. Familias y servicios: lo que releva el RENABAP para la mayoría de cada barrio. Las otras {miles(fo)} familias viven en {bo} barrios de Santo Tomé, en una zona sin zonificar.', 40, my + 64, 22, FR, TINTA, 1000, 29)
o.append(txt)
txt, yy = parrafo('Fuentes: RENABAP 2023, Secretaría de Integración Socio Urbana · Áreas de riesgo hídrico (Ley 11.730), Secretaría de Recursos Hídricos de Santa Fe · Trazas de defensas, Secretaría de Aguas · vía IDESF. Mapa: QGIS. Diseño: Inkscape.', 40, yy + 40, 17, FR, GRIS, 1000, 23)
o.append(txt + '</g></svg>')
print('números: método hasta', round(yy))
open('diseno/paralelosur_04_2_numeros.svg', 'w').write('\n'.join(o))
