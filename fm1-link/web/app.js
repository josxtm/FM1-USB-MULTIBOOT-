"use strict";
const $=id=>document.getElementById(id);
const all=s=>Array.from(document.querySelectorAll(s));
const names={internal:"Zero W",minilab:"MiniLab 3",fm1_a:"FM-1 A",fm1_b:"FM-1 B"};
const defaults={minilab:[50,15],router:[50,46],fm1_a:[23,82],fm1_b:[77,82]};
function stored(key,fallback){try{return JSON.parse(localStorage.getItem("fm1link."+key))??fallback}catch{return fallback}}
function save(key,value){try{localStorage.setItem("fm1link."+key,JSON.stringify(value))}catch{}}
const clone=value=>JSON.parse(JSON.stringify(value));
let positions=stored("positions",clone(defaults));
if(!positions||Object.keys(defaults).some(k=>!Array.isArray(positions[k])||positions[k].length!==2||positions[k].some(x=>!Number.isFinite(x)||x<0||x>100)))positions=clone(defaults);
let colors=stored("colors",["#81d9ba","#71a7e8"]);
if(!Array.isArray(colors)||colors.length!==2||colors.some(x=>!/^#[0-9a-f]{6}$/i.test(x)))colors=["#81d9ba","#71a7e8"];
let token="",state=null,busy=false,generation=0,dirty=false,rebindCap=false,confirmedAt=null;
function notice(message){$("notice").textContent=message}
function tab(id){all(".view").forEach(e=>e.hidden=e.id!==id);all("[data-tab]").forEach(e=>e.setAttribute("aria-selected",String(e.dataset.tab===id)));if(id==="nodes")drawGraph()}
all("[data-tab]").forEach(b=>b.onclick=()=>tab(b.dataset.tab));
document.body.classList.toggle("light",stored("light",false)===true);
$("theme").onclick=()=>save("light",document.body.classList.toggle("light"));
$("full").onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();else notice("Este navegador no permite pantalla completa; usa Añadir a inicio si está disponible.")}catch{notice("Pantalla completa no disponible.")}};
function valid(s){return s&&typeof s.running==="boolean"&&Object.prototype.hasOwnProperty.call(names,s.master)&&(s.bpm===null||Number.isFinite(s.bpm))&&Array.isArray(s.routes)&&Array.isArray(s.recent)&&["received","sent","skipped_clock_ticks"].every(k=>Number.isSafeInteger(s[k])&&s[k]>=0)}
// Generated projection of CORE v1.0.0; catalogue SHA-256 d9e08c1ff738dbce5a01c3ca750c952b1ad718483b292dd8dd468b33b669f424.
const HARMONIC_CHORDS=[["Mayor",145],["Menor",137],["Disminuido",73],["Aumentado",273],["Quinta de potencia",129],["Mayor con quinta disminuida",81],["Suspendido de segunda",133],["Suspendido de cuarta",161],["Suspendido de segunda y cuarta",165],["Suspendido con séptima",1185],["Séptima suspendida de segunda",1157],["Novena suspendida",1189],["Trecena suspendida",1701],["Séptima mayor suspendida",2209],["Suspendido con sexta",673],["Mayor con sexta",657],["Menor con sexta",649],["Mayor seis-nueve",661],["Menor seis-nueve",653],["Mayor con novena añadida",149],["Menor con novena añadida",141],["Mayor con segunda añadida",149],["Menor con segunda añadida",141],["Mayor con cuarta añadida",177],["Menor con cuarta añadida",169],["Mayor con oncena añadida",177],["Menor con oncena añadida",169],["Mayor con oncena aumentada añadida",209],["Mayor con trecena añadida",657],["Menor con trecena añadida",649],["Aumentado con novena añadida",277],["Séptima mayor",2193],["Séptima menor",1161],["Séptima dominante",1169],["Séptima disminuida",585],["Semidisminuido",1097],["Menor con séptima mayor",2185],["Aumentado con séptima mayor",2321],["Mayor séptima con quinta disminuida",2129],["Dominante con quinta aumentada",1297],["Dominante con quinta disminuida",1105],["Menor séptima con quinta aumentada",1289],["Novena mayor",2197],["Novena menor",1165],["Novena dominante",1173],["Menor novena con séptima mayor",2189],["Semidisminuido con novena",1101],["Mayor novena con quinta aumentada",2325],["Dominante novena con quinta aumentada",1301],["Dominante novena con quinta disminuida",1109],["Oncena mayor",2229],["Oncena menor",1197],["Oncena dominante",1205],["Oncena menor con séptima mayor",2221],["Mayor con oncena aumentada",2257],["Mayor novena con oncena aumentada",2261],["Dominante novena con oncena aumentada",1237],["Menor séptima con oncena añadida",1193],["Trecena mayor",2741],["Trecena menor",1709],["Trecena dominante",1717],["Menor trecena con séptima mayor",2733],["Trecena mayor con oncena aumentada",2773],["Trecena dominante con oncena aumentada",1749],["Menor séptima con trecena añadida",1673],["Dominante con trecena añadida",1681],["Dominante con novena menor",1171],["Dominante con novena aumentada",1177],["Dominante con oncena aumentada",1233],["Dominante con trecena menor",1425],["Dominante quinta aumentada y novena menor",1299],["Dominante quinta aumentada y novena aumentada",1305],["Dominante quinta disminuida y novena menor",1107],["Dominante quinta disminuida y novena aumentada",1113],["Dominante novena menor y oncena aumentada",1235],["Dominante novena aumentada y oncena aumentada",1241],["Dominante novena menor y trecena menor",1427],["Dominante novena aumentada y trecena menor",1433],["Dominante con ambas novenas",1179],["Trecena dominante con novena menor",1683],["Trecena dominante con novena aumentada",1689],["Trecena dominante con novena menor y oncena aumentada",1747],["Dominante alterado (ejemplo)",1307],["Cuartal de tres notas",1057],["Cuartal de cuatro notas",1065],["Quintal de tres notas",133],["Quintal de cuatro notas",645],["Clúster cromático",7],["Clúster diatónico",21]];
const HARMONIC_NAMES=["C","C♯/D♭","D","D♯/E♭","E","F","F♯/G♭","G","G♯/A♭","A","A♯/B♭","B"];
function harmonicResult(notes){
  if(!Array.isArray(notes)||notes.length>128||notes.some(n=>!Number.isInteger(n)||n<0||n>127)||new Set(notes).size!==notes.length)return null;
  const pcs=[...new Set(notes.map(n=>n%12))].sort((a,b)=>a-b), bass=notes.length?Math.min(...notes)%12:null;
  const mask=pcs.reduce((m,p)=>m|(1<<p),0), candidates=[];
  if(pcs.length>=3)HARMONIC_CHORDS.forEach(([name,pattern],i)=>{
    for(let root=0;root<12;root++)if((((pattern<<root)|(pattern>>>(12-root)))&4095)===mask)
      candidates.push({id:"chord-"+String(i+1).padStart(3,"0"),name,root,bass});
  });
  return {pcs,bass,candidates};
}
function harmonicView(s,ch){
  if(!s||s.recovery_state!=="ready"||s.harmony?.scope!=="observed_minilab_keys_not_audio"||s.harmony?.baseline!=="operator_assumed"||!Array.isArray(s.harmony.channels)||s.harmony.channels.length!==16)return {reason:"Sin observación disponible",result:null};
  const row=s.harmony.channels[ch-1];
  if(row?.channel!==ch||row.valid!==true)return {reason:"Observación no fiable · nueva sesión requerida",result:null};
  const result=harmonicResult(row.notes);
  return {reason:result?null:"Datos no válidos",result};
}
function renderHarmony(s){
  const channel=Number($("harmony-channel").value), view=harmonicView(s,channel), r=view.result;
  $("harmony-status").textContent=view.reason|| (r.pcs.length<3?"Toca al menos 3 clases de nota":r.candidates.length?`${r.candidates.length} candidato(s) exacto(s)`:"Sin coincidencia exacta");
  $("harmony-bass").textContent=r&&r.bass!==null?HARMONIC_NAMES[r.bass]:"—";
  for(const key of all("[data-pc]"))key.classList.toggle("active",!!r&&r.pcs.includes(Number(key.dataset.pc)));
  const out=$("harmony-candidates");out.replaceChildren();
  if(r)for(const c of r.candidates){const li=document.createElement("li");li.textContent=HARMONIC_NAMES[c.root]+" · "+c.name+(c.bass!==c.root?" / bajo "+HARMONIC_NAMES[c.bass]:"");out.append(li)}
}

