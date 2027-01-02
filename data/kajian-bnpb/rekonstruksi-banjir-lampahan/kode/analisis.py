from dasar import *;import datetime as dt
from shapely.geometry import Polygon,LineString,Point
from scipy.ndimage import uniform_filter as uf,binary_dilation as bd,distance_transform_edt as edt
from scipy.stats import rankdata
H={}
osm=json.load(open('osm.json',encoding='utf8'))['elements'];wib=lambda t:'%02d.%02d'%divmod(int(round(19*60+t/60))%1440,60)
def penuh(d,a,f=1,isi=0.):
    i0,i1,j0,j1=d['S'];o=np.full((NY,NX),isi,'f4');x=d[a]
    if f>1:x=np.repeat(np.repeat(x,f,0),f,1)
    o[i0:i0+x.shape[0],j0:j0+x.shape[1]]=x;return o
def kelas(D,V,DV):
    k=np.zeros(np.shape(D),int);D,V,DV=map(np.asarray,(D,V,DV))
    for c,(d,v,q) in reversed(list(enumerate(((.3,2,.3),(.5,2,.6),(1.2,2,.6),(2,2,1.),(4,4,4.)),1))): k[(D<=d)&(V<=v)&(DV<=q)]=c
    k[k==0]=6;k[D<.15]=0;return k
B=[]
for e in osm:
    if e['type']=='way' and 'building' in e['tags'] and len(e['geometry'])>3:
        x,y=ke([p['lon'] for p in e['geometry']],[p['lat'] for p in e['geometry']]);B.append(Polygon(zip(x,y)))
def bangunan(d,f=1):
    hm,vm,hv,tb,tp=[penuh(d,a,f) for a in('hm','vm','hv','tb','tp')];ak=penuh(d,'ak',f)>0;o=[]
    for n,p in enumerate(B):
        # sel yang pusatnya dalam 5 m dari denah
        x0,y0,x1,y1=p.bounds;q=p.buffer(5);c=[(i,j) for i in range(int((Y0-y1-5)/DX),int((Y0-y0+5)/DX)+1) for j in range(int((x0-5-X0)/DX),int((x1+5-X0)/DX)+1) if 0<=i<NY and 0<=j<NX and q.contains(Point(X0+j*DX+5,Y0-i*DX-5))]
        if not c or not any(ak[i,j] for i,j in c):continue
        i,j=max(c,key=lambda s:hm[s]);o.append((n,float(hm[i,j]),float(max(vm[s] for s in c)),float(max(hv[s] for s in c)),float(tb[i,j]),float(tp[i,j])))
    o=np.array(o);k=kelas(o[:,1],o[:,2],o[:,3]);return o,k
u=np.load('run/utama.npz');o,k=bangunan(u);np.savez('bangunan.npz',o=o,k=k)
H['bangunan_di_area']=len(o);H['bangunan_kelas']={f'H{c}':int((k==c).sum()) for c in range(1,7)};H['bangunan_15cm']=int((k>0).sum());H['bangunan_h_maks']=round(float(o[:,1].max()),2)
hm=penuh(u,'hm');tb=penuh(u,'tb',1,-1);ak=penuh(u,'ak')>0;hv=penuh(u,'hv');vm=penuh(u,'vm');das=penuh(u,'das')>0
tl=u['tl'];H['luas_genangan_puncak_serentak_ha']=round(float(tl[:,3].max()),1);H['luas_genangan_maks_ha']=round(float((hm>=.15).sum()/100),1);H['jam_luas_puncak']=wib(tl[tl[:,3].argmax(),0])
# jalan nasional
g=[]
for e in osm:
    if e['type']=='way' and e['tags'].get('highway')=='trunk':
        x,y=ke([p['lon'] for p in e['geometry']],[p['lat'] for p in e['geometry']]);L=LineString(zip(x,y))
        for s in np.arange(0,L.length,2.):
            p=L.interpolate(s);i,j=int((Y0-p.y)/DX),int((p.x-X0)/DX)
            if 0<=i<NY and 0<=j<NX and abs(p.x-252395)<700 and abs(p.y-526385)<700:g.append((hm[i,j],vm[i,j],tb[i,j],i,j))
