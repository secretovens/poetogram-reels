const {chromium}=require('playwright');const fs=require('fs');
const k=fs.readFileSync('/home/claude/poetogram-reels/tools/fonts/Kalam-Bold.ttf').toString('base64');
const R={chalk:[["हम ज़िंदगी को","#f6f3ea"],["रिहर्सल समझकर","#f6f3ea"],["जीते रहे —","#f6f3ea"],["और पर्दा","#f2d16a"],["बिना बताए","#f2d16a"],["गिर गया।","#f2d16a"]],
wall:[["आदमी अँधेरे से","#1d1915"],["नहीं डरता —","#1d1915"],["अँधेरे में","#9e1b16"],["ख़ुद के साथ","#9e1b16"],["अकेले रह जाने से","#9e1b16"],["डरता है।","#9e1b16"]]};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:300}});
for(const [s,rows] of Object.entries(R)){let i=0;for(const [t,c] of rows){i++;
await p.setContent(`<style>@font-face{font-family:K;src:url(data:font/ttf;base64,${k})}body{margin:0;background:transparent}span{font-family:K;font-size:120px;line-height:1.25;color:${c};white-space:nowrap;padding:0 10px;display:inline-block}</style><span>${t}</span>`);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
await (await p.$('span')).screenshot({path:`ov/${s}_r${i}.png`,omitBackground:true});}}
await b.close();})();
