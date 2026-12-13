// Historical source only: execution disabled to protect canonical V4 assets.
throw new Error('Historical renderer: do not execute against current artwork');
// Deterministic, dependency-free vector figures. Node 18+.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const dir=path.join(root,'docs/diagrams/textbook');
const data=JSON.parse(fs.readFileSync(path.join(dir,'sample-results.json'),'utf8'));
function build(data){
 const C={model:["#F2EAFE","#7043B8"],tool:["#E5F0FE","#245FBB"],state:["#DDF5F1","#087C78"],success:["#E1F4E6","#177245"],failure:["#FCE9EB","#B4233A"],budget:["#FFF0D6","#9A5707"],ink:"#18283D",muted:"#536579",line:"#8292A6",grid:"#DDE4EC"};
 const esc=s=>String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
 const out={};
 for(const zh of [false,true]){
 const L=(e,c)=>zh?c:e;
 let parts=[],W=900,H=300;
 function start(h){H=h;parts=[]}
 function box(x,y,w,h,k,title,sub,num){
   const [fill,stroke]=C[k];
   parts.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" fill="${fill}" stroke="${stroke}" stroke-width="1.7"/>`);
   if(num!==undefined){parts.push(`<circle cx="${x+23}" cy="${y+24}" r="13" fill="${stroke}"/>`);txt(x+23,y+30,num,16,"#FFFFFF","middle",700)}
   txt(x+w/2,y+(num!==undefined?57:36),title,22,stroke,"middle",700);
   if(sub)txt(x+w/2,y+(num!==undefined?83:64),sub,17,C.ink,"middle");
 }
 function txt(x,y,s,size=19,color=C.ink,anchor="start",weight=500){parts.push(`<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}" font-weight="${weight}" fill="${color}">${esc(s)}</text>`)}
 function line(x1,y1,x2,y2,arrow=false,color=C.line,width=2.2,dash=""){parts.push(`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${width}" ${arrow?'marker-end="url(#arrow)"':""} ${dash?`stroke-dasharray="${dash}"`:""}/>`)}
 function path(d,color=C.line){parts.push(`<path d="${d}" fill="none" stroke="${color}" stroke-width="2.2" stroke-linejoin="round" marker-end="url(#arrow)"/>`)}
 function dot(x,y,color,r=5){parts.push(`<circle cx="${x}" cy="${y}" r="${r}" fill="${color}"/>`)}
 function rect(x,y,w,h,fill,stroke="none",rx=4){parts.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}"/>`)}
 function save(id,title,desc){out[id+(zh?".zh-CN":"")+".svg"]=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="title desc"><title id="title">${esc(title)}</title><desc id="desc">${esc(desc)}</desc><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L8 4L0 8Z" fill="${C.line}"/></marker></defs><rect width="${W}" height="${H}" fill="#FFFFFF"/><g font-family="${zh?"Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif":"Inter, Arial, 'Noto Sans CJK SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"}">${parts.join("\n")}</g></svg>\n`}
 // Four evenly spaced stages with local failure exits. Labels deliberately short.
 start(278);
 const xs=[16,244,472,700],bw=184;
 box(xs[0],18,bw,110,"model",L("Propose","模型提议"),'read(B1)',1);
 box(xs[1],18,bw,110,"tool",L("Validate","结构校验"),L("Name + types","名称与类型"),2);
 box(xs[2],18,bw,110,"budget",L("Authorize","权限检查"),L("Actor = owner?","身份 = 所有者？"),3);
 box(xs[3],18,bw,110,"success",L("Execute","执行工具"),L("Return result","返回结果"),4);
 for(let i=0;i<3;i++)line(xs[i]+bw+3,73,xs[i+1]-5,73,true);
 line(336,130,336,177,true);txt(350,156,L("invalid","不合法"),16,C.failure[1]);
 line(564,130,564,177,true);txt(578,156,L("denied","未授权"),16,C.failure[1]);
 box(244,182,184,80,"failure",L("Reject shape","拒绝结构"),L("No effect","无副作用"));
 box(472,182,184,80,"failure",L("Reject access","拒绝访问"),L("No effect","无副作用"));
 save("05-authority",L("Tool authority","工具权限"),L("Four stages, with local schema and permission rejection exits.","四步流程，结构或权限校验失败时直接拒绝。"));
 // matrix contrasts shape with permission, not a redundant flowchart
 start(298);
 const gx=286,gy=62,cw=290,ch=97;
 txt(435,32,L("Authorized","已授权"),21,C.success[1],"middle",700);txt(735,32,L("Not authorized","未授权"),21,C.failure[1],"middle",700);
 txt(24,110,L("Valid schema","结构合法"),21,C.tool[1],"start",700);txt(24,213,L("Invalid schema","结构非法"),21,C.failure[1],"start",700);
 const grid=[["success",L("EXECUTE","允许执行"),L("Both gates pass","两个条件都满足")],["failure",L("DENY","拒绝权限"),L("Shape is not permission","结构合法不代表授权")],["failure",L("REJECT","拒绝结构"),L("Permission is not enough","有权限也需合法参数")],["failure",L("REJECT","拒绝结构"),L("Both gates fail","两个条件都不满足")]];
 grid.forEach((a,i)=>box(gx+i%2*(cw+10),gy+Math.floor(i/2)*(ch+12),cw,ch,a[0],a[1],a[2]));
 save("05-gates",L("Two independent gates","两道独立门槛"),L("Only valid shape and trusted authorization together permit execution.","仅结构和授权同时满足才允许执行。"));
 start(252);
 txt(210,28,L("Unauthorized reads (count)","越权读取次数"),20,C.ink,"start",700);
 const bx=210, by=52, span=645;
 for(let i=0;i<=1;i++){let x=bx+i*span;line(x,45,x,212,false,C.grid,1);txt(x,240,i,18,C.muted,"middle")}
 for(const [i,k,lab,role] of [[0,"schema_only",L("Schema only","仅结构校验"),"failure"],[1,"scoped",L("Scoped authority","独立权限校验"),"success"]]){
  const y=70+i*75,v=data.tool[k];txt(bx-18,y+31,lab,20,C.ink,"end",600);
  if(v)rect(bx,y,span*v,40,C[role][1]);else dot(bx,y+20,C[role][1],6);
  txt(v?bx+span*v-12:bx+14,y+28,v,20,v?"#FFFFFF":C[role][1],v?"end":"start",700);
 }
 save("05-results",L("Unauthorized reads","越权读取次数"),L("Two tested dispatchers on the same five synthetic fixtures.","相同五条合成样例上比较两种分发器。"));
 // serpentine sequence, compact gap, numbered each node.
 start(280);
 const nodes=[
 [16,16,"state",L("Task","当前任务"),L("Order A100?","查询订单 A100"),1],
 [342,16,"model",L("Decide","模型决策"),'lookup(A100)',2],
 [668,16,"tool",L("Execute","工具执行"),L("Result: shipped","结果：已发货"),3],
 [668,152,"state",L("Observe","记录观察"),L("Append to history","追加到历史"),4],
 [342,152,"model",L("Decide","模型决策"),L("Return final","返回最终答案"),5],
 [16,152,"success",L("Finish","完成任务"),L("No further tools","不再调用工具"),6]];
 for(const [x,y,k,a,b,n] of nodes)box(x,y,216,112,k,a,b,n);
 line(236,72,336,72,true);line(562,72,662,72,true);line(776,132,776,146,true);line(662,208,564,208,true);line(336,208,238,208,true);
 save("06-loop-trace",L("Agent execution trace","Agent 执行轨迹"),L("Six numbered stages; two decisions and one invocation.","六个编号步骤，两次模型决策，一次工具调用。"));
 // two aligned timelines, no detached branches
 start(250);
 const cx=[220,400,580,760];
 const labels=[L("Poll 1","轮询 1"),L("Poll 2","轮询 2"),L("Poll 3","轮询 3"),L("Outcome","终态")];
 labels.forEach((v,i)=>txt(cx[i]+62,30,v,18,C.muted,"middle",600));
 for(const [i,label,vals,roles] of [[0,L("A · Progress","A · 有进展"),[L("Pending","等待"),L("Pending","等待"),L("Ready","就绪"),L("Success","成功")],["state","state","success","success"]],[1,L("B · Stalled","B · 停滞"),[L("Pending","等待"),L("Pending","等待"),L("Pending","等待"),L("Stuck","停滞")],["state","state","state","failure"]]]){
 const y=50+i*106;txt(16,y+34,label,20,C.ink,"start",700);
 vals.forEach((v,j)=>{box(cx[j],y,124,77,roles[j],v,j===3?L("Stop","停止"):L("Observation","观察"));if(j<3)line(cx[j]+128,y+38,cx[j+1]-5,y+38,true)});
 }
 save("06-failure",L("Polling progress versus stagnation","轮询进展与停滞"),L("Aligned observations distinguish two outcomes at identical action names.","并列观察说明相同动作名不代表相同结果。"));
 function axes(h,maxX,maxY,xLabel,yLabel,yTicks,xTicks){
  start(h);const left=86,right=874,top=38,bottom=h-56;
  const X=x=>left+(right-left)*x/maxX,Y=y=>bottom-(bottom-top)*y/maxY;
  txt(left,23,yLabel,19,C.ink,"start",600);
  for(const y of yTicks){line(left,Y(y),right,Y(y),false,C.grid,1);txt(left-13,Y(y)+6,y,17,C.muted,"end")}
  for(const x of xTicks){line(X(x),bottom,X(x),bottom+5,false,C.line,1);txt(X(x),bottom+26,x,17,C.muted,"middle")}
  line(left,top,left,bottom,false,C.line,1.4);line(left,bottom,right,bottom,false,C.line,1.4);
  txt((left+right)/2,h-5,xLabel,18,C.ink,"middle",600);return {X,Y};
 }
 let a=axes(330,20,100,L("Number of steps H","步骤数 H"),L("All steps correct (%)","全部步骤正确概率 (%)"),[0,25,50,75,100],[0,5,10,15,20]);
 for(const [p,col] of [[.99,C.success[1]],[.95,C.model[1]],[.9,C.failure[1]]]){
  let pts=Array.from({length:81},(_,i)=>i/4).map(x=>`${a.X(x).toFixed(2)},${a.Y(100*p**x).toFixed(2)}`).join(" ");
  parts.push(`<polyline points="${pts}" stroke="${col}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`);
  dot(a.X(20),a.Y(100*p**20),col);
  const dy=p===.99?-12:p===.95?-10:21;
  txt(a.X(20)-12,a.Y(100*p**20)+dy,`p = ${p.toFixed(2)} · ${(100*p**20).toFixed(1)}%`,17,col,"end",700)
 }
 save("06-reliability",L("Independent step reliability","独立步骤可靠性"),L("Analytical curves p^H, not measured agent accuracy.","解析曲线 p^H，不是真实 Agent 准确率。"));
 a=axes(330,20,200,L("Number of steps H","步骤数 H"),L("Event copies / stored events","累计复制事件数 / 存储事件数"),[0,50,100,150,200],[0,5,10,15,20]);
 for(const [f,col,lab] of [[x=>x*(x-1)/2,C.model[1],L("Copies: H(H−1)/2","累计复制：H(H−1)/2")],[x=>x,C.state[1],L("Stored: H","存储：H")]]){
 const pts=Array.from({length:21},(_,i)=>`${a.X(i)},${a.Y(f(i))}`).join(" ");
 parts.push(`<polyline points="${pts}" stroke="${col}" stroke-width="3.5" fill="none" stroke-linejoin="round"/>`);
 dot(a.X(20),a.Y(f(20)),col);txt(a.X(20)-15,a.Y(f(20))+(f(20)>100?20:-12),`${lab} = ${f(20)}`,17,col,"end",700);
 }
 save("06-copy-cost",L("History copy cost","历史复制成本"),L("Analytic cumulative copies versus retained events for one appended event per step.","每步追加一事件时的理论累计复制与存储数量。"));
 start(328);
 const xx=220,span2=640,top=40,bottom=272;
 txt(xx,22,L("Tool calls (count)","工具调用次数"),20,C.ink,"start",700);
 for(let i=0;i<=8;i+=2){let x=xx+i/8*span2;line(x,top,x,bottom,false,C.grid,1);txt(x,298,i,17,C.muted,"middle")}
 const ss={success:L("success","成功"),stuck:L("stuck","停滞"),budget:L("budget","预算耗尽")};
 const statusColor={success:"success",stuck:"failure",budget:"budget"};
 for(const [i,k,lab] of [[0,"none",L("Budget only","仅预算")],[1,"action",L("Action only","仅动作")],[2,"progress",L("Action + result","动作 + 观察")]]){
  const y=48+i*75;txt(xx-16,y+28,lab,19,C.ink,"end",600);
  for(const [j,caseKey] of ["eventually_ready","never_ready"].entries()){
   const row=data.loop[k][caseKey],yy=y+j*26,c=C[statusColor[row.status]][1],w=row.calls/8*span2;
   rect(xx,yy,w,21,c);txt(xx+8,yy+16,`${j===0?"A":"B"} · ${row.calls} · ${ss[row.status]}`,15,"#FFFFFF","start",700);
  }
 }
 txt(xx,322,L("A = eventually ready     B = never ready","A = 最终就绪     B = 始终等待"),17,C.muted);
 save("06-detectors",L("Detector results","检测器实验结果"),L("Actual deterministic toy experiment outputs; bar lengths are tool-call counts.","确定性教学实验实际输出，条长为工具调用次数。"));
 }
 return out;
}
const figures=build(data);
for(const [name,svg] of Object.entries(figures)){
 const target=path.join(dir,name);
 if(process.argv.includes('--check')){if(fs.readFileSync(target,'utf8')!==svg)throw Error('stale '+name)}else fs.writeFileSync(target,svg);
}
console.log('Verified/generated '+Object.keys(figures).length+' localized SVG figures');
