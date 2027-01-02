import sys,re,json,datetime as dt,urllib.parse
from concurrent.futures import ThreadPoolExecutor
R='D:/Project/Work/BNPB/poskokarhutla/'; sys.path.insert(0,R+'scripts/cuaca')
import imerg as I
tok=[l.split('=',1)[1].strip().strip('"\'') for l in open(R+'.env',encoding='utf8') if l.startswith('EARTHDATA_TOKEN=')][0]
amb=I.buka(tok)
i0,i1=2765,2769; j0,j1=945,949   # 96.55..96.95, 4.55..4.95
def daftar(kol,d):
    try:t=amb(f"{I.BASE}/data/GPM_L3/{kol}/{d:%Y}/{d:%j}/",1)
    except Exception as e: print(kol,d,e); return []
    return sorted(set(re.findall(r'3B-HHR[-A-Z]*\.MS\.MRG\.3IMERG\.[\w.-]+?\.(?:HDF5|RT-H5)(?=")',t)))
out={}
for kol in ('GPM_3IMERGHH.07','GPM_3IMERGHHL.07','GPM_3IMERGHHE.07'):
    tug=[(d,f) for d in (dt.date(2026,12,5),dt.date(2026,12,6)) for f in daftar(kol,d)]
    tug=[(d,f) for d,f in tug if d.day==5 or int(re.search(r'-S(\d\d)',f).group(1))<6]
    print(kol,len(tug),tug[:1])
    def a(x):
        d,f=x; u=f"{I.BASE}/opendap/GPM_L3/{kol}/{d:%Y}/{d:%j}/{f}.ascii?"+urllib.parse.quote(f"precipitation[0:0][{i0}:{i1}][{j0}:{j1}]",safe=':')
        t=amb(u); n={}
        for m in re.finditer(r'\[0\]\[(\d+)\],\s*(.*)',t):
            for j,v in enumerate(m.group(2).split(',')): n[f"{i0+int(m.group(1))},{j0+j}"]=float(v)
        s=re.search(r'(\d{8})-S(\d\d)(\d\d)',f); return s.group(1)+s.group(2)+s.group(3),n
    if tug:
        with ThreadPoolExecutor(6) as p: out[kol]=dict(p.map(a,tug))
json.dump(out,open('imerg.json','w'))
for k,o in out.items():
    print(k); 
    for c in sorted(next(iter(o.values()))): print(c,'lon%.2f lat%.2f'%(-179.95+.1*int(c.split(',')[0]),-89.95+.1*int(c.split(',')[1])),[round(o[s][c]/2,1) for s in sorted(o)][20:], 'tot 19-07WIB',round(sum(o[s][c]/2 for s in o if '202612051200'<=s<'202612060000'),1))
