const L = {
 en:{title:"Your dinner is a job shop.",lead:"The dishes are orders, the burners are machines, and your two hands are the bottleneck. Pick a menu and get the minute to start each step, so everything lands on the table hot.",
  start:"Start cooking at",serve:"Dinner at",menu:"What are you cooking?",menuS:"Choose 2 to 5 dishes.",cooks:"Cooks",burners:"Burners",shelves:"Oven shelves",
  cmp:"Same menu, five ways to run the kitchen",cmpS:"Minutes from the first step to serving. Tap a row to see its plan.",optimal:"This planner",count_back:"Count back from dinner",longest_first:"Longest dish first",all_at_once:"Start everything at once",one_at_a_time:"One dish at a time",
  cold:(n)=>n?`${n} min of cooling`:"all hot",min:"min",chart:"The kitchen, minute by minute",chartS:"Each lane is something you can run out of. Solid blocks need your hands.",hands:"Hands",burner:"Burner",oven:"Oven",rest:"Resting",
  steps:"Your steps",stepsS:"Clock times count back from dinner.",cook:"Start cooking now",demo:"Watch it at 60× speed",close:"Close",left:"to dinner",now:"Now",next:"Next",late:"+5 min, I'm behind",nothing:"Nothing to do. Clean up a little.",done:"Dinner is served.",share:"Copy link",copied:"Copied",
  note:"Times are typical home-cooking estimates, not tested recipes. Cook meat, fish and eggs until they are safe, whatever the timer says.",how:"The planner runs in your browser with a local search checked against proven optimal plans. Code and results:",hot:"hands-on",free:"runs by itself"},
 ar:{title:"عشاؤك ورشة إنتاج.",lead:"الأطباق طلبات، والشعلات آلات، ويداك هما عنق الزجاجة. اختر أطباقك واعرف دقيقة بدء كل خطوة، ليصل كل شيء إلى المائدة ساخنا.",
  start:"ابدأ الطبخ الساعة",serve:"موعد العشاء",menu:"ماذا ستطبخ؟",menuS:"اختر من طبقين إلى خمسة.",cooks:"الطباخون",burners:"الشعلات",shelves:"رفوف الفرن",
  cmp:"القائمة نفسها بخمس طرق",cmpS:"الدقائق من أول خطوة حتى التقديم. اضغط على أي صف لترى خطته.",optimal:"هذا المخطط",count_back:"العد للخلف من موعد العشاء",longest_first:"الطبق الأطول أولا",all_at_once:"بدء كل شيء معا",one_at_a_time:"طبق بعد طبق",
  cold:(n)=>n?`${n} دقيقة تبريد`:"كل شيء ساخن",min:"دقيقة",chart:"المطبخ دقيقة بدقيقة",chartS:"كل مسار مورد محدود. الكتل الممتلئة تحتاج يديك.",hands:"اليدان",burner:"شعلة",oven:"الفرن",rest:"انتظار",
  steps:"خطواتك",stepsS:"الأوقات محسوبة للخلف من موعد العشاء.",cook:"ابدأ الطبخ الآن",demo:"شاهده بسرعة 60×",close:"إغلاق",left:"حتى العشاء",now:"الآن",next:"التالي",late:"تأخرت، أضف 5 دقائق",nothing:"لا شيء الآن. رتب المطبخ قليلا.",done:"العشاء جاهز.",share:"نسخ الرابط",copied:"تم النسخ",
  note:"الأوقات تقديرات منزلية شائعة وليست وصفات مجربة. اطبخ اللحم والسمك والبيض حتى النضج الآمن مهما قال المؤقت.",how:"يعمل المخطط داخل متصفحك ببحث محلي قورن بخطط مثبتة المثالية. الكود والنتائج:",hot:"يحتاج يديك",free:"يعمل وحده"},
 id:{title:"Makan malammu adalah job shop.",lead:"Hidangan adalah pesanan, kompor adalah mesin, dan kedua tanganmu adalah bottleneck. Pilih menu dan lihat menit mulai tiap langkah, agar semua tersaji panas.",
  start:"Mulai memasak pukul",serve:"Makan malam pukul",menu:"Mau masak apa?",menuS:"Pilih 2 sampai 5 hidangan.",cooks:"Juru masak",burners:"Tungku",shelves:"Rak oven",
  cmp:"Menu sama, lima cara menjalankan dapur",cmpS:"Menit dari langkah pertama sampai penyajian. Ketuk baris untuk melihat rencananya.",optimal:"Perencana ini",count_back:"Hitung mundur dari jam makan",longest_first:"Hidangan terlama dulu",all_at_once:"Mulai semua sekaligus",one_at_a_time:"Satu per satu",
  cold:(n)=>n?`${n} menit mendingin`:"semua panas",min:"menit",chart:"Dapur, menit demi menit",chartS:"Setiap jalur adalah sumber daya terbatas. Blok penuh butuh tanganmu.",hands:"Tangan",burner:"Tungku",oven:"Oven",rest:"Didiamkan",
  steps:"Langkahmu",stepsS:"Waktu dihitung mundur dari jam makan.",cook:"Mulai memasak sekarang",demo:"Lihat dengan kecepatan 60×",close:"Tutup",left:"menuju makan malam",now:"Sekarang",next:"Berikutnya",late:"+5 menit, saya terlambat",nothing:"Tidak ada tugas. Rapikan dapur sebentar.",done:"Makan malam siap.",share:"Salin tautan",copied:"Tersalin",
  note:"Waktu adalah perkiraan masakan rumahan, bukan resep teruji. Masak daging, ikan, dan telur sampai aman, apa pun kata timer.",how:"Perencana berjalan di browser dengan local search yang dibandingkan dengan rencana optimal terbukti. Kode dan hasil:",hot:"butuh tangan",free:"berjalan sendiri"}};
