import re
src=open('analisis.py',encoding='utf8').read();exec(src[:src.index("u=np.load('run/utama.npz');o,k=bangunan")])
import glob,os,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;from matplotlib import font_manager as fm;from matplotlib.colors import ListedColormap,BoundaryNorm,LinearSegmentedColormap;from matplotlib.patches import Patch;from matplotlib.lines import Line2D
for f in glob.glob(os.path.expanduser('~/.claude/skills/ppt-konsultan/bnpb/assets/fonts/Roboto-*.ttf')):fm.fontManager.addfont(f)
plt.rcParams.update({'font.family':'Roboto','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#6B7280','savefig.dpi':220,'savefig.bbox':'tight'})
NV,OR,BI,ME,AB='#051C2C','#D9600B','#2F86D1','#C8102E','#9AA3AD'
HJ=json.load(open('hasil.json'));u=np.load('run/utama.npz');hm,vm,hv,tb=[penuh(u,a,1,-1 if a=='tb' else 0) for a in('hm','vm','hv','tb')];das=penuh(u,'das')>0;z=np.load('das_fabdem.npz')['z'];A=np.load('das_fabdem.npz')['A'];zb=np.load('bangunan.npz');jl=u['jl'];tl=u['tl']
gy,gx=np.gradient(z,DX);az,al=np.radians(315),np.radians(45);sl=np.arctan(np.hypot(gx,gy)*1.3);as_=np.arctan2(gy,-gx);hs=np.clip(np.sin(al)*np.cos(sl)+np.cos(al)*np.sin(sl)*np.cos(az-np.pi/2-as_),0,1)
rgb=np.dstack([rasterio.open(f's2/2026-11-142610_{b}.tif').read(1) for b in('B04','B03','B02')]);rgb=np.clip((rgb-1000)/1700,0,1)**.65
E=[X0,X0+NX*DX,Y0-NY*DX,Y0];cx,cy=X0+jl[1]*DX,Y0-jl[0]*DX
def jalan(a,**k):
    for e in osm:
        t=e['tags'].get('highway') if e['type']=='way' else None
        if t=='trunk': x,y=ke([p['lon'] for p in e['geometry']],[p['lat'] for p in e['geometry']]);a.plot(x,y,color='white',lw=3.4,zorder=4);a.plot(x,y,color='#E3A008',lw=1.8,zorder=5)
def bersih(a,sk,x,y):
    a.set_xticks([]);a.set_yticks([]);[s.set_visible(False) for s in a.spines.values()]
    a.plot([x,x+sk],[y,y],color='white',lw=5,zorder=9,solid_capstyle='butt');a.plot([x,x+sk],[y,y],color=NV,lw=2.5,zorder=9,solid_capstyle='butt');a.text(x+sk/2,y+sk*.05,f'{sk/1000:g} km'.replace('.',','),ha='center',va='bottom',zorder=9,color=NV,weight='bold',bbox=dict(fc='white',ec='none',alpha=.8,pad=1.2))
