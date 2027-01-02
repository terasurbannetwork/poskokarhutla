import base64,io,os,subprocess
from PIL import Image
R='D:/Project/Work/BNPB/poskokarhutla/';K=os.path.expanduser('~/.claude/skills/ppt-konsultan/bnpb/assets/').replace('\\','/')
def im(p):
    i=Image.open(p).convert('RGBA');i.thumbnail((400,110));b=io.BytesIO();i.save(b,'PNG',optimize=True);return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
f=lambda p:'data:font/ttf;base64,'+base64.b64encode(open(p,'rb').read()).decode()
subprocess.run(['node',R+'node_modules/esbuild/bin/esbuild','web/utama.js','--bundle','--minify','--format=iife','--outfile=web/utama.min.js','--log-level=warning','--alias:three='+R+'public/vendor/three/three.module.min.js','--alias:three/addons='+R+'public/vendor/three/addons'],check=True)
h=open('web/kerangka.html',encoding='utf8').read()
for k,v in {'FR':f(K+'fonts/Roboto-Regular.ttf'),'FB':f(K+'fonts/Roboto-Bold.ttf'),'BNPB':im(K+'proyek-bnpb/logo/sumber-bnpb.png'),'KRIS':im(R+'data/laporan-bnpb/generator/sampul/media/kris-logo.png'),'DATA':open('web/data.json').read(),'JS':open('web/utama.min.js',encoding='utf8').read().replace('</script','<\\/script')}.items():h=h.replace('%%'+k+'%%',v)
open('web/index.html','w',encoding='utf8').write(h);print(len(h)/1e6,'MB')
