import type { Bundle, Command, Draft } from '../domain/types';
import { transition } from '../domain/draft';
export interface RepositoryPort { save(state:Draft,bundle:Bundle,expectedRevision:number|null):Promise<void> }
// Every accepted command is serialized behind its preceding committed revision.
export class DraftController {
 state:Draft; savedRevision:number|null; error=''; private queue=Promise.resolve();
 constructor(state:Draft,readonly bundle:Bundle,private repo:RepositoryPort,savedRevision:number|null,private changed:()=>void){this.state=state;this.savedRevision=savedRevision;}
 dispatch(cmd:Command){const result=transition(this.state,cmd,this.bundle);if(!result.ok)return result;this.state=result.value;this.changed();this.persist();return result;}
 persist(){
  const snapshot=this.state;
  this.queue=this.queue.then(async()=>{
   if(this.error)return;
   try{await this.repo.save(snapshot,this.bundle,this.savedRevision);this.savedRevision=snapshot.revision;}
   catch(e){this.error=e instanceof Error?e.message:'Save failed.';}
   this.changed();
  });return this.queue;
 }
 retry(){this.error='';return this.persist();}
 flush(){return this.queue;}
}
