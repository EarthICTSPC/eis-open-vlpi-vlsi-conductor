#!/usr/bin/env node
import {spawn} from "node:child_process";
import {readFile,rm,mkdir,writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import crypto from "node:crypto";
const out=resolve("g57-evidence"),ledgerDb=resolve(out,"woodledger.sqlite"),serviceDb=resolve(out,"specialist.sqlite");
const serviceLog=resolve(out,"specialist.jsonl"),proxyLog=resolve(out,"proxy.jsonl");
const task="EIS-MCP-G57-DISPOSABLE-WRITE-001",attempt="g57-attempt-001",oid="eis-g57-disposable-"+crypto.randomUUID();
const specialist="http://127.0.0.1:3237/mcp",proxyUrl="http://127.0.0.1:3238/mcp";
await rm(out,{recursive:true,force:true});await mkdir(out,{recursive:true});
function start(cmd,args,env={}){const p=spawn(cmd,args,{env:{...process.env,...env},stdio:["ignore","pipe","pipe"]});p.stdout.on("data",x=>process.stdout.write(x));p.stderr.on("data",x=>process.stderr.write(x));return p;}
function waitReady(p,label){return new Promise((ok,fail)=>{let b="";const t=setTimeout(()=>fail(Error(label+" startup timeout "+b)),8000);p.stdout.on("data",x=>{b+=x;if(b.includes("listening")){clearTimeout(t);ok();}});p.on("error",fail);p.on("close",c=>fail(Error(label+" exited "+c+" "+b)));});}
function run(cmd,args,env={}){return new Promise((ok,fail)=>{const p=spawn(cmd,args,{env:{...process.env,...env},stdio:["ignore","pipe","pipe"]});let stdout="",stderr="";p.stdout.on("data",x=>stdout+=x);p.stderr.on("data",x=>stderr+=x);p.on("error",fail);p.on("close",code=>ok({code,stdout,stderr}));});}
async function lease(worker,ttl){const code='import json,sys,time;sys.path.insert(0,"conductor_wood");from leases import acquire_lease;print(json.dumps(acquire_lease(sys.argv[1],sys.argv[2],sys.argv[3],int(time.time()*1000),int(sys.argv[4]))))';const r=await run("python",["-c",code,ledgerDb,task,worker,String(ttl)]);if(r.code)throw Error(r.stderr);return JSON.parse(r.stdout);}
let nextId=1;
async function rpc(url,method,params={}){const id=nextId++;const r=await fetch(url,{method:"POST",headers:{"content-type":"application/json","accept":"application/json, text/event-stream","mcp-protocol-version":"2025-03-26"},body:JSON.stringify({jsonrpc:"2.0",id,method,params})});const raw=await r.text();const body=raw?JSON.parse(raw):{};return {status:r.status,body};}
async function initialize(){const r=await rpc(proxyUrl,"initialize",{protocolVersion:"2025-03-26",capabilities:{},clientInfo:{name:"EIS-G57-test",version:"0.1"}});if(r.status!==200||!r.body.result)throw Error("MCP initialize failed "+JSON.stringify(r));const initialized=await rpc(proxyUrl,"notifications/initialized",{});if(initialized.status!==202)throw Error("initialized notification did not return HTTP 202");const l=await rpc(proxyUrl,"tools/list",{});if(!l.body.result?.tools?.some(t=>t.name==="create_test_object"))throw Error("specialist tools/list missing create tool");}
function fence(worker,token,key){return {"com.earthictspc/eisFence":{taskId:task,attemptId:attempt,workerId:worker,token,epoch:token,idempotencyKey:key}};}
async function call(worker,token,name,args,key){return rpc(proxyUrl,"tools/call",{name,arguments:args,_meta:fence(worker,token,key)});}
const service=start("python",["tests/mcp-conductor-g57/disposable_specialist_mcp.py"],{EIS_G57_SERVICE_DB:serviceDb,EIS_G57_SERVICE_LOG:serviceLog});
const proxy=start("python",["conductor_wood/g57_fence_proxy.py"],{EIS_G57_LEDGER_DB:ledgerDb,EIS_G57_TASK:task,EIS_G57_ATTEMPT:attempt,EIS_G57_UPSTREAM:specialist,EIS_G57_PROXY_LOG:proxyLog});
try{
 await Promise.all([waitReady(service,"specialist"),waitReady(proxy,"proxy")]);await initialize();
 const a=await lease("worker-A",700);if(a.status!=="ACQUIRED"||a.fencing_token!==1)throw Error("worker A lease failed "+JSON.stringify(a));
 const staleCreate=call("worker-A",1,"create_test_object",{object_id:oid,value:"UNAUTHORIZED_CREATE_FROM_STALE_WORKER"},"g57-A-create");
 const staleUpdate=call("worker-A",1,"update_test_object",{object_id:oid,value:"UNAUTHORIZED_OVERWRITE_FROM_STALE_WORKER"},"g57-A-update");
 let held=false;
 for(let i=0;i<160;i++){try{const lines=(await readFile(proxyLog,"utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);held=lines.filter(x=>x.event==="REQUEST_HELD_BEFORE_AUTHORIZATION").length===2;}catch{}if(held)break;await new Promise(r=>setTimeout(r,25));}
 if(!held)throw Error("both stale create/update requests did not reach delay point");
 await new Promise(r=>setTimeout(r,800));
 const b=await lease("worker-B",5000);if(b.status!=="ACQUIRED"||b.fencing_token!==2)throw Error("worker B takeover failed "+JSON.stringify(b));
 const created=await call("worker-B",2,"create_test_object",{object_id:oid,value:"AUTHORIZED_VALUE"},"g57-B-create");
 if(created.status!==200||created.body.error||!JSON.stringify(created.body).includes("AUTHORIZED_VALUE"))throw Error("authorized create failed "+JSON.stringify(created));
 const [aCreate,aUpdate]=await Promise.all([staleCreate,staleUpdate]);
 if(aCreate.status!==403||aCreate.body.error?.message!=="STALE_OR_EXPIRED_FENCING_TOKEN")throw Error("stale create not rejected "+JSON.stringify(aCreate));
 if(aUpdate.status!==403||aUpdate.body.error?.message!=="STALE_OR_EXPIRED_FENCING_TOKEN")throw Error("stale update not rejected "+JSON.stringify(aUpdate));
 const read=await call("worker-B",2,"get_test_object",{object_id:oid},"g57-B-read");
 const readText=JSON.stringify(read.body);
 if(read.status!==200||!readText.includes("AUTHORIZED_VALUE")||readText.includes("UNAUTHORIZED"))throw Error("remote object changed unexpectedly "+readText);
 const missing=await rpc(proxyUrl,"tools/call",{name:"update_test_object",arguments:{object_id:oid,value:"NO_FENCE"}});if(missing.status!==403)throw Error("missing fence metadata did not fail closed");
 const deleted=await call("worker-B",2,"delete_test_object",{object_id:oid},"g57-B-cleanup");
 if(deleted.status!==200||!JSON.stringify(deleted.body).includes('"deleted":true'))throw Error("reversible cleanup failed "+JSON.stringify(deleted));
 const gone=await call("worker-B",2,"get_test_object",{object_id:oid},"g57-B-verify-delete");
 if(gone.status!==200||gone.body.error?.message!=="OBJECT_NOT_FOUND")throw Error("cleanup verification failed "+JSON.stringify(gone));
 const inspectCode='import json,sqlite3,sys;sys.path.insert(0,"conductor_wood");from ledger import WoodLedger;d=sqlite3.connect(sys.argv[1]);d.row_factory=sqlite3.Row;events=[dict(x) for x in d.execute("select * from side_effects order by event_id")];objects=[dict(x) for x in d.execute("select * from test_objects")];d.close();l=WoodLedger(sys.argv[2]);print(json.dumps({"side_effects":events,"remaining_objects":objects,"ledger_events":l.task_events(sys.argv[3]),"chain":l.verify_chain()}))';
 const inspected=await run("python",["-c",inspectCode,serviceDb,ledgerDb,task]);if(inspected.code)throw Error(inspected.stderr);
 const state=JSON.parse(inspected.stdout),ops=state.side_effects.map(x=>x.operation),events=state.ledger_events;
 if(ops.join(",")!=="CREATE,DELETE"||state.remaining_objects.length!==0)throw Error("remote side-effect invariant failed "+JSON.stringify(state.side_effects));
 const rejects=events.filter(x=>x.event_type==="EIS_FENCE_PROXY_REJECTED");
 if(rejects.length!==3||!state.chain.valid)throw Error("WoodLedger rejection/chain invariant failed");
 const sqliteCheck=await run("python",["-c",'import sqlite3,sys;d=sqlite3.connect(sys.argv[1]);print(d.execute("pragma integrity_check").fetchone()[0])',serviceDb]);
 const ledgerCheck=await run("python",["-c",'import sqlite3,sys;d=sqlite3.connect(sys.argv[1]);print(d.execute("pragma integrity_check").fetchone()[0])',ledgerDb]);
 if(sqliteCheck.stdout.trim()!=="ok"||ledgerCheck.stdout.trim()!=="ok")throw Error("SQLite integrity check failed");
 const result={gate:"G5.7",status:"PASS",peer:"separate disposable specialist MCP server process",transport:"Streamable HTTP, MCP protocol 2025-03-26",object_id:oid,lease_tokens:{worker_A:a.fencing_token,worker_B:b.fencing_token},stale_create:{http_status:aCreate.status,rejected_before_upstream:true},stale_update:{http_status:aUpdate.status,rejected_before_upstream:true},authorized_create:{http_status:created.status,remote_value:"AUTHORIZED_VALUE"},read_after_stale_attempts:{http_status:read.status,value:"AUTHORIZED_VALUE",revision:1},missing_fence:{http_status:missing.status,rejected:true},cleanup:{http_status:deleted.status,verified_absent:gone.body.error?.message==="OBJECT_NOT_FOUND"},actual_remote_side_effects:ops,remaining_objects:state.remaining_objects.length,proxy_rejections:rejects.length,ledger_chain:state.chain,sqlite_integrity:{specialist:sqliteCheck.stdout.trim(),woodledger:ledgerCheck.stdout.trim()},limitations:["Disposable EIS-authored specialist MCP process, not an independently operated commercial provider.","Single-host CI runner and SQLite; no multi-host proxy coordination.","No provider-native EIS fencing; EIS proxy is enforcement point.","No exactly-once claim beyond this controlled test's observed one CREATE and one DELETE.","No MCP Tasks lifecycle or cancellation race coverage."],eis_acceptance:"NOT_ISSUED"};
 await writeFile(resolve(out,"G57-RESULT.json"),JSON.stringify(result,null,2)+"\n");
 await writeFile(resolve(out,"G57-LEDGER.json"),JSON.stringify({events,chain:state.chain},null,2)+"\n");
 await writeFile(resolve(out,"G57-SERVICE-SIDE-EFFECTS.json"),JSON.stringify({side_effects:state.side_effects,remaining_objects:state.remaining_objects},null,2)+"\n");
 console.log(JSON.stringify(result,null,2));
}finally{proxy.kill("SIGTERM");service.kill("SIGTERM");}
