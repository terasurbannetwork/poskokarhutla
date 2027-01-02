import numpy as np,rasterio,heapq,json
from numba import njit
from rasterio.warp import reproject,Resampling,transform
from rasterio.transform import from_origin
X0,Y0,NX,NY,DX=249300.,534290.,1336,1056,10.
T=from_origin(X0,Y0,DX,DX);CRS='EPSG:32647'
def ke(lon,lat):
    x,y=transform('EPSG:4326',CRS,np.atleast_1d(lon).tolist(),np.atleast_1d(lat).tolist());return np.array(x),np.array(y)
def rc(lon,lat):
    x,y=ke(lon,lat);return ((Y0-y)/DX).astype(int),((x-X0)/DX).astype(int)
def warp(f,res=Resampling.cubic_spline,dt='float32'):
    with rasterio.open(f) as r:
        d=np.zeros((NY,NX),dt);reproject(rasterio.band(r,1),d,dst_transform=T,dst_crs=CRS,resampling=res);return d
D8=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
def isi(z,eps=1e-3):
    ny,nx=z.shape;f=z.astype('float64').copy();done=np.zeros(z.shape,bool);par=np.full(z.shape,-1,np.int64);h=[];urut=[]
    for i in range(ny):
        for j in (range(nx) if i in(0,ny-1) else (0,nx-1)): heapq.heappush(h,(f[i,j],i*nx+j));done[i,j]=1
    while h:
        v,k=heapq.heappop(h);i,j=divmod(k,nx);urut.append(k)
        for a,b in D8:
            p,q=i+a,j+b
            if 0<=p<ny and 0<=q<nx and not done[p,q]:
                done[p,q]=1;par[p,q]=k
                if f[p,q]<=v:f[p,q]=v+eps
                heapq.heappush(h,(f[p,q],p*nx+q))
    return f,par,np.array(urut)
def akum(f,par,urut):
    ny,nx=f.shape;r=np.full((ny,nx),-1,np.int64);best=np.zeros((ny,nx))
    for a,b in D8:
        g=np.full((ny,nx),-1e9);s0=slice(max(0,-a),ny-max(0,a));s1=slice(max(0,-b),nx-max(0,b));t0=slice(max(0,a),ny-max(0,-a));t1=slice(max(0,b),nx-max(0,-b))
        g[s0,s1]=(f[s0,s1]-f[t0,t1])/np.hypot(a,b);idx=np.arange(ny*nx).reshape(ny,nx)+a*nx+b
        m=g>best;r[m]=idx[m];best[m]=g[m]
    A=np.ones(ny*nx);R=r.ravel()
    for k in urut[::-1]:
        if R[k]>=0:A[R[k]]+=A[k]
    return R,A.reshape(ny,nx)
def hulu(R,urut,k0):
    m=np.zeros(R.size,bool);m[k0]=1
    for k in urut:
        if R[k]>=0 and m[R[k]]:m[k]=1
    return m
