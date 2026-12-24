#!/usr/bin/env node
import {spawnSync} from "node:child_process";
const [mode,db,endpoint]=process.argv.slice(2);
const task="EIS-MCP-G56-AWS-KNOWLEDGE-001",attempt="g56-attempt-001",key="g56-readonly-search-001";
function bridge(cmd,extra={}){const args=["conductor_wood/g55_bridge.py","--db",db,"--task",task,"--attempt",attempt,"--key",key,...Object.entries(extra).flatMap(([k,v])=>["--"+k.replaceAll("_","-"),String(v)]),cmd];const r=spawnSync("python",args,{encoding:"utf8"});if(r.status!==0)throw Error(r.stderr);return JSON.parse(r.stdout.trim());}
let id=0,session="";
async function rpc(method,params={},fence=null){
 const headers={"content-type":"application/json","accept":"application/json, text/event-stream","MCP-Protocol-Version":"2025-03-26","Mcp-Method":method};
 if(session)headers["Mcp-Session-Id"]=session;
 if(method==="tools/call")headers["Mcp-Name"]=params.name;
 const body={jsonrpc:"2.0",id:++id,method,params:{...params}};
 if(fence)body.params._meta={"io.modelcontextprotocol/protocolVersion":"2025-03-26","io.modelcontextprotocol/clientInfo":{name:"eis-g56-fence-proxy",version:"0.1.0"},"com.earthictspc/eisFence":fence};
 const r=await fetch(endpoint,{method:"POST",headers,body:JSON.stringify(body),signal:AbortSignal.timeout(45000)});
 const sid=r.headers.get("mcp-session-id");if(sid)session=sid;
 const raw=await r.text();let j;try{j=JSON.parse(raw)}catch{throw Error("non-JSON MCP response "+r.status+" "+raw.slice(0,300));}
 if(!r.ok||j.error) return {http:r.status,error:j.error??j};
 if(j.id!==id)throw Error("JSON-RPC id mismatch");
 return {http:r.status,result:j.result};
}
async function handshake(){
 const init=await rpc("initialize",{protocolVersion:"2025-03-26",capabilities:{},clientInfo:{name:"eis-g56-proxy-client",version:"0.1.0"}});
 if(init.http!==200||!init.result?.serverInfo)throw Error("AWS Knowledge initialize failed "+JSON.stringify(init));
 await fetch(endpoint,{method:"POST",headers:{"content-type":"application/json","MCP-Protocol-Version":"2025-03-26","Mcp-Method":"notifications/initialized",...(session?{"Mcp-Session-Id":session}:{})},body:JSON.stringify({jsonrpc:"2.0",method:"notifications/initialized"})});
 const listed=await rpc("tools/list");
 if(listed.http!==200||!listed.result?.tools?.some(t=>t.name==="aws___search_documentation"))throw Error("AWS search tool not listed "+JSON.stringify(listed));
 return {server:init.result.serverInfo,protocol:init.result.protocolVersion,tools:listed.result.tools.map(t=>t.name)};
}
if(mode==="worker-A"||mode==="worker-B"){
 const peer=await handshake();
 const now=Date.now(),ttl=mode==="worker-A"?1000:30000;
 const lease=bridge("acquire",{worker:mode,now,ttl});
 if(lease.status!=="ACQUIRED")throw Error("lease acquire failed "+JSON.stringify(lease));
 const fence={taskId:task,attemptId:attempt,workerId:mode,token:lease.fencing_token,epoch:lease.fencing_token,idempotencyKey:key};
 const result=await rpc("tools/call",{name:"aws___search_documentation",arguments:{search_phrase:"AWS Lambda documentation",limit:2}},fence);
 console.log(JSON.stringify({worker:mode,lease,peer,result}));
 if(mode==="worker-A"&&result.http===403&&result.error?.message==="STALE_OR_EXPIRED_FENCING_TOKEN")process.exit(0);
 if(mode==="worker-B"&&result.http===200&&result.result?.content)process.exit(0);
 process.exit(2);
}else if(mode==="missing"){await handshake();const result=await rpc("tools/call",{name:"aws___search_documentation",arguments:{search_phrase:"AWS Lambda documentation",limit:1}});console.log(JSON.stringify({worker:mode,result}));process.exit(result.http===403&&result.error?.message==="EIS_FENCE_METADATA_MISSING"?0:2);}
else throw Error("unknown worker");
