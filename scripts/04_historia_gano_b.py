"""PARALELO SUR · historia "ganó la B" (1080 x 1920), SVG con capas para Inkscape.
La capa "GUÍA sticker" está oculta: marca dónde va el sticker de pregunta de Instagram."""
import sys, json, base64
sys.path.insert(0, 'scripts')
from texto_svg import texto_trazo, ancho, filtros

TINTA = '#141414'; PAPEL = '#EDE6D6'; AMAR = '#F2B705'; GRIS = '#6E685F'; BLANCO = '#F7F2E7'; ROJO = '#D7262E'
AN = 'Anton-Regular.ttf'; FM = 'FiraSans-Medium.ttf'; FR = 'FiraSans-Regular.ttf'; CP = 'CourierPrime-Bold.ttf'; ST = 'SairaStencilOne-Regular.ttf'
W, H = 1080, 1920
res = json.load(open('datos/resumen.json'))
def miles(v): return f'{v:,.0f}'.replace(',', '.')
def b64(f): return 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
def T(t, x, y, s, f, fill, anchor='start', track=0):
    w = ancho(t, s, f, track)
    x0 = x - w / 2 if anchor == 'middle' else (x - w if anchor == 'end' else x)
    d, _ = texto_trazo(t, x0, y, s, f, track)
    return f'<path d="{d}" fill="{fill}"/>'

