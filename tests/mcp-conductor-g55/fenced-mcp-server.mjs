#!/usr/bin/env node
import http from "node:http";
import {spawnSync} from "node:child_process";
const db=process.env.EIS_G55_DB,task=process.env.EIS_G55_TASK??"EIS-MCP-G55-SHARED-TASK-001",key=process.env.EIS_G55_KEY??"eis-g55-idempotency-001",port=Number(process.env.EIS_G55_PORT??3224);
if(!db)throw Error("EIS_G55_DB required");
function bridge(command,args={}){const argv=["conductor_wood/g55_bridge.py","--db",db,"--task",task,"--key",key,...Object.entries(args).flatMap(([k,v])=>["--"+k.replaceAll("_","-"),String(v)]),command];const r=spawnSync("python",argv,{encoding:"utf8"});if(r.status!==0)throw Error("bridge "+command+" failed: "+r.stderr);return JSON.parse(r.stdout.trim());}
function reply(res,id,result){res.writeHead(200,{"content-type":"application/json"});res.end(JSON.stringify({jsonrpc:"2.0",id,result}));}
const server=http.createServer(async(req,res)=>{let raw="";for await(const c of req)raw+=c;let m;try{m=JSON.parse(raw)}catch{res.writeHead(400);res.end("invalid JSON");return;}const id=m.id??null,p=m.params??{};try{
 if(m.method==="initialize")return reply(res,id,{protocolVersion:"2026-07-28",capabilities:{tools:{},extensions:{"io.modelcontextprotocol/tasks":{}}},serverInfo:{name:"eis-g55-fenced-test-receiver",version:"0.1.0"}});
 if(m.method==="notifications/initialized"){res.writeHead(204);res.end();return;}
 if(m.method==="tools/list")return reply(res,id,{tools:[{name:"modern_task",description:"Create one synthetic fenced task",inputSchema:{type:"object",properties:{worker_id:{type:"string"},fencing_token:{type:"integer"},now_ms:{type:"integer"}},required:["worker_id","fencing_token","now_ms"]}}]});
 if(m.method==="server/discover")return reply(res,id,{capabilities:{extensions:{"io.modelcontextprotocol/tasks":{}}},protocolVersion:"2026-07-28"});
 if(m.method==="tools/call"){if(p.name!=="modern_task")return reply(res,id,{isError:true,content:[{type:"text",text:"UNKNOWN_TOOL"}]});const a=p.arguments??{};const r=bridge("create",{worker:a.worker_id,token:a.fencing_token,now:a.now_ms});if(!["CREATED","DEDUPLICATED"].includes(r.status))return reply(res,id,{isError:true,content:[{type:"text",text:JSON.stringify(r)}]});return reply(res,id,{resultType:"task",taskId:r.remote_task_id,status:"working",pollIntervalMs:50});}
 if(m.method==="tasks/get"){const s=bridge("inspect"),remote=s.remote_task?.remote_task_id;if(p.taskId!==remote)return reply(res,id,{isError:true,content:[{type:"text",text:"UNKNOWN_OR_UNBOUND_TASK"}]});return reply(res,id,{taskId:remote,status:"completed",pollIntervalMs:50});}
 return reply(res,id,{isError:true,content:[{type:"text",text:"METHOD_NOT_SUPPORTED"}]});
 }catch(e){res.writeHead(500,{"content-type":"application/json"});res.end(JSON.stringify({error:String(e)}));}});
server.listen(port,"127.0.0.1",()=>process.stdout.write(JSON.stringify({listening:port,protocol:"2026-07-28",tasks:true})+"\n"));
process.on("SIGTERM",()=>server.close(()=>process.exit(0)));
