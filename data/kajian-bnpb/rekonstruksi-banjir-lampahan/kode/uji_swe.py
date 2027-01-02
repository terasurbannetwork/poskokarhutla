from swe import *;import time,json;out={}
def pita(n,m=5):
    a=np.zeros((m+2,n+2),bool);a[1:-1,1:-1]=1;return a
# 1 air tenang di dasar kasar, dinding = tanah tinggi
rng=np.random.default_rng(1);b=rng.random((42,42))*3;b[:2]=b[-2:]=9;b[:,:2]=b[:,-2:]=9;a=np.zeros(b.shape,bool);a[1:-1,1:-1]=1
h0=np.maximum(2-b,0);r=jalan(b,.03,a,10,600,h0=h0);out['air_tenang_kec_maks']=float(np.abs(np.hypot(r['qx'],r['qy'])).max());out['air_tenang_galat_massa']=float(r['galat'])
# 2 bendungan jebol dasar kering (Ritter) dan basah (Stoker), tanpa gesekan
N=1000;dx=1.;x=(np.arange(N+2)-.5-N/2)*dx;t=30.;c0=math.sqrt(G*2)
h0=np.tile(np.where(x<0,2.,0.),(7,1));r=jalan(np.zeros(h0.shape),0.,pita(N),dx,t,h0=h0,cfl=.4)
e=np.where(x<-c0*t,2,np.where(x>2*c0*t,0,(2*c0-x/t)**2/(9*G)));s=r['h'][3];out['ritter_L1_relatif']=float(np.abs(s-e)[1:-1].sum()/e[1:-1].sum())
h0=np.tile(np.where(x<0,2.,.2),(7,1));r=jalan(np.zeros(h0.shape),0.,pita(N),dx,t,h0=h0,cfl=.4)
from scipy.optimize import brentq
f=lambda hm:2*(c0-math.sqrt(G*hm))-(hm-.2)*math.sqrt(G*(hm+.2)/(2*hm*.2));hm=brentq(f,.21,1.99);um=2*(c0-math.sqrt(G*hm));sh=um*hm/(hm-.2)
e=np.where(x<-c0*t,2,np.where(x<(um-math.sqrt(G*hm))*t,(2*c0-x/t)**2/(9*G),np.where(x<sh*t,hm,.2)));out['stoker_L1_relatif']=float(np.abs(r['h'][3]-e)[1:-1].sum()/e[1:-1].sum())
# 3 hujan tetap di lereng curam: debit setimbang dan kedalaman normal Manning, L=1000 m, dx 10 m
for nama,S0,n,qt in(('lereng_tipis',.02,.05,.0044),('lereng_tipis',.1,.05,.0044),('lereng_tipis',.3,.05,.0044),('sungai',.02,.045,5.),('sungai',.04,.045,5.),('sungai',.08,.045,5.),('sungai',.04,.045,1.)):
    L=100;xx=(np.arange(L+2))*10.;b2=np.tile((xx[::-1])*S0,(7,1));a=pita(L);ii=qt/800
    b2[:2]+=50;b2[-2:]+=50;kl=np.zeros(b2.shape,'i8');kl[:2]=kl[-2:]=1
    r=jalan(b2,n,a,10.,7200. if qt<.1 else 2400.,hujan=lambda t:(np.array([ii,0.]),1e18),kls=kl);j=80;q=ii*j*10;hn=(q*n/math.sqrt(S0))**.6
    k=f'{nama}_S{S0}_q{qt}';out[k]=dict(kedalaman_per_normal=round(float(r['h'][3,j]/hn),3),debit_sel_per_teori=round(float(r['qx'][3,j]/q),3),h=round(hn,3),galat_massa=float(r['galat']))
print(json.dumps(out));json.dump(out,open('uji_swe.json','w'))
