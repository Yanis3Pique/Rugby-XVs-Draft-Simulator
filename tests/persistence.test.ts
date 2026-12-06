import 'fake-indexeddb/auto';
import { afterEach,describe,expect,it } from 'vitest';
import { DraftRepository,decodeExport,hashBundle } from '../src/adapters/persistence';
import { createSyntheticBundle } from '../src/content/synthetic';
import { startDraft,transition } from '../src/domain/draft';
import { DraftController } from '../src/application/controller';
const repos:DraftRepository[]=[];
const fresh=()=>{const r=new DraftRepository(crypto.randomUUID());repos.push(r);return r;};
afterEach(async()=>{for(const r of repos)await r.delete();repos.length=0;});
async function fixture(){const b=createSyntheticBundle(),hash=await hashBundle(b);return {b,s:startDraft('saved','vii',5,hash,b)};}
describe('Persistence and application sequencing',()=>{
 it('roundtrips offer, RNG, complete bundle and detects cross-tab conflicts',async()=>{
  const r=fresh(),{s,b}=await fixture();await r.save(s,b,null);expect(await r.load(s.id)).toEqual({saveSchemaVersion:1,state:s,bundle:b});
  await expect(r.save(s,b,null)).rejects.toThrow('conflict');expect((await r.list())).toHaveLength(1);
 });
 it('preserves unsupported versions and reports missing bundles',async()=>{
  const r=fresh(),{s,b}=await fixture();await r.save(s,b,null);await r.drafts.update(s.id,{saveSchemaVersion:2 as 1});await expect(r.load(s.id)).rejects.toThrow('Unsupported');expect((await r.drafts.get(s.id))!.saveSchemaVersion).toBe(2);
  await r.drafts.update(s.id,{saveSchemaVersion:1});await r.bundles.clear();await expect(r.load(s.id)).rejects.toThrow('missing');
 });
 it('rejects bad references, modified bundles and future import schemas',async()=>{
  const {s,b}=await fixture();await expect(decodeExport({saveSchemaVersion:2,state:s,bundle:b})).rejects.toThrow();
  const corrupt=structuredClone(b);corrupt.profiles[0].attributes.acceleration=99;await expect(decodeExport({saveSchemaVersion:1,state:s,bundle:corrupt})).rejects.toThrow('integrity');
  await expect(decodeExport({saveSchemaVersion:1,state:{...s,offer:{...s.offer,cards:['missing']}},bundle:b})).rejects.toThrow();
 });
 it('rolls back both stores when draft writing fails',async()=>{
  const r=fresh(),{s,b}=await fixture();r.drafts.hook('creating',()=>{throw Error('Quota fixture');});await expect(r.save(s,b,null)).rejects.toThrow('Quota');expect(await r.bundles.count()).toBe(0);expect(await r.drafts.count()).toBe(0);
 });
 it('serializes accepted actions and retains visible errors with retry',async()=>{
  const {s,b}=await fixture(),calls:(number|null)[]=[];let fail=true;
  const c=new DraftController(s,b,{save:async(_s,_b,rev)=>{if(fail)throw Error('Quota exceeded');calls.push(rev);}},null,()=>{});
  await c.persist();expect(c.error).toContain('Quota');expect(c.savedRevision).toBeNull();fail=false;await c.retry();expect(c.savedRevision).toBe(0);
  const result=c.dispatch({type:'pick',revision:0,offerId:s.offer!.id,cardId:s.offer!.cards[0]});expect(result.ok).toBe(true);await c.flush();expect(calls).toEqual([null,0]);expect(c.savedRevision).toBe(1);
 });
});
