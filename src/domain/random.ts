// mulberry32-v1: one state increment per sample; stable ID order before sampling.
export function random(state:number):[number,number] {
 const next=(state+0x6D2B79F5)>>>0; let t=next;
 t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);
 return [((t^(t>>>14))>>>0)/4294967296,next];
}
export function sample(ids:string[],state:number,count=5):{ids:string[];state:number} {
 const pool=[...ids].sort(),out:string[]=[];
 while(pool.length&&out.length<count){const [r,n]=random(state);state=n;out.push(pool.splice(Math.floor(r*pool.length),1)[0]);}
 return {ids:out,state};
}
