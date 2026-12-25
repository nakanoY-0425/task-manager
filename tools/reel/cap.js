// node cap.js layers.json outdir : render each text layer at full frame crop
const {chromium}=require('playwright');const fs=require('fs');const [,,inp,out]=process.argv;
const L=JSON.parse(fs.readFileSync(inp));fs.mkdirSync(out,{recursive:true});
const d=process.cwd()+'/node_modules/@fontsource/zen-old-mincho/';
const css=fs.readFileSync(d+'900.css','utf8').replace(/url\(\.\/files\/([^)]+)\)/g,(m,f)=>`url(file://${d}files/${f})`);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
fs.writeFileSync(out+'/p.html',`<style>${css} body{margin:0;background:transparent}</style><div id=r></div>`);await p.goto('file://'+process.cwd()+'/'+out+'/p.html');
for(const l of L){const lines=l.text.split('\n');const t=lines.map((s,i)=>`<tspan x="${l.x}" y="${l.y+i*l.size*1.25}">${s}</tspan>`).join('');
const A=`text-anchor="middle" font-family="Zen Old Mincho" font-weight="900" font-size="${l.size}"`;
await p.evaluate(h=>{document.getElementById('r').innerHTML=h},`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" style="display:block"><g style="filter:drop-shadow(-3.5px 3.5px 5px rgba(0,0,0,.45))"><text ${A} fill="${l.color}" stroke="#000" stroke-width="${l.w*2}" stroke-linejoin="round" paint-order="stroke">${t}</text></g></svg>`);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(60);await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:`${out}/${l.id}.png`,omitBackground:true});}
await b.close()})();
