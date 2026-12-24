#!/usr/bin/env node
import http from "node:http";
import {appendFile} from "node:fs/promises";
const upstream=process.env.EIS_G55_UPSTREAM??"http://127.0.0.1:3224/mcp",log=process.env.EIS_G55_PROXY_LOG??"g55-proxy.jsonl",delay=Number(process.env.EIS_G55_DELAY_MS??700);
const server=http.createServer(async(req,res)=>{let raw="";for await(const c of req)raw+=c;let body;try{body=JSON.parse(raw)}catch{res.writeHead(400);res.end();return;}const a=body.params?.arguments??{},held=a.worker_id==="worker-A";if(held){await appendFile(log,JSON.stringify({event:"REQUEST_HELD_BEFORE_RECEIVER",worker:a.worker_id,token:a.fencing_token})+"\n");await new Promise(r=>setTimeout(r,delay));}
try{const up=await fetch(upstream,{method:"POST",headers:{"content-type":"application/json","MCP-Protocol-Version":"2026-07-28"},body:raw});const text=await up.text();await appendFile(log,JSON.stringify({event:"RECEIVER_RESPONSE",worker:a.worker_id,token:a.fencing_token,status:up.status,body:text})+"\n");res.writeHead(up.status,{"content-type":"application/json"});res.end(text);}catch(e){res.writeHead(502);res.end(String(e));}});
server.listen(3225,"127.0.0.1",()=>process.stdout.write("delay proxy listening 3225\n"));
process.on("SIGTERM",()=>server.close(()=>process.exit(0)));
