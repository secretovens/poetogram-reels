const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1400}});
await p.goto('file://'+process.cwd()+'/designs.html');await p.waitForTimeout(800);
for(const id of ['c1','c2','c3','c4']){await (await p.$('#'+id)).screenshot({path:id+'.png'});}
await b.close();})();
