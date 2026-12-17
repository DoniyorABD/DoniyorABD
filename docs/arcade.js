'use strict';
const $=s=>document.querySelector(s);
const games={
 night:['Night Line','#ffca79','Collect all 56 riders and reach East Gate by midnight. Each move spends time and battery.','Choose a route with 1–3. The clock moves only when you do.'],
 rush:['Signal Rush','#80efc9','Hit each signal as it crosses the striped line. Build a combo over 30 seconds.','D / F / J / K or tap the four lanes. P pauses.'],
 market:['Market Panic','#a7bcff','Turn $10,000 into $13,000 in 15 sessions. Read the news, trade, then close the session.','1–3 select a stock. B buys, S sells, N advances. Fictional market.'],
 deploy:['Deploy at Midnight','#ffa598','Restore five services before the 90-second release window closes. A wrong fix costs eight seconds.','Choose a fix with 1–3. P pauses.']
};
let game, state, done=false, paused=false, actions=[],frame=0,sound=false,audio, last=0;
const stage=$('#stage'), controls=$('#controls'), notice=$('#notice'), pauseBtn=$('#pause');
const fmt=n=>Math.round(n).toLocaleString('en-US'), money=n=>'$'+fmt(n), clamp=(n,min,max)=>Math.max(min,Math.min(max,n));
function best(){try{return Number(localStorage.getItem('night-arcade-v1-'+game))||0}catch{return 0}}
function record(n=0){
 const value=Math.max(n,best());
 if(n>0)try{localStorage.setItem('night-arcade-v1-'+game,value)}catch{}
 $('#record').textContent='LOCAL BEST  /  '+(value?(game==='market'?money(value):fmt(value)+' PTS'):'—');
}
function tone(hz=440,len=.1){
 if(!sound)return;
 try{
  audio??=new (window.AudioContext||window.webkitAudioContext)();
  if(audio.state==='suspended')audio.resume();
  const o=audio.createOscillator(),g=audio.createGain();
  o.type='triangle';o.frequency.value=hz;o.connect(g);g.connect(audio.destination);
  g.gain.setValueAtTime(.13,audio.currentTime);g.gain.exponentialRampToValueAtTime(.001,audio.currentTime+len);
  o.start();o.stop(audio.currentTime+len);
 }catch{sound=false}
}
function hud(...values){
 $('#hud').innerHTML=values.map(([key,v])=>'<div class="stat"><small>'+key+'</small><b>'+v+'</b></div>').join('');
}
function button(text,fn,klass='',parent=controls){
 const b=document.createElement('button');b.className=klass;b.innerHTML=text;
 b.onclick=fn;parent.append(b);return b;
}
function choose(label,detail,fn){
 const n=actions.length;
 const run=()=>{if(done||paused)return;tone(360+n*110);fn()};
 actions.push(run);
 button('<kbd>'+(n+1)+'</kbd><span><b>'+label+'</b><em>'+detail+'</em></span>',run,'choice');
}
function clearActions(){actions=[];controls.replaceChildren()}
function overlay(tag,title,info,cta,fn){
 stage.querySelector('.end')?.remove();
 const box=document.createElement('div');box.className='end';
 box.innerHTML='<span class="tag">'+tag+'</span><h2>'+title+'</h2><p>'+info+'</p>';
 button(cta,fn,'primary',box);stage.append(box);
}
function finish(title,info,score,win=true){
 done=true;cancelAnimationFrame(frame);pauseBtn.hidden=true;record(score);tone(win?880:140,.45);
 clearActions();
 const tag=game==='market'?money(score)+' FINAL EQUITY':fmt(score)+' PTS';
 notice.textContent=title+'  /  '+tag;
 overlay(tag,title,info,'Play again ↵',start);
 const next=Object.keys(games)[(Object.keys(games).indexOf(game)+1)%4];
 button('Next game  →  '+games[next][0],()=>location.hash=next);
}
function start(){
 cancelAnimationFrame(frame);game=Object.hasOwn(games,location.hash.slice(1))?location.hash.slice(1):'night';
 state={};done=paused=false;clearActions();stage.replaceChildren();pauseBtn.hidden=true;pauseBtn.textContent='Pause';
 $('#nav').innerHTML=Object.entries(games).map(([k,g],i)=>'<a href="#'+k+'" '+(k===game?'aria-current="page"':'')+'><i>0'+(i+1)+'</i>'+g[0]+'</a>').join('');
 const [title,accent,desc,help]=games[game];$('#title').textContent=title;$('#desc').textContent=desc;
 $('#help').textContent=help;document.documentElement.style.setProperty('--accent',accent);record();
 document.title=title+' | Tashkent Night Arcade';
 ({night:nightStart,rush:rushStart,market:marketStart,deploy:deployStart})[game]();
}
function timed(){
 state.running=true;last=performance.now();pauseBtn.hidden=false;frame=requestAnimationFrame(tick);
}
function tick(now){
 if(done||paused||!state.running)return;
 const dt=Math.max(0,(now-last)/1000);last=now;
 if(game==='rush')rushTick(dt);else if(game==='deploy')deployTick(dt);
 if(!done)frame=requestAnimationFrame(tick);
}
function pause(){
 if(!state.running||done)return;
 if(paused){paused=false;pauseBtn.textContent='Pause';stage.querySelector('.end')?.remove();timed();return}
 paused=true;cancelAnimationFrame(frame);pauseBtn.textContent='Resume';
 overlay('CLOCK STOPPED','Paused','Your run is saved until you leave this game.','Resume',pause);
}
function random(seed){
 return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
}
function svg(w,h,content,desc,cls=''){
 return '<svg class="'+cls+'" role="img" aria-label="'+desc+'" viewBox="0 0 '+w+' '+h+'" xmlns="http://www.w3.org/2000/svg">'+content+'</svg>';
}
function label(x,y,v,color='#c3d0d6',sz=16,anchor='middle'){
 return '<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" font-size="'+sz+'" fill="'+color+'" font-weight="600">'+v+'</text>';
}
// Night Line: a fictional rail network, with a fixed clock and finite charge.
const stations={
 A:['Depot',0,0],C:['Chorsu',1,-1,18],L:['Canal',1,1,8],J:['Junction',2,0],
 T:['Tower',3,-1,14],B:['Battery',3,1,0,5],E:['East Gate',4,0]
};
const edges=[['A','C',4,2],['A','L',2,1],['C','L',3,2],['C','J',2,1],['L','J',2,1],
 ['J','T',3,2],['J','B',2,1],['J','E',3,4],['T','E',4,1,'Local'],['T','E',2,3,'Express'],['B','E',2,2]];
