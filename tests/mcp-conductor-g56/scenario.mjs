#!/usr/bin/env node
import {spawn} from "node:child_process";
import {readFile,writeFile,mkdir,rm} from "node:fs/promises";
import {resolve} from "node:path";
const root=process.cwd(),out=resolve("g56-evidence"),db=resolve(out,"g56.sqlite"),task="EIS-MCP-G56-EXTERNAL-SPECIALIST-001";
await rm(out,{recursive:true,force:true});await mkdir(out,{recursive:true});
const env={...process.env,EIS_G56_DB:db,EIS_G56_UPSTREAM:"https://api.sondahub.com/mcp",EIS_G56_PROXY_LOG:resolve(out,"fence-proxy.jsonl"),EIS_G56_RELAY_LOG:resolve(out,"delay-relay.jsonl"),EIS_G56_RELEASE_FILE:resolve(out,"release-stale-request")};
function run(cmd,args,extra={}){return new Promise((ok,fail)=>{const p=spawn(cmd,args,{cwd:root,env:{...env,...extra},stdio:["ignore","pipe","pipe"]});let stdout="",stderr="";p.stdout.on("data",x=>stdout+=x);p.stderr.on("data",x=>stderr+=x);p.on("error",fail);p.on("close",code=>ok({code,stdout,stderr}));});}
async function start(cmd,args,extra={},ready="G56_READY"){const p=spawn(cmd,args,{cwd:root,env:{...env,...extra},stdio:["ignore","pipe","pipe"]});await new Promise((ok,fail)=>{let b="";const t=setTimeout(()=>fail(Error("startup timeout: "+b)),10000);p.stdout.on("data",x=>{b+=x;if(b.includes(ready)){clearTimeout(t);ok();}});p.stderr.on("data",x=>b+=x);p.on("error",fail);p.on("close",c=>fail(Error("process exited "+c+" "+b)));});return p;}
async function stop(p){p.kill("SIGTERM");await new Promise(r=>setTimeout(r,250));}
const init=await run("python",["conductor_wood/g56_control.py","--db",db,"--task",task,"init"]);if(init.code!==0)throw Error(init.stderr);
let proxy=await start("python",["conductor_wood/g56_fence_proxy.py"],{},'"proxy":"EIS-G56"');
const relay=await start("python",["tests/mcp-conductor-g56/delay-relay.py"],{},""); // delay relay has no startup banner; process is listening after brief settle
await new Promise(r=>setTimeout(r,250));
try{
 const A=run("node",["tests/mcp-conductor-g56/worker.mjs","worker-A",db,"http://127.0.0.1:3237/mcp"]);
 let held=false;for(let i=0;i<200;i++){try{const s=await readFile(env.EIS_G56_RELAY_LOG,"utf8");held=s.includes('"event": "HELD"')||s.includes('"event":"HELD"');}catch{}if(held)break;await new Promise(r=>setTimeout(r,50));}
 if(!held)throw Error("worker A request did not reach delay relay");
 const B=await run("node",["tests/mcp-conductor-g56/worker.mjs","worker-B",db,"http://127.0.0.1:3236/mcp"]);
 if(B.code!==0)throw Error("worker B external MCP call failed: "+B.stderr+" "+B.stdout);
 await stop(proxy);
 proxy=await start("python",["conductor_wood/g56_fence_proxy.py"],{},'"proxy":"EIS-G56"');
 await writeFile(env.EIS_G56_RELEASE_FILE,"release\n");
 const a=await A;if(a.code!==0)throw Error("stale worker did not receive controlled rejection: "+a.stderr+" "+a.stdout);
 const proxyLog=(await readFile(env.EIS_G56_PROXY_LOG,"utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);
 const rejects=proxyLog.filter(x=>x.event==="FENCE_REJECTED"&&x.worker_id==="worker-A");
 const reasons=rejects[0]?.reasons??[];
 if(!reasons.includes("STALE_OR_EXPIRED_FENCE")||!reasons.includes("TASK_TERMINAL")||!reasons.includes("DUPLICATE_IDEMPOTENCY_KEY"))throw Error("stale request did not fail all required gates: "+JSON.stringify(rejects));
 const forwards=proxyLog.filter(x=>x.event==="FORWARDED"&&x.tool==="fleet_send_command");
 if(forwards.length!==1||forwards[0].worker_id!=="worker-B")throw Error("unexpected external side-effect forwarding count: "+JSON.stringify(forwards));
 const relayLog=(await readFile(env.EIS_G56_RELAY_LOG,"utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);
 if(!relayLog.some(x=>x.event==="RELEASED_TO_FENCE_PROXY"&&x.worker==="worker-A"))throw Error("stale request was not replayed after proxy restart");
 const inspected=await run("python",["conductor_wood/g56_control.py","--db",db,"--task",task,"inspect"]);if(inspected.code!==0)throw Error(inspected.stderr);
 const state=JSON.parse(inspected.stdout);if(state.chain.valid!==true||state.task_state?.state!=="COMPLETE")throw Error("ledger or terminal state invalid");
 const result={gate:"G5.6",status:"PASS",external_peer:"SondaHub public MCP test server",endpoint:"https://api.sondahub.com/mcp",transport:"Streamable HTTP",protocol:"2025-11-25",auth:"none",peer_write:"fleet_send_command action=identify; provider documents writes as simulated",fence_boundary:"EIS-owned proxy validates params._meta against durable SQLite WoodLedger/lease state before forwarding",fence_carrier:"eis.fence.token, eis.fence.epoch, eis.task.id, eis.attempt.id, eis.worker.id, eis.idempotency.key, eis.now.ms",proxy_restart:"proxy restarted after worker B completed and before delayed worker A request was released",worker_B_forwarded_write_count:forwards.length,worker_A_rejection_reasons:reasons,stale_request_forwarded:false,ledger_chain:state.chain,terminal_state:state.task_state,proxy_log:proxyLog,relay_log:relayLog,registry_verification:"TESTED; this CI artifact is the verification reference",limitations:["Provider does not claim EIS fence-token support; the EIS proxy is the enforcement boundary.","SondaHub's writes are simulated and its HTTP session state is a test sandbox, not a production specialist system.","Single-host SQLite and one proxy instance; no multi-host consensus or distributed proxy failover.","The provider is independent but is a public test service; service availability and rate limits are outside EIS control.","No proof of exactly-once execution if an upstream write succeeds but the proxy crashes before committing its response record."],eis_acceptance:"NOT_ISSUED"};
 await writeFile(resolve(out,"G56-RESULT.json"),JSON.stringify(result,null,2)+"\n");await writeFile(resolve(out,"WORKER-A.json"),a.stdout);await writeFile(resolve(out,"WORKER-B.json"),B.stdout);await writeFile(resolve(out,"WOODLEDGER-INSPECT.json"),JSON.stringify(state,null,2)+"\n");console.log(JSON.stringify(result,null,2));
}finally{await stop(relay);await stop(proxy);}
