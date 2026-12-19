const {chromium}=require('playwright');const fs=require('fs');
const k=fs.readFileSync('/home/claude/poetogram-reels/tools/fonts/Kalam-Bold.ttf').toString('base64');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:300}});
for(const [n,c] of [["chalk_sig","#f6f3ea"],["wall_sig","#1d1915"]]){
await p.setContent(`<style>@font-face{font-family:K;src:url(data:font/ttf;base64,${k})}body{margin:0}span{font-family:K;font-size:120px;line-height:1.25;color:${c};white-space:nowrap;padding:0 10px;display:inline-block}</style><span>— its_poetogram</span>`);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);await (await p.$('span')).screenshot({path:`ov/${n}.png`,omitBackground:true});}
await b.close();})();
