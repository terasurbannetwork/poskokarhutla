import {luncur} from 'file:///D:/Project/Work/BNPB/poskokarhutla/data/laporan-bnpb/generator/pw.mjs';import fs from 'fs';
const [S,i,n]=[process.argv[2],+process.argv[3],+process.argv[4]],F=25,b=await luncur(),p=await b.newPage({viewport:{width:540,height:675},deviceScaleFactor:2});fs.mkdirSync(S+'/web/f',{recursive:true});
await p.goto('file:///'+S+'/web/index.html#reel');await p.waitForFunction('window.siap',null,{timeout:90000});
for(let k=i;k<52*F;k+=n){await p.evaluate(`reel(${k/F})`);await p.screenshot({path:`${S}/web/f/${String(k).padStart(5,'0')}.jpg`,type:'jpeg',quality:93})}await b.close();
