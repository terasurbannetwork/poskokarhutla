import rasterio
from rasterio.windows import from_bounds
B=(96.70,4.70,96.90,4.86)
with rasterio.open('/vsizip//vsicurl/https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/N00E090-N10E100_FABDEM_V1-2.zip/N04E096_FABDEM_V1-2.tif') as r:
    w=from_bounds(*B,r.transform).round_offsets().round_lengths();a=r.read(1,window=w);print(a.shape,a.min(),a.max())
    with rasterio.open('fabdem.tif','w',driver='GTiff',height=a.shape[0],width=a.shape[1],count=1,dtype='float32',crs=r.crs,transform=r.window_transform(w)) as o:o.write(a,1)
