import { type Format, type Slot } from './types';
const xv = ['LH','HK','TH','LOCK','LOCK','BF','OF','N8','SH','FH','WING','IC','OC','WING','FB'];
const vii = ['PROP','HK','PROP','SH','FH','C','WING'];
export const labels: Record<string,string> = { LH:'Loosehead prop', HK:'Hooker', TH:'Tighthead prop', LOCK:'Lock', BF:'Blindside flanker', OF:'Openside flanker', N8:'Number eight', SH:'Scrum-half', FH:'Fly-half', WING:'Wing', IC:'Inside centre', OC:'Outside centre', FB:'Fullback', PROP:'Prop', C:'Centre' };
export function slots(format: Format): Slot[] {
 const models = format==='xv'?xv:vii;
 const starters = models.map((m,i)=>({id:`${format}-${i+1}`,label:labels[m],model:`${format==='xv'?'XV':'VII'}-${m}`,bench:false}));
 return [...starters,...Array.from({length:format==='xv'?8:5},(_,i)=>({id:`bench-${i+1}`,label:format==='xv'&&i<3?`${labels[['LH','HK','TH'][i]]} cover`:`Replacement ${i+1}`,model:format==='xv'&&i<3?`XV-${['LH','HK','TH'][i]}`:undefined,bench:true}))];
}