function routes(s){
 const options=[];
 for(const [from,to,m,e,type] of edges){
  const dest=s.at===from?to:(s.at==='L'&&from==='C'&&to==='L'?'C':null);
  if(dest&&!s.visited.includes(dest))options.push({dest,m,e,type});
 }
 return options;
}
function moveTrain(s,r){
 const t=stations[r.dest];
 return {...s,at:r.dest,mins:s.mins-r.m,power:s.power-r.e+(t[4]||0),riders:s.riders+(t[3]||0),visited:[...s.visited,r.dest]};
}
function skyline(w,h){
 const rand=random(42);let city='<rect width="100%" height="100%" fill="#0c141d"/>';
 for(let i=0;i<83;i++)city+='<circle cx="'+rand()*w+'" cy="'+rand()*h+'" r="1" fill="#76828e" opacity=".38"/>';
 for(let x=0;x<w;x+=22){
  let ht=9+rand()*h*.26;
  city+='<rect x="'+x+'" y="'+(h-ht)+'" width="20" height="'+ht+'" fill="#1b2832"/>';
  for(let y=8;y<ht;y+=9)if(rand()>.42)city+='<path d="M'+(x+4)+' '+(h-ht+y)+'h4m5 0h3" stroke="#465057" stroke-width="3"/>';
 }
 return city;
}
function nightMap(){
 const s=state,small=stage.clientWidth<620,w=small?500:990,h=small?322:304;
 const xy=id=>[w*.11+stations[id][1]*w*.195,h/2+stations[id][2]*(small?91:81)];
 let art=skyline(w,h);
 art+='<g opacity=".23" stroke="#677987" class="rain">';
 for(let k=0;k<80;k++){let x=k*113%w,y=k*73%h-50;art+='<path d="M'+x+' '+y+'l-4 10"/>'}art+='</g>';
 const paths=[];
 for(const [a,b,m,e,kind] of edges){
  if(kind==='Local')continue;
  const [x,y]=xy(a),[X,Y]=xy(b);
  const used=s.visited.some((v,i)=>v===a&&s.visited[i+1]===b||v===b&&s.visited[i+1]===a);
  const can=(a===s.at&&routes(s).some(r=>r.dest===b))||(b===s.at&&a==='C'&&routes(s).some(r=>r.dest===a));
  const col=used?'#89e8c6':can?'#ffca79':'#475967';
  const d='M'+x+' '+y+' L'+X+' '+Y;
  paths.push('<path d="'+d+'" stroke="'+col+'" stroke-width="7"/><path d="'+d+'" stroke="#0e151e" stroke-width="2" stroke-dasharray="6 6" class="'+(can?'flow':'')+'"/>');
 }
 art+=paths.join('');
 for(const [id,[name,,row,plus,charge]] of Object.entries(stations)){
  const [x,y]=xy(id),here=s.at===id,past=s.visited.includes(id);
  const color=here?'#ffca79':past?'#89e8c6':'#e0e7e8';
  const textY=row===1?y+39:y-31;
  if(here)art+='<circle class="pulse" cx="'+x+'" cy="'+y+'" r="26" fill="#ffca7938" stroke="#ffca79"/>';
  art+='<circle cx="'+x+'" cy="'+y+'" r="12" fill="#0c141d" stroke="'+color+'" stroke-width="4"/>';
  if(here||past)art+='<circle cx="'+x+'" cy="'+y+'" r="6" fill="'+color+'"/>';
  art+=label(x,textY,name,color,small?19:18);
  if(!past&&(plus||charge))art+=label(x,textY+(row===1?21:-21),charge?'+5 cells':'+'+plus,'#83e6bf',small?17:16);
  if(id==='E')art+=label(x,y+44,'00:00','#ffca79',17);
 }
 if(s.visited.length>1&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
  const [x,y]=xy(s.visited.at(-2)),[X,Y]=xy(s.at);
  art+='<g><rect x="-11" y="-7" width="22" height="14" rx="4" fill="#ffca79"/><path d="M-7 0h4m2 0h4m2 0h3" stroke="#111" stroke-width="5"/><animateMotion path="M'+x+' '+y+' L'+X+' '+Y+'" dur=".5s" fill="freeze"/></g>';
 }
 stage.innerHTML=svg(w,h,art,'Route from the depot to East Gate. Current station '+stations[s.at][0],'map');
}
function nightStart(){
 state={at:'A',visited:['A'],riders:16,mins:12,power:9};nightRender();
}
function nightRender(){
 const s=state;
 hud(['Clock',s.mins>0?'23:'+String(60-s.mins).padStart(2,'0'):'00:'+String(-s.mins).padStart(2,'0')],['Riders',s.riders+'/56'],['Cells',Math.max(0,s.power)],['Minutes',Math.max(0,s.mins)]);
 nightMap();clearActions();
 const route=s.visited.map(i=>stations[i][0]).join(' → ');
 if(s.power<0||s.mins<0)return finish(s.power<0?'Out of power':'Gate closed',route+'. '+(s.power<0?'Try the battery stop or use the local line.':'Save time by visiting the Canal first.'),0,false);
 if(s.at==='E'){
  const all=s.riders===56;
  return finish(all?'All 56 made it!':s.riders>=42?'Last connection':'The short run',route+'. '+(all?'A perfect shift. The last doors close at midnight.':(56-s.riders)+' riders stayed behind. Can you reach all three platforms?'),s.riders*100+s.mins*10+s.power+(all?1000:0),all);
 }
 notice.textContent=({A:'16 aboard. Chorsu has 18 waiting, Canal 8 and Tower 14. You can visit each stop once.',C:'18 board at Chorsu. A conductor reports the Tower express takes two minutes and three cells.',L:'8 board at the Canal. Chorsu to Junction takes two minutes and one cell.',J:'Tower has 14 waiting. Battery restores five cells. East Gate closes at 00:00.',T:'14 board at the Tower. The local saves power. The express saves time.',B:'Five cells restored. The next train goes directly to East Gate.'})[s.at];
 for(const r of routes(s))choose((r.type?r.type+' · ':'')+stations[r.dest][0],
  r.m+' min / '+r.e+' cell'+(r.e===1?'':'s')+(stations[r.dest][3]?' / +'+stations[r.dest][3]+' riders':''),
  ()=>{state=moveTrain(s,r);nightRender()});
}

