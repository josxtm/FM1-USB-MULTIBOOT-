"use strict";
const $=id=>document.getElementById(id);
const all=s=>Array.from(document.querySelectorAll(s));
const names={internal:"Zero W",minilab:"MiniLab 3",fm1_a:"FM-1 A",fm1_b:"FM-1 B"};
const defaults={minilab:[50,15],router:[50,46],fm1_a:[23,82],fm1_b:[77,82]};
function stored(key,fallback){try{return JSON.parse(localStorage.getItem("fm1link."+key))??fallback}catch{return fallback}}
function save(key,value){try{localStorage.setItem("fm1link."+key,JSON.stringify(value))}catch{}}
let positions=stored("positions",defaults);
if(!positions||Object.keys(defaults).some(k=>!Array.isArray(positions[k])||positions[k].length!==2||positions[k].some(x=>!Number.isFinite(x)||x<0||x>100)))positions=structuredClone(defaults);
let colors=stored("colors",["#81d9ba","#71a7e8"]);
if(!Array.isArray(colors)||colors.length!==2||colors.some(x=>!/^#[0-9a-f]{6}$/i.test(x)))colors=["#81d9ba","#71a7e8"];
let token="",state=null,busy=false,generation=0,dirty=false;
function notice(message){$("notice").textContent=message}
function tab(id){all(".view").forEach(e=>e.hidden=e.id!==id);all("[data-tab]").forEach(e=>e.setAttribute("aria-selected",String(e.dataset.tab===id)));if(id==="nodes")drawGraph()}
all("[data-tab]").forEach(b=>b.onclick=()=>tab(b.dataset.tab));
document.body.classList.toggle("light",stored("light",false)===true);
$("theme").onclick=()=>save("light",document.body.classList.toggle("light"));
$("full").onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();else notice("Este navegador no permite pantalla completa; usa Añadir a inicio si está disponible.")}catch{notice("Pantalla completa no disponible.")}};
function valid(s){return s&&typeof s.running==="boolean"&&Object.hasOwn(names,s.master)&&(s.bpm===null||Number.isFinite(s.bpm))&&Array.isArray(s.routes)&&Array.isArray(s.recent)&&["received","sent","skipped_clock_ticks"].every(k=>Number.isSafeInteger(s[k])&&s[k]>=0)}
function render(){
  const live=state!==null, internal=live&&state.master==="internal", enabled=internal&&!busy;
  $("connection").textContent=live?"Sesión activa":"Sin sesión";
  $("master").textContent=live?names[state.master]:"—";
  $("tempo").textContent=live&&state.bpm!==null?String(Math.round(state.bpm*10)/10):"—";
  $("transport").textContent=live?(state.running?"RUNNING":"STOPPED"):"SIN DATOS";
  if(live&&state.bpm!==null&&!dirty)$("bpm").value=state.bpm;
  $("bpm").disabled=!enabled;
  all("[data-delta], [data-preset], #apply-bpm").forEach(b=>b.disabled=!enabled);
  all("[data-action]").forEach(b=>{const a=b.dataset.action;b.disabled=busy||!live||(a!=="panic"&&(!internal||(a==="stop"?!state.running:state.running)))});
  $("export").disabled=!internal||busy;
  for(const [role,id] of [["minilab","keys-state"],["fm1_a","a-state"],["fm1_b","b-state"]]){
    const routes=live?state.routes.filter(r=>r.destination===role||r.source===role):[];
    $(id).textContent=live?(routes.length?routes.length+" ruta(s) activa(s)":"Sin ruta musical"):"Sin datos";
  }
  $("route-rows").replaceChildren();
  if(!live){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=6;td.textContent="Sin sesión disponible";tr.append(td);$("route-rows").append(tr)}
  else for(const r of state.routes){
    const tr=document.createElement("tr");
    const kinds=(r.kinds||[]).map(k=>({128:"Off",144:"On",160:"Poly",176:"CC",192:"PC",208:"Pressure",224:"Bend"})[k]||String(k)).join(", ");
    for(const v of [names[r.source]||r.source,names[r.destination]||r.destination,r.input_channel,r.output_channel,kinds,(r.cc_allow||[]).join(", ")||"Bloqueados"]){const td=document.createElement("td");td.textContent=String(v);tr.append(td)}
    $("route-rows").append(tr);
  }
  for(const [id,key] of [["received","received"],["sent","sent"],["skipped","skipped_clock_ticks"]])$(id).textContent=live?state[key]:"—";
  $("events").textContent=live?state.recent.map(e=>e.seq+" "+(e.direction==="in"?"IN ":"OUT")+" "+(names[e.role]||e.role)+" · "+e.bytes.map(x=>x.toString(16).padStart(2,"0").toUpperCase()).join(" ")).join("\n")||"Sin eventos recientes":"Sin datos";
  drawGraph();
}
async function api(action=null){
  if(!token||busy)return;
  const g=generation;
  busy=true;render();
  try{
    const options={headers:{"Authorization":"Bearer "+token},cache:"no-store",signal:AbortSignal.timeout(4000)};
    if(action){options.method="POST";options.headers["Content-Type"]="application/json";options.body=JSON.stringify(action)}
    const res=await fetch(action?"/api/command":"/api/status",options);
    const data=await res.json();
    if(g!==generation)return;
    if(!res.ok||!data.ok||!valid(data.state))throw Error(data.error||"Respuesta no válida");
    state=data.state;
    if(action?.action==="bpm")dirty=false;
    notice("Sesión conectada · Estado confirmado por el servicio");
  }catch(e){if(g===generation){state=null;notice("Sin confirmación del servicio. "+(action?"Consulta el estado antes de repetir. ":"")+e.message)}}
  finally{busy=false;render()}
}
$("connect").onclick=()=>{generation++;token=$("token").value.trim();$("token").value="";state=null;if(!token){notice("Introduce la clave local.");render();return}if(!busy)api()};
$("disconnect").onclick=()=>{generation++;token="";state=null;notice("Interfaz desconectada; el motor puede seguir funcionando.");render()};
all("[data-action]").forEach(b=>b.onclick=()=>api({action:b.dataset.action}));
$("bpm").oninput=()=>{dirty=true};
all("[data-delta]").forEach(b=>b.onclick=()=>{dirty=true;$("bpm").value=Math.max(40,Math.min(240,(Number($("bpm").value)||125)+Number(b.dataset.delta)))});
$("apply-bpm").onclick=()=>{const bpm=Number($("bpm").value);if(!Number.isFinite(bpm)||bpm<40||bpm>240){notice("BPM debe estar entre 40 y 240.");return}api({action:"bpm",bpm})};
all("[data-preset]").forEach(b=>b.onclick=()=>api({action:"bpm",bpm:Number(b.dataset.preset)}));
$("export").onclick=()=>{if(!state||state.bpm===null)return;const data={master:state.master,bpm:state.bpm,routes:state.routes};const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="fm1-link-profile.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
function drawGraph(){
  all("[data-node]").forEach(n=>{const [x,y]=positions[n.dataset.node];n.style.left=x+"%";n.style.top=y+"%"});
  const svg=$("cables");svg.replaceChildren();
  const ns="http://www.w3.org/2000/svg";
  function cable(a,b,color){const line=document.createElementNS(ns,"line");const [x,y]=positions[a],[u,v]=positions[b];for(const [k,val] of Object.entries({x1:x*10,y1:y*6,x2:u*10,y2:v*6,stroke:color,"stroke-width":4,"vector-effect":"non-scaling-stroke","stroke-linecap":"round"}))line.setAttribute(k,val);svg.append(line)}
  if(state){if(state.routes.some(r=>r.source==="minilab"))cable("minilab","router","#9caeaa");for(const [i,role] of ["fm1_a","fm1_b"].entries())if(state.routes.some(r=>r.destination===role))cable("router",role,colors[i])}
}
for(const n of all("[data-node]")){
  function move(x,y){const rect=$("graph").getBoundingClientRect();const mx=Math.min(48,50*n.offsetWidth/rect.width+1),my=Math.min(48,50*n.offsetHeight/rect.height+1);positions[n.dataset.node]=[Math.min(100-mx,Math.max(mx,x)),Math.min(100-my,Math.max(my,y))];drawGraph()}
  n.onpointerdown=e=>{n.setPointerCapture(e.pointerId)};
  n.onpointermove=e=>{if(n.hasPointerCapture(e.pointerId)){const r=$("graph").getBoundingClientRect();move((e.clientX-r.left)*100/r.width,(e.clientY-r.top)*100/r.height)}};
  n.onpointerup=n.onpointercancel=()=>save("positions",positions);
  n.onkeydown=e=>{const d={ArrowLeft:[-2,0],ArrowRight:[2,0],ArrowUp:[0,-2],ArrowDown:[0,2]}[e.key];if(d){e.preventDefault();const p=positions[n.dataset.node];move(p[0]+d[0],p[1]+d[1]);save("positions",positions)}};
}
$("reset-nodes").onclick=()=>{positions=JSON.parse(JSON.stringify(defaults));save("positions",positions);drawGraph()};
for(const [i,id] of ["color-a","color-b"].entries()){$(id).value=colors[i];$(id).oninput=()=>{colors[i]=$(id).value;save("colors",colors);drawGraph()}}
render();setInterval(()=>{if(token&&!busy)api()},1000);
