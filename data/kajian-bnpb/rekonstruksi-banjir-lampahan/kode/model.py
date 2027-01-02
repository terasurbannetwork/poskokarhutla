"""Rekonstruksi: python model.py NAMA key=val ..."""
import sys,time;from dasar import *;from swe import jalan
from scipy.ndimage import binary_dilation
WC={10:0,20:1,30:1,40:2,50:3,60:2,80:4,90:4,95:0,100:1}
CN2=[60,69,75,85,100]      # hutan, semak-rumput, pertanian, permukiman, air (USDA TR-55, kelompok tanah B)
MAN=[.10,.05,.05,.08,.035]
def hujan30():
    o=json.load(open('imerg.json'));o=o['GPM_3IMERGHHL.07'];s=sorted(o);return s,o
def bobot(m):
    ii,jj=np.where(m);from rasterio.warp import transform as tf
    lo,la=tf(CRS,'EPSG:4326',(X0+jj[::20]*DX+5).tolist(),(Y0-ii[::20]*DX-5).tolist());w={}
    for a,b in zip(lo,la):
        k=f'{round((a+179.95)/.1)},{round((b+89.95)/.1)}';w[k]=w.get(k,0)+1
    n=sum(w.values());return {k:v/n for k,v in w.items()}
MULAI='202612051200'   # 19.00 WIB
def siap(dem='fabdem',k=4.,cn=0,man=1.,alur=0.,sel=1):
    d=np.load(f'das_{dem}.npz');z,R,u,A=d['z'].astype('f8'),d['R'],d['u'],d['A']
    ti,tj=int((Y0-526385)/DX),int((252395-X0)/DX);w=A[ti-6:ti+7,tj-6:tj+7];q=np.unravel_index(w.argmax(),w.shape);jl=(ti-6+q[0],tj-6+q[1])
    # titik keluaran: 1.500 m ke hilir jalan
    c=jl[0]*NX+jl[1]; jalur=[c]; L=0
    while L<1500:
        n=R[c];L+=DX*np.hypot(*(np.array(divmod(n,NX))-divmod(c,NX)));c=n;jalur.append(c)
    das=hulu(R,u,c).reshape(NY,NX);dj=hulu(R,u,jl[0]*NX+jl[1]).reshape(NY,NX)
    # daerah hitung: sub-DAS + sabuk 200 m di sekitar alur utama agar luapan tidak terpotong batas
    al=np.zeros((NY,NX),bool);al[:]=(A>60000)&das;ak=das|binary_dilation(al,iterations=20)
    b=d['f'].copy()
    if alur>0:
        lb=binary_dilation((A>20000)&das,np.ones((3,3)));b[lb]-=alur;b,_,_=isi(b)
    kl=np.vectorize(lambda x:WC.get(x,0))(warp('wc.tif',Resampling.mode,'uint8'));N=np.array(MAN)[kl]*man
    N[binary_dilation((A>10000)&das,np.ones((3,3)))]=.045*man
    s,o=hujan30();s=[x for x in s if x>=MULAI];W=bobot(das);P=np.array([sum(o[x][a]*v for a,v in W.items())/2 for x in s])*k  # mm per 30 menit
    cn3=np.array([min(100,23*c/(10+.13*c)+0) for c in np.clip(np.array(CN2)+cn,30,100)])   # kondisi basah (AMC III)
    Sx=25400/cn3-254;C=np.concatenate([[0],P.cumsum()]);Q=np.array([np.where(C>.2*x,(C-.2*x)**2/(C+.8*x),0) for x in Sx]).T
    lj=np.diff(Q,axis=0)/1000/1800
    def huj(t):
        i=int((t+1e-6)//1800);return (lj[i],(i+1)*1800.) if i<len(lj) else (np.zeros(5),1e18)
    return dict(b=b,n=N,ak=ak,das=das,dj=dj,kl=kl,huj=huj,P=P,s=s,jl=jl,jalur=[divmod(int(x),NX) for x in jalur],A=A,z=z,cn3=cn3,lj=lj,W=W)
def lari(nama,jam=10.,tiap=300.,simpan=False,**kw):
    m=siap(**kw);ak=m['ak'];i=np.where(ak.any(1))[0];j=np.where(ak.any(0))[0];S=(slice(i[0]-2,i[-1]+3),slice(j[0]-2,j[-1]+3))
    if kw.get('sel',1)==1: B,N,K,a,dx=m['b'][S],m['n'][S],m['kl'][S],ak[S],DX
    else:   # grid 20 m: rata-rata blok 2x2 lalu cekungan diisi ulang
        f=2;ny=(S[0].stop-S[0].start)//f*f;nx=(S[1].stop-S[1].start)//f*f;S=(slice(S[0].start,S[0].start+ny),slice(S[1].start,S[1].start+nx));blk=lambda x:x[S].reshape(ny//f,f,nx//f,f)
        B,_,_=isi(blk(m['b']).mean((1,3)));N=np.exp(np.log(blk(m['n'])).mean((1,3)));a=blk(ak).mean((1,3))>=.5;a[[0,-1]]=0;a[:,[0,-1]]=0;K=blk(m['kl'])[:,0,:,0];dx=DX*f
    f=int(kw.get('sel',1));ji,jj=(m['jl'][0]-S[0].start)//f,(m['jl'][1]-S[1].start)//f;g=lambda x:x//f
    dj=m['dj'][S];tl=[];fr=[]
    # debit di jalan: fluks melintasi kolom x tetap 20 m di hulu jalan, sepanjang +-250 m
    def cup(t,h,qx,qy):
        r=slice(ji-g(25),ji+g(25)+1);tl.append((t,float(-qx[r,jj].sum()*dx),float(h[ji-g(2):ji+g(2)+1,jj-g(2):jj+g(2)+1].max()),float((h[a]>=.15).sum()*dx*dx/1e4)))
        if simpan:fr.append(h[:, :].astype('f4').copy())
    t0=time.time();r=jalan(B,N,a,dx,jam*3600,hujan=m['huj'],kls=K,cuplik=cup,tiap=tiap)
    tl=np.array(tl);wib=lambda t:'%02d.%02d'%divmod(int(round((19*60+t/60)))%1440,60)
    ip=tl[:,1].argmax();ar=r['tiba'][ji-g(2):ji+g(2)+1,jj-g(2):jj+g(2)+1];ar=ar[ar>=0]
    h=dict(nama=nama,**kw,hujan_mm=round(float(m['P'].sum()),1),q_puncak=round(float(tl[ip,1]),1),jam_q=wib(tl[ip,0]),h_jalan=round(float(tl[:,2].max()),2),luas15_ha=round(float((r['hmaks'][a]>=.15).sum()*dx*dx/1e4),1),galat=float(r['galat']),langkah=r['langkah'],detik=round(time.time()-t0),luas_das=round(float(m['das'].sum()*1e-4),2),luas_jalan=round(float(m['dj'].sum()*1e-4),2))
    for amb in(20,30,40,50):
        x=np.where(tl[:,1]>=amb)[0];h[f'jam_q{amb}']=wib(tl[x[0],0]) if len(x) else None
    h['jam_tiba_jalan']=wib(ar.min()) if len(ar) else None
    np.savez_compressed(f'run/{nama}.npz',tl=tl,hm=r['hmaks'].astype('f4'),vm=r['vmaks'].astype('f4'),hv=r['hvmaks'].astype('f4'),tb=r['tiba'].astype('f4'),tp=r['tpuncak'].astype('f4'),S=[S[0].start,S[0].stop,S[1].start,S[1].stop],jl=m['jl'],ak=a,das=m['das'][S],b=B.astype('f4'),P=m['P'],jalur=m['jalur'],fr=np.array(fr) if simpan else 0)
    json.dump(h,open(f'run/{nama}.json','w'));print(json.dumps(h),flush=True)
if __name__=='__main__':
    import os;os.makedirs('run',exist_ok=True)
    kw={}
    for x in sys.argv[2:]:
        a,b=x.split('=');kw[a]=b if a=='dem' else float(b)
    jam=kw.pop('jam',9.5);simpan=bool(kw.pop('simpan',0))
    lari(sys.argv[1],jam=jam,simpan=simpan,**kw)
