from dasar import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
osm=json.load(open('osm.json',encoding='utf8'))['elements']
bx=[];jl=[]
for e in osm:
    if e['type']!='way':continue
    g=e['geometry'];x,y=ke([p['lon'] for p in g],[p['lat'] for p in g])
    if 'building' in e['tags']:bx.append((x.mean(),y.mean()))
    elif e['tags'].get('highway')=='trunk':jl.append((x,y,e['tags'].get('bridge')))
bx=np.array(bx)
br=ke(96.7713757,4.7516545);print('jembatan trunk',br)
fig,ax=plt.subplots(1,3,figsize=(24,11))
for a,n in zip(ax,('fabdem','gedtm','glo30')):
    z=warp(n+'.tif');f,p,u=isi(z);R,A=akum(f,p,u);np.savez_compressed(f'das_{n}.npz',z=z,f=f,R=R,A=A,u=u)
    i,j=int((Y0-br[1][0])/DX),int((br[0][0]-X0)/DX);w=A[i-25:i+26,j-25:j+26];q=np.unravel_index(w.argmax(),w.shape);k=(i-25+q[0],j-25+q[1])
    m=hulu(R,u,k[0]*NX+k[1]).reshape(NY,NX);print(n,'sel jembatan',k,'luas km2',A[k]*1e-4,'elev',z[m].min(),z[m].max(),'isian maks',(f-z)[m].max(),'jumlah sel isi>1m',int(((f-z)[m]>1).sum()))
    hs=np.gradient(z,DX);a.imshow(np.clip(.5-hs[1]*.7+hs[0]*.7,0,1),cmap='gray',extent=[X0,X0+NX*DX,Y0-NY*DX,Y0])
    yy,xx=np.where(A>2000);a.scatter(X0+xx*DX+5,Y0-yy*DX-5,s=np.clip(np.log10(A[yy,xx])-3,.1,3)*3,c='deepskyblue');a.contour(m,[.5],extent=[X0,X0+NX*DX,Y0,Y0-NY*DX],colors='yellow')
    a.scatter(bx[:,0],bx[:,1],s=.4,c='red');[a.plot(x,y,'orange',lw=1) for x,y,_ in jl];a.plot(*br,'m*',ms=12);a.set_title(n)
plt.tight_layout();plt.savefig('das.png',dpi=65)