hal=dict(bbox=dict(fc='white',ec='none',alpha=.88,pad=2.5),zorder=10,color=NV,fontsize=9)
# 1 lokasi
f,a=plt.subplots(figsize=(7.2,5.6));a.imshow(hs,cmap='gray',extent=E,vmin=.1,vmax=1);m=np.ma.masked_where(~das,z);im=a.imshow(m,cmap='YlGn_r',extent=E,alpha=.55);a.contour(das,[.5],extent=[E[0],E[1],E[3],E[2]],colors=NV,linewidths=1.6)
yy,xx=np.where((A>15000)&das);a.scatter(X0+xx*DX+5,Y0-yy*DX-5,s=np.sqrt(A[yy,xx])/130,color=BI,lw=0,zorder=3);jalan(a)
bb=np.array([[p.centroid.x,p.centroid.y] for p in B]);a.scatter(bb[:,0],bb[:,1],s=.5,color=ME,lw=0,zorder=3)
a.plot(cx,cy,'o',ms=8,mfc=OR,mec='white',zorder=8);a.annotate('Sungai Lampahan memotong\njalan nasional Bireuen–Takengon',(cx,cy),(cx-2400,cy+2700),arrowprops=dict(arrowstyle='-',color=NV),**hal)
a.text(257300,530250,'Sub-DAS Lampahan\n18,8 km²',ha='center',**{**hal,'fontsize':10});a.set_xlim(249400,260500);a.set_ylim(524000,532600);bersih(a,2000,257900,524350)
c=f.colorbar(im,ax=a,orientation='horizontal',fraction=.035,pad=.03);c.set_ticks([1000,1500,2000,2500],labels=['1.000','1.500','2.000','2.500']);c.set_label('Ketinggian sub-DAS (meter di atas permukaan laut)');c.outline.set_visible(False);f.savefig('gbr/lokasi.png');plt.close()
# 2 hujan & debit
f,(a,b)=plt.subplots(2,1,figsize=(7.2,5),sharex=True,height_ratios=[1,1.5]);P=u['P']/4;x=19+np.arange(len(P))*.5+.25
a.bar(x[x<28.5],P[x<28.5],.42,color=BI);a.set_ylabel('Hujan satelit\n(mm per 30 menit)');i=P.argmax();a.text(x[i]+.05,P[i]+.15,f'{P[i]:.1f}'.replace('.',','),ha='center',weight='bold',color=NV);a.set_ylim(0,P.max()*1.2)
th=19+tl[:,0]/3600;b.axvspan(26,27,color='#FBE7D6',lw=0);b.text(25.9,100,'Jam kejadian yang\npaling sering dilaporkan,\n02.00 sampai 03.00',ha='right',va='center',fontsize=8.5,color='#8A3D06')
b.plot(th,tl[:,1],color=NV,lw=2.2);b.axhspan(29,41,color=ME,alpha=.18,lw=0);b.text(19.1,43,'Kapasitas gorong-gorong 3 x 3 m, 29 sampai 41 m³/s',color=ME,fontsize=9);i=tl[:,1].argmax();b.plot(th[i],tl[i,1],'o',color=OR);b.annotate('Puncak 124 m³/s\npukul 02.50',(th[i],tl[i,1]),(27.35,127),color=NV,va='center',weight='bold')
b.set_ylabel('Debit di jalan nasional (m³/s)');b.set_ylim(0,142);b.set_xlim(19,28.6);t=np.arange(19,29);b.set_xticks(t,[f'{int(q%24):02d}.00' for q in t]);b.set_xlabel('Waktu (WIB), 5 sampai 6 Desember 2026');f.align_ylabels();f.savefig('gbr/hujan-debit.png');plt.close()
# 3 genangan maksimum + bangunan ; 4 jam tiba
win=(cx-1150,cx+850,cy-950,cy+650)
def peta(ax):
    ax.imshow(rgb,extent=E,interpolation='bilinear');jalan(ax);ax.set_xlim(win[0],win[1]);ax.set_ylim(win[2],win[3]);bersih(ax,500,win[1]-620,win[2]+60)
f,a=plt.subplots(figsize=(7.2,6.3));peta(a);cm=LinearSegmentedColormap.from_list('a',['#BFE3FA','#5DB1EC','#1F6FC0','#0B2F6B']);im=a.imshow(np.ma.masked_less(hm,.15),cmap=cm,vmin=.15,vmax=2,extent=E,alpha=.85,zorder=3)
kw={0:'#E9ECEF',1:'#F2C230',2:'#F2C230',3:'#EE7F1B',4:'#EE7F1B',5:ME,6:ME};d={int(r[0]):int(q) for r,q in zip(zb['o'],zb['k'])}
for n,p in enumerate(B):
    X,Y=p.exterior.xy;a.fill(X,Y,fc=kw[d.get(n,0)],ec=NV,lw=.25,zorder=6)
