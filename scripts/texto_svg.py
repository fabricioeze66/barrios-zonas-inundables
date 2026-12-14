"""Convierte texto en trazos SVG con fontTools (las letras se ven igual en cualquier compu)."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
FD = 'fuentes/'
_f = {}
def _font(n):
    if n not in _f:
        f = TTFont(FD + n); _f[n] = (f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    return _f[n]
def ancho(t, size, fname, track=0):
    gs, cmap, upm = _font(fname); s = size / upm
    return sum(gs[cmap.get(ord(c))].width * s + track for c in t) - track
def texto_trazo(t, x, y, size, fname, track=0):
    gs, cmap, upm = _font(fname); s = size / upm; pen = SVGPathPen(gs); cx = x
    for c in t:
        g = cmap.get(ord(c)); gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cx, y))); cx += gs[g].width * s + track
    return pen.getCommands(), cx - track - x

def filtros(seed=3):
    return f'''  <!-- DESGASTE DE FOTOCOPIA: un ruido fino (feTurbulence) decide dónde "falta tinta";
       feComposite deja ver la letra solo donde hay tinta, y feDisplacementMap mueve un poco los bordes para que se vean rotos. -->
  <filter id="desgaste" inkscape:label="Desgaste de fotocopia" x="-0.02" y="-0.02" width="1.04" height="1.04" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="{seed}" result="fino"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="{seed+5}" result="manchas"/>
    <feColorMatrix in="manchas" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="zonas"/>
    <feComposite in="fino" in2="zonas" operator="arithmetic" k1="0" k2="1" k3="0.4" k4="-0.2" result="mezcla"/>
    <feColorMatrix in="mezcla" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -18 11.9" result="tinta"/>
    <feComposite in="SourceGraphic" in2="tinta" operator="in" result="gastado"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="{seed+9}" result="borde"/>
    <feDisplacementMap in="gastado" in2="borde" scale="4" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="desgaste_suave" inkscape:label="Desgaste suave" x="-0.02" y="-0.02" width="1.04" height="1.04" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="{seed+1}" result="fino"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="{seed+6}" result="manchas"/>
    <feComposite in="fino" in2="manchas" operator="arithmetic" k1="0" k2="1" k3="0.4" k4="-0.2" result="mezcla"/>
    <feColorMatrix in="mezcla" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -20 13.9" result="tinta"/>
    <feComposite in="SourceGraphic" in2="tinta" operator="in" result="gastado"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="{seed+9}" result="borde"/>
    <feDisplacementMap in="gastado" in2="borde" scale="4" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <!-- PAPEL: grano fino oscuro sobre el color de fondo -->
  <filter id="papel" inkscape:label="Grano de papel" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" seed="{seed+2}" result="r"/>
    <feColorMatrix in="r" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.9 0.42"/>
  </filter>
  <filter id="papel_claro" inkscape:label="Grano claro" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" seed="{seed+3}" result="r"/>
    <feColorMatrix in="r" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 -1.1 0.5"/>
  </filter>
  <filter id="manchado" inkscape:label="Manchas de papel" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.004" numOctaves="3" seed="{seed+4}" result="r"/>
    <feColorMatrix in="r" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.55 -0.24"/>
  </filter>
'''
