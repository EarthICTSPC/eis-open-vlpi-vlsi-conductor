#!/usr/bin/env node
import {spawnSync} from "node:child_process";
const [mode,db,endpoint]=process.argv.slice(2),task="EIS-MCP-G56-EXTERNAL-SPECIALIST-001",attempt="g56-attempt-001";
function control(cmd,args={}){const a=["conductor_wood/g56_control.py","--db",db,"--task",task,...Object.entries(args).flatMap(([k,v])=>["--"+k.replaceAll("_","-"),String(v)]),cmd];const r=spawnSync("python",a,{encoding:"utf8"});if(r.status!==0)throw Error(r.stderr);return JSON.parse(r.stdout.trim());}
let id=0;
async function rpc(method,params={}){const n=++id,r=await fetch(endpoint,{method:"POST",headers:{"content-type":"application/json","accept":"application/json, text/event-stream","MCP-Protocol-Version":"2025-11-25"},body:JSON.stringify({jsonrpc:"2.0",id:n,method,params})});const j=await r.json();if(!r.ok||j.id!==n)throw Error(JSON.stringify(j));if(j.error)throw Object.assign(new Error(j.error.message),{data:j.error.data});return j.result;}
async function notify(method){await fetch(endpoint,{method:"POST",headers:{"content-type":"application/json","MCP-Protocol-Version":"2025-11-25"},body:JSON.stringify({jsonrpc:"2.0",method})});}
async function handshake(){const init=await rpc("initialize",{protocolVersion:"2025-11-25",capabilities:{},clientInfo:{name:"eis-g56-conductor-worker",version:"0.1.0"}});if(init.protocolVersion!=="2025-11-25")throw Error("protocol negotiation mismatch");await notify("notifications/initialized");const tools=await rpc("tools/list");for(const name of ["list_records","fleet_send_command"])if(!tools.tools?.some(t=>t.name===name))throw Error("external peer missing "+name);}
function meta(worker,token,now,key){return {"eis.fence.token":token,"eis.fence.epoch":token,"eis.task.id":task,"eis.attempt.id":attempt,"eis.worker.id":worker,"eis.idempotency.key":key,"eis.now.ms":now};}
async function call(worker,token,now,key,name,args,url){return rpc("tools/call",{name,arguments:args,_meta:meta(worker,token,now,key)});}
if(mode==="worker-A"||mode==="worker-B"){
 const worker=mode,now=mode==="worker-A"?1000:1200,ttl=mode==="worker-A"?100:300,lease=control("acquire",{worker,now,ttl});
 if(lease.status!=="ACQUIRED")throw Error("lease acquisition failed "+JSON.stringify(lease));
 await handshake();
 const listed=await call(worker,lease.fencing_token,now+5,task+":devices:"+worker,"list_records",{api:"fleet",collection:"devices",limit:1,fields:["serial"]},endpoint);
 const text=JSON.stringify(listed);const serialMatch=text.match(/"serial"\s*:\s*"([^"]+)"/);if(!serialMatch)throw Error("external fleet device listing contained no serial: "+text.slice(0,1000));
 const command=await call(worker,lease.fencing_token,now+10,task+":identify-device","fleet_send_command",{serial:serialMatch[1],action:"identify"},endpoint);
 const writeMeta=JSON.stringify(command).includes("sondahub/write")||JSON.stringify(command).includes("simulated");
 if(!writeMeta)throw Error("external provider response did not identify its simulated write result: "+JSON.stringify(command).slice(0,1000));
 if(worker==="worker-B"){const done=control("complete",{worker,token:lease.fencing_token,now:now+20});if(done.status!=="COMPLETE")throw Error("could not mark terminal "+JSON.stringify(done));}
 console.log(JSON.stringify({worker,lease,serial:serialMatch[1],write_result:command,terminal:worker==="worker-B"}));
}else throw Error("unknown worker mode");