function currentHarmony(){return state&&confirmedAt!==null&&Date.now()-confirmedAt>=0&&Date.now()-confirmedAt<=5000?state:null}
$("harmony-channel").onchange=()=>renderHarmony(currentHarmony());
function render(){
  $("rebind").hidden=$("rebind-help").hidden=!rebindCap;
  $("rebind").disabled=!token||!state||busy||draftBusy||state.running||state.held_notes!==0||state.held_pedals!==0||!["ready","waiting","disarmed","maintenance"].includes(state.recovery_state);
  const phase=state?.recovery_state, ready=!phase||phase==="ready";
  const live=state!==null&&ready, internal=live&&state.master==="internal", enabled=internal&&!busy;
  $("recovery-panel").hidden=!phase||phase==="ready";
  $("recovery-reason").textContent=phase==="waiting"?"Esperando USB: "+(state.recovery_reason||""):phase==="disarmed"?"USB verificado. Detén los secuenciadores, suelta teclas y pedales. Rearma antes de tocar.":phase==="maintenance"?"MIDI desconectado. Consulta Ajustes para completar la reasignación.":"";
  $("arm").disabled=busy||draftBusy||phase!=="disarmed"||state.held_notes!==0||state.held_pedals!==0;
  $("connection").textContent=live?"Sesión activa":phase==="waiting"?"Esperando USB":phase==="disarmed"?"Rearme requerido":phase==="maintenance"?"Mantenimiento":"Sin sesión";
  $("master").textContent=live?names[state.master]:"—";
  $("tempo").textContent=live&&state.bpm!==null?String(Math.round(state.bpm*10)/10):"—";
  $("transport").textContent=live?(state.running?"RUNNING":"STOPPED"):phase==="disarmed"?"REARME":phase==="waiting"?"ESPERANDO USB":phase==="maintenance"?"MANTENIMIENTO":"SIN DATOS";
  if(live&&state.bpm!==null&&!dirty)$("bpm").value=state.bpm;
  $("bpm").disabled=!enabled;
  all("[data-delta], [data-preset], #apply-bpm").forEach(b=>b.disabled=!enabled);
  all("[data-action]").forEach(b=>{const a=b.dataset.action;b.disabled=busy||!live||(a!=="panic"&&(!internal||(a==="stop"?!state.running:state.running)))});
  $("export").disabled=!internal||busy;
  $("copy-active").disabled=!live||state.bpm===null||busy;
  $("load-draft").disabled=$("stage-draft").disabled=!token||busy||draftBusy;
  $("activate-draft").disabled=!internal||busy||draftBusy||state.running||state.held_notes!==0||state.held_pedals!==0||!Number.isInteger(state.profile_revision);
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
  renderHarmony(currentHarmony());
  $("export-diagnostics").disabled=!state||!token||busy||draftBusy||confirmedAt===null;
  const t=state?.clock_timing,w=state?.worker_diagnostics,m=w?.route_monitor;
  const ms=v=>Number.isFinite(v)?(v/1e6).toFixed(3)+" ms":"—";
  const pct=v=>Number.isFinite(v)?v.toFixed(2)+" %":"—";
  $("timing-diagnostics").textContent=state?[`Pulsos medidos: ${t?.samples??"—"}`,`Retraso P95: ${ms(t?.p95_lateness_upper_ns)}`,`Error de intervalo P95: ${ms(t?.p95_interval_error_upper_ns)}`,`CPU media del worker: ${pct(w?.cpu_average_percent)}`,`Pico RSS: ${Number.isFinite(w?.peak_rss_kib)?(w.peak_rss_kib/1024).toFixed(1)+" MiB":"—"}`,`Última comprobación ALSA: ${ms(m?.last_duration_ns)}`,`Comprobaciones ALSA correctas: ${m?.successful_samples??"—"}`].join("\n"):"Sin datos";
  drawGraph();
}
async function api(action=null){
  if(!token||busy)return;
  const g=generation;
  busy=true;render();
  const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),4000);
  try{
    const options={headers:{"Authorization":"Bearer "+token},cache:"no-store",signal:controller.signal};
    if(action){options.method="POST";options.headers["Content-Type"]="application/json";options.body=JSON.stringify(action)}
    const res=await fetch(action?"/api/command":"/api/status",options);
    const data=await res.json();
    if(g!==generation)return;
    if(!res.ok||!data.ok||!valid(data.state))throw Error(data.error||"Respuesta no válida");
    state=data.state;confirmedAt=Date.now();
    if(action?.action==="bpm"||action?.action==="apply_profile")dirty=false;
    if(action?.action==="apply_profile")draftNotice("Perfil aplicado a la sesión. Transporte detenido; no persistido como perfil de arranque.");
    if(action?.action!=="apply_profile")notice(state.recovery_state&&state.recovery_state!=="ready"?"Recuperación USB · "+state.recovery_state:"Sesión conectada · Estado confirmado por el servicio");
  }catch(e){if(g===generation){state=null;const msg="Sin confirmación del servicio. "+(action?"Consulta el estado antes de repetir. ":"")+e.message;if(action?.action==="apply_profile")draftNotice(msg);else notice(msg)}}
  finally{clearTimeout(timer);busy=false;render()}
}
$("connect").onclick=()=>{rebindCap=false;generation++;token=$("token").value.trim();$("token").value="";state=null;if(!token){notice("Introduce la clave local.");render();return}if(!busy)api();loadCapabilities()};
$("disconnect").onclick=()=>{rebindCap=false;generation++;token="";state=null;notice("Interfaz desconectada; el motor puede seguir funcionando.");render()};
all("[data-action]").forEach(b=>b.onclick=()=>api({action:b.dataset.action}));
$("arm").onclick=()=>{if(state?.recovery_state==="disarmed"&&confirm("¿Rearmar MIDI? Detén los secuenciadores, libera teclas y pedales y centra el pitch bend. No inicia el reloj."))api({action:"arm",expected_revision:state.profile_revision})};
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
  if(state&&(!state.recovery_state||state.recovery_state==="ready")){if(state.routes.some(r=>r.source==="minilab"))cable("minilab","router","#9caeaa");for(const [i,role] of ["fm1_a","fm1_b"].entries())if(state.routes.some(r=>r.destination===role))cable("router",role,colors[i])}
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

