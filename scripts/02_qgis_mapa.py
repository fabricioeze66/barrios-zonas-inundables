# -*- coding: utf-8 -*-
"""PARALELO SUR #04 · Vivir donde se inunda.
Simboliza las áreas de riesgo hídrico (Ley 11.730), las defensas y los barrios populares (RENABAP 2023)
del Gran Santa Fe en QGIS y renderiza capas transparentes para el diseño en Inkscape.
Correr en la consola de Python de QGIS."""
import os, json
from qgis.core import (QgsProject, QgsRasterLayer, QgsVectorLayer, QgsPalettedRasterRenderer, QgsFillSymbol,
    QgsMarkerSymbol, QgsCentroidFillSymbolLayer, QgsSingleSymbolRenderer, QgsProperty, QgsSymbolLayer,
    QgsFeatureRequest, QgsMapSettings, QgsMapRendererParallelJob, QgsRectangle, QgsCoordinateReferenceSystem)
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor, QImage, QPainter

B = r'C:\Users\pc\geopython\barrios-zonas-inundables'          # carpeta del repositorio
D = os.path.join(B, 'datos'); OUT = os.path.join(B, 'capas'); os.makedirs(OUT, exist_ok=True)
CRS = QgsCoordinateReferenceSystem('EPSG:5347')                # POSGAR 2007 / Argentina faja 5

# 1) áreas de riesgo hídrico: raster clasificado (0 sin zonificar, 1 Área I, 2 Área II, 3 Área III)
riesgo = QgsRasterLayer(os.path.join(D, 'riesgo_hidrico_ley11730_20m.tif'), 'Áreas de riesgo hídrico (Ley 11.730)')
clases = [QgsPalettedRasterRenderer.Class(0, QColor(0, 0, 0, 0), 'Sin zonificar'),
          QgsPalettedRasterRenderer.Class(1, QColor('#141414'), 'Área I · cauces y cuerpos de agua'),
          QgsPalettedRasterRenderer.Class(2, QColor('#8A847A'), 'Área II · vías de evacuación de crecidas'),
          QgsPalettedRasterRenderer.Class(3, QColor('#C9C1AE'), 'Área III · otras áreas con riesgo')]
riesgo.setRenderer(QgsPalettedRasterRenderer(riesgo.dataProvider(), 1, clases))

# 2) defensas: línea clara, como un muro
defensas = QgsRasterLayer(os.path.join(D, 'defensas_20m.tif'), 'Defensas contra inundaciones')
defensas.setRenderer(QgsPalettedRasterRenderer(defensas.dataProvider(), 1, [
    QgsPalettedRasterRenderer.Class(0, QColor(0, 0, 0, 0), ''),
    QgsPalettedRasterRenderer.Class(1, QColor('#F7F2E7'), 'Defensa')]))

# 3) barrios populares: un círculo por barrio, el área del círculo es proporcional a las familias
barrios = QgsVectorLayer(os.path.join(D, 'barrios_populares_gran_santa_fe.geojson'), 'Barrios populares (RENABAP 2023)', 'ogr')
punto = QgsMarkerSymbol.createSimple({'name': 'circle', 'outline_color': '20,20,20,255', 'outline_width': '0.28'})
capa_punto = punto.symbolLayer(0)
# tamaño en mm: diámetro = 0,2383 x raíz de las familias (igual que en el póster); mínimo 1,22 mm
capa_punto.setDataDefinedProperty(QgsSymbolLayer.PropertySize,
    QgsProperty.fromExpression('max(1.22, 0.2383 * sqrt("cantidad_familias_aproximada"))'))
# amarillo si la mitad o más del barrio está en área de riesgo; blanco si no
capa_punto.setDataDefinedProperty(QgsSymbolLayer.PropertyFillColor,
    QgsProperty.fromExpression("if(\"en_riesgo\", '#F2B705', '#F7F2E7')"))
centro = QgsCentroidFillSymbolLayer(); centro.setPointOnSurface(True); centro.setPointOnAllParts(False)
centro.setSubSymbol(punto)
relleno = QgsFillSymbol(); relleno.changeSymbolLayer(0, centro)
ren = QgsSingleSymbolRenderer(relleno)
ren.setOrderBy(QgsFeatureRequest.OrderBy([QgsFeatureRequest.OrderByClause('cantidad_familias_aproximada', False)]))
ren.setOrderByEnabled(True)                                    # los grandes abajo, los chicos arriba
barrios.setRenderer(ren)

pr = QgsProject(); pr.setCrs(CRS)   # proyecto aparte: no toca el proyecto abierto
for l in (riesgo, defensas, barrios): pr.addMapLayer(l)
pr.write(os.path.join(B, 'vivir_donde_se_inunda.qgz'))

EXT = QgsRectangle(5418500, 6484200, 5455300, 6522200)
W, H = 2000, round(2000 * EXT.height() / EXT.width())
def render(capas, nombre, fondo=QColor(0, 0, 0, 0)):
    ms = QgsMapSettings(); ms.setLayers(capas); ms.setDestinationCrs(CRS); ms.setOutputSize(QSize(W, H))
    ms.setOutputDpi(300); ms.setBackgroundColor(fondo); ms.setExtent(EXT)
    j = QgsMapRendererParallelJob(ms); j.start(); j.waitForFinished(); j.renderedImage().save(os.path.join(OUT, nombre), 'PNG')
    v = ms.visibleExtent(); return {'xmin': v.xMinimum(), 'ymin': v.yMinimum(), 'xmax': v.xMaximum(), 'ymax': v.yMaximum(), 'w': W, 'h': H}
info = {'riesgo': render([riesgo], 'riesgo.png'), 'defensas': render([defensas], 'defensas.png'),
        'barrios': render([barrios], 'barrios.png'), 'crs': 'EPSG:5347'}
# mapa completo de QGIS (sin diseño) para la carpeta de salidas
render([barrios, defensas, riesgo], 'mapa_qgis.png', QColor('#EDE6D6'))
json.dump(info, open(os.path.join(OUT, 'extension.json'), 'w'), indent=1)
print('PARALELO SUR #04 · capas listas en', OUT)
