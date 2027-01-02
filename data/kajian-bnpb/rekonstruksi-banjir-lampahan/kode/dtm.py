import rasterio,numpy as np
from rasterio.windows import from_bounds
B=(96.70,4.70,96.90,4.86)
g=rasterio.open('glo30.tif').read(1)
for u in ['https://s3.opengeohub.org/global/edtm/gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v20250611.tif','https://s3.opengeohub.org/global/edtm/legendtm_rf_30m_m_s_20000101_20231231_go_epsg.4326_v20250130.tif']:
    try:
        with rasterio.open(u) as r:
            w=from_bounds(*B,r.transform).round_offsets().round_lengths();a=r.read(1,window=w).astype('float32');print(u[-60:],r.dtypes,r.scales,r.nodata,a.shape,a.min(),a.max(),r.tags())
            if a.max()>5000:a/=10
            with rasterio.open('gedtm.tif','w',driver='GTiff',height=a.shape[0],width=a.shape[1],count=1,dtype='float32',crs=r.crs,transform=r.window_transform(w)) as o:o.write(a,1)
            break
    except Exception as e: print(u,e)
