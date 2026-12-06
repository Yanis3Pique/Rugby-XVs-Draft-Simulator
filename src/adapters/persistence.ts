import Dexie, { type Table } from 'dexie';
import { z } from 'zod';
import { decodeBundle, decodeDraft } from '../content/schema';
import type { Bundle, Draft } from '../domain/types';
export const SAVE_VERSION=1;
export interface Save { saveSchemaVersion:1; id:string; revision:number; updatedAt:string; state:Draft; bundleHash:string }
export interface Export { saveSchemaVersion:1; state:Draft; bundle:Bundle }
function canonical(value:unknown):unknown { if(Array.isArray(value))return value.map(canonical); if(value!==null && typeof value==="object")return Object.fromEntries(Object.entries(value).sort(([a],[b])=>a<b?-1:a>b?1:0).map(([k,v])=>[k,canonical(v)]));return value; }

// Canonical runtime bundles are immutable application content. Hashing a real
// XV bundle means canonicalising several thousand players, so cache the promise
// by object identity instead of repeating that work on every autosave.
const bundleHashCache=new WeakMap<Bundle,Promise<string>>();
export function hashBundle(b:Bundle):Promise<string>{
 const cached=bundleHashCache.get(b);
 if(cached)return cached;
 const pending=crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(canonical(b))))
  .then(digest=>Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,'0')).join(''));
 bundleHashCache.set(b,pending);
 return pending;
}
export async function decodeExport(raw:unknown):Promise<Export> {
 const e=z.object({saveSchemaVersion:z.literal(1),state:z.unknown(),bundle:z.unknown()}).strict().parse(raw);
 const b=decodeBundle(e.bundle),s=decodeDraft(e.state,b);
 if(await hashBundle(b)!==s.bundleHash)throw Error('Bundle integrity check failed.');
 return {saveSchemaVersion:1,state:s,bundle:b};
}

export async function deleteLegacyDraftDatabases(){
 await Promise.all(['rugby-draft','rugby-draft-v1'].map(name=>Dexie.delete(name).catch(()=>undefined)));
}

export class DraftRepository extends Dexie {
 drafts!:Table<Save,string>;bundles!:Table<{hash:string;bundle:Bundle},string>;
 constructor(name='rugby-draft-v2'){super(name);this.version(1).stores({drafts:'id,updatedAt',bundles:'hash'});}
 async save(state:Draft,bundle:Bundle,expectedRevision:number|null){
  decodeDraft(state,bundle);
  if(await hashBundle(bundle)!==state.bundleHash)throw Error('Bundle integrity check failed.');
  await this.transaction('rw',this.drafts,this.bundles,async()=>{
   const old=await this.drafts.get(state.id);
   if((old?.revision??null)!==expectedRevision)throw Error('Save conflict: another tab changed this draft. Reload the saved draft or export your copy.');
   // Content-addressed bundles are immutable. A canonical XV bundle is large,
   // so write it once per hash instead of rewriting thousands of players on every autosave.
   if(!await this.bundles.get(state.bundleHash))
    await this.bundles.put({hash:state.bundleHash,bundle});
   await this.drafts.put({saveSchemaVersion:1,id:state.id,revision:state.revision,updatedAt:new Date().toISOString(),state,bundleHash:state.bundleHash});
  });
 }
 async load(id:string):Promise<Export>{
  const raw=await this.drafts.get(id);if(!raw)throw Error('Saved draft not found.');
  if(raw.saveSchemaVersion!==1)throw Error('Unsupported save version. Original save preserved.');
  const bundle=await this.bundles.get(raw.bundleHash);if(!bundle)throw Error('Saved content bundle is missing.');
  if(raw.revision!==raw.state.revision||raw.id!==raw.state.id||raw.bundleHash!==raw.state.bundleHash)throw Error('Save envelope is inconsistent.');
  return decodeExport({saveSchemaVersion:raw.saveSchemaVersion,state:raw.state,bundle:bundle.bundle});
 }
 async list(){return this.drafts.orderBy('updatedAt').reverse().toArray();}
}