const M = ["optimal","count_back","longest_first","all_at_once","one_at_a_time"], $ = (s) => document.querySelector(s), html = document.documentElement;
const store = { get(k){try{return localStorage.getItem(k)}catch(e){return null}}, set(k,v){try{localStorage.setItem(k,v)}catch(e){}} };
const S = { lang:"en", menu:["saltah","roast_chicken","spiced_rice","flatbread","sahawiq"], cooks:1, burners:2, shelves:2, serve:"19:00", view:"optimal" };
const q = new URLSearchParams(location.hash.slice(1));
const nl = (navigator.language||"en").slice(0,2); S.lang = L[q.get("lang")]?q.get("lang"):L[store.get("djs-lang")]?store.get("djs-lang"):L[nl]?nl:"en";
if(q.get("menu")){const m=[...new Set(q.get("menu").split(","))].filter(d=>Object.hasOwn(R,d)).slice(0,5); if(m.length>1) S.menu=m;}
for(const [k,hi] of [["cooks",3],["burners",4],["shelves",3]]){const v=+q.get(k); if(Number.isInteger(v)&&v>=1&&v<=hi) S[k]=v;}
if(/^([01]\d|2[0-3]):[0-5]\d$/.test(q.get("serve")||"")) S.serve=q.get("serve");
html.dataset.theme = ["dark","light"].includes(q.get("theme")) ? q.get("theme") : store.get("djs-theme") || (matchMedia("(prefers-color-scheme: light)").matches?"light":"dark");
let P = {}, t = L[S.lang];
const col = (d) => `var(--c${S.menu.indexOf(d)})`, n = (x) => `<span class="num">${x}</span>`;
const hm = (m) => { m=((Math.round(m)%1440)+1440)%1440; return String(Math.floor(m/60)).padStart(2,"0")+":"+String(m%60).padStart(2,"0"); };
const serveMin = () => { const [a,b]=S.serve.split(":").map(Number); return a*60+b; };
const clock = (p,m) => hm(serveMin()-p.window+m);
function solve(){ const K={cooks:S.cooks,burners:S.burners,shelves:S.shelves}; P={optimal:Engine.plan(R,S.menu,K)}; M.slice(1).forEach(k=>P[k]=Engine.rule(R,S.menu,K,k)); }
function link(){ const h=new URLSearchParams({menu:S.menu.join(","),cooks:S.cooks,burners:S.burners,shelves:S.shelves,serve:S.serve,lang:S.lang}).toString().replace(/%2C/g,",").replace(/%3A/g,":"); try{history.replaceState(null,"","#"+h)}catch(e){} }
function gantt(p){
  const T=p.tasks,St=p.start,W=1040,X=92,PW=W-X-14,sc=PW/p.window,lh=34;
  const lanes=[]; const add=(attr,name,cnt)=>{const m=Engine.lanes(T,St,attr);for(let i=0;i<cnt;i++)lanes.push([cnt>1?`${name} ${i+1}`:name,Object.keys(m).filter(k=>m[k]===i).map(Number)]);};
  add("h",t.hands,S.cooks); add("b",t.burner,S.burners); add("o",t.oven,S.shelves);
  const rest=T.map((_,i)=>i).filter(i=>!T[i].h&&!T[i].b&&!T[i].o).sort((a,b)=>St[a]-St[b]),fr=[];
  rest.forEach(i=>{let j=fr.findIndex(f=>f[1]<=St[i]);if(j<0)j=fr.push([[],0])-1;fr[j][0].push(i);fr[j][1]=St[i]+T[i].dur;}); fr.forEach((f,i)=>lanes.push([i?"":t.rest,f[0]]));
  const Ht=lanes.length*lh+34; let g="";
  const st=p.window>200?30:p.window>100?20:10;
  for(let m=0;m<=p.window;m+=st){const x=X+m*sc;g+=`<line x1="${x}" x2="${x}" y1="4" y2="${Ht-26}" stroke="var(--grid)"/>`; if(p.window-m>st*.6||m===0)g+=`<text x="${x}" y="${Ht-8}" font-size="13" fill="var(--mut)" text-anchor="middle">${clock(p,m)}</text>`;}
  g+=`<line x1="${X+PW}" x2="${X+PW}" y1="4" y2="${Ht-26}" stroke="var(--gold)" stroke-width="2"/><text x="${X+PW+10}" y="${Ht-8}" font-size="13" font-weight="700" fill="var(--gold)" text-anchor="end">${S.serve}</text>`;
  lanes.forEach(([nm,ks],r)=>{const y=6+r*lh;g+=`<text x="${X-12}" y="${y+18}" font-size="14" fill="var(--soft)" text-anchor="end">${nm}</text>`;
    ks.forEach(i=>{const k=T[i],x=X+St[i]*sc,w=k.dur*sc-2;g+=`<rect data-i="${i}" tabindex="0" role="img" aria-label="${R[k.dish].name[S.lang]}: ${k.name[S.lang]}, ${clock(p,St[i])}, ${k.dur} ${t.min}" x="${x}" y="${y}" width="${Math.max(w,2)}" height="${lh-8}" rx="4" fill="${col(k.dish)}" fill-opacity="${k.h?1:.38}" stroke="${col(k.dish)}" stroke-width="${k.h?0:1.5}"/>`;});});
  return `<svg viewBox="0 0 ${W} ${Ht}">${g}</svg>`;
}
function draw(){
  t=L[S.lang]; html.lang=S.lang; html.dir=S.lang==="ar"?"rtl":"ltr"; document.title="Dinner Job Shop · "+t.title; link();
  document.querySelectorAll("[data-t]").forEach(e=>e.textContent=t[e.dataset.t]); $("#lang").value=S.lang; $("#serve").value=S.serve;
  const o=P.optimal,v=P[S.view]; $("#startat").textContent=clock(o,0);
  $("#chips").innerHTML=Object.keys(R).map(d=>{const on=S.menu.includes(d);return `<button class="chip" data-d="${d}" aria-pressed="${on}" ${!on&&S.menu.length>=5||on&&S.menu.length<=2?"disabled":""}><i ${on?`style="background:${col(d)};border-color:${col(d)}"`:""}></i>${R[d].name[S.lang]}</button>`}).join("");
  ["cooks","burners","shelves"].forEach(k=>$("#v-"+k).textContent=S[k]);
  const mx=Math.max(...M.map(k=>P[k].window));
  $("#cmp").innerHTML=M.map(k=>`<button data-m="${k}" class="${k==="optimal"?"opt":""}" aria-pressed="${S.view===k}"><span>${t[k]}</span><span class="track"><span class="bar" style="display:block;width:${P[k].window/mx*100}%"></span></span><span>${n(P[k].window)} ${t.min}<small>${t.cold(P[k].cold)}</small></span></button>`).join("");
  $("#g").innerHTML=gantt(v);
  $("#leg").innerHTML=S.menu.map(d=>`<span><i class="dot" style="background:${col(d)};border-color:${col(d)}"></i>${R[d].name[S.lang]}</span>`).join("");
  $("#steps").innerHTML=v.tasks.map((k,i)=>[k,v.start[i]]).sort((a,b)=>a[1]-b[1]||b[0].h-a[0].h).map(([k,s])=>`<tr><td>${n(clock(v,s))}</td><td>${k.name[S.lang]}<small><i class="dot" style="background:${col(k.dish)};border-color:${col(k.dish)}"></i>${R[k.dish].name[S.lang]} · ${k.h?t.hot:t.free}</small></td><td>${n(k.dur)} ${t.min}</td></tr>`).join("");
}
function change(){ solve(); draw(); }
$("#chips").onclick=(e)=>{const b=e.target.closest("[data-d]");if(!b)return;const d=b.dataset.d;S.menu=S.menu.includes(d)?S.menu.filter(x=>x!==d):[...S.menu,d];change();$(`[data-d="${d}"]`).focus();};
$("#set").onclick=(e)=>{const b=e.target.closest("[data-k]");if(!b)return;const hi={cooks:3,burners:4,shelves:3}[b.dataset.k];S[b.dataset.k]=Math.min(hi,Math.max(1,S[b.dataset.k]+ +b.dataset.v));change();};
$("#cmp").onclick=(e)=>{const b=e.target.closest("[data-m]");if(b){S.view=b.dataset.m;draw();$(`[data-m="${S.view}"]`).focus();}};
$("#serve").onchange=(e)=>{if(e.target.value){S.serve=e.target.value;draw();}};
$("#lang").onchange=(e)=>{S.lang=e.target.value;store.set("djs-lang",S.lang);draw();};
$("#theme").onclick=()=>{html.dataset.theme=html.dataset.theme==="dark"?"light":"dark";store.set("djs-theme",html.dataset.theme);};
$("#share").onclick=async()=>{try{await navigator.clipboard.writeText(location.href);$("#share").textContent=t.copied;setTimeout(()=>$("#share").textContent=t.share,1500);}catch(e){}};
const tip=$("#tip"),show=(e)=>{const r=e.target.closest("[data-i]");if(!r){tip.hidden=true;return;}const v=P[S.view],i=+r.dataset.i,k=v.tasks[i];tip.innerHTML=`<b>${k.name[S.lang]}</b><br>${R[k.dish].name[S.lang]}<br>${n(clock(v,v.start[i])+"–"+clock(v,v.start[i]+k.dur))}`;tip.hidden=false;const b=r.getBoundingClientRect();tip.style.left=Math.max(8,Math.min(innerWidth-268,b.left))+"px";tip.style.top=(b.bottom+8)+"px";};
$("#g").addEventListener("pointerover",show);$("#g").addEventListener("focusin",show);$("#g").addEventListener("click",show);$("#g").addEventListener("pointerleave",()=>tip.hidden=true);$("#g").addEventListener("focusout",()=>tip.hidden=true);addEventListener("scroll",()=>tip.hidden=true,true);
/* cook mode: a live clock over the plan. "+5" pushes every step that has not started yet. */
let C=null,wake=null,ac=null;
const beep=()=>{try{const o=ac.createOscillator(),g=ac.createGain();o.frequency.value=880;g.gain.setValueAtTime(.15,ac.currentTime);g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+.5);o.connect(g).connect(ac.destination);o.start();o.stop(ac.currentTime+.5);}catch(e){}};
async function lock(){try{wake=await navigator.wakeLock.request("screen");}catch(e){}}
function open_(speed){const p=P.optimal;C={speed,t0:Date.now(),T:p.tasks,St:p.start.slice(),D:p.tasks.map(k=>k.dur),seen:""};try{ac=ac||new (window.AudioContext||window.webkitAudioContext)();ac.resume();}catch(e){}$("#cook").hidden=false;document.body.style.overflow="hidden";if(speed===1)lock();$("#late").hidden=speed!==1;$("#close").focus();tick();C.id=setInterval(tick,speed===1?500:100);}
function close_(){clearInterval(C.id);C=null;$("#cook").hidden=true;document.body.style.overflow="";try{wake&&wake.release()}catch(e){}wake=null;}
const mmss=(m)=>{const s=Math.max(0,Math.ceil(m*60));return Math.floor(s/60)+":"+String(s%60).padStart(2,"0");};
function tick(){const m=(Date.now()-C.t0)/60000*C.speed,end=Math.max(...C.St.map((s,i)=>s+C.D[i])),ix=C.T.map((_,i)=>i);
  const on=ix.filter(i=>C.St[i]<=m&&m<C.St[i]+C.D[i]).sort((a,b)=>C.T[b].h-C.T[a].h||C.St[a]-C.St[b]),nx=ix.filter(i=>C.St[i]>m).sort((a,b)=>C.St[a]-C.St[b]).slice(0,4);
  const key=on.join();if(key!==C.seen){if(C.seen!=="")beep();C.seen=key;}
  $("#left").textContent=mmss(end-m);
  const d=(k)=>`<small><i class="dot" style="background:${col(k.dish)};border-color:${col(k.dish)}"></i>${R[k.dish].name[S.lang]} · ${k.h?t.hot:t.free}</small>`;
  $("#now").innerHTML=m>=end?`<div class="task"><b>${t.done}</b></div>`:on.length?on.map(i=>`<div class="task ${C.T[i].h?"hand":""}"><b>${C.T[i].name[S.lang]}</b>${n(mmss(C.St[i]+C.D[i]-m))}${d(C.T[i])}</div>`).join(""):`<div class="task"><b>${t.nothing}</b></div>`;
  $("#nx").innerHTML=nx.map(i=>`<li>${n(mmss(C.St[i]-m))} &nbsp;${C.T[i].name[S.lang]} · ${R[C.T[i].dish].name[S.lang]}</li>`).join("");
  if(m>=end)clearInterval(C.id);}
$("#go").onclick=()=>open_(1);$("#demo").onclick=()=>open_(60);$("#close").onclick=close_;
$("#late").onclick=()=>{const m=(Date.now()-C.t0)/60000;C.T.forEach((k,i)=>{if(C.St[i]>m)C.St[i]+=5;else if(C.St[i]+C.D[i]>m&&k.h)C.D[i]+=5;});
  C.T.forEach((k,i)=>{if(k.nowait&&C.St[i]>m)C.St[i]=C.St[k.after]+C.D[k.after];});tick();};
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&C)close_();});
document.addEventListener("visibilitychange",()=>{if(C&&C.speed===1&&document.visibilityState==="visible")lock();});
change();
