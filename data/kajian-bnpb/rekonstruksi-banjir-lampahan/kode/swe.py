"""Persamaan air dangkal 2D, volume hingga orde 1, fluks HLL, rekonstruksi hidrostatik Chen & Noelle (2017), gesekan Manning implisit."""
import numpy as np,numba as nb,math
from numba import njit,prange
G=9.81;KERING=1e-5
@njit(inline='always')
def fluks(hl,ul,vl,bl,hr,ur,vr,br):
    # u = arah normal. Mengembalikan fluks massa, momentum normal, momentum lintang, dan dasar muka bf
    el=hl+bl;er=hr+br
    bf=min(max(bl,br),min(el,er));a=max(0.,min(el-bf,hl));c=max(0.,min(er-bf,hr))
    if a<=KERING and c<=KERING:return 0.,0.,0.,bf,a,c
    ca=math.sqrt(G*a);cc=math.sqrt(G*c)
    if a<=KERING: s1=ur-2*cc;s2=ur+cc
    elif c<=KERING: s1=ul-ca;s2=ul+2*ca
    else:
        us=.5*(ul+ur)+ca-cc;cs=abs(.5*(ca+cc)+.25*(ul-ur));s1=min(ul-ca,us-cs);s2=max(ur+cc,us+cs)
    f1l=a*ul;f1r=c*ur;f2l=a*ul*ul+.5*G*a*a;f2r=c*ur*ur+.5*G*c*c
    if s1>=0:m,p=f1l,f2l
    elif s2<=0:m,p=f1r,f2r
    else:
        d=1/(s2-s1);m=(s2*f1l-s1*f1r+s1*s2*(c-a))*d;p=(s2*f2l-s1*f2r+s1*s2*(c*ur-a*ul))*d
    return m,p,(m*vl if m>=0 else m*vr),bf,a,c
@njit(parallel=True)
def langkah(h,qx,qy,b,n2,aktif,hujan,kls,dt,dx,H,QX,QY,keluar):
    ny,nx=h.shape;r=dt/dx
    for i in prange(1,ny-1):
        for j in range(1,nx-1):
            if not aktif[i,j]:continue
            hc=h[i,j];hj=hujan[kls[i,j]]
            if hc<=0 and h[i,j-1]<=0 and h[i,j+1]<=0 and h[i-1,j]<=0 and h[i+1,j]<=0:
                H[i,j]=hj*dt;QX[i,j]=0;QY[i,j]=0;continue
            bc=b[i,j]
            uc=qx[i,j]/hc if hc>KERING else 0.;vc=qy[i,j]/hc if hc>KERING else 0.
            dh=0.;du=0.;dv=0.
            for s in range(4):
                ii=i+(s==2)-(s==3);jj=j+(s==0)-(s==1)
                if aktif[ii,jj]: hn=h[ii,jj];bn=b[ii,jj];un=qx[ii,jj]/hn if hn>KERING else 0.;vn=qy[ii,jj]/hn if hn>KERING else 0.
                else:   # tepi: air boleh keluar, tidak pernah masuk (cermin bila arus mengarah ke dalam)
                    hn=hc;bn=bc;un=uc;vn=vc
                    if (s==0 and uc<0) or (s==1 and uc>0):un=-uc
                    if (s==2 and vc<0) or (s==3 and vc>0):vn=-vc
                if s==0: m,p,t,bf,a,c=fluks(hc,uc,vc,bc,hn,un,vn,bn);dh-=m;du-=p+.5*G*(hc+a)*(bf-bc);dv-=t
                elif s==1:
                    m,p,t,bf,a,c=fluks(hn,un,vn,bn,hc,uc,vc,bc);dh+=m;du+=p+.5*G*(hc+c)*(bf-bc);dv+=t
                    m=-m
                elif s==2: m,p,t,bf,a,c=fluks(hc,vc,uc,bc,hn,vn,un,bn);dh-=m;dv-=p+.5*G*(hc+a)*(bf-bc);du-=t
                else:
                    m,p,t,bf,a,c=fluks(hn,vn,un,bn,hc,vc,uc,bc);dh+=m;dv+=p+.5*G*(hc+c)*(bf-bc);du+=t
                    m=-m
                if not aktif[ii,jj]: keluar[i]+=m*dt*dx
            hn=hc+r*dh+hj*dt
            if hn<=KERING: H[i,j]=max(hn,0.);QX[i,j]=0;QY[i,j]=0;continue
            a=qx[i,j]+r*du;c=qy[i,j]+r*dv;q=math.sqrt(a*a+c*c)
            if q>0:
                # akar kuadrat implisit: Q = q/(1+dt g n2 Q/h^(7/3))
                k=dt*G*n2[i,j]/hn**(7/3);f=2/(1+math.sqrt(1+4*k*q));a*=f;c*=f
            H[i,j]=hn;QX[i,j]=a;QY[i,j]=c
