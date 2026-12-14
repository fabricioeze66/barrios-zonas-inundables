# Vivir donde se inunda: barrios populares y riesgo hídrico en el Gran Santa Fe

Cruce de los **barrios populares del RENABAP 2023** con las **áreas de riesgo hídrico de la Ley provincial 11.730** y las **defensas contra inundaciones** del Gran Santa Fe. Análisis en **Python**, cartografía en **QGIS** y diseño final en **Inkscape**. Es el mapa #04 de [Paralelo Sur](https://www.instagram.com/paralelosur26/), elegido por votación, y la primera pieza de su línea social.

[![Mapa: vivir donde se inunda](salidas/vista_previa.jpg)](salidas/poster_2160x2700.png)

## Resultados principales

| Indicador | Valor |
|---|---|
| Barrios populares en el Gran Santa Fe | **99** barrios, 21.638 familias (estimación RENABAP) |
| Barrios con la mitad o más de su superficie en un área de riesgo | **48** barrios, **7.579 familias** (35 %) |
| Barrios con alguna parte en un área de riesgo (más del 5 %) | 55 barrios, 9.708 familias |
| Barrios del casco de Santa Fe, rodeado por defensas | 46 barrios, **13.311 familias** |
| Barrios donde la red cloacal es el desagüe principal | **0 de 99**: en 94 es solo pozo ciego, en 3 cámara séptica y pozo, en 2 a la intemperie |

De los 48 barrios en riesgo, 38 (6.545 familias) están sobre todo en el **Área III**, 8 (585 familias) en el **Área II** y uno (53 familias) en el **Área I**. El más grande es **Alto Verde**, con unas 3.300 familias.

| Localidad | Barrios | Familias | Familias en barrios en riesgo |
|---|---:|---:|---:|
| Santa Fe | 69 | 19.099 | 5.788 |
| Santo Tomé | 9 | 1.155 | 407 |
| Recreo | 6 | 529 | 529 |
| San José del Rincón | 6 | 385 | 385 |
| Sauce Viejo | 6 | 346 | 346 |
| Arroyo Leyes | 2 | 77 | 77 |
| Arroyo Aguiar | 1 | 47 | 47 |

Tabla completa por barrio en [`datos/barrios_riesgo.csv`](datos/barrios_riesgo.csv).

### Las tres áreas de la Ley 11.730

- **Área I:** cauces de agua naturales y artificiales y cuerpos de agua permanentes.
- **Área II:** vías de evacuación de crecidas y áreas de almacenamiento (recurrencia de 10 años; en el Paraná, de 15 a 20 años). Tiene prohibiciones y restricciones de uso.
- **Área III:** otras áreas con riesgo de inundación, delimitadas con criterios de suelos y geomorfología. Tiene advertencia de uso.

## Datos

| Fuente | Uso |
|---|---|
| [Registro Nacional de Barrios Populares (RENABAP)](https://www.datos.gob.ar/dataset/habitat-registro-nacional-barrios-populares), corte 2023, Secretaría de Integración Socio Urbana | Polígonos de los barrios, familias y servicios |
| Áreas de riesgo hídrico, Ley 11.730, Secretaría de Recursos Hídricos de Santa Fe, servicio WMS de la [IDESF](https://www.santafe.gob.ar/idesf/) (`areas_de_riesgo_hidrico`) | Áreas I, II y III |
| Trazas de defensas, Secretaría de Aguas de Santa Fe, WMS de la IDESF (`saguas_defensas`) | Defensas contra inundaciones |

## Método

1. **Riesgo hídrico.** La capa no se publica como vector descargable, así que `scripts/00_descargar.py` baja la imagen del WMS en una grilla de 20 m (POSGAR 2007 faja 5, EPSG:5347) y clasifica cada píxel por su color en Área I, II o III. Las defensas solo se sirven en Campo Inchauspe faja 5 (EPSG:22185): se bajan a 5 m y se reproyectan a la misma grilla.
2. **Cruce** (`scripts/01_cruce.py`): se vectorizan las tres áreas y se calcula qué parte de cada barrio cae en cada una. Un barrio cuenta como **en riesgo** si la mitad o más de su superficie está en las Áreas I, II o III. El casco defendido es la mancha sin zonificar que contiene el centro de Santa Fe.
3. **Cartografía en QGIS** (`scripts/02_qgis_mapa.py`, PyQGIS 3.38): raster paletado para las áreas, defensas como línea clara y un círculo por barrio, con el área proporcional a las familias y el color según el riesgo.
4. **Diseño** (`scripts/03_poster.py` y `scripts/04_historia_gano_b.py`): SVG con capas de Inkscape y textos en trazos.

> **Limitaciones.** La clasificación por color de una imagen WMS de 20 m es una aproximación del vector original: los bordes pueden correrse unos 20 m. La cartografía de la Ley 11.730 no zonifica el casco urbano: eso no quiere decir que no se inunde (en 2003 el Salado entró por un tramo sin terminar de la defensa oeste y en 2007 la ciudad se inundó por lluvia). Las familias son estimaciones del RENABAP.

## Cómo reproducirlo

```bash
pip install -r requirements.txt
python scripts/00_descargar.py raw datos
python scripts/01_cruce.py raw datos
python scripts/03_poster.py
python scripts/04_historia_gano_b.py
```

Las capas del mapa se generan en la consola de Python de QGIS (cambiar `B` por la carpeta del repositorio):

```python
exec(open(r'scripts/02_qgis_mapa.py', encoding='utf-8').read())
```

## Licencia

Código bajo licencia MIT. Los datos son de sus autores: RENABAP (Secretaría de Integración Socio Urbana) y Gobierno de la Provincia de Santa Fe (IDESF).