// Signal Rush: time-based hit windows independent of the display refresh rate.
const keys=['D','F','J','K'];
function rushStart(){
 state={time:0,notes:[],score:0,combo:0,peak:0,hit:0,pressed:[0,0,0,0],message:'',until:0};
 const s=state;
 let prev=-1;
 for(let t=1.7;t<29.9;t+=.71-.012*t){
  let lane=Math.floor(Math.random()*4);if(prev===lane)lane=(lane+1)%4;
  s.notes.push({lane,t,judged:false});prev=lane;
 }
 stage.innerHTML='<canvas aria-label="Four signal lanes. Hit the notes when they cross the line."></canvas>';
 notice.textContent='Perfect ±70 ms. Good ±160 ms. The more you chain, the higher the multiplier.';
 const pad=document.createElement('div');pad.className='lanes';controls.append(pad);
 keys.forEach((k,i)=>{
  const b=button(k,e=>{if(e.detail===0)hit(i)},'',pad);
  b.onpointerdown=e=>{e.preventDefault();hit(i)};
 });
 stage.firstChild.onpointerdown=e=>{
  e.preventDefault();const rect=e.target.getBoundingClientRect();hit(clamp(Math.floor((e.clientX-rect.left)/rect.width*4),0,3))
 };
 rushHUD();drawRush();
 overlay('30 SEC  /  RHYTHM','Signal Rush','Tap a lane when its signal reaches the striped line. Use D, F, J, K on a keyboard.','Start run ↵',beginTimed);
}
function beginTimed(){
 if(state.running||done)return;
 stage.querySelector('.end')?.remove();tone(600);timed();
}
function rushHUD(){
 const s=state;
 hud(['Time',(30-s.time).toFixed(1)+'s'],['Score',fmt(s.score)],['Combo',s.combo],['Boost','×'+(1+Math.min(4,Math.floor(s.combo/6)))]);
}
function judge(n,error){
 const s=state;
 if(n)n.judged=true;
 if(error>.16){s.message='MISS';s.combo=0;tone(100)}
 else{
  s.hit++;s.combo++;s.peak=Math.max(s.peak,s.combo);
  s.score+=(error<=.07?100:60)*(1+Math.min(4,Math.floor(s.combo/6)));
  s.message=error<=.07?'PERFECT':'GOOD';tone([330,440,554,660][n.lane]);
 }
 s.until=s.time+.32;rushHUD();
}
function hit(i){
 const s=state;if(paused||done||!s.running)return;
 const t=s.time+Math.max(0,(performance.now()-last)/1000);
 const n=s.notes.find(v=>!v.judged&&v.lane===i&&Math.abs(t-v.t)<=.16);
 s.pressed[i]=s.time+.13;judge(n,n?Math.abs(t-n.t):1);
}
function drawRush(){
 const s=state,canvas=stage.querySelector('canvas'),g=canvas.getContext('2d');
 const w=canvas.clientWidth,h=canvas.clientHeight,k=Math.min(2,window.devicePixelRatio||1);
 if(canvas.width!==Math.round(w*k)||canvas.height!==Math.round(h*k)){canvas.width=Math.round(w*k);canvas.height=Math.round(h*k)}
 g.setTransform(k,0,0,k,0,0);g.clearRect(0,0,w,h);
 const line=h*.8,wide=w/4,speed=line/(1.36-s.time*.017);
 for(let i=0;i<4;i++){
  const hot=s.pressed[i]>s.time, x=i*wide;
  controls.firstChild.children[i].classList.toggle('pressed',hot);
  g.fillStyle=hot?'#245346':i%2?'#101c23':'#0e171f';g.fillRect(x+1,0,wide-2,h);
  g.fillStyle='#4d646c';for(let y=s.time*speed%36;y<h;y+=36)g.fillRect(x+wide*.5-1,y,2,5);
  g.fillStyle='#cce0e5';g.textAlign='center';g.font='bold 17px monospace';g.fillText(keys[i],x+wide*.5,h-12);
 }
 g.fillStyle='#8afacd14';g.fillRect(0,line-.16*speed,w,.32*speed);
 g.fillStyle='#9edbc4';for(let x=0;x<w;x+=12)g.fillRect(x,line,7,3);
 for(const n of s.notes){
  if(n.judged)continue;
  const y=line+(s.time-n.t)*speed;
  if(y< -18||y>h)continue;
  const x=(n.lane+.5)*wide;
  g.fillStyle=['#ffca79','#82e5c1','#b9baff','#ffa598'][n.lane];
  g.fillRect(x-wide*.33,y-9,wide*.66,18);g.fillStyle='#10151c';g.font='bold 15px monospace';g.fillText(keys[n.lane],x,y+5);
 }
 if(s.until>s.time){g.font='bold 19px monospace';g.fillStyle=s.message==='MISS'?'#ff9088':'white';g.fillText(s.message,w/2,30)}
}
function rushTick(dt){
 const s=state;s.time=Math.min(30,s.time+dt);
 for(const n of s.notes)if(!n.judged&&s.time>n.t+.16)judge(n,1);
 if(s.time===30){
  finish(s.hit===s.notes.length?'Perfect line':'Shift complete',s.hit+' of '+s.notes.length+' signals hit. Longest combo ×'+s.peak+'.',s.score,s.hit>=s.notes.length*.7);return
 }
 rushHUD();drawRush();
}
// Market Panic: each round reveals a directional clue, not a guaranteed return.
const tickers=['RAIL','VOLT','BYTE'];
const events=[
 ['A city rail tender opens. RAIL is the front-runner.',[.13,0,-.02]],
 ['A new battery plant is delayed. VOLT warns of shortages.',[.02,-.15,.01]],
 ['Chip orders surge. BYTE expands its forecast.',[0,.01,.13]],
 ['Rail workers announce a strike. Freight may stall.',[-.14,.02,.01]],
 ['A heat wave drives demand for VOLT storage units.',[-.01,.14,0]],
 ['A software recall forces BYTE to suspend sales.',[0,.03,-.16]],
 ['A credit freeze threatens all three companies.',[-.12,-.15,-.19]],
 ['Ports reopen. RAIL and VOLT expect a rebound.',[.12,.11,-.04]],
 ['The central bank cuts rates. Growth stocks rally.',[.04,.07,.12]],
 ['An overseas rival undercuts BYTE and VOLT.',[.03,-.1,-.09]]
];
function marketStart(){
 const seed=Math.floor(Math.random()*4294967296),rng=random(seed);
 const news=Array.from({length:15},()=>Math.floor(rng()*events.length));news[6]=6;
 state={cash:10000,prices:[100,100,100],qty:[0,0,0],lines:[[100],[100],[100]],day:0,sel:0,rng,news};
 marketRender();
}
function equity(s){return s.cash+s.qty.reduce((sum,n,i)=>sum+n*s.prices[i],0)}
function trade(s,portion){
 let i=s.sel,price=s.prices[i],count=portion>0?Math.floor(s.cash*portion/(price*1.005)):-Math.ceil(s.qty[i]*-portion);
 if(!count)return false;
 const fee=Math.ceil(Math.abs(count*price)*.005-1e-9);
 if(s.cash<count*price+fee)return false;
 s.cash-=count*price+fee;s.qty[i]+=count;return true;
}
function closeSession(s){
 const event=events[s.news[s.day]][1];
 s.prices=s.prices.map((p,i)=>{
  let next=Math.max(5,Math.round(p*(1+event[i]+(s.rng()-.5)*.22)));
  s.lines[i].push(next);return next
 });
 s.day++;
}
function chart(s){
 let v='',min=Math.min(90,...s.lines.flat())-3,max=Math.max(110,...s.lines.flat())+3;
 const width=stage.clientWidth<630?400:940;
 const x=n=>50+n*(width-80)/15,y=p=>160-(p-min)*134/(max-min);
 for(let i=0;i<4;i++){
  const val=Math.round(min+i*(max-min)/3),yy=y(val);
  v+=label(42,yy+5,'$'+val,'#9fadb6',13,'end')+'<path d="M50 '+yy+'H'+(width-22)+'" stroke="#29373f" stroke-dasharray="3 3"/>';
 }
 for(let i=0;i<=15;i+=3)v+=label(x(i),182,i,'#a6b1b9',13);
 const colors=['#ffc36f','#80efc9','#a7bcff'];
 for(let i of [0,1,2].sort((a,b)=>Number(a===s.sel)-Number(b===s.sel))){
  const line=s.lines[i],points=line.map((p,k)=>x(k)+','+y(p)).join(' ');
  v+='<polyline points="'+points+'" stroke="'+colors[i]+'" stroke-width="'+(i===s.sel?4:2)+'" fill="none" opacity="'+(i===s.sel?1:.62)+'"/>';
  v+='<circle cx="'+x(s.day)+'" cy="'+y(s.prices[i])+'" r="'+(i===s.sel?6:3)+'" fill="'+colors[i]+'"/>';
 }
 return svg(width,190,v,'Session-by-session prices for RAIL, VOLT and BYTE','chart');
}
function marketRender(){
 const s=state,net=equity(s);
 hud(['Session',Math.min(15,s.day+1)+'/15'],['Cash',money(s.cash)],['Equity',money(net)],['Target','$13,000']);
 clearActions();
 stage.innerHTML='<div class="tickers"></div>'+chart(s)+'<div class="holdings">'+tickers.map((k,i)=>'<span>'+k+' × '+s.qty[i]+'</span>').join('')+'<span>0.5% fee, rounded up</span></div>';
 tickers.forEach((k,i)=>{
  const diff=s.prices[i]-(s.lines[i].at(-2)||100);
  let b=button(k+' <span>'+money(s.prices[i])+' '+(diff>=0?'+':'')+diff+'</span>',()=>{if(done)return;s.sel=i;marketRender()},s.sel===i?'selected':'',stage.firstChild);
  b.style.color=['#ffc36f','#80efc9','#a7bcff'][i];b.setAttribute('aria-pressed',String(s.sel===i));
 });
 if(s.day===15)return finish(net>=13000?'Target reached':'Closing bell',money(net)+' in cash and shares. Return '+((net-10000)/100).toFixed(1)+'%. Your next run has a different news feed.',net,net>=13000);
 notice.textContent=events[s.news[s.day]][0]+'  /  Trading '+tickers[s.sel];
 const row=document.createElement('div');row.className='trade';controls.append(row);
 const orders=[.25,1,-.5,-1];
 orders.forEach((amt,i)=>{
  const b=button(['Buy 25%','Buy max','Sell half','Sell all'][i],()=>{if(!done&&trade(s,amt)){tone(amt>0?570:380);marketRender()}},amt>0?'positive':'negative',row);
  const probe={...s,qty:s.qty.slice()};b.disabled=!trade(probe,amt);
 });
 button((s.day===14?'Finish trading':'Close session')+'  →  [N]',()=>{if(!done){closeSession(s);tone();marketRender()}},'primary advance');
}

