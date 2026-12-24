#!/usr/bin/env node
/**
 * G5.8: real persistent writes against independently operated Mockbird MCP.
 * Per-run remote project has a TTL and is explicitly deleted on successful cleanup.
 * adminKey is memory-only and must never enter logs or artifacts.
 */
import {spawn} from "node:child_process";
import {readFile,rm,mkdir,writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import crypto from "node:crypto";
const ENDPOINT="https://mockbird.mockbird.workers.dev/mcp";
const PROXY="http://127.0.0.1:3248/mcp";
const OUT=resolve("g58-evidence"), DB=resolve(OUT,"woodledger.sqlite"), LOG=resolve(OUT,"proxy.jsonl");
const TASK="EIS-MCP-G58-INDEPENDENT-WRITE-001", ATTEMPT="g58-"+crypto.randomUUID();
const RUN="eis-g58-"+crypto.randomUUID().slice(0,8), RESOURCE="g58_records";
await rm(OUT,{recursive:true,force:true}); await mkdir(OUT,{recursive:true});
function start(cmd,args,env={}) {
 const p=spawn(cmd,args,{env:{...process.env,...env},stdio:["ignore","pipe","pipe"]});
 p.stdout.on("data",x=>process.stdout.write(x)); p.stderr.on("data",x=>process.stderr.write(x)); return p;
}
function waitReady(p,label) {
 return new Promise((ok,fail)=>{let b="";const t=setTimeout(()=>fail(Error(label+" startup timeout "+b)),8000);
 p.stdout.on("data",x=>{b+=x;if(b.includes("listening")){clearTimeout(t);ok();}});
 p.on("error",fail);p.on("close",c=>fail(Error(label+" exited "+c+" "+b)));});
}
function run(cmd,args) {
 return new Promise((ok,fail)=>{const p=spawn(cmd,args,{stdio:["ignore","pipe","pipe"]});let stdout="",stderr="";
 p.stdout.on("data",x=>stdout+=x);p.stderr.on("data",x=>stderr+=x);p.on("error",fail);p.on("close",code=>ok({code,stdout,stderr}));});
}
async function lease(worker,ttl) {
 const code='import json,sys,time;sys.path.insert(0,"conductor_wood");from leases import acquire_lease;print(json.dumps(acquire_lease(sys.argv[1],sys.argv[2],sys.argv[3],int(time.time()*1000),int(sys.argv[4]))))';
 const r=await run("python",["-c",code,DB,TASK,worker,String(ttl)]);if(r.code)throw Error(r.stderr);return JSON.parse(r.stdout);
}
async function release(worker,token) {
 const code='import json,sys,time;sys.path.insert(0,"conductor_wood");from leases import release_lease;print(json.dumps(release_lease(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(time.time()*1000))))';
 const r=await run("python",["-c",code,DB,TASK,worker,String(token)]);if(r.code)throw Error(r.stderr);return JSON.parse(r.stdout);
}
let id=1;
async function rpc(method,params={},url=PROXY) {
 const req={jsonrpc:"2.0",id:id++,method,params};
 const response=await fetch(url,{method:"POST",headers:{"content-type":"application/json","accept":"application/json, text/event-stream","mcp-protocol-version":"2025-06-18"},body:JSON.stringify(req)});
 const raw=await response.text();let body={};if(raw){try{body=JSON.parse(raw)}catch{body={raw}}}
 return {status:response.status,body,raw,headers:Object.fromEntries(response.headers.entries())};
}
function parseText(s) { if(typeof s!=="string")return s; try{return JSON.parse(s)}catch{return s;} }
function payloadOf(r) {
 const result=r.body?.result;if(!result)return result;
 if(result.structuredContent!==undefined)return result.structuredContent;
 const texts=(result.content||[]).filter(x=>x.type==="text").map(x=>x.text||"");
 if(texts.length===1)return parseText(texts[0]);
 return texts.map(parseText);
}
function findKey(v,key) {
 if(!v||typeof v!=="object")return undefined;
 if(Object.prototype.hasOwnProperty.call(v,key))return v[key];
 for(const x of Object.values(v)){const got=findKey(x,key);if(got!==undefined)return got;}
}
function stringify(v){return typeof v==="string"?v:JSON.stringify(v);}
const tools=new Map();
function filteredArgs(name,candidates) {
 const schema=tools.get(name)?.inputSchema;if(!schema)throw Error("Missing input schema for "+name);
 const props=schema.properties||{}, required=schema.required||[];
 const out={};for(const [k,v] of Object.entries(candidates))if(Object.prototype.hasOwnProperty.call(props,k))out[k]=v;
 const missing=required.filter(k=>out[k]===undefined);
 if(missing.length)throw Error("Missing required arguments for "+name+": "+missing.join(", ")+"; schema="+JSON.stringify(schema));
 return out;
}
function fence(worker,token,key) {return {"com.earthictspc/eisFence":{taskId:TASK,attemptId:ATTEMPT,workerId:worker,token,epoch:token,idempotencyKey:key}};}
async function callRawTool(worker,token,name,candidates,key) {
 const args=filteredArgs(name,candidates);
 const r=await rpc("tools/call",{name,arguments:args,_meta:fence(worker,token,key)});
 return {http:r.status,body:r.body,output:payloadOf(r),raw:r.raw,sha256:crypto.createHash("sha256").update(r.raw).digest("hex")};
}
async function callTool(worker,token,name,candidates,key) {
 const r=await callRawTool(worker,token,name,candidates,key);
 if(r.http!==200)throw Error(name+" HTTP "+r.http+" "+stringify(r.body));
 if(r.body.error)throw Error(name+" JSON-RPC error "+stringify(r.body.error));
 if(r.body.result?.isError)throw Error(name+" tool error "+stringify(r.output));
 return r;
}
function recordArray(v) {
 if(Array.isArray(v))return v;
 if(!v||typeof v!=="object")return [];
 for(const key of ["records","data","items","results"]){if(Array.isArray(v[key]))return v[key];}
 for(const x of Object.values(v)){const got=recordArray(x);if(got.length)return got;}
 return [];
}
function safeRemoteOutput(v) {
 const text=stringify(v);
 return text.replace(/(adminKey|apiKey|secret|token)\s*["']?\s*[:=]\s*["']?[^,"'\s}]+/gi,"$1:[REDACTED]");
}
const proxy=start("python",["conductor_wood/g58_fence_proxy.py"],{EIS_G58_LEDGER_DB:DB,EIS_G58_TASK:TASK,EIS_G58_ATTEMPT:ATTEMPT,EIS_G58_UPSTREAM:ENDPOINT,EIS_G58_PROXY_LOG:LOG});
let projectId=null,adminKey=null,createdId=null,cleanupDone=false;
const remoteEvidence=[];
try {
 await waitReady(proxy,"G5.8 proxy");
 const init=await rpc("initialize",{protocolVersion:"2025-06-18",capabilities:{},clientInfo:{name:"EIS-G58-Conductor",version:"0.1"}});
 if(init.status!==200||!init.body.result)throw Error("Independent MCP initialize failed: "+stringify(init.body));
 const note=await fetch(PROXY,{method:"POST",headers:{"content-type":"application/json","accept":"application/json, text/event-stream","mcp-protocol-version":"2025-06-18"},body:JSON.stringify({jsonrpc:"2.0",method:"notifications/initialized",params:{}})});
 if(note.status!==202)throw Error("MCP initialized notification expected HTTP 202, got "+note.status);
 const listed=await rpc("tools/list",{});
 if(listed.status!==200||!listed.body.result?.tools)throw Error("Independent MCP tools/list failed");
 for(const t of listed.body.result.tools)tools.set(t.name,t);
 const requiredTools=["create_project","add_resource","write_record","query_records","inspect_requests","delete_project"];
 const absent=requiredTools.filter(x=>!tools.has(x));if(absent.length)throw Error("Independent peer missing required tools: "+absent.join(", "));
 const schemaSummary=Object.fromEntries(requiredTools.map(n=>[n,{required:tools.get(n).inputSchema?.required||[],properties:Object.keys(tools.get(n).inputSchema?.properties||{})}]));
 const bootstrap=await lease("bootstrap",60000);if(bootstrap.status!=="ACQUIRED"||bootstrap.fencing_token!==1)throw Error("Bootstrap lease failed");
 const project=await callTool("bootstrap",1,"create_project",{name:RUN,preset:"blank",ttl:3600},"g58-project-create");
 projectId=findKey(project.output,"id")||findKey(project.output,"project");
 adminKey=findKey(project.output,"adminKey");
 if(!projectId||!adminKey)throw Error("create_project response omitted project id/adminKey (secret not emitted)");
 remoteEvidence.push({tool:"create_project",http:project.http,response_sha256:project.sha256,project_id:projectId,admin_key_preserved_in_memory:true});
 const resource=await callTool("bootstrap",1,"add_resource",{project:projectId,adminKey,name:RESOURCE,fields:[{name:"marker",type:"word"},{name:"value",type:"word"}],seed:0},"g58-resource-create");
 remoteEvidence.push({tool:"add_resource",http:resource.http,response_sha256:resource.sha256,output:safeRemoteOutput(resource.output)});
 const seed=await callTool("bootstrap",1,"write_record",{project:projectId,adminKey,resource:RESOURCE,method:"POST",body:{marker:RUN+"_SEED",value:"BASE"}},"g58-seed-create");
 createdId=findKey(seed.output,"id")||findKey(seed.output,"recordId")||findKey(seed.output,"_id");
 if(createdId===undefined) {
  const list=await callTool("bootstrap",1,"query_records",{project:projectId,resource:RESOURCE,params:{_limit:100}},"g58-seed-query");
  const rows=recordArray(list.output);const row=rows.find(x=>x.marker===RUN+"_SEED");createdId=row?.id??row?._id;
 }
 if(createdId===undefined)throw Error("Could not recover created record id");
 remoteEvidence.push({tool:"write_record:POST",http:seed.http,response_sha256:seed.sha256,record_id:String(createdId),output:safeRemoteOutput(seed.output)});
 const rel=await release("bootstrap",1);if(rel.status!=="RELEASED")throw Error("Bootstrap lease release failed");
 const a=await lease("worker-A",1400);if(a.status!=="ACQUIRED"||a.fencing_token!==2)throw Error("Worker A lease failed");
 const staleMarker=RUN+"_STALE_CREATE";
 const staleUpdate=callRawTool("worker-A",2,"write_record",{project:projectId,adminKey,resource:RESOURCE,method:"PATCH",id:String(createdId),body:{value:"STALE_UPDATE"}},"g58-stale-update");
 const staleCreate=callRawTool("worker-A",2,"write_record",{project:projectId,adminKey,resource:RESOURCE,method:"POST",body:{marker:staleMarker,value:"STALE_CREATE"}},"g58-stale-create");
 let held=false;
 for(let i=0;i<200;i++){try{const lines=(await readFile(LOG,"utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);held=lines.filter(x=>x.event==="REQUEST_HELD_BEFORE_AUTHORIZATION").length===2;}catch{}if(held)break;await new Promise(r=>setTimeout(r,25));}
 if(!held)throw Error("Both stale writes did not reach the proxy hold point");
 await new Promise(r=>setTimeout(r,1500));
 const b=await lease("worker-B",30000);if(b.status!=="ACQUIRED"||b.fencing_token!==3)throw Error("Worker B takeover failed");
 const authorized=await callTool("worker-B",3,"write_record",{project:projectId,adminKey,resource:RESOURCE,method:"PATCH",id:String(createdId),body:{value:"AUTHORIZED"}},"g58-authorized-update");
 remoteEvidence.push({tool:"write_record:PATCH",http:authorized.http,response_sha256:authorized.sha256,output:safeRemoteOutput(authorized.output)});
 const [staleU,staleC]=await Promise.all([staleUpdate,staleCreate]);
 for(const [name,r] of [["stale update",staleU],["stale create",staleC]]) {
  if(r.http!==403||r.body.error?.message!=="STALE_OR_EXPIRED_FENCING_TOKEN")throw Error(name+" not rejected with terminal no-retry reason: "+stringify(r.body));
 }
 const state=await callTool("worker-B",3,"query_records",{project:projectId,adminKey,resource:RESOURCE,params:{_limit:100}},"g58-readback");
 const rows=recordArray(state.output);
 const seedRow=rows.find(x=>String(x.id??x._id)===String(createdId));
 const staleRows=rows.filter(x=>JSON.stringify(x).includes(staleMarker)||JSON.stringify(x).includes("STALE_CREATE"));
 if(!seedRow||seedRow.value!=="AUTHORIZED"||staleRows.length!==0||rows.length!==1)throw Error("Independent remote state violates fence invariant: "+safeRemoteOutput(state.output));
 remoteEvidence.push({tool:"query_records:readback",http:state.http,response_sha256:state.sha256,record_count:rows.length,record_id:String(createdId),value:seedRow.value});
 const inspected=await callTool("worker-B",3,"inspect_requests",{project:projectId,adminKey,limit:50},"g58-inspect-requests");
 const logText=stringify(inspected.output);
 if(logText.includes("STALE_UPDATE")||logText.includes(staleMarker))throw Error("Independent provider request inspector saw a stale mutation");
 remoteEvidence.push({tool:"inspect_requests",http:inspected.http,response_sha256:inspected.sha256,stale_markers_observed:false,output:safeRemoteOutput(inspected.output)});
 const deleted=await callTool("worker-B",3,"write_record",{project:projectId,adminKey,resource:RESOURCE,method:"DELETE",id:String(createdId)},"g58-cleanup-delete");
 remoteEvidence.push({tool:"write_record:DELETE",http:deleted.http,response_sha256:deleted.sha256,output:safeRemoteOutput(deleted.output)});
 const after=await callTool("worker-B",3,"query_records",{project:projectId,adminKey,resource:RESOURCE,params:{_limit:100}},"g58-verify-delete");
 if(recordArray(after.output).some(x=>String(x.id??x._id)===String(createdId)))throw Error("Remote record remained after cleanup");
 remoteEvidence.push({tool:"query_records:verify-delete",http:after.http,response_sha256:after.sha256,record_absent:true});
 const remove=await callTool("worker-B",3,"delete_project",{project:projectId,adminKey},"g58-project-cleanup");
 cleanupDone=true;remoteEvidence.push({tool:"delete_project",http:remove.http,response_sha256:remove.sha256,deleted:true});
 const inspectCode='import json,sqlite3,sys;sys.path.insert(0,"conductor_wood");from ledger import WoodLedger;d=sqlite3.connect(sys.argv[1]);d.row_factory=sqlite3.Row;l=WoodLedger(sys.argv[1]);print(json.dumps({"events":l.task_events(sys.argv[2]),"chain":l.verify_chain(),"integrity":d.execute("pragma integrity_check").fetchone()[0]}))';
 const ir=await run("python",["-c",inspectCode,DB,TASK]);if(ir.code)throw Error(ir.stderr);const ledger=JSON.parse(ir.stdout);
 const reject=ledger.events.filter(x=>x.event_type==="EIS_FENCE_PROXY_REJECTED");
 if(!ledger.chain.valid||ledger.integrity!=="ok"||reject.length!==2)throw Error("WoodLedger evidence validation failed");
 const result={gate:"G5.8",status:"PASS",peer:"Mockbird independently operated hosted MCP service",endpoint:ENDPOINT,protocol_version:"2025-06-18",transport:"Streamable HTTP",project_id:projectId,project_ttl_seconds:3600,lease_tokens:{bootstrap:1,worker_A:2,worker_B:3},stale_update:{http_status:staleU.http,reason:staleU.body.error.message,rejected_before_forward:true},stale_create:{http_status:staleC.http,reason:staleC.body.error.message,rejected_before_forward:true},authorized_remote_update:{http_status:authorized.http,value:"AUTHORIZED"},remote_readback:{record_count:rows.length,value:seedRow.value,stale_create_absent:true},provider_request_inspector:{checked:true,stale_markers_seen:false},remote_cleanup:{record_deleted:true,record_absence_verified:true,project_deleted:true},remote_response_evidence:remoteEvidence,woodledger:{event_count:ledger.chain.event_count,head_sha256:ledger.chain.head_sha256,rejections:reject.length,integrity:ledger.integrity},limitations:["Mockbird is a hosted mock REST/MCP service, not a production specialist domain API.","Provider-side native fencing is not implemented; EIS proxy is the enforcement boundary.","Single-host CI and SQLite; multi-host coordination remains open.","No exactly-once claim beyond observed remote state and provider request inspector.","No MCP Tasks or cancellation race tested."],eis_acceptance:"NOT_ISSUED"};
 await writeFile(resolve(OUT,"G58-RESULT.json"),JSON.stringify(result,null,2)+"\n");
 await writeFile(resolve(OUT,"G58-REMOTE-RESPONSES.json"),JSON.stringify(remoteEvidence,null,2)+"\n");
 await writeFile(resolve(OUT,"G58-LEDGER.json"),JSON.stringify({events:ledger.events,chain:ledger.chain},null,2)+"\n");
 await writeFile(resolve(OUT,"G58-TOOL-SCHEMAS.json"),JSON.stringify(schemaSummary,null,2)+"\n");
 console.log(JSON.stringify(result,null,2));
} catch(e) {
 console.error("G5.8 FAILED: "+e.message);
 process.exitCode=1;
} finally {
 if(projectId&&adminKey&&!cleanupDone) {
  try {
   const b=await lease("worker-B-cleanup",30000);
   if(b.status==="ACQUIRED") {
    const r=await callTool("worker-B-cleanup",b.fencing_token,"delete_project",{project:projectId,adminKey},"g58-finally-delete");
    console.error("G5.8 cleanup attempted; project deletion result="+r.http);
   }
  } catch(err) {console.error("G5.8 cleanup deferred to provider TTL; "+err.message);}
 }
 proxy.kill("SIGTERM");
}