g=np.array(g);b=g[:,0]>=.15;H['jalan_tergenang_m']=int(b.sum()*2);H['jalan_h_maks']=round(float(g[:,0].max()),2);H['jalan_v_maks']=round(float(g[b,1].max()),2);H['jalan_tiba']=wib(g[b,2].min())
H['jl']=u['jl'].tolist()
wc=warp('wc.tif',Resampling.mode,'uint8');H['tutupan']={int(c):round(float((wc[das]==c).mean()*100),1) for c in np.unique(wc[das])}
z=np.load('das_fabdem.npz')['z'];H['elev']=[round(float(z[das].min())),round(float(z[das].max()))]
sl=np.hypot(*np.gradient(z,DX));H['lereng_rata']=round(float(sl[das].mean()),3)
# kesesuaian luas antar skenario (indeks kesesuaian CSI) dan bangunan per skenario
H['sken']={}
for n in('s2','s2h','s3','s4','s5','s6','cnm','cnp','nm','np','ged','glo','alur'):
    d=np.load(f'run/{n}.npz');m=penuh(d,'hm',2)>=.15;r=hm>=.15;w=ak&(penuh(d,'ak',2)>0);oo,kk=bangunan(d,2)
    H['sken'][n]=dict(csi=round(float((m&r&w).sum()/((m|r)&w).sum()),2),bangunan=int((kk>0).sum()),h56=int((kk>=5).sum()))
# --- radar
def db(t,p):return 10*np.log10(np.maximum(uf(rasterio.open(f's1/{t}_{p}.tif').read(1),3),1e-4))
O={'135':['2026-10-18','2026-11-11','2026-11-23','2026-12-05','2026-12-17'],'41':['2026-10-12','2026-10-24','2026-11-05','2026-11-17','2026-11-29','2026-12-11','2026-12-23']}
A=np.load('das_fabdem.npz')['A'];ut=(A>60000);yy,xx=np.mgrid[:NY,:NX]
kota=(np.hypot(yy-u['jl'][0],xx-u['jl'][1])<150)   # 1,5 km dari jalan nasional
dl=(hm>=.3)&ak&kota;jr=edt(~(hm>=.05))*DX;lu=(jr>50)&(jr<300)&kota
dk=np.hypot(yy-u['jl'][0],xx-u['jl'][1])<10
H['radar']=[];H['radar_n']=[int(dl.sum()),int(lu.sum())]
for ob,T in O.items():
    for p in('vv','vh'):
        S={t:db(t+'_'+ob,p) for t in T};pra=[t for t in T if t<'2026-12-05']
        for t in T:
            r=[x for x in pra if x!=t];d=S[t]-np.mean([S[x] for x in r],0);a=np.abs(d);a1,a0=a[dl],a[lu];rk=rankdata(np.r_[a1,a0]);auc=(rk[:len(a1)].sum()-len(a1)*(len(a1)+1)/2)/len(a1)/len(a0)
            q=np.quantile(a0,.95);H['radar'].append(dict(orbit=ob,pol=p,tgl=t,sesudah=t>='2026-12-05',auc=round(float(auc),3),beda_db=round(float(d[dl].mean()-d[lu].mean()),2),kuat_dalam=round(float((a1>q).mean()*100),1),kuat_100m=round(float((a[dk]>q).mean()*100),1)))
for r in H['radar']:print(r)
# --- optik 9 Des
def s2(t,b):return rasterio.open(f's2/{t}_{b}.tif').read(1)
nd=lambda t:(s2(t,'B08')-s2(t,'B04'))/np.maximum(s2(t,'B08')+s2(t,'B04')-2000,1)
a,b_='2026-11-142610','2026-12-095712';jer=np.isin(s2(a,'SCL'),[4,5,6,7])&np.isin(s2(b_,'SCL'),[4,5,6])&(s2(b_,'B02')<1900)&kota
H['optik']=dict(jernih_dalam=int((jer&dl).sum()),jernih_luar=int((jer&lu).sum()),dndvi_dalam=round(float(np.median((nd(b_)-nd(a))[jer&dl])),3) if (jer&dl).any() else None,dndvi_luar=round(float(np.median((nd(b_)-nd(a))[jer&lu])),3))
H['uji']=json.load(open('uji_swe.json'))
r=radar=None;json.dump(H,open('hasil.json','w'),indent=1);H.pop('radar');H.pop('uji');print(json.dumps(H))
for t,q,h,l in tl[::3]:print(wib(t),round(q,1),round(h,2),round(l,1),end=' | ')
