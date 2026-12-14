"""PARALELO SUR #04 · Vivir donde se inunda · póster 1080 x 1350 (SVG con capas para Inkscape).
Primera pieza de la línea social: tinta y amarillo, estilo expediente."""
import sys, json, base64
import numpy as np, geopandas as gpd
from pyproj import Transformer
sys.path.insert(0, 'scripts')
from texto_svg import texto_trazo, ancho, filtros

TINTA = '#141414'; PAPEL = '#EDE6D6'; AMA = '#F2B705'; GRAF = '#8A847A'; GRIS = '#6E685F'; CARTA = '#F7F2E7'; CLARO = '#C9C1AE'
AN = 'Anton-Regular.ttf'; FR = 'FiraSans-Regular.ttf'; FM = 'FiraSans-Medium.ttf'; CP = 'CourierPrime-Bold.ttf'
CPR = 'CourierPrime-Regular.ttf'; ST = 'SairaStencilOne-Regular.ttf'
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

o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
     f'<defs>{filtros(41)}</defs>']
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Papel"><rect width="{W}" height="{H}" fill="{PAPEL}"/><rect width="{W}" height="{H}" filter="url(#manchado)" opacity="0.5"/><rect width="{W}" height="{H}" filter="url(#papel)" opacity="0.55"/></g>')

# ---------- mapa (capas de QGIS)
MX, MY, MW = 40, 286, 668; MH = MW * E['h'] / E['w']
def P(x, y): return MX + (x - E['xmin']) / (E['xmax'] - E['xmin']) * MW, MY + (E['ymax'] - y) / (E['ymax'] - E['ymin']) * MH
def G(lon, lat): return P(*tr.transform(lon, lat))
o.append('<g inkscape:groupmode="layer" inkscape:label="Mapa (QGIS)">')
o.append(f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" xlink:href="{b64("capas/riesgo.png")}" filter="url(#desgaste_suave)"/>')
o.append(f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" xlink:href="{b64("capas/defensas.png")}"/>')
o.append(f'<rect x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" fill="none" stroke="{TINTA}" stroke-width="2.5"/>')
o.append('</g>')

# ---------- barrios: círculos proporcionales a las familias
K = 27 / np.sqrt(3300)
o.append('<g inkscape:groupmode="layer" inkscape:label="Barrios populares">')
pts = bar.representative_point()
for i in np.argsort(-bar.cantidad_familias_aproximada.values):
    b = bar.iloc[i]; x, y = P(pts.iloc[i].x, pts.iloc[i].y); r = max(2.4, K * np.sqrt(b.cantidad_familias_aproximada))
    fill = AMA if b.en_riesgo else CARTA
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{TINTA}" stroke-width="1.6"/>')
o.append('</g>')

# ---------- rótulos
o.append('<g inkscape:groupmode="layer" inkscape:label="Rótulos">')
for t, lon, lat, s, rot in (('RÍO SALADO', -60.786, -31.548, 12.5, -72), ('LAGUNA SETÚBAL', -60.655, -31.585, 12.5, -48),
                            ('ENTRE RÍOS', -60.52, -31.745, 13, None)):
    x, y = G(lon, lat); o.append(T(t, x, y, s, CPR, TINTA if t != 'ENTRE RÍOS' else GRIS, 'middle', track=2, halo=PAPEL if t != 'ENTRE RÍOS' else None, rot=rot))
for t, lon, lat, al in (('SANTA FE', -60.705, -31.615, 'middle'), ('SANTO TOMÉ', -60.79, -31.675, 'middle'),
                        ('RECREO', -60.73, -31.475, 'middle'), ('SAN JOSÉ', -60.575, -31.585, 'middle'), ('DEL RINCÓN', -60.575, -31.585, 'middle')):
    x, y = G(lon, lat); y += 17 if t == 'DEL RINCÓN' else 0
    o.append(T(t, x, y, 15, CP, TINTA, al, track=1.5, halo=PAPEL))
# Alto Verde, el barrio más grande en área de riesgo
ab = bar[bar.nombre_barrio == 'Alto Verde']; p = ab.representative_point().iloc[0]; ax, ay = P(p.x, p.y)
lx, ly = ax + 70, ay + 92
o.append(f'<path d="M{ax+14:.1f},{ay+22:.1f} L{lx-4:.1f},{ly-16:.1f}" stroke="{TINTA}" stroke-width="1.8" fill="none"/>')
o.append(T('ALTO VERDE', lx, ly, 15, CP, TINTA, halo=PAPEL) + T('3.300 familias', lx, ly + 17, 13, CPR, TINTA, halo=PAPEL))
o.append('</g>')

# ---------- título
o.append('<g inkscape:groupmode="layer" inkscape:label="Título">')
o.append(T('PARALELO SUR #04  ·  GRAN SANTA FE  ·  INFORME SOCIAL', 42, 60, 16.5, CP, TINTA, track=1))
s = 98; y1 = 82 + s * 0.80; y2 = y1 + s * 0.80 + 14
w2 = ancho('SE INUNDA', s, AN)
o.append(f'<rect x="32" y="{y2 - s*0.80 - 8:.1f}" width="{w2 + 18:.1f}" height="{s*0.80 + 18:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste)">' + T('VIVIR DONDE', 40, y1, s, AN, TINTA) + T('SE INUNDA', 40, y2, s, AN, TINTA) + '</g>')
o.append(f'<image x="{W-40-290}" y="34" width="290" height="56" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/>')
# sello de expediente
sx, sy = 820, 150
o.append(f'<g transform="rotate(-7 {sx} {sy})" filter="url(#desgaste)" opacity="0.9"><rect x="{sx-112}" y="{sy-38}" width="224" height="76" fill="none" stroke="{TINTA}" stroke-width="4"/>'
         f'<rect x="{sx-104}" y="{sy-30}" width="208" height="60" fill="none" stroke="{TINTA}" stroke-width="1.5"/>'
         + T('BARRIOS POPULARES', sx, sy - 6, 16, ST, TINTA, 'middle', track=1) + T('RENABAP · LEY 11.730', sx, sy + 18, 14, CP, TINTA, 'middle', track=1) + '</g>')
o.append('</g>')

# ---------- columna derecha: cifras
cx, cw = 734, 306
o.append('<g inkscape:groupmode="layer" inkscape:label="Cifras">')
def bloque(y, rotulo, cifra, texto, s, resalte):
    g = [f'<rect x="{cx}" y="{y}" width="{cw}" height="4" fill="{TINTA}"/>', T(rotulo, cx, y + 30, 17, ST, TINTA, track=1)]
    yc = y + 40 + s * 0.80
    if resalte:
        wc = ancho(cifra, s, AN)
        g.append(f'<rect x="{cx-4}" y="{yc - s*0.80 - 6:.1f}" width="{wc + 14:.1f}" height="{s*0.80 + 12:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
    g.append('<g filter="url(#desgaste_suave)">' + T(cifra, cx, yc, s, AN, TINTA) + '</g>')
    txt, yf = parrafo(texto, cx, yc + 34, 17, FM, TINTA, cw, 22)
    g.append(txt)
    return ''.join(g), yf
fr = res['familias_mitad_en_riesgo']; br = res['barrios_mitad_en_riesgo']
fd = res['familias_ciudad_defendida']; bd = res['barrios_ciudad_defendida']
g, y = bloque(286, 'EN ÁREAS DE RIESGO HÍDRICO', miles(fr),
              f'familias de {br} barrios populares viven en zonas que la ley provincial marca como inundables.', 86, True)
o.append(g)
g, y = bloque(y + 34, 'DETRÁS DE LAS DEFENSAS', miles(fd),
              f'familias de {bd} barrios del casco de Santa Fe dependen de terraplenes y bombas. En 2003 el Salado entró por un tramo sin terminar de la defensa oeste.', 64, False)
o.append(g)
g, y = bloque(y + 34, 'SIN CLOACA', '0 DE 99',
              f'barrios populares tienen red cloacal: {res["servicios_en_riesgo"]["pozo_ciego_todos"]} desagotan a pozo ciego.', 64, False)
o.append(g)
o.append('</g>')
print('columna hasta', round(y))

# ---------- leyenda bajo el mapa
o.append('<g inkscape:groupmode="layer" inkscape:label="Leyenda">')
ly = MY + MH + 40
o.append(T('ÁREAS DE RIESGO HÍDRICO · LEY 11.730', 40, ly, 14, CP, TINTA, track=0.5))
for i, (sw, t) in enumerate(((TINTA, 'Área I · cauces y cuerpos de agua'), (GRAF, 'Área II · evacuación de crecidas'),
                             (CLARO, 'Área III · otras áreas con riesgo'), (PAPEL, 'Sin zonificar (áreas urbanas)'))):
    yy = ly + 16 + i * 32
    o.append(f'<rect x="40" y="{yy}" width="30" height="19" fill="{sw}" stroke="{TINTA}" stroke-width="1.5"/>' + T(t, 82, yy + 15, 15, CPR, TINTA))
yy = ly + 16 + 4 * 32
o.append(f'<rect x="40" y="{yy+5}" width="30" height="9" fill="{CARTA}" stroke="{TINTA}" stroke-width="1.5"/>' + T('Defensa contra inundaciones', 82, yy + 15, 15, CPR, TINTA))
bx = 430
o.append(T('BARRIOS POPULARES · FAMILIAS', bx, ly, 14, CP, TINTA, track=0.5))
o.append(f'<circle cx="{bx+10}" cy="{ly+26}" r="9" fill="{AMA}" stroke="{TINTA}" stroke-width="1.6"/>' + T('En área de riesgo', bx + 28, ly + 31, 15, CPR, TINTA))
o.append(f'<circle cx="{bx+10}" cy="{ly+58}" r="9" fill="{CARTA}" stroke="{TINTA}" stroke-width="1.6"/>' + T('Fuera de esas áreas', bx + 28, ly + 63, 15, CPR, TINTA))
base = ly + 150
for v, xx in ((100, bx + 12), (1000, bx + 62), (3000, bx + 140)):
    r = K * np.sqrt(v)
    o.append(f'<circle cx="{xx}" cy="{base - r:.1f}" r="{r:.1f}" fill="none" stroke="{TINTA}" stroke-width="1.4"/>' + T(miles(v), xx, base + 16, 12, CPR, TINTA, 'middle'))
# escala
km = 5000 / (E['xmax'] - E['xmin']) * MW; sx0 = bx; sy0 = ly + 196
for i in range(5):
    o.append(f'<rect x="{sx0 + i*km/5:.1f}" y="{sy0}" width="{km/5:.1f}" height="6" fill="{TINTA if i % 2 == 0 else PAPEL}" stroke="{TINTA}" stroke-width="1"/>')
o.append(T('0', sx0, sy0 - 6, 12, CPR, TINTA, 'middle') + T('5 km', sx0 + km, sy0 - 6, 12, CPR, TINTA, 'middle'))
o.append('</g>')
print('leyenda hasta', round(base + 16))

# ---------- nota de método (columna derecha, abajo)
o.append('<g inkscape:groupmode="layer" inkscape:label="Método">')
my = 1000
o.append(f'<rect x="{cx}" y="{my}" width="{cw}" height="2" fill="{TINTA}"/>' + T('CÓMO SE CONTÓ', cx, my + 24, 13, CP, TINTA, track=0.5))
txt, _ = parrafo('Un barrio cuenta como en riesgo si la mitad o más de su superficie cae en las Áreas I, II o III. Que la ley no zonifique un lugar no quiere decir que no se inunde. Familias: estimación del RENABAP.', cx, my + 48, 15, FR, TINTA, cw, 21)
o.append(txt + '</g>')

# ---------- pie
o.append('<g inkscape:groupmode="layer" inkscape:label="Pie">')
o.append(T('Fuentes: RENABAP 2023, Secretaría de Integración Socio Urbana · Áreas de riesgo hídrico (Ley 11.730), Secretaría', 40, 1300, 12, CPR, TINTA))
o.append(T('de Recursos Hídricos de Santa Fe, y trazas de defensas, Secretaría de Aguas, vía IDESF. Mapa: QGIS. Diseño: Inkscape.', 40, 1318, 12, CPR, TINTA))
o.append('</g></svg>')
open(sys.argv[1] if len(sys.argv) > 1 else 'diseno/paralelosur_04_vivir_donde_se_inunda.svg', 'w').write('\n'.join(o))
print('ok')
