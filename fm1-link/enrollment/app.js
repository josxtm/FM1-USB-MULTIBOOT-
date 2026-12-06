"use strict";
const roles=["minilab","fm1_a","fm1_b"];
const el=id=>document.getElementById(id);
let scan=null,busy=false,canCancel=false;
function refresh(){
  el("scan").disabled=busy;
  for(const role of roles)el(role).disabled=busy||!scan;
  el("export").disabled=busy||!scan||roles.some(role=>!el(role).value);
  el("cancel-rebind").hidden=!canCancel;
  el("cancel-rebind").disabled=busy||!canCancel;
  el("activate").hidden=!scan||!scan.can_activate;
  el("activate").disabled=el("export").disabled;
}
async function request(path,data){
  const headers={Authorization:"Bearer "+el("token").value.trim()};
  const options={headers,cache:"no-store"};
  if(data!==undefined){options.method="POST";headers["Content-Type"]="application/json";options.body=JSON.stringify(data);}
  const response=await fetch(path,options);
  const body=await response.json();
  if(!response.ok||!body.ok)throw Error(body.error||"Error de comunicación");
  return body;
}
function reset(){
  scan=null;el("result").hidden=true;
  for(const role of roles)el(role).replaceChildren(new Option("Selecciona un puerto",""));
}
el("scan").addEventListener("click",async()=>{
  busy=true;canCancel=false;reset();refresh();
  try{
    const caps=await request("/api/capabilities");
    canCancel=caps.can_cancel===true;
    scan=await request("/api/scan");
    for(const role of roles){
      const ports=scan.ports.filter(p=>(role==="minilab"?p.source:p.sink)&&!p.connected);
      for(const p of ports)el(role).add(new Option(p.slot+" · "+p.port+" · "+p.vid+":"+p.pid+" ("+p.endpoint+")",p.endpoint));
    }
    el("status").textContent=scan.ports.length+" puertos USB detectados. Identifica los tres instrumentos.";
  }catch(error){reset();el("status").textContent=error.message;}
  finally{busy=false;refresh();}
});
for(const role of roles)el(role).addEventListener("change",refresh);
el("token").addEventListener("input",()=>{canCancel=false;reset();refresh();});
el("export").addEventListener("click",async()=>{
  busy=true;refresh();
  try{
    const selection=Object.fromEntries(roles.map(role=>[role,el(role).value]));
    const body=await request("/api/enroll",{fingerprint:scan.fingerprint,selection});
    const text=JSON.stringify(body.bindings,null,2)+"\n";
    el("result").textContent=text;el("result").hidden=false;
    const url=URL.createObjectURL(new Blob([text],{type:"application/json"}));
    const a=document.createElement("a");a.href=url;a.download="bindings.json";a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
    el("status").textContent="Asignaciones validadas. No se ha enviado MIDI ni aplicado ningún cambio.";
  }catch(error){reset();el("status").textContent=error.message+" · Vuelve a buscar.";}
  finally{busy=false;refresh();}
});
reset();refresh();
el("activate").addEventListener("click",async()=>{
  if(!scan||!scan.can_activate||!window.confirm("Guardar los tres puertos físicos y abrir el router desarmado? No se iniciará la reproducción."))return;
  busy=true;refresh();
  try{
    const selection=Object.fromEntries(roles.map(role=>[role,el(role).value]));
    const body=await request("/api/activate",{fingerprint:scan.fingerprint,selection});
    if(!body.committed)throw Error("La sesión no se ha guardado");
    canCancel=false;reset();el("status").textContent="Sesión guardada. El router se abrirá desarmado. Recarga esta página para acceder a la GUI.";
  }catch(error){reset();el("status").textContent=error.message+" · Comprueba el estado antes de repetir.";}finally{busy=false;refresh();}
});

el("cancel-rebind").addEventListener("click",async()=>{
  if(!canCancel||!confirm("¿Recuperar los puertos anteriores? El router quedará desarmado."))return;
  busy=true;refresh();
  try{
    const body=await request("/api/cancel",{});
    if(!body.cancelled)throw Error("Cancelación no confirmada");
    canCancel=false;reset();el("status").textContent="Asignaciones anteriores recuperadas. Recarga para acceder a la GUI.";
  }catch(e){reset();el("status").textContent=e.message;}
  finally{busy=false;refresh();}
});