a.annotate('Jalan nasional',(cx,cy),(cx-820,cy+420),arrowprops=dict(arrowstyle='-',color='white'),**hal)
c=f.colorbar(im,ax=a,orientation='horizontal',fraction=.035,pad=.02);c.set_label('Kedalaman air maksimum (meter)');c.outline.set_visible(False);c.set_ticks([.15,.5,1,1.5,2],labels=['0,15','0,5','1,0','1,5','2,0 atau lebih'])
f.legend(handles=[Patch(fc='#F2C230',label='Waspada (H1–H2), 77'),Patch(fc='#EE7F1B',label='Berbahaya (H3–H4), 28'),Patch(fc=ME,label='Sangat berbahaya (H5–H6), 61'),Patch(fc='#E9ECEF',ec=NV,lw=.4,label='Tidak tergenang')],loc='lower center',ncol=2,frameon=False,bbox_to_anchor=(.5,-.065));f.savefig('gbr/genangan.png');plt.close()
f,a=plt.subplots(figsize=(7.2,6));peta(a);T=np.where(tb>=0,19+tb/3600,np.nan);im=a.imshow(np.ma.masked_invalid(np.clip(T,25,27.5)),cmap='plasma',vmin=25,vmax=27.5,extent=E,zorder=3,alpha=.9)
for p in B:X,Y=p.exterior.xy;a.fill(X,Y,fc='none',ec='white',lw=.35,zorder=6)
c=f.colorbar(im,ax=a,orientation='horizontal',fraction=.035,pad=.02);c.set_ticks([25,25.5,26,26.5,27,27.5],labels=['01.00','01.30','02.00','02.30','03.00','03.30']);c.set_label('Jam air pertama kali mencapai 15 cm (WIB, 6 Desember 2026)');c.outline.set_visible(False);f.savefig('gbr/jam-tiba.png');plt.close()
# 5 pengali hujan
J=[json.load(open(f'run/{n}.json')) for n in('s1','s1h','s2','s2h','s3','s4','s5','s6')];jam=lambda s:None if s is None else (int(s[:2])+int(s[3:])/60)
f,(a,b)=plt.subplots(1,2,figsize=(7.4,3.5));k=[j['k'] for j in J];q=[j['q_puncak'] for j in J];a.plot(k,q,'-o',color=NV);a.axhspan(29,41,color=ME,alpha=.18,lw=0);a.text(6,20,'Kapasitas\ngorong-gorong',ha='right',va='center',color=ME,fontsize=8.5);a.set_xlabel('Pengali hujan satelit');a.set_ylabel('Debit puncak di jalan nasional (m³/s)');a.set_ylim(0,240)
b.axhspan(2,3,color='#FBE7D6',lw=0);b.text(6.1,2.93,'Jam yang dilaporkan',ha='right',va='top',fontsize=8.5,color='#8A3D06');kk=[j['k'] for j in J if j['jam_q30']];lo=[jam(j['jam_q30']) for j in J if j['jam_q30']];hi=[jam(j['jam_q40']) or np.nan for j in J if j['jam_q30']]
b.plot(kk,lo,'-o',color=NV,label='30 m³/s terlampaui');b.plot(kk,hi,'--s',color=OR,ms=4,label='40 m³/s terlampaui');b.set_ylim(4,.8);b.set_yticks([1.5,2,2.5,3,3.5],['01.30','02.00','02.30','03.00','03.30']);b.set_xlim(.7,6.3);b.set_xlabel('Pengali hujan satelit');b.set_ylabel('Jam debit terlampaui (WIB)');b.legend(frameon=False,loc='upper left',fontsize=8.5);b.text(1,3.8,'Pengali 1 dan 1,5 tidak pernah mencapai 30 m³/s',fontsize=8.5,color=ME,ha='left');f.tight_layout();f.savefig('gbr/pengali.png');plt.close()
# 6 radar
f,ax=plt.subplots(1,2,figsize=(7.4,3.4),sharey=True)
for a,p in zip(ax,('vv','vh')):
    r=sorted([x for x in HJ['radar'] if x['pol']==p],key=lambda x:x['tgl']);y=[x['kuat_100m'] for x in r];c=[(OR if x['tgl']=='2026-12-05' else '#F0B48A') if x['sesudah'] else AB for x in r];a.bar(range(len(r)),y,color=c);a.axhline(5,color=NV,lw=1,ls='--')
    B_={'10':'Okt','11':'Nov','12':'Des'};tg=lambda s:'6 Des' if s=='2026-12-05' else ('18 Des' if s=='2026-12-17' else f'{int(s[8:])} {B_[s[5:7]]}');a.set_xticks(range(len(r)),[tg(x['tgl']) for x in r],rotation=60,ha='right',rotation_mode='anchor',fontsize=8.5);a.set_title('Polarisasi '+p.upper(),fontsize=10,color=NV,weight='bold')
    for i,v in enumerate(y):a.text(i,v+.2,f'{v:.0f}',ha='center',fontsize=8)