o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{filtros(61)}'
     f'<filter id="sombra" x="-10%" y="-10%" width="130%" height="130%"><feGaussianBlur in="SourceAlpha" stdDeviation="8"/><feOffset dx="5" dy="10"/>'
     f'<feFlood flood-color="#000" flood-opacity="0.30"/><feComposite operator="in" in2="SourceGraphic"/><feComposite operator="in"/>'
     f'<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
     f'<pattern id="olas" width="60" height="22" patternUnits="userSpaceOnUse"><rect width="60" height="22" fill="{TINTA}"/>'
     f'<path d="M0,11 Q15,3 30,11 T60,11" fill="none" stroke="{AMAR}" stroke-width="3"/></pattern></defs>']
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Papel"><rect width="{W}" height="{H}" fill="{PAPEL}"/><rect width="{W}" height="{H}" filter="url(#manchado)" opacity="0.5"/><rect width="{W}" height="{H}" filter="url(#papel)" opacity="0.55"/></g>')

# cabecera
o.append('<g inkscape:groupmode="layer" inkscape:label="Cabecera">')
o.append(f'<rect x="60" y="232" width="{W-120}" height="3" fill="{TINTA}"/>')
o.append(T('PARALELO SUR', 60, 214, 22, CP, ROJO, track=1) + T('RESULTADO DE LA VOTACIÓN', W - 60, 214, 22, CP, TINTA, 'end', track=1))
o.append('</g>')

# título: GANÓ / LA B, con la B resaltada
o.append('<g inkscape:groupmode="layer" inkscape:label="Título">')
s = 180; y1 = 276 + s * 0.80
o.append('<g filter="url(#desgaste)">' + T('GANÓ', 60, y1, s, AN, TINTA) + '</g>')
y2 = y1 + s * 0.80 + 26
wla = ancho('LA ', s, AN); wb = ancho('B', s, AN)
o.append(f'<rect x="{60 + wla - 14:.1f}" y="{y2 - s*0.80 - 14:.1f}" width="{wb + 28:.1f}" height="{s*0.80 + 28:.1f}" fill="{AMAR}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste)">' + T('LA B', 60, y2, s, AN, TINTA) + '</g>')
# sello
sx, sy = 800, y2 - 70
o.append(f'<g transform="rotate(-9 {sx} {sy})" filter="url(#desgaste)"><rect x="{sx-150}" y="{sy-46}" width="300" height="92" fill="none" stroke="{TINTA}" stroke-width="5"/>'
         f'<rect x="{sx-141}" y="{sy-37}" width="282" height="74" fill="none" stroke="{TINTA}" stroke-width="2"/>'
         + T('ELEGIDO', sx, sy + 17, 46, ST, TINTA, 'middle', track=3) + '</g>')
o.append(T('Ustedes votaron y el #04 es social.', 60, y2 + 62, 34, FM, TINTA))
o.append('</g>')
top = y2 + 104
print('título hasta', round(top))

# tarjeta B
bx0, by0, bw, bh = 70, top, 940, 380
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Tarjeta B"><g transform="rotate(-1.5 {bx0+bw/2} {by0+bh/2})"><g filter="url(#sombra)"><rect x="{bx0}" y="{by0}" width="{bw}" height="{bh}" fill="{TINTA}"/></g>')
base = by0 + 235
o.append(f'<rect x="{bx0+470}" y="{base}" width="{bw-510}" height="110" fill="url(#olas)"/>')
for k, hx in enumerate(range(bx0 + 495, bx0 + bw - 70, 88)):
    hh = 70 + (k % 3) * 18; hy = base - hh + 34
    o.append(f'<path d="M{hx},{hy+28} L{hx+33},{hy} L{hx+66},{hy+28} L{hx+66},{base+34} L{hx},{base+34} Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="3"/>')
    o.append(f'<rect x="{hx+24}" y="{hy+48}" width="18" height="{max(10, base+34-hy-48)}" fill="{TINTA}"/>')
o.append(f'<rect x="{bx0+470}" y="{base+30}" width="{bw-510}" height="80" fill="url(#olas)" opacity="0.93"/>')
o.append('<g filter="url(#desgaste_suave)">' + T('B', bx0 + 40, by0 + 150, 130, AN, AMAR) + '</g>')
o.append(T('VIVIR DONDE', bx0 + 40, by0 + 228, 52, AN, PAPEL) + T('SE INUNDA', bx0 + 40, by0 + 284, 52, AN, PAPEL))
o.append(T('Barrios populares y', bx0 + 42, by0 + 330, 24, FR, PAPEL) + T('zonas inundables.', bx0 + 42, by0 + 360, 24, FR, PAPEL))
o.append('</g></g>')

# adelanto del dato
dy = by0 + bh + 58
o.append('<g inkscape:groupmode="layer" inkscape:label="Adelanto">')
o.append(T('ADELANTO', 60, dy, 26, ST, TINTA, track=2))
cifra = miles(res['familias_mitad_en_riesgo']) + ' FAMILIAS'
s2 = 104; yc = dy + 26 + s2 * 0.80
wc = ancho(cifra, s2, AN)
o.append(f'<rect x="52" y="{yc - s2*0.80 - 10:.1f}" width="{wc + 22:.1f}" height="{s2*0.80 + 20:.1f}" fill="{AMAR}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste_suave)">' + T(cifra, 62, yc, s2, AN, TINTA) + '</g>')
o.append(T(f'de {res["barrios_mitad_en_riesgo"]} barrios populares del Gran Santa Fe', 60, yc + 56, 31, FM, TINTA))
o.append(T('viven en zonas que la ley marca como inundables.', 60, yc + 96, 31, FM, TINTA))
o.append('</g>')
qy = yc + 126
print('adelanto hasta', round(qy))

# sticker de pregunta
sh = 170
o.append(f'<g inkscape:groupmode="layer" inkscape:label="GUÍA sticker (ocultar)" style="display:none" id="guia">'
         f'<rect x="170" y="{qy}" width="740" height="{sh}" rx="28" fill="#2F7DE1" fill-opacity="0.12" stroke="#2F7DE1" stroke-width="4" stroke-dasharray="16 10"/>'
         + T('PREGUNTA: ¿SE INUNDA TU BARRIO?', W / 2, qy + sh / 2 + 12, 30, CP, '#2F7DE1', 'middle') + '</g>')
o.append(T('CONTANOS', 95, qy + sh / 2 + 10, 22, CP, ROJO, 'middle', track=1) + T('CONTANOS', W - 95, qy + sh / 2 + 10, 22, CP, ROJO, 'middle', track=1))
o.append(T('El mapa completo, en el feed.', W / 2, qy + sh + 52, 32, FM, TINTA, 'middle'))
print('cierre hasta', round(qy + sh + 52))
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Firma"><image x="{W/2-150:.0f}" y="1640" width="300" height="58" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/></g>')
svg = '\n'.join(o) + '</svg>'
open('diseno/historia_gano_b_04.svg', 'w').write(svg)
open('diseno/historia_gano_b_04_GUIA.svg', 'w').write(svg.replace('style="display:none" id="guia"', 'id="guia"'))
print('ok')
