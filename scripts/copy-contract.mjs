import {copyFileSync,mkdirSync,readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=fileURLToPath(new URL('../',import.meta.url));
const pin=JSON.parse(readFileSync(path.join(root,'protocol/pin.json'),'utf8'));
const source=path.join(root,'protocol/generated'), raw=readFileSync(path.join(source,'protocol-v1-schema.json'));
const manifest=JSON.parse(readFileSync(path.join(source,'protocol-v1-manifest.json'),'utf8'));
if(createHash('sha256').update(raw).digest('hex')!==pin.schemaSha256||manifest.schemaSha256!==pin.schemaSha256||manifest.browserRevision!==pin.browserRevision)throw Error('Contract digest/revision mismatch');
for(const dest of ['packages/python/src/bowl_sdk/protocol','packages/javascript/dist/protocol']){
 const d=path.join(root,dest);mkdirSync(d,{recursive:true});
 for(const f of ['extension-schema.json','protocol-v1-schema.json','protocol-v1-manifest.json'])copyFileSync(path.join(source,f),path.join(d,f));
 copyFileSync(path.join(root,'protocol/pin.json'),path.join(d,'pin.json'));
}