// Deploy at Midnight. Each incident has two possible observations and three operator actions.
const services=['Edge','API','Queue','Cache','DB'];
const faults=[
 [0,'Checkout returns 503','Only the new edge pool is failing.','Origin probe returns 200. Edge points to port 8081, API listens on 8080.','Point edge at 8080','Recycle API workers','Clear the cache'],
 [0,'Stale prices','All regions see yesterday’s price.','Origin shows the new price. Response age is 86,400 seconds.','Purge the price cache','Restart the database','Scale the queue'],
 [1,'Release failed','The new image exits on boot.','Trace shows missing BILLING_MODE. Previous image is healthy.','Roll back the image','Flush the cache','Restart the same image'],
 [1,'Timeouts rising','CPU stays at 99% and inbound traffic doubled.','DB and cache latency are normal. All API workers are busy.','Add API workers','Retry every request','Increase cache TTL'],
 [2,'Orders stuck','Backlog climbs by 80 jobs each second.','No active consumers. Worker replicas are set to zero.','Restore consumers','Add API replicas','Extend job timeout'],
 [2,'Same invoice keeps returning','One job has 9,800 failed attempts.','Worker reports invalid payload. All other jobs succeed.','Quarantine the job','Add more consumers','Retry without delay'],
 [3,'Response time jumps','Cache hit rate fell from 95% to 2%.','TTL changed from 300 seconds to zero after release.','Restore the old TTL','Purge all keys','Add API retries'],
 [3,'Memory pressure','Cache evictions spike. Free memory is zero.','Hot keys expire early. A bulk import is caching every row.','Pause the bulk import','Cache larger batches','Double the key lifetime'],
 [4,'Database pool exhausted','All 100 connections are busy. CPU is at 7%.','New worker holds idle transactions. The old worker releases them.','Roll back the worker','Add more workers','Rebuild the index'],
 [4,'Reports taking 40 seconds','Only queries filtering by customer are slow.','Query plan scans every row. Release removed the customer index.','Restore the index','Scale the web tier','Clear the report cache']
];
function shuffled(list){
 const a=list.slice();
 for(let i=a.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}
 return a;
}
function deployStart(){
 state={order:shuffled(services.map((_,i)=>faults[i*2+Math.floor(Math.random()*2)])),time:90,index:0,errors:0,probes:0,score:0};
 deployHUD();deployBoard();
 overlay('OPS SIMULATOR  /  90 SEC','The pager just rang','Fix five incidents. Inspect a trace for a three-second cost, or act immediately. Wrong fixes cost eight seconds.','Take shift ↵',beginTimed);
 notice.textContent='No live systems are connected. Choose a fix with the buttons or number keys.';
}
function deployHUD(){
 const s=state;hud(['Time',Math.ceil(Math.max(s.time,0))+'s'],['Fixed',s.index+'/5'],['Errors',s.errors],['Score',Math.max(0,s.index*1000-s.errors*125)]);
}
function deployBoard(){
 const s=state,[node,title,log,clue,...options]=s.order[s.index];
 clearActions();
 const nodes=services.map((name,i)=>{
  const fail=i===node,repaired=s.order.slice(0,s.index).some(row=>row[0]===i);
  return '<div class="service '+(fail?'fault':'')+'">'+name+'<small>'+(fail?'ALERT':repaired?'FIXED':'OK')+'</small></div>'
 });
 stage.innerHTML='<div class="services">'+nodes.join('<i></i>')+'</div><div class="log"><span class="tag">Incident 0'+(s.index+1)+' / '+services[node]+'</span><b class="negative">'+title+'</b><p>'+log+'</p><p id="trace" class="accent"></p></div>';
 notice.textContent='Pick a fix or inspect the trace first.';
 for(let choice of shuffled(options)){
  const pos=actions.length;
  choose(choice,'Apply fix',()=>{
   if(!s.running||paused||done)return;
   if(choice===options[0]){
    tone(760);s.index++;deployHUD();
    if(s.index===5){
     s.score=Math.max(0,5000-s.errors*125+Math.floor(s.time)*10);
     return finish('All systems healthy',s.errors+' wrong fixes, '+s.probes+' traces. You handed over with '+Math.floor(s.time)+' seconds left.',s.score);
    }
    deployBoard();notice.textContent=services[node]+' restored. Next alert incoming.';
   }else{
    s.errors++;tone(110);controls.children[pos].disabled=true;actions[pos]=null;
    notice.textContent='No recovery. Eight seconds lost. Check the trace or try a different fix.';deployTick(8);
   }
  })
 }
 const trace=button('Inspect trace  [T]  −3s',()=>{
  if(!s.running||paused||done||trace.disabled)return;
  trace.disabled=true;s.probes++;$('#trace').textContent=clue;deployTick(3);
 });
}
function deployTick(dt){
 state.time-=dt;deployHUD();
 if(state.time<=0)finish('Window closed',state.index+' of 5 services recovered. A trace can reveal the cause before you commit to a fix.',Math.max(0,state.index*1000-state.errors*125),false);
}
function refreshSize(){
 if(done||paused)return;
 if(game==='night')nightMap();
 if(game==='market')marketRender();
 if(game==='rush')drawRush();
}
$('#sound').onclick=()=>{
 sound=!sound;$('#sound').textContent=sound?'Sound on':'Sound off';$('#sound').setAttribute('aria-pressed',String(sound));tone(650);
};
$('#restart').onclick=start;pauseBtn.onclick=pause;
window.addEventListener('hashchange',start);
window.addEventListener('resize',refreshSize);
document.addEventListener('visibilitychange',()=>{if(document.hidden&&!paused&&state.running&&!done)pause()});
document.addEventListener('keydown',e=>{
 if(e.repeat||e.altKey||e.metaKey||e.ctrlKey)return;
 const k=e.key.toUpperCase();
 if(k==='ENTER'&&stage.querySelector('.end')&&!e.target.closest('button,a')){e.preventDefault();stage.querySelector('.end button').click();return}
 if(k==='P'&&state.running){pause();return}
 if(paused||done)return;
 if(game==='rush'){if(keys.includes(k))hit(keys.indexOf(k));return}
 if(game==='market'){
  if(['1','2','3'].includes(k))stage.firstChild.children[Number(k)-1].click();
  if(k==='B')$('.trade').children[0].click();if(k==='S')$('.trade').children[3].click();if(k==='N')$('.advance').click();return;
 }
 if(game==='deploy'&&!state.running)return;
 if(game==='deploy'&&k==='T')controls.lastChild.click();
 if(['1','2','3'].includes(k))actions[Number(k)-1]?.();
});
start();
