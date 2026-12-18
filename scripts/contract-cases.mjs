import fs from 'node:fs';
const schema=JSON.parse(fs.readFileSync(new URL('../protocol/generated/protocol-v1-schema.json',import.meta.url)));
const sample=s=>{
 if('const'in s)return s.const;if(s.enum)return s.enum[0];if(s.anyOf||s.oneOf)return sample((s.anyOf||s.oneOf)[0]);
 if(s.type==='object')return Object.fromEntries((s.required||[]).map(k=>[k,sample(s.properties[k])]));
 if(s.type==='array')return Array.from({length:s.minItems||0},()=>sample(s.items));
 if(s.type==='integer'||s.type==='number')return s.minimum??0;
 if(s.type==='boolean')return true;if(s.type==='null')return null;
 if(s.type==='string'){if(s.format==='uuid')return 'be65e8ba-6836-437c-8de3-3df608f59ce8';if(s.pattern?.includes('@'))return '@0123456789abcdef-1';if(s.pattern?.includes('{64}'))return '0'.repeat(64);return 'fixture';}
 throw Error('Unhandled schema');
};
const cases=Object.fromEntries(Object.entries(schema.methods).map(([method,s])=>[method,{params:sample(s.params),result:sample(s.result),invalidParams:{unexpected:true},invalidResult:null}]));
const events=Object.fromEntries(Object.entries(schema.events).map(([name,s])=>[name,{version:1,event:name,sequence:1,data:sample(s)}]));
const data={cases,events};
process.stdout.write(JSON.stringify(data,null,2)+'\n');
