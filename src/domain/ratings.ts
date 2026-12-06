import { attributeIds, groups, mean, round, attributes, type Attributes, type Attribute, type Bundle, type Player } from './types';
export type Weights = Partial<Record<Attribute,number>>;
export function validateWeights(w: Weights) {
 if(Object.keys(w).some(k=>!attributeIds.includes(k as Attribute)) || Object.values(w).some(v=>!Number.isFinite(v)||v!<0) || Math.abs(Object.values(w).reduce((a,b)=>a+b,0)-1)>1e-10) throw Error('Invalid weight profile');
}
export function evaluatePosition(a: Attributes, w: Weights) {
 validateWeights(w);
 const contributions = Object.entries(w).map(([key,weight])=>({attribute:key as Attribute,weight:weight!,value:a[key as Attribute],contribution:a[key as Attribute]*weight!}));
 const raw = contributions.reduce((s,c)=>s+c.contribution,0);
 return {raw,display:round(raw),contributions};
}

/**
 * Position rating for a player card. Synthetic/legacy cards keep the original
 * absolute weighted-attribute behaviour. Real current cards carry a frozen
 * baseOvr; their primary model is anchored exactly to that OVR and alternate
 * models move only by the difference between the two weighted skill profiles.
 */
export function evaluatePlayerPosition(b:Bundle,p:Player,model:string) {
 const targetWeights=weights[model];
 if(!targetWeights)throw Error(`Unknown rating model ${model}`);
 const a=attributes(b,p);
 const target=evaluatePosition(a,targetWeights);
 if(p.baseOvr===undefined)return target;
 const anchorWeights=weights[p.primary];
 if(!anchorWeights)throw Error(`Unknown primary rating model ${p.primary}`);
 const anchor=evaluatePosition(a,anchorWeights);
 const raw=Math.max(1,Math.min(99,p.baseOvr+(target.raw-anchor.raw)));
 return {...target,raw,display:round(raw),baseOvr:p.baseOvr,anchorRaw:anchor.raw};
}
export const summaries = (a: Attributes) => Object.fromEntries(Object.entries(groups).map(([g,ids])=>[g,round(mean(ids.map(id=>a[id])))]));
export const weights: Record<string,Weights> = {};
weights["XV-LH"] = {"looseheadTechnique":0.19999999999999998,"strength":0.19999999999999998,"cleanoutTechnique":0.19999999999999998,"contactCarrying":0.075,"lineoutLifting":0.075,"tackleTechnique":0.075,"ballPresentation":0.075,"stamina":0.03333333333333333,"discipline":0.03333333333333333,"maulTechnique":0.03333333333333333};
weights["XV-HK"] = {"hookingTechnique":0.19999999999999998,"lineoutThrowing":0.19999999999999998,"tackleTechnique":0.19999999999999998,"strength":0.075,"cleanoutTechnique":0.075,"contactCarrying":0.075,"ballPresentation":0.075,"stamina":0.03333333333333333,"discipline":0.03333333333333333,"maulTechnique":0.03333333333333333};
weights["XV-TH"] = {"tightheadTechnique":0.19999999999999998,"strength":0.19999999999999998,"cleanoutTechnique":0.19999999999999998,"contactCarrying":0.075,"lineoutLifting":0.075,"tackleTechnique":0.075,"ballPresentation":0.075,"stamina":0.03333333333333333,"discipline":0.03333333333333333,"maulTechnique":0.03333333333333333};
weights["XV-LOCK"] = {"lineoutJumping":0.19999999999999998,"strength":0.19999999999999998,"tackleTechnique":0.19999999999999998,"lineoutLifting":0.075,"maulTechnique":0.075,"cleanoutTechnique":0.075,"contactCarrying":0.075,"stamina":0.03333333333333333,"discipline":0.03333333333333333,"defensiveReading":0.03333333333333333};
weights["XV-BF"] = {"tackleTechnique":0.19999999999999998,"contactCarrying":0.19999999999999998,"cleanoutTechnique":0.19999999999999998,"strength":0.075,"lineoutJumping":0.075,"defensivePositioning":0.075,"jackaling":0.075,"repeatEffort":0.03333333333333333,"discipline":0.03333333333333333,"supportPlay":0.03333333333333333};
weights["XV-OF"] = {"jackaling":0.19999999999999998,"tackleTechnique":0.19999999999999998,"defensiveReading":0.19999999999999998,"cleanoutTechnique":0.075,"repeatEffort":0.075,"supportPlay":0.075,"ballPresentation":0.075,"discipline":0.03333333333333333,"acceleration":0.03333333333333333,"decisionMaking":0.03333333333333333};
weights["XV-N8"] = {"contactCarrying":0.19999999999999998,"ballHandling":0.19999999999999998,"tackleTechnique":0.19999999999999998,"strength":0.075,"offloading":0.075,"supportPlay":0.075,"cleanoutTechnique":0.075,"stamina":0.03333333333333333,"decisionMaking":0.03333333333333333,"ballPresentation":0.03333333333333333};
weights["XV-SH"] = {"ruckDelivery":0.19999999999999998,"shortPassing":0.19999999999999998,"decisionMaking":0.19999999999999998,"longPassing":0.075,"handKickAccuracy":0.075,"supportPlay":0.075,"defensiveReading":0.075,"acceleration":0.03333333333333333,"composure":0.03333333333333333,"repeatEffort":0.03333333333333333};
weights["XV-FH"] = {"longPassing":0.15,"decisionMaking":0.15,"handKickAccuracy":0.15,"gameManagement":0.15,"shortPassing":0.075,"runningLines":0.075,"evasion":0.075,"composure":0.075,"tackleTechnique":0.03333333333333333,"kickingDistance":0.03333333333333333,"defensiveReading":0.03333333333333333};
weights["XV-IC"] = {"contactCarrying":0.19999999999999998,"shortPassing":0.19999999999999998,"tackleTechnique":0.19999999999999998,"longPassing":0.075,"offloading":0.075,"defensivePositioning":0.075,"decisionMaking":0.075,"acceleration":0.03333333333333333,"runningLines":0.03333333333333333,"composure":0.03333333333333333};
weights["XV-OC"] = {"runningLines":0.19999999999999998,"defensiveReading":0.19999999999999998,"evasion":0.19999999999999998,"acceleration":0.075,"sprintSpeed":0.075,"tackleTechnique":0.075,"shortPassing":0.075,"defensivePositioning":0.03333333333333333,"finishing":0.03333333333333333,"decisionMaking":0.03333333333333333};
weights["XV-WING"] = {"sprintSpeed":0.19999999999999998,"evasion":0.19999999999999998,"finishing":0.19999999999999998,"acceleration":0.075,"runningLines":0.075,"aerialContesting":0.075,"supportPlay":0.075,"tackleTechnique":0.03333333333333333,"defensivePositioning":0.03333333333333333,"ballHandling":0.03333333333333333};
weights["XV-FB"] = {"aerialContesting":0.19999999999999998,"defensivePositioning":0.19999999999999998,"handKickAccuracy":0.19999999999999998,"sprintSpeed":0.075,"evasion":0.075,"defensiveReading":0.075,"ballHandling":0.075,"decisionMaking":0.03333333333333333,"tackleTechnique":0.03333333333333333,"kickingDistance":0.03333333333333333};
weights["VII-PROP"] = {"repeatEffort":0.19999999999999998,"contactCarrying":0.19999999999999998,"tackleTechnique":0.19999999999999998,"sprintSpeed":0.075,"ballHandling":0.075,"aerialContesting":0.075,"cleanoutTechnique":0.075,"looseheadTechnique":0.03333333333333333,"tightheadTechnique":0.03333333333333333,"supportPlay":0.03333333333333333};
weights["VII-HK"] = {"repeatEffort":0.19999999999999998,"ballHandling":0.19999999999999998,"tackleTechnique":0.19999999999999998,"contactCarrying":0.075,"shortPassing":0.075,"aerialContesting":0.075,"cleanoutTechnique":0.075,"hookingTechnique":0.03333333333333333,"supportPlay":0.03333333333333333,"discipline":0.03333333333333333};
weights["VII-SH"] = {"shortPassing":0.19999999999999998,"ruckDelivery":0.19999999999999998,"decisionMaking":0.19999999999999998,"acceleration":0.075,"repeatEffort":0.075,"evasion":0.075,"defensivePositioning":0.075,"restartKicking":0.03333333333333333,"tackleTechnique":0.03333333333333333,"supportPlay":0.03333333333333333};
weights["VII-FH"] = {"longPassing":0.19999999999999998,"decisionMaking":0.19999999999999998,"evasion":0.19999999999999998,"shortPassing":0.075,"sprintSpeed":0.075,"repeatEffort":0.075,"defensiveReading":0.075,"restartKicking":0.03333333333333333,"dropKicking":0.03333333333333333,"handKickAccuracy":0.03333333333333333};
weights["VII-C"] = {"contactCarrying":0.19999999999999998,"evasion":0.19999999999999998,"tackleTechnique":0.19999999999999998,"sprintSpeed":0.075,"offloading":0.075,"runningLines":0.075,"defensivePositioning":0.075,"repeatEffort":0.03333333333333333,"shortPassing":0.03333333333333333,"supportPlay":0.03333333333333333};
weights["VII-WING"] = {"sprintSpeed":0.19999999999999998,"evasion":0.19999999999999998,"finishing":0.19999999999999998,"acceleration":0.075,"supportPlay":0.075,"tackleTechnique":0.075,"repeatEffort":0.075,"ballHandling":0.03333333333333333,"defensivePositioning":0.03333333333333333,"aerialContesting":0.03333333333333333};
