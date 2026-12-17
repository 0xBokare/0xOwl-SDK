import test from 'node:test';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {mkdtempSync,rmSync,readFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {Browser,InvalidResponseError,OperationCancelledError} from '../dist/index.js';
import {CONTRACT,METHODS,valid} from '../dist/contracts.js';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const casesPath=join(root,'tests/fixtures/generated-cases.json');
const cases=JSON.parse(readFileSync(casesPath,'utf8'));
async function peer(scenario,fn){
 const dir=mkdtempSync(join(tmpdir(),'owl-sdk-')),socketPath=join(dir,'peer.sock');
 const child=spawn('python3',[join(root,'tests/fixtures/peer.py'),socketPath,scenario,join(root,'protocol/generated/protocol-v1-schema.json'),casesPath],{stdio:['ignore','pipe','inherit']});
 try{
  await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('peer startup timeout')),5000);child.stdout.once('data',b=>{clearTimeout(timer);String(b).includes('PEER_READY')?resolve():reject(Error('peer startup'));});child.once('error',reject);});
  await fn(socketPath);
 }finally{if(child.exitCode===null){child.kill();await new Promise(r=>child.once('exit',r));}rmSync(dir,{recursive:true,force:true});}
}
const connect=socketPath=>Browser.connect({socketPath,instance:'fixture-instance',capabilities:CONTRACT.capabilities,credentialProvider:()=> '0'.repeat(64)});
test('all generated contract cases and event shapes',()=>{
 assert.deepEqual(Object.keys(cases.cases),Object.keys(METHODS));for(const [name,c] of Object.entries(cases.cases)){assert(valid(name+':params',c.params),name);assert(!valid(name+':params',c.invalidParams));assert(valid(name+':result',c.result),name);assert(!valid(name+':result',c.invalidResult));}for(const e of Object.values(cases.events))assert(valid('event',e));
});
test('all supported method requests and local input validation',async()=>peer('normal',async path=>{const b=await connect(path);try{
 assert.equal(await b.authorizedTab().title(),'Fixture');assert.equal(await b.version(),'0.0.1');
 for(const [m,c] of Object.entries(cases.cases))if(m!=='session.disconnect')await b.request(m,c.params);
 await assert.rejects(b.request('browser.eval',{}),{code:'UNSUPPORTED_METHOD'});
 await assert.rejects(b.request('page.title',{extra:true}),{code:'INVALID_REQUEST'});
 }finally{await b.disconnect();}assert(b.closed);}));
test('explicit cancellation and AbortSignal',async()=>peer('normal',async path=>{const b=await connect(path);try{
 await b.subscribe();const op=b.start('wait.text',{text:'never',timeoutMs:3000});assert.equal((await b.nextEvent()).event,'operation.started');
 assert((await op.cancel()).priorEffectsMayRemain);await assert.rejects(op.result,OperationCancelledError);assert.equal((await b.nextEvent()).event,'operation.cancelled');
 const abort=new AbortController();const next=b.start('wait.text',{text:'never',timeoutMs:3000},{signal:abort.signal});assert.equal((await b.nextEvent()).event,'operation.started');abort.abort();await assert.rejects(next.result,OperationCancelledError);
 abort.abort();assert.throws(()=>b.start('page.title',{}, {signal:abort.signal}),{code:'OPERATION_CANCELLED'});
 }finally{await b.disconnect();}}));
test('malformed peers fail closed',async()=>{for(const s of ['invalid-json','invalid-utf8','oversized','wrong-id','wrong-type','missing-result','wrong-version','event-sequence','unknown-event'])await peer(s,async path=>{const b=await connect(path);try{await assert.rejects(b.authorizedTab().title(),InvalidResponseError);assert(b.closed);}finally{await b.disconnect();}});});
test('server codes preserved, unsafe peer message discarded, uncertain mutation',async()=>{for(const [s,code] of [['revoked','SESSION_REVOKED'],['expired','SESSION_EXPIRED'],['error','CAPABILITY_DENIED']])await peer(s,async path=>{const b=await connect(path);try{await assert.rejects(b.authorizedTab().title(),e=>e.code===code&&!e.message.includes('untrusted peer'));}finally{await b.disconnect();}});await peer('drop-write',async path=>{const b=await connect(path);try{await assert.rejects(b.request('element.click',{ref:'@0123456789abcdef-1'}),e=>e.priorEffectsMayRemain);}finally{await b.disconnect();}});});
test('denial and unavailable endpoint',async()=>{await peer('denied',async path=>assert.rejects(connect(path),{code:'AUTHENTICATION_FAILED'}));await assert.rejects(connect('/tmp/invalid-owl-sdk.sock'),{code:'ENDPOINT_INVALID'});});
