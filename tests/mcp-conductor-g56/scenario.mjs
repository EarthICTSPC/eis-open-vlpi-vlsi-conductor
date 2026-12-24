#!/usr/bin/env node
import {spawn} from "node:child_process";
import {readFile,rm,mkdir,writeFile} from "node:fs/promises";
import {resolve} from "node:path";
const out=resolve("g56-evidence"),db=resolve(out,"g56-woodledger.sqlite"),endpoint="http://127.0.0.1:3226/mcp",task="EIS-MCP-G56-AWS-KNOWLEDGE-001",proxyLog=resolve(out,"g56-proxy.jsonl");
await rm(out,{recursive:true,force:true});await mkdir(out,{recursive:true});
function run(cmd,args,env={}){return new Promise((ok,fail)=>{const p=spawn(cmd,args,{env:{...process.env,...env},stdio:["ignore","pipe","pipe"]});let stdout="",stderr="";p.stdout.on("data",x=>stdout+=x);p.stderr.on("data",x=>stderr+=x);p.on("error",fail);p.on("close",code=>ok({code,stdout,stderr}));});}
const proxy=spawn("python",["conductor_wood/g56_fence_proxy.py"],{env:{...process.env,EIS_G56_DB:db,EIS_G56_TASK:task,EIS_G56_UPSTREAM:"https://knowledge-mcp.global.api.aws",EIS_G56_DELAY_A_MS:"30000",EIS_G56_PROXY_LOG:proxyLog},stdio:["ignore","pipe","pipe"]});
await new Promise((ok,fail)=>{let b="";const t=setTimeout(()=>fail(Error("proxy startup timeout "+b)),8000);proxy.stdout.on("data",x=>{b+=x;if(b.includes("listening")){clearTimeout(t);ok();}});proxy.stderr.on("data",x=>b+=x);proxy.on("error",fail);proxy.on("close",c=>fail(Error("proxy exited "+c+" "+b)));});
try{
 const A=run("node",["tests/mcp-conductor-g56/worker.mjs","worker-A",db,endpoint]);
 let held=false;
 for(let i=0;i<120;i++){try{const lines=(await readFile(proxyLog,"utf8")).trim().split("\n").filter(Boolean);held=lines.some(line=>JSON.parse(line).event==="REQUEST_HELD_BEFORE_AUTHORIZATION");}catch{}if(held)break;await new Promise(r=>setTimeout(r,50));}
 if(!held)throw Error("worker A request never reached fence proxy");
 await new Promise(r=>setTimeout(r,1150)); // A's 1s lease expires while its request remains held for 2.6s.
 const B=await run("node",["tests/mcp-conductor-g56/worker.mjs","worker-B",db,endpoint]);
 const a=await A;
 if(a.code!==0||B.code!==0)throw Error("G5.6 workers failed A="+JSON.stringify(a)+" B="+JSON.stringify(B));
 const missing=await run("node",["tests/mcp-conductor-g56/worker.mjs","missing",db,endpoint]);
 if(missing.code!==0)throw Error("missing fence metadata was not rejected: "+JSON.stringify(missing));
 const inspect=await run("python",["-c",`import sys,json;sys.path.insert(0,"conductor_wood");from ledger import WoodLedger;l=WoodLedger(r"${db}");print(json.dumps({"events":l.events("${task}"),"chain":l.verify_chain()}))`]);
 if(inspect.code!==0)throw Error(inspect.stderr);
 const state=JSON.parse(inspect.stdout),events=state.events,authorized=events.filter(e=>e.event_type==="EIS_FENCE_PROXY_AUTHORIZED"),forwarded=events.filter(e=>e.event_type==="EIS_FENCE_PROXY_FORWARDED"),rejected=events.filter(e=>e.event_type==="EIS_FENCE_PROXY_REJECTED");
 if(state.chain.valid!==true||authorized.length!==1||forwarded.length!==1||rejected.length!==2||!rejected.some(e=>e.payload.fencing_token===1&&e.payload.idempotency_key==="g56-readonly-search-001")||!rejected.some(e=>e.payload.reason==="FENCE_METADATA_MISSING")||forwarded[0].payload.fencing_token!==2||forwarded[0].payload.fencing_epoch!==2||forwarded[0].payload.idempotency_key!=="g56-readonly-search-001")throw Error("fence audit invariant failed");
 const result={gate:"G5.6",artifact:"EIS-G56-INDEPENDENT-MCP-FENCE-PROXY-001",status:"PASS",specialist_service:"AWS Knowledge MCP",endpoint:"https://knowledge-mcp.global.api.aws",transport:"independently hosted Streamable HTTP MCP; protocol negotiated by worker handshake",workers:"two independent Node OS processes",fence_carrier:"params._meta[com.earthictspc/eisFence] with taskId, attemptId, workerId, token, epoch, idempotencyKey",proxy_enforcement:"WoodLedger-backed EIS proxy; SQLite write transaction held across upstream request forwarding, serializing lease takeover against admitted calls",worker_A:"token 1 request delayed before proxy admission; rejected after token 2 takeover; did not reach AWS service",worker_B:"token 2 request admitted and forwarded; read-only AWS documentation search returned",upstream_forwarded_count:forwarded.length,proxy_rejected_count:rejected.length,missing_fence_request:"REJECTED_BEFORE_UPSTREAM",ledger_event_types:events.map(e=>e.event_type),hash_chain:state.chain,limitations:["This AWS Knowledge service is a separately hosted, read-only specialist MCP endpoint; it does not claim MCP Tasks support or provider-native EIS fencing.","EIS proxy is the enforcement authority for untrusted providers; third-party service ignores/need not implement the EIS fence extension.","Single-host SQLite transaction serializes proxy admission and lease takeover; not multi-host/distributed proxy coordination.","The proxy cannot retract work already accepted by the provider; it holds the lease coordination lock through the HTTP response, but asynchronous provider-side work after response remains outside this proof.","No exactly-once guarantee, signed/external ledger anchor, or EIS acceptance."],eis_acceptance:"NOT_ISSUED"};
 await writeFile(resolve(out,"G56-RESULT.json"),JSON.stringify(result,null,2)+"\n");
 await writeFile(resolve(out,"G56-WORKER-A.json"),a.stdout);await writeFile(resolve(out,"G56-WORKER-B.json"),B.stdout);await writeFile(resolve(out,"G56-MISSING-FENCE.json"),missing.stdout);await writeFile(resolve(out,"G56-LEDGER.json"),JSON.stringify(state,null,2)+"\n");
 console.log(JSON.stringify(result,null,2));
}finally{proxy.kill("SIGTERM");}
