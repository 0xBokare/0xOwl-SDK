import {readFileSync,writeFileSync} from 'node:fs';
const root=new URL('../',import.meta.url);
const schema=JSON.parse(readFileSync(new URL('protocol/generated/protocol-v1-schema.json',root),'utf8'));
const q=JSON.stringify;
function ts(s){
 if('const' in s)return q(s.const);
 if(s.enum)return s.enum.map(qv=>q(qv)).join(' | ');
 if(s.anyOf||s.oneOf)return '('+(s.anyOf||s.oneOf).map(ts).join(' | ')+')';
 if(s.type==='array')return 'Array<'+ts(s.items)+'>';
 if(s.type==='object'){
  return Object.keys(s.properties||{}).length?'{ '+Object.entries(s.properties).map(([key,v])=>q(key)+((s.required||[]).includes(key)?'':'?')+': '+ts(v)).join('; ')+' }':s.additionalProperties===false?'Record<string, never>':'Record<string, unknown>';
 }
 if(s.type==='integer'||s.type==='number')return 'number';
 if(['string','boolean','null'].includes(s.type))return s.type;
 throw Error('Unexpected schema shape: '+Object.keys(s).join(','));
}
let out='// Generated from the pinned browser contract. Do not edit.\n';
out+='export type Capability = '+schema.capabilities.map(qv=>q(qv)).join(' | ')+';\n';
out+='export type ErrorCode = '+Object.keys(schema.errorCodes).map(qv=>q(qv)).join(' | ')+';\n';
out+='export interface MethodMap {\n'+Object.entries(schema.methods).map(([name,m])=>'  '+q(name)+': {params: '+ts(m.params)+'; result: '+ts(m.result)+'};').join('\n')+'\n}\n';
out+='export type Method = keyof MethodMap;\nexport type Params<M extends Method> = MethodMap[M]["params"];\nexport type Result<M extends Method> = MethodMap[M]["result"];\n';
out+='export type ProtocolEvent = '+ts(schema.event)+';\nexport type ConnectResult = '+ts(schema.connectResult)+';\n';
const dest=new URL('packages/javascript/src/generated.ts',root);
if(process.argv.includes('--check')){if(readFileSync(dest,'utf8')!==out)throw Error('Generated types drift');}else writeFileSync(dest,out);
