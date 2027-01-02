import requests,rasterio,numpy as np,planetary_computer as pc
from concurrent.futures import ThreadPoolExecutor
from rasterio.warp import transform_bounds,reproject,Resampling
from rasterio.transform import from_origin
B=(96.74,4.735,96.86,4.83)
s=requests.Session()
def cari(k,dr): 
    r=requests.post('https://planetarycomputer.microsoft.com/api/stac/v1/search',json=dict(collections=[k],bbox=[96.76,4.75,96.80,4.78],datetime=dr,limit=60),timeout=60).json()['features'];return r
x0,y0,x1,y1=transform_bounds(4326,32647,*B); x0=x0//10*10;y1=y1//10*10+10
W=int((x1-x0)/10)+1;H=int((y1-y0)/10)+1;T=from_origin(x0,y1,10,10);print(W,H,T)
def baca(url,out,res,dt='float32'):
    with rasterio.open(pc.sign(url)) as r:
        d=np.zeros((r.count,H,W),dt)
        for b in range(r.count): reproject(rasterio.band(r,b+1),d[b],dst_transform=T,dst_crs='EPSG:32647',resampling=res,dst_nodata=0)
    with rasterio.open(out,'w',driver='GTiff',height=H,width=W,count=d.shape[0],dtype=dt,crs='EPSG:32647',transform=T,compress='deflate') as o:o.write(d)
    return d
tug=[]
for f in cari('sentinel-1-rtc','2026-10-01/2026-12-24'):
    for p in('vv','vh'): tug.append((f['assets'][p]['href'],f"s1/{f['properties']['datetime'][:10]}_{f['properties']['sat:relative_orbit']}_{p}.tif",Resampling.bilinear,'float32'))
for f in cari('sentinel-2-l2a','2026-10-28/2026-12-20'):
    n=f['properties']['datetime'][:10]+f['id'][-4:]
    for b,r in(('B02',1),('B03',1),('B04',1),('B08',1),('B11',1),('SCL',0)): tug.append((f['assets'][b]['href'],f"s2/{n}_{b}.tif",Resampling(r),'float32'))
def j(t):
    try: d=baca(*t);return t[1],float((d>0).mean())
    except Exception as e: return t[1],str(e)[:90]
with ThreadPoolExecutor(8) as p: h=list(p.map(j,tug))
for a in h:
    if 's1' in a[0] : print(a)
import glob
for f in sorted(glob.glob('s2/*_SCL.tif')):
    a=rasterio.open(f).read(1); i,k=rasterio.open(f).index(*rasterio.warp.transform(4326,32647,[96.7685],[4.757])); i=int(i[0]);k=int(k[0]);w=a[i-150:i+150,k-150:k+150]; print(f,'jernih 3km Lampahan',round(float(np.isin(w,[4,5,6,7]).mean()),2))
