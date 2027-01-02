import re,base64,io
src=open('analisis.py',encoding='utf8').read();exec(src[:src.index("u=np.load('run/utama.npz');o,k=bangunan")])
from PIL import Image
u=np.load('run/utama.npz');tl=u['tl'];jl=u['jl'];hm=penuh(u,'hm');tb=penuh(u,'tb',1,-1);hv=penuh(u,'hv');vm=penuh(u,'vm');das=penuh(u,'das')>0;zb=np.load('bangunan.npz');HJ=json.load(open('hasil.json'))
# jendela: sub-DAS + tepi
i0,i1,j0,j1=[int(x) for x in u['S']];i0=max(0,i0-60);i1=min(NY,i1+40);j0=max(0,j0-60);j1=min(NX,j1+60);i1=i0+(i1-i0)//4*4;j1=j0+(j1-j0)//4*4;W=(slice(i0,i1),slice(j0,j1));ny,nx=i1-i0,j1-j0;print(ny,nx)
z=warp('glo30.tif')   # medan tampilan: Copernicus GLO-30
def png(a,mode=None,**k):
    b=io.BytesIO();Image.fromarray(a,mode).save(b,'PNG',optimize=True);return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def jpg(a,q=86):
    b=io.BytesIO();Image.fromarray(a).save(b,'JPEG',quality=q);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
rgb=np.dstack([rasterio.open(f's2/2026-11-142610_{b}.tif').read(1) for b in('B04','B03','B02')])[W];rgb=(np.clip((rgb-1000)/1700,0,1)**.65*255).astype('u1')
zz=z[W];st=4;zd=zz.reshape(ny//st,st,nx//st,st).mean((1,3));z16=np.round((zd-zd.min())*10).astype('<u2')
q=lambda a:np.clip(np.round(a*60),0,255).astype('u1')
fr=u['fr'];S=u['S'];F=[];jam=[]
for t in range(66*300+0,34200+1,900):   # 00.30 .. 04.30
    k=round(t/300)-1;x=np.zeros((NY,NX),'f4');x[S[0]:S[0]+fr.shape[1],S[2]:S[2]+fr.shape[2]]=fr[k];x=np.where(x>=.05,x,0);F.append(png(q(x[W])));jam.append(t)
print(len(F),[wib(t) for t in jam])
tiba=np.where(tb>=0,np.clip((tb-6*3600)/ (2.5*3600)*254+1,1,255),0).astype('u1')[W]   # 01.00..03.30
def zat(x,y):
    j=int(np.clip((x-X0)/DX,0,NX-1));i=int(np.clip((Y0-y)/DX,0,NY-1));return float(z[i,j])
d={int(r[0]):(r,int(c)) for r,c in zip(zb['o'],zb['k'])};bg=[];ox,oy=X0+j0*DX,Y0-i0*DX
for n,p in enumerate(B):
    c=p.centroid
    if not(ox+20<c.x<ox+nx*DX-20 and oy-ny*DX+20<c.y<oy-20):continue
    s=p.simplify(.6);xy=[round(v,1) for a,b in list(s.exterior.coords)[:-1] for v in(a-ox,oy-b)]
    r=d.get(n);bg.append([xy,r[1],round(r[0][1],2),round(r[0][2],1),wib(r[0][5]) if r[1] else ''] if r else [xy,0])
jln=[]
for e in osm:
    t=e['tags'].get('highway') if e['type']=='way' else None
    if t in('trunk','tertiary','residential','unclassified','secondary'):
        x,y=ke([p['lon'] for p in e['geometry']],[p['lat'] for p in e['geometry']]);xy=[round(v,1) for a,b in zip(x,y) if ox<a<ox+nx*DX and oy-ny*DX<b<oy for v in(a-ox,oy-b)]
        if len(xy)>3:jln.append([int(t=='trunk'),xy])
D=dict(nx=nx,ny=ny,dx=DX,st=st,z0=float(zd.min()),z=base64.b64encode(z16.tobytes()).decode(),foto=jpg(rgb),das=png((das[W]*255).astype('u1')),maks=png(q(np.where(hm>=.15,hm,0)[W])),tiba=png(tiba),bing=F,jam=jam,bangunan=bg,jalan=jln,titik=[float((jl[1]-j0)*DX+5),float((jl[0]-i0)*DX+5)],hujan=[round(float(x),2) for x in u['P']/4],debit=[[int(t),round(float(max(a,0)),1),round(float(l),1)] for t,a,_,l in tl])
json.dump(D,open('web/data.json','w'),separators=(',',':'));import os;print(os.path.getsize('web/data.json')/1e6,'MB',len(bg),len(jln),sum(map(len,F))/1e6)