ax[0].set_ylabel('Piksel berubah kuat dalam radius\n100 m dari jalan nasional (%)');f.legend(handles=[Patch(fc=AB,label='Sebelum banjir (kontrol)'),Patch(fc=OR,label='6 Desember, 06.19 WIB'),Patch(fc='#F0B48A',label='Sesudahnya'),Line2D([],[],color=NV,ls='--',lw=1,label='Tingkat latar 5%')],loc='lower center',ncol=4,frameon=False,fontsize=8.5,bbox_to_anchor=(.5,-.07));f.tight_layout();f.savefig('gbr/radar.png');plt.close()
# 7 alur metode
f,a=plt.subplots(figsize=(7.4,3.6));a.axis('off');a.set_xlim(0,100);a.set_ylim(0,48)
def kt(x,y,w,h,j,t,c):
    a.add_patch(plt.matplotlib.patches.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=1',fc=c,ec='none'));p='white' if c==NV else NV;a.text(x+w/2,y+h-2.6,j,ha='center',va='top',weight='bold',color=p,fontsize=9.5);a.text(x+w/2,y+h-7.2,t,ha='center',va='top',color=p,fontsize=8.3,linespacing=1.35)
D_='#DCEBF8'
for y,j,t in((36,'Bentuk lahan','FABDEM, GEDTM30, GLO-30'),(24,'Tutupan lahan','ESA WorldCover 2021'),(12,'Hujan','GPM IMERG, 30 menit'),(0,'Bangunan dan jalan','OpenStreetMap')):kt(0,y,26,11,j,t,D_)
kt(34,12,32,23,'Simulasi aliran 2D','Persamaan air dangkal penuh\nGrid 10 m, 19.00–04.30 WIB\nResapan SCS-CN\nGesekan Manning',NV)
kt(74,36,26,11,'Kalibrasi','Pengali hujan',D_);kt(74,18,26,16,'Pembanding terpisah','Radar dan kontrolnya\nLokasi dan jumlah rumah',D_);kt(74,0,26,16,'Uji ketahanan','15 skenario hujan,\nresapan, gesekan, elevasi',D_)
ar=dict(arrowstyle='-|>',color='#6B7280',lw=1.3)
for y in(41.5,29.5,17.5,5.5):a.annotate('',(33.6,23.5+(y-23.5)*.35),(26.4,y),arrowprops=ar)
for y in(41.5,26,8):a.annotate('',(73.6,y),(66.4,23.5+(y-23.5)*.35),arrowprops=ar)
f.savefig('gbr/alur.png');plt.close()
from PIL import Image
im=[Image.open(f'gbr/{n}.png').convert('RGB') for n in('lokasi','hujan-debit','genangan','jam-tiba','pengali','radar','alur')];W=Image.new('RGB',(2400,2500),'white');pos=[(0,0),(800,0),(1600,0),(0,850),(800,850),(1600,850),(800,1500)]
for i,p in zip(im,pos):i.thumbnail((790,840));W.paste(i,p)
W.crop((0,0,2400,1950)).save('lembar.png')
