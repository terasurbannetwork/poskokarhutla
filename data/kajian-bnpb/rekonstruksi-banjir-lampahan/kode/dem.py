import rasterio, numpy as np
from rasterio.windows import from_bounds
B=(96.70,4.70,96.90,4.86)
for n,u in {'glo30':'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N04_00_E096_00_DEM/Copernicus_DSM_COG_10_N04_00_E096_00_DEM.tif',
 'wc':'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N03E096_Map.tif'}.items():
    with rasterio.open(u) as r:
        w=from_bounds(*B,r.transform).round_offsets().round_lengths(); a=r.read(1,window=w); t=r.window_transform(w)
        p=dict(driver='GTiff',height=a.shape[0],width=a.shape[1],count=1,dtype=a.dtype,crs=r.crs,transform=t,compress='deflate')
        with rasterio.open(n+'.tif','w',**p) as o:o.write(a,1)
        print(n,a.shape,a.min(),a.max(),np.unique(a)[:12] if n=='wc' else '')