@njit
def laju_baris(h,qx,qy,aktif,i):
    s=0.
    for j in range(h.shape[1]):
        if aktif[i,j] and h[i,j]>KERING:
            v=max(abs(qx[i,j]),abs(qy[i,j]))/h[i,j]+math.sqrt(G*h[i,j])
            if v>s:s=v
    return s
@njit(parallel=True)
def laju(h,qx,qy,aktif,dx):
    m=np.zeros(h.shape[0])
    for i in prange(h.shape[0]):m[i]=laju_baris(h,qx,qy,aktif,i)
    return m.max()
@njit(parallel=True)
def catat(h,qx,qy,aktif,t,hm,vm,hvm,tiba,tp,amb):
    for i in prange(h.shape[0]):
        for j in range(h.shape[1]):
            if aktif[i,j]:
                d=h[i,j]
                if d>hm[i,j]:hm[i,j]=d;tp[i,j]=t
                if d>=amb and tiba[i,j]<0:tiba[i,j]=t
                if d>.02:
                    q=math.sqrt(qx[i,j]**2+qy[i,j]**2);hvm[i,j]=max(hvm[i,j],q)
                    if d>.05:vm[i,j]=max(vm[i,j],q/d)
def jalan(b,n,aktif,dx,t1,hujan=None,kls=None,h0=None,cfl=.45,dtmaks=2.,cuplik=None,tiap=300.,amb=.15,catatan=True,qx0=None):
    """hujan: fungsi(t)->(laju m/s per kelas, waktu berubah berikutnya)"""
    b=b.astype('f8');n2=(np.broadcast_to(n,b.shape)**2).astype('f8').copy();h=np.zeros(b.shape) if h0 is None else h0.copy();qx=np.zeros(b.shape) if qx0 is None else qx0.copy();qy=np.zeros(b.shape)
    H=h.copy();QX=qx.copy();QY=qy.copy();kls=np.zeros(b.shape,'i8') if kls is None else kls.astype('i8');kel=np.zeros(b.shape[0])
    hm=h.copy();vm=np.zeros(b.shape);hv=vm.copy();tb=np.full(b.shape,-1.);tp=vm.copy();t=0.;masuk=0.;ns=0;bk=tiap;v0=h[aktif].sum()*dx*dx
    luas=np.array([((kls==k)&aktif).sum() for k in range(max(kls.max()+1,len(hujan(0.)[0]) if hujan else 1))])*dx*dx
    while t<t1-1e-9:
        rj,tj=hujan(t) if hujan else (np.zeros(len(luas)),1e18)
        s=laju(h,qx,qy,aktif,dx);dt=min(dtmaks,cfl*dx/s if s>0 else dtmaks,t1-t,tj-t,bk-t)
        langkah(h,qx,qy,b,n2,aktif,rj,kls,dt,dx,H,QX,QY,kel);h,H=H,h;qx,QX=QX,qx;qy,QY=QY,qy;t+=dt;ns+=1;masuk+=float((rj*luas).sum())*dt
        if catatan and ns%5==0:catat(h,qx,qy,aktif,t,hm,vm,hv,tb,tp,amb)
        if t>=bk-1e-9:
            if cuplik:cuplik(t,h,qx,qy)
            bk+=tiap
    v=h[aktif].sum()*dx*dx
    return dict(h=h,qx=qx,qy=qy,hmaks=hm,vmaks=vm,hvmaks=hv,tiba=tb,tpuncak=tp,langkah=ns,masuk=masuk,keluar=kel.sum(),simpan=v,galat=(v-v0-masuk+kel.sum())/max(masuk+v0,1e-9))
