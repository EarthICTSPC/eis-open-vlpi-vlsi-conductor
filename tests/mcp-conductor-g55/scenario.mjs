#!/usr/bin/env node
import {spawn} from "node:child_process";
import {readFile,rm,mkdir,writeFile} from "node:fs/promises";
import {resolve} from "node:path";
const root=process.cwd(),out=resolve("g55-evidence"),db=resolve(out,"g55.sqlite"),task="EIS-MCP-G55-SHARED-TASK-001",key="eis-g55-idempotency-001";
await rm(out,{recursive:true,force:true});await mkdir(out,{recursive:true});
function run(cmd,args,env={}){return new Promise((ok,fail)=>{const p=spawn(cmd,args,{cwd:root,env:{...process.env,...env},stdio:["ignore","pipe","pipe"]});let stdout="",stderr="";p.stdout.on("data",x=>stdout+=x);p.stderr.on("data",x=>stderr+=x);p.on("error",fail);p.on("close",code=>ok({code,stdout,stderr}));});}
async function start(file,env){const p=spawn("node",[file],{cwd:root,env:{...process.env,...env},stdio:["ignore","pipe","pipe"]});await new Promise((ok,fail)=>{let buf="";const t=setTimeout(()=>fail(Error("startup timeout "+buf)),5000);p.stdout.on("data",x=>{buf+=x;if(buf.includes("listening")){clearTimeout(t);ok();}});p.on("error",fail);p.on("close",c=>fail(Error("server exited "+c+" "+buf)));});return p;}
const env={EIS_G55_DB:db,EIS_G55_TASK:task,EIS_G55_KEY:key},receiver=await start("tests/mcp-conductor-g55/fenced-mcp-server.mjs",env),proxy=await start("tests/mcp-conductor-g55/delay-proxy.mjs",{...env,EIS_G55_PROXY_LOG:resolve(out,"proxy.jsonl"),EIS_G55_DELAY_MS:"700"});
try{
 const A=run("node",["tests/mcp-conductor-g55/worker.mjs","worker-A",db,"http://127.0.0.1:3225/mcp"]);
 const proxyLogPath=resolve(out,"proxy.jsonl");
 let held=false;
 for(let i=0;i<100;i++){try{const lines=(await readFile(proxyLogPath,"utf8")).trim().split("\\n").filter(Boolean);held=lines.some(line=>JSON.parse(line).event==="REQUEST_HELD_BEFORE_RECEIVER");}catch{}if(held)break;await new Promise(r=>setTimeout(r,25));}
 if(!held)throw Error("worker A request did not reach delay proxy before takeover");
 const B=await run("node",["tests/mcp-conductor-g55/worker.mjs","worker-B",db,"http://127.0.0.1:3224/mcp"]),a=await A;
 if(B.code!==0||a.code!==0)throw Error("worker failure A="+JSON.stringify(a)+" B="+JSON.stringify(B));
 const log=(await readFile(proxyLogPath,"utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);
 if(!log.some(x=>x.event==="REQUEST_HELD_BEFORE_RECEIVER"&&x.worker==="worker-A"))throw Error("worker A request was not held");
 if(!log.some(x=>x.event==="RECEIVER_RESPONSE"&&x.worker==="worker-A"&&x.body.includes("STALE_OR_EXPIRED_FENCING_TOKEN")))throw Error("stale request not rejected by MCP receiver");
 const resume=await run("node",["tests/mcp-conductor-g55/worker.mjs","resume",db,"http://127.0.0.1:3224/mcp"]);if(resume.code!==0)throw Error("restart recovery failed: "+JSON.stringify(resume));
 const inspect=await run("python",["conductor_wood/g55_bridge.py","--db",db,"--task",task,"--key",key,"inspect"]);if(inspect.code!==0)throw Error(inspect.stderr);
 const state=JSON.parse(inspect.stdout),creates=state.events.filter(x=>x.event_type==="FENCED_REMOTE_CREATE_ACCEPTED");
 if(state.chain.valid!==true||creates.length!==1||state.remote_task?.fencing_token!==2)throw Error("ledger/fence invariant failed");
 const result={gate:"G5.5",artifact:"EIS-G55-LIVE-MCP-LEASE-FENCING-INTEGRATION-001",status:"PASS",transport:"MCP HTTP JSON-RPC Tasks endpoint, protocol 2026-07-28",workers:"two independent OS processes",winner:"worker-B",stale_worker:"worker-A",stale_request:"delayed until after takeover; receiver rejected token 1 after token 2 takeover",accepted_remote_creates:creates.length,remote_task:state.remote_task,ledger_event_types:state.events.map(x=>x.event_type),hash_chain:state.chain,restart_resume:JSON.parse(resume.stdout),limitations:["Synthetic EIS MCP Tasks receiver, not a third-party production provider or pinned Inspector fixture.","Single-host SQLite; no multi-host consensus or clock-skew proof.","The MCP receiver atomically enforces fencing with its synthetic task record; arbitrary providers may ignore EIS fencing metadata.","No exactly-once guarantee for providers without idempotency/fencing."],eis_acceptance:"NOT_ISSUED"};
 await writeFile(resolve(out,"G55-RESULT.json"),JSON.stringify(result,null,2)+"\n");await writeFile(resolve(out,"G55-WORKER-A.json"),a.stdout);await writeFile(resolve(out,"G55-WORKER-B.json"),B.stdout);await writeFile(resolve(out,"G55-RESUME.json"),resume.stdout);console.log(JSON.stringify(result,null,2));
}finally{proxy.kill("SIGTERM");receiver.kill("SIGTERM");}