let draftBusy=false;
const midiKinds=[[128,"Note Off"],[144,"Note On"],[160,"Poly pressure"],[176,"CC"],[192,"Program"],[208,"Pressure"],[224,"Pitch Bend"]];
function newRoute(destination="fm1_a"){return {source:"minilab",destination,input_channel:destination==="fm1_a"?1:2,output_channel:1,kinds:[128,144,176,224],cc_allow:[]}}
let draft={master:"internal",bpm:125,routes:[newRoute(),newRoute("fm1_b")]};
let library=stored("profiles",[]);
if(!Array.isArray(library))library=[];
library=library.filter(x=>x&&typeof x.name==="string"&&x.name.length<=64&&x.profile).slice(0,40);
function normalize(p){
  if(!p||Object.keys(p).sort().join()!=="bpm,master,routes"||!["internal","minilab","fm1_a","fm1_b"].includes(p.master)||typeof p.bpm!=="number"||!Number.isFinite(p.bpm)||p.bpm<40||p.bpm>240||!Array.isArray(p.routes)||p.routes.length>32)throw Error("Perfil inválido: comprueba maestro, BPM y rutas.");
  const ins=new Set(),outs=new Set();
  for(const r of p.routes){
    if(!r||Object.keys(r).sort().join()!=="cc_allow,destination,input_channel,kinds,output_channel,source"||r.source!=="minilab"||!["fm1_a","fm1_b"].includes(r.destination)||![r.input_channel,r.output_channel].every(n=>Number.isInteger(n)&&n>=1&&n<=16)||!Array.isArray(r.kinds)||!Array.isArray(r.cc_allow)||r.kinds.some(k=>!midiKinds.some(m=>m[0]===k))||r.cc_allow.some(n=>!Number.isInteger(n)||n<0||n>119)||new Set(r.kinds).size!==r.kinds.length||new Set(r.cc_allow).size!==r.cc_allow.length||r.kinds.includes(128)!==r.kinds.includes(144))throw Error("Ruta inválida. Note On y Off deben ir juntos; CC 0–119.");
    const a=r.destination+":"+r.input_channel,b=r.destination+":"+r.output_channel;
    if(ins.has(a)||outs.has(b))throw Error("Conflicto de canales en "+names[r.destination]);
    ins.add(a);outs.add(b);
  }
  if(JSON.stringify(p,null,2).length+1>16384)throw Error("Perfil demasiado grande");
  return clone(p);
}
function draftNotice(t){$("draft-status").textContent=t;notice(t)}
function getDraft(){
  draft.master=$("draft-master").value;draft.bpm=Number($("draft-bpm").value);
  return normalize(draft);
}
function controlField(label,element){const l=document.createElement("label");l.append(document.createTextNode(label),element);return l}
function selectField(options,value,change){const el=document.createElement("select");for(const [v,t] of options){const o=document.createElement("option");o.value=v;o.textContent=t;el.append(o)}el.value=value;el.onchange=()=>change(el.value);return el}
function redrawDraft(){
  $("draft-master").value=draft.master;$("draft-bpm").value=draft.bpm;
  const root=$("draft-routes");root.replaceChildren();
  draft.routes.forEach((r,i)=>{
    const row=document.createElement("div");row.className="route-editor";
    const title=document.createElement("h3");title.textContent="Ruta "+(i+1)+" · MiniLab 3";row.append(title);
    const fields=document.createElement("div");fields.className="editor-head";
    fields.append(controlField("Destino",selectField([["fm1_a","FM-1 A"],["fm1_b","FM-1 B"]],r.destination,v=>r.destination=v)));
    const channels=Array.from({length:16},(_,i)=>[i+1,"CH "+(i+1)]);
    fields.append(controlField("Entrada",selectField(channels,r.input_channel,v=>r.input_channel=Number(v))),controlField("Salida",selectField(channels,r.output_channel,v=>r.output_channel=Number(v))));
    const remove=document.createElement("button");remove.textContent="Eliminar ruta";remove.onclick=()=>{draft.routes.splice(i,1);redrawDraft()};fields.append(remove);row.append(fields);
    const types=document.createElement("div");types.className="kind-list";
    for(const [kind,name] of midiKinds){const cb=document.createElement("input");cb.type="checkbox";cb.checked=r.kinds.includes(kind);cb.onchange=()=>{const group=kind===128||kind===144?[128,144]:[kind];r.kinds=r.kinds.filter(k=>!group.includes(k));if(cb.checked)r.kinds.push(...group);redrawDraft()};types.append(controlField(name,cb))}
    row.append(types);
    const cc=document.createElement("input");cc.type="text";cc.placeholder="74, 71";cc.value=r.cc_allow.join(", ");cc.oninput=()=>{const raw=cc.value.trim();r.cc_allow=raw?raw.split(",").map(x=>/^\s*\d+\s*$/.test(x)?Number(x):NaN):[]};
    row.append(controlField("CC permitidos (separados por coma; vacío = bloqueados)",cc));root.append(row);
  });
}
$("draft-master").onchange=()=>draft.master=$("draft-master").value;
$("draft-bpm").oninput=()=>draft.bpm=Number($("draft-bpm").value);
$("add-route").onclick=()=>{if(draft.routes.length>=32)return draftNotice("Máximo 32 rutas.");draft.routes.push(newRoute());redrawDraft()};
$("copy-active").onclick=()=>{if(state&&state.bpm!==null){draft=clone({master:state.master,bpm:state.bpm,routes:state.routes});redrawDraft();draftNotice("Sesión copiada al borrador; no aplicada.")}};
function showLibrary(){
  $("profile-list").replaceChildren();
  for(const item of library){const o=document.createElement("option");o.value=item.name;o.textContent=item.name;$("profile-list").append(o)}
  $("load-profile").disabled=$("delete-profile").disabled=!library.length;
}
function persistLibrary(next){localStorage.setItem("fm1link.profiles",JSON.stringify(next));library=next;showLibrary()}
$("save-profile").onclick=()=>{try{const name=$("profile-name").value.trim();if(!name||name.length>64)throw Error("Introduce un nombre de hasta 64 caracteres.");const profile=getDraft();const next=library.filter(x=>x.name!==name);if(next.length>=40)throw Error("Máximo 40 perfiles.");if(library.some(x=>x.name===name)&&!confirm("¿Sustituir el perfil guardado "+name+"?"))return;next.push({name,profile});persistLibrary(next);$("profile-list").value=name;draftNotice("Perfil guardado en este navegador; no aplicado.")}catch(e){draftNotice(e.message)}};
$("load-profile").onclick=()=>{try{const item=library.find(x=>x.name===$("profile-list").value);if(!item)return;draft=normalize(item.profile);redrawDraft();tab("matrix");draftNotice("Perfil abierto en el editor.")}catch(e){draftNotice(e.message)}};
$("delete-profile").onclick=()=>{try{const name=$("profile-list").value;if(confirm("¿Eliminar "+name+" del navegador?"))persistLibrary(library.filter(x=>x.name!==name))}catch(e){draftNotice(e.message)}};
$("export-draft").onclick=()=>{try{const profile=getDraft(),url=URL.createObjectURL(new Blob([JSON.stringify(profile,null,2)],{type:"application/json"})),a=document.createElement("a");a.href=url;a.download="fm1-link-draft.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}catch(e){draftNotice(e.message)}};
$("import-profile").onchange=async e=>{try{const file=e.target.files[0];if(!file)return;if(file.size>16384)throw Error("Archivo demasiado grande.");draft=normalize(JSON.parse(await file.text()));redrawDraft();tab("matrix");draftNotice("Perfil importado; no aplicado.")}catch(err){draftNotice(err.message)}finally{e.target.value=""}};
async function serverDraft(write){
  if(!token||draftBusy||busy)return;
  const g=generation;draftBusy=true;render();
  const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),4000);
  try{const options={headers:{Authorization:"Bearer "+token},cache:"no-store",signal:controller.signal};if(write){options.method="POST";options.headers["Content-Type"]="application/json";options.body=JSON.stringify(getDraft())}const res=await fetch("/api/draft",options),data=await res.json();if(g!==generation)return;if(!res.ok||!data.ok)throw Error(data.error||"Borrador no disponible");if(!data.profile){draftNotice("No hay borrador en Zero W.");return}if(!write){draft=normalize(data.profile);redrawDraft()}draftNotice(write?"Borrador guardado en Zero W. Requiere rearme manual; no aplicado.":"Borrador recuperado. No aplicado.")}catch(e){if(g===generation)draftNotice(e.message)}finally{clearTimeout(timer);draftBusy=false;render()}
}
$("activate-draft").onclick=()=>{
  try{
    if(!state||state.running||state.master!=="internal")throw Error("Detén el reloj interno.");
    const profile=getDraft();
    if(profile.master!==state.master)throw Error("Cambiar maestro requiere rearme manual.");
    if(!confirm("¿Aplicar este perfil a la sesión detenida? Suelta las teclas y pedales. No inicia reproducción."))return;
    api({action:"apply_profile",profile,expected_revision:state.profile_revision});
  }catch(e){draftNotice(e.message)}
};
$("stage-draft").onclick=()=>serverDraft(true);
$("load-draft").onclick=()=>serverDraft(false);
redrawDraft();showLibrary();render();setInterval(()=>{if(!currentHarmony())renderHarmony(null);if(token&&!busy&&!draftBusy)api()},1000);


