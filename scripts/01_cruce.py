"""Cruza los barrios populares (RENABAP 2023) del Gran Santa Fe con las áreas de
riesgo hídrico de la Ley 11.730 y con la zona defendida."""
import sys, json
import numpy as np, geopandas as gpd, pandas as pd, rasterio
from rasterio import features
from shapely.geometry import shape, box
from shapely.ops import unary_union

RAW, OUT = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('raw', 'datos')
NOMBRES = {0: 'Sin zonificar', 1: 'Área I', 2: 'Área II', 3: 'Área III'}

with rasterio.open(f'{OUT}/riesgo_hidrico_ley11730_20m.tif') as r:
    clase = r.read(1); tr = r.transform; crs = r.crs; b = r.bounds
with rasterio.open(f'{OUT}/defensas_20m.tif') as r:
    dfs = r.read(1)

# polígonos de riesgo (clases 1 a 3)
geoms = {k: [] for k in (1, 2, 3)}
for g, v in features.shapes(clase, mask=clase > 0, transform=tr):
    geoms[int(v)].append(shape(g))
riesgo = gpd.GeoDataFrame({'clase': [1, 2, 3], 'area': [NOMBRES[k] for k in (1, 2, 3)]},
                          geometry=[unary_union(geoms[k]) for k in (1, 2, 3)], crs=crs)
riesgo['geometry'] = riesgo.buffer(0).simplify(10)
riesgo.to_crs(4326).to_file(f'{OUT}/riesgo_hidrico_ley11730.geojson', driver='GeoJSON')

# líneas de defensa vectorizadas como polígonos finos
lin = [shape(g) for g, v in features.shapes(dfs, mask=dfs > 0, transform=tr)]
gpd.GeoDataFrame(geometry=[unary_union(lin)], crs=crs).to_crs(4326).to_file(
    f'{OUT}/defensas.geojson', driver='GeoJSON')

# barrios populares del Gran Santa Fe
g = gpd.read_file(f'{RAW}/renabap.gpkg')
g = g[(g.provincia == 'Santa Fe') & (g.departamento == 'La Capital')].to_crs(crs)
ventana = box(b.left, b.bottom, b.right, b.top)
g = g[g.representative_point().within(ventana)].copy()
g['area_m2'] = g.area
for k in (1, 2, 3):
    inter = g.intersection(riesgo.loc[riesgo.clase == k, 'geometry'].iloc[0])
    g[f'p_area{k}'] = (inter.area / g.area_m2).round(4)
g['p_sinzon'] = (1 - g[['p_area1', 'p_area2', 'p_area3']].sum(axis=1)).clip(0, 1).round(4)
g['p_riesgo'] = (1 - g.p_sinzon).round(4)
cols = ['p_sinzon', 'p_area1', 'p_area2', 'p_area3']
g['clase_dom'] = g[cols].idxmax(1).map({'p_sinzon': 'Sin zonificar',
                                         'p_area1': 'Área I', 'p_area2': 'Área II',
                                         'p_area3': 'Área III'})
g['en_riesgo'] = g.p_riesgo >= 0.5
# casco de Santa Fe rodeado por defensas: la mancha sin zonificar que contiene el centro
from scipy import ndimage
from pyproj import Transformer
lab, _ = ndimage.label(clase == 0)
cx, cy = Transformer.from_crs(4326, crs, always_xy=True).transform(-60.70, -31.63)
inv = ~tr
c0, r0 = inv * (cx, cy); L = lab[int(r0), int(c0)]
pt = g.representative_point()
rc = [inv * (a, b) for a, b in zip(pt.x, pt.y)]
g['ciudad_defendida'] = [bool(lab[int(r), int(c)] == L) for c, r in rc]
fam = 'cantidad_familias_aproximada'
g = g.drop(columns=['area_m2'])
g.to_crs(4326).to_file(f'{OUT}/barrios_populares_gran_santa_fe.geojson', driver='GeoJSON')
g.drop(columns='geometry').to_csv(f'{OUT}/barrios_riesgo.csv', index=False)

tot_b, tot_f = len(g), int(g[fam].sum())
res = {'barrios': tot_b, 'familias': tot_f,
       'barrios_mitad_en_riesgo': int(g.en_riesgo.sum()),
       'familias_mitad_en_riesgo': int(g.loc[g.en_riesgo, fam].sum()),
       'barrios_algo_en_riesgo': int((g.p_riesgo > 0.05).sum()),
       'barrios_ciudad_defendida': int((g.ciudad_defendida & ~g.en_riesgo).sum()),
       'familias_ciudad_defendida': int(g.loc[g.ciudad_defendida & ~g.en_riesgo, fam].sum()),
       'familias_algo_en_riesgo': int(g.loc[g.p_riesgo > 0.05, fam].sum()),
       'por_clase_dominante': g.groupby('clase_dom').agg(barrios=(fam, 'size'), familias=(fam, 'sum')).astype(int).to_dict('index'),
       'por_localidad': g.groupby('localidad').agg(barrios=(fam, 'size'), familias=(fam, 'sum'),
                                                   fam_riesgo=(fam, lambda s: int(s[g.loc[s.index, 'en_riesgo']].sum()))).astype(int).to_dict('index')}
# servicios en los barrios en riesgo
r = g[g.en_riesgo]
res['servicios_en_riesgo'] = {
    'con_red_cloacal_todos': int(g.efluentes_cloacales.str.contains('red cloacal|red pública', case=False, na=False).sum()),
    'pozo_ciego_todos': int(g.efluentes_cloacales.str.contains('pozo', case=False, na=False).sum()),
    'agua_irregular_pct': round(float(r.agua_corriente.str.contains('irregular', case=False, na=False).mean() * 100), 1)}
json.dump(res, open(f'{OUT}/resumen.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
