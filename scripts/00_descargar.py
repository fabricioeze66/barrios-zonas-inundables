"""Descarga los datos del #04 Vivir donde se inunda.
1. RENABAP 2023 (barrios populares) desde datos.gob.ar
2. Áreas de riesgo hídrico Ley 11.730 (WMS IDESF, Secretaría de Recursos Hídricos)
3. Trazas de defensas (WMS IDESF, Secretaría de Aguas)
El riesgo hídrico no se publica como vector descargable, así que se baja la
imagen del WMS en una grilla de 10 m (EPSG:5347) y se clasifica por color."""
import os, io, sys, math, subprocess
import numpy as np
from PIL import Image
import rasterio
from rasterio.transform import from_origin
from pyproj import Transformer

RAW = sys.argv[1] if len(sys.argv) > 1 else 'raw'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'datos'
os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)

def curl(url, dst):
    subprocess.run(['curl', '-s', '-m', '180', '-o', dst, url], check=True)

if not os.path.exists(f'{RAW}/renabap.gpkg'):
    curl('https://archivo.infraestructura.gob.ar/dataset/ssisu/20231205_info_publica.gpkg', f'{RAW}/renabap.gpkg')

# grilla en POSGAR 2007 faja 5
t = Transformer.from_crs(4326, 5347, always_xy=True)
x0, y0 = t.transform(-60.87, -31.79)
x1, y1 = t.transform(-60.47, -31.44)
RES = 20.0  # el WMS no dibuja la capa con menos de ~18 m por píxel
X0 = math.floor(x0 / 100) * 100; Y1 = math.ceil(y1 / 100) * 100
W = int(math.ceil((x1 - X0) / RES)); H = int(math.ceil((Y1 - y0) / RES))
TILE = 1000
print('grilla', W, H)

def wms(capa, dst_png, url='https://aswe.santafe.gov.ar/idesf/wms', epsg=5347,
        X0=X0, Y1=Y1, W=W, H=H, RES=RES):
    lienzo = np.zeros((H, W, 4), np.uint8)
    for r in range(0, H, TILE):
        for c in range(0, W, TILE):
            w = min(TILE, W - c); h = min(TILE, H - r)
            bx0 = X0 + c * RES; by1 = Y1 - r * RES
            bbox = f'{bx0},{by1 - h * RES},{bx0 + w * RES},{by1}'
            q = (f'{url}?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS={capa}&STYLES='
                 f'&SRS=EPSG:{epsg}&BBOX={bbox}&WIDTH={w}&HEIGHT={h}&FORMAT=image/png&TRANSPARENT=TRUE')
            tmp = f'{RAW}/_tile.png'
            curl(q, tmp)
            im = np.array(Image.open(tmp).convert('RGBA'))
            lienzo[r:r + h, c:c + w] = im
            print(capa, r, c, (im[..., 3] > 0).mean().round(3))
    Image.fromarray(lienzo).save(dst_png)
    return lienzo

riesgo = wms('areas_de_riesgo_hidrico', f'{RAW}/riesgo_wms.png')
# las defensas solo se sirven en Campo Inchauspe faja 5 (EPSG:22185): se bajan a 5 m
# en esa proyección y después se reproyectan a la grilla de 20 m
from rasterio.warp import reproject, Resampling, transform_bounds
bx = transform_bounds(5347, 22185, X0, Y1 - H * RES, X0 + W * RES, Y1)
R2 = 5.0
DX0 = math.floor(bx[0]); DY1 = math.ceil(bx[3])
DW = int(math.ceil((bx[2] - DX0) / R2)); DH = int(math.ceil((DY1 - bx[1]) / R2))
defensas = wms('saguas_defensas', f'{RAW}/defensas_wms.png', epsg=22185,
               X0=DX0, Y1=DY1, W=DW, H=DH, RES=R2)

# clasificar por color: 1 = Área I (cauces y cuerpos de agua), 2 = Área II (vías de
# evacuación de crecidas), 3 = Área III (otras áreas con riesgo), 0 = sin zonificar
rgb = riesgo[..., :3].astype(int); a = riesgo[..., 3]
ref = {1: (0, 0, 255), 2: (100, 208, 235), 3: (40, 207, 155)}
d = np.stack([np.abs(rgb - np.array(v)).sum(-1) for v in ref.values()], -1)
clase = (np.argmin(d, -1) + 1).astype(np.uint8)
clase[(a < 128) | (d.min(-1) > 60)] = 0
tr = from_origin(X0, Y1, RES, RES)
prof = dict(driver='GTiff', width=W, height=H, count=1, crs='EPSG:5347', transform=tr,
            compress='deflate', nodata=255)
with rasterio.open(f'{OUT}/riesgo_hidrico_ley11730_20m.tif', 'w', dtype='uint8', **prof) as f:
    f.write(clase, 1)
mask_def = np.zeros((H, W), np.uint8)
reproject((defensas[..., 3] > 60).astype(np.uint8), mask_def,
          src_transform=from_origin(DX0, DY1, R2, R2), src_crs='EPSG:22185',
          dst_transform=tr, dst_crs='EPSG:5347', resampling=Resampling.max)
with rasterio.open(f'{OUT}/defensas_20m.tif', 'w', dtype='uint8', **prof) as f:
    f.write(mask_def, 1)
for k in range(4):
    print('clase', k, round((clase == k).mean() * 100, 1), '%')