async function loadCapabilities(){
  const g=generation;
  try{
    const res=await fetch("/api/capabilities",{headers:{Authorization:"Bearer "+token},cache:"no-store"});
    const data=await res.json();
    if(g===generation){rebindCap=res.ok&&data.ok&&data.reassignment===true;render()}
  }catch(e){if(g===generation){rebindCap=false;render()}}
}
$("rebind").onclick=async()=>{
  if($("rebind").disabled||!confirm("¿Reasignar instrumentos? Detén también los secuenciadores físicos y suelta teclas y pedales. MIDI se desconectará; no habrá reproducción automática."))return;
  const g=generation,rev=state.profile_revision;
  busy=true;render();
  try{
    const res=await fetch("/api/rebind",{method:"POST",headers:{Authorization:"Bearer "+token,"Content-Type":"application/json"},body:JSON.stringify({expected_revision:rev})});
    const data=await res.json();
    if(g!==generation)return;
    if(!res.ok||!data.ok||!data.reassignment)throw Error(data.error||"Reasignación no confirmada");
    state=null;token="";generation++;rebindCap=false;
    notice("MIDI desconectado. Recarga para asignar instrumentos o cancelar.");
  }catch(e){if(g===generation)notice(e.message+" · Comprueba el estado antes de continuar.")}
  finally{busy=false;render()}
};

