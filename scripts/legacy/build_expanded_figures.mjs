// Historical source only: execution disabled to protect canonical V4 assets.
throw new Error('Historical renderer: do not execute against current artwork');
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const dir=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../docs/diagrams/textbook');
function generate(specs){
const palette=[["#DDF5F1","#087C78"],["#E5F0FE","#245FBB"],["#F2EAFE","#7043B8"],["#FFF0D6","#9A5707"]];
const esc=s=>String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const result={};
for(const s of specs)for(const zh of [false,true]){
const l=x=>x.split("|")[zh?1:0]??x.split("|")[0],n=s.id.slice(0,2);
let p=[],h=240;
const t=(x,y,v,fs=20,col="#18283D",anchor="start",weight=500)=>p.push(`<text x="${x}" y="${y}" font-size="${fs}" fill="${col}" text-anchor="${anchor}" font-weight="${weight}">${esc(v)}</text>`);
const rect=(x,y,w,hh,fill,stroke="none",rx=8)=>p.push(`<rect x="${x}" y="${y}" width="${w}" height="${hh}" rx="${rx}" fill="${fill}" stroke="${stroke}" stroke-width="1.6"/>`);
const line=(x1,y1,x2,y2,arrow=false,col="#8292A6")=>p.push(`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="2"${arrow?' marker-end="url(#arrow)"':""}/>`);
const save=(key,i)=>{result[n+"-"+key+(zh?".zh-CN":"")+".svg"]=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 ${h}" role="img" aria-labelledby="title desc"><title id="title">${esc(l(s.metric))}</title><desc id="desc">${esc(l(s.captions[i]))}</desc><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#8292A6"/></marker></defs><rect width="900" height="${h}" fill="#FFFFFF"/><g font-family="${zh?"Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif":"Inter, Arial, sans-serif"}">${p.join("\n")}</g></svg>\n`};
h=140;p=[];s.flow.forEach((v,i)=>{let x=16+i*300,[bg,fg]=palette[({"02":[1,0,3],"08":[3,1,0],"09":[1,0,1],"10":[0,3,0],"13":[0,1,0],"33":[0,1,1],"49":[0,1,2],"51":[2,1,1],"54":[1,1,1],"57":[2,3,1]}[n]||[0,1,2])[i]];rect(x,8,268,124,bg,fg,12);p.push(`<circle cx="${x+25}" cy="34" r="14" fill="${fg}"/>`);t(x+25,40,i+1,17,"#FFFFFF","middle",700);t(x+134,84,l(v),l(v).length>22?18:22,fg,"middle",700);if(i<2)line(x+272,70,x+295,70,true)});save("concept",0);
h=244;p=[];s.case.forEach((v,i)=>{let y=8+i*78,[bg,fg]=palette[0];rect(16,y,868,70,bg,fg,10);t(42,y+43,`0${i+1}`,21,fg,"start",700);t(105,y+43,l(v),22,"#18283D","start",600)});save("worked",1);
h=310;p=[];
if(n==="49"||n==="51"){
const min=n==="49"?-2:0,max=n==="49"?2:100,xmax=n==="49"?2:16,X=x=>70+x/xmax*794,Y=y=>252-(y-min)/(max-min)*210;
t(70,25,l(s.metric),19,"#18283D","start",700);
for(let i=0;i<=4;i++){let v=min+(max-min)*i/4;line(70,Y(v),864,Y(v),false,"#DDE4EC");t(58,Y(v)+6,v,17,"#536579","end")}
for(const v of (n==="49"?[0,.5,1,1.5,2]:[0,4,8,12,16]))t(X(v),278,v,17,"#536579","middle");
t(467,302,n==="49"?"r":l("Group size G|组大小 G"),18,"#18283D","middle");
const series=n==="49"?[[x=>Math.min(x,Math.max(.8,Math.min(1.2,x))),palette[2][1],"A=+1"],[x=>Math.min(-x,-Math.max(.8,Math.min(1.2,x))),palette[1][1],"A=−1"]]:[[x=>100*(.1**x+.9**x),palette[2][1],"p=.1 / .9"],[x=>100*(2*.5**x),palette[1][1],"p=.5"]];
series.forEach(([f,c,label],i)=>{const points=Array.from({length:n==="49"?81:15},(_,j)=>n==="49"?j/40:2+j).map(x=>`${X(x).toFixed(2)},${Y(f(x)).toFixed(2)}`).join(" ");p.push(`<polyline points="${points}" fill="none" stroke="${c}" stroke-width="3.5"/>`);t(465+i*175,25,label,18,c,"start",700)});
}else{
const left=16,right=884,max=Math.max(...s.values),limit=max<=1?1:max<=2?2:Math.ceil(max/4)*4;
h=92+60*s.values.length;
t(left,25,l(s.metric),20,"#18283D","start",700);
for(let i=0;i<=4;i++){let v=limit*i/4,x=left+(right-left)*i/4;line(x,h-30,x,h-24,false,"#8292A6");t(x,h-6,Number(v.toFixed(2)),17,"#536579",i===0?"start":i===4?"end":"middle")}
line(left,h-30,right,h-30,false,"#8292A6");
s.values.forEach((v,i)=>{const y=52+i*60,w=(right-left)*v/limit,c=palette[i%4][1];t(left,y,l(s.labels[i]),20,"#18283D","start",600);rect(left,y+8,right-left,27,"#DDE4EC");if(v)rect(left,y+8,w,27,c);else p.push(`<circle cx="${left+5}" cy="${y+21}" r="5" fill="${c}"/>`);t(w>100?left+w-9:left+w+14,y+29,Number(v.toFixed(3)),17,w>100?"#FFFFFF":c,w>100?"end":"start",700)});
}
save("quantitative",2);
}
return result;
}
const figures=generate(JSON.parse(fs.readFileSync(path.join(dir,'expanded-spec.json'),'utf8')));
for(const [name,svg] of Object.entries(figures)){const p=path.join(dir,name);if(process.argv.includes('--check')){if(fs.readFileSync(p,'utf8')!==svg)throw Error('stale '+name)}else fs.writeFileSync(p,svg)}
console.log('Verified/generated '+Object.keys(figures).length+' figures');
