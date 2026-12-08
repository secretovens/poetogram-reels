const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/reel.html');await p.waitForTimeout(800);
const st=[['h1','h2','h3'],['h2','h3'],['h3'],[]];
for(let i=0;i<4;i++){await p.evaluate(c=>{document.body.className=c.join(' ')},st[i]);await (await p.$('#c1')).screenshot({path:`f${i}.png`});}
await b.close();})();