function diagnosticSnapshot(s,at,now){
  if(!s||!Number.isFinite(at)||now-at>5000||now<at)throw Error("Estado no reciente. Actualiza la conexión.");
  const number=v=>typeof v==="number"&&Number.isFinite(v)&&v>=0?v:null;
  const pick=(obj,keys)=>Object.fromEntries(keys.map(k=>[k,number(obj?.[k])]));
  return {
    schema:1,scope:"software_diagnostics_snapshot_not_physical_certification",
    captured_at_tablet:new Date(now).toISOString(),
    confirmed_at_tablet:new Date(at).toISOString(),
    age_ms:now-at,
    recovery_state:["ready","waiting","disarmed","maintenance"].includes(s.recovery_state)?s.recovery_state:null,
    running:typeof s.running==="boolean"?s.running:null,
    master:["internal","minilab","fm1_a","fm1_b"].includes(s.master)?s.master:null,
    ...pick(s,["bpm","received","sent","skipped_clock_ticks","held_notes","held_pedals","recovery_count","profile_revision"]),
    clock_timing:{scope:"software_pre_send_dispatch",...pick(s.clock_timing,["samples","p95_lateness_upper_ns","max_lateness_ns","interval_samples","p95_interval_error_upper_ns","max_interval_error_ns"])},
    worker_diagnostics:{scope:"midi_worker_only",...pick(s.worker_diagnostics,["cpu_average_percent","peak_rss_kib"]),
      route_monitor:pick(s.worker_diagnostics?.route_monitor,["successful_samples","last_duration_ns","max_duration_ns","interval_ms","freshness_limit_ms"])},
    limitations:["Tablet timestamps are not synchronized hardware timestamps.","Counters and dispatch measurements do not certify USB delivery, end-to-end latency or whole-system resource usage."]
  };
}
$("export-diagnostics").onclick=()=>{
  if($("export-diagnostics").disabled)return;
  try{
    const report=diagnosticSnapshot(state,confirmedAt,Date.now());
    const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)+"\n"],{type:"application/json"}));
    const a=document.createElement("a");a.href=url;a.download="FM1-LINK-R22-diagnostic.json";a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }catch(e){notice(e.message)}
};
