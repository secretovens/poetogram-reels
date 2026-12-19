// Render handwritten Hindi rows (Kalam) as transparent PNGs for tools/scene_text.py.
// Usage: node tools/scene_rows.js <out_dir> <prefix> '<json>'
// json: {"rows":[["text","#hex"],...], "sig":"#hex", "font":"Kalam-Bold.ttf"}
// Writes <out_dir>/<prefix>_r1.png ... and <prefix>_sig.png ("— its_poetogram").
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const [outDir, prefix, js] = process.argv.slice(2); const spec = JSON.parse(js);
const font = fs.readFileSync(path.join(__dirname, 'fonts', spec.font || 'Kalam-Bold.ttf')).toString('base64');
(async () => {
  fs.mkdirSync(outDir, {recursive: true});
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1800, height: 300}});
  const items = spec.rows.map((r, i) => [`${prefix}_r${i + 1}.png`, r[0], r[1]]);
  items.push([`${prefix}_sig.png`, '— its_poetogram', spec.sig || spec.rows[0][1]]);
  for (const [name, text, color] of items) {
    await p.setContent(`<style>@font-face{font-family:K;src:url(data:font/ttf;base64,${font})}body{margin:0;background:transparent}span{font-family:K;font-size:120px;line-height:1.25;color:${color};white-space:nowrap;padding:18px 10px 6px;display:inline-block}</style><span>${text}</span>`);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
    await (await p.$('span')).screenshot({path: path.join(outDir, name), omitBackground: true});
  }
  await b.close();
})();
