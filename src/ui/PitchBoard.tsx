import { useState } from 'react';
import type { Bundle, Command, Draft } from '../domain/types';
import { displayName, player, round } from '../domain/types';
import { captainSlots } from '../domain/draft';
import { chemistryStarters, coachChemistryIdentity, evaluateChemistry } from '../domain/chemistry';
import { cardView } from '../application/selectors';
import { slots } from '../domain/formats';
import styles from './App.module.css';

type Point = { x: number; y: number };
// Layout-only rugby coordinates: never used as positional eligibility rules.
const XV: Point[] = [
  { x: 23, y: 12 }, { x: 50, y: 12 }, { x: 77, y: 12 },
  { x: 37, y: 25 }, { x: 63, y: 25 },
  { x: 24, y: 38 }, { x: 76, y: 38 }, { x: 50, y: 38 },
  { x: 39, y: 50 }, { x: 60, y: 62 },
  { x: 10, y: 83 }, { x: 38, y: 74 }, { x: 64, y: 74 },
  { x: 90, y: 83 }, { x: 50, y: 90 },
];
const VII: Point[] = [
  { x: 22, y: 17 }, { x: 50, y: 16 }, { x: 78, y: 17 },
  { x: 35, y: 42 }, { x: 65, y: 54 },
  { x: 32, y: 71 }, { x: 74, y: 86 },
];
const onPitch = ({x,y}:Point):React.CSSProperties => ({left:`${x}%`,top:`${y}%`});

export default function PitchBoard({ s, b, send, inspect }: {
  s: Draft;
  b: Bundle;
  send: (command: Command) => void;
  inspect: (cardId: string) => void;
}) {
  const [focused, setFocused] = useState('');
  const starters = slots(s.format).filter(slot => !slot.bench);
  const placements = s.format === 'xv' ? XV : VII;
  const filled = starters.flatMap((slot,index) => {
    const selection = s.selections.find(x=>x.slotId===slot.id);
    return selection ? [{slot,index,selection,card:player(b,selection.cardId)}] : [];
  });
  const coach = b.coaches.find(c=>c.id===s.coach);
  // Squad-wide nation/league/club thresholds; NOT pairwise relationship scores.
  const chemistry = evaluateChemistry(
    chemistryStarters(b,filled.map(x=>({id:x.selection.instanceId,card:x.card,inPosition:true}))),
    coach?{affiliation:coachChemistryIdentity(coach)}:undefined,
    s.format,
  );
  const teamChem=chemistry.total,maxChem=chemistry.max;
  const focus=filled.find(x=>x.slot.id===focused);
  const focusChem=focus&&chemistry.players.find(x=>x.id===focus.selection.instanceId);
  const pending=s.pendingCaptain&&b.players.find(p=>p.id===s.pendingCaptain);
  const active=s.offer?.target;

  return <div className={styles.arena}>
    <section className={styles.fieldSection} aria-label="Interactive rugby formation">
      <div className={styles.pitchHeading}>
        <div><span className={styles.pitchKicker}>TEAM MANAGEMENT / {s.format==='xv'?'FULL FIELD':'OPEN SPACE'}</span>
          <h2>YOUR STARTING {s.format==='xv'?'XV':'VII'}</h2>
          <p>{s.phase==='captainPlacement'?'Choose a glowing slot for your captain.':s.phase==='starters'&&!s.offer?'Select an empty position to draft your next player.':s.offer?'Your side stays in view while you choose.':'Select a player for their full profile.'}</p>
        </div>
        <div className={styles.liveChem}><span>TEAM CHEMISTRY <small>{coach?'COACH ACTIVE':'COACH PENDING'}</small></span>
          <b>{teamChem}<small>/{maxChem}</small></b><div className={styles.chemMeter}><i style={{width:`${100*teamChem/maxChem}%`}}/></div>
        </div>
      </div>
      <div className={styles.pitchScroller}>
        <div className={`${styles.rugbyPitch} ${s.format==='xv'?styles.rugbyXV:styles.rugbyVII}`}>
          <div className={styles.inGoalTop}>IN-GOAL · FORWARDS</div>
          <div className={styles.fieldMidline} aria-hidden="true"/><div className={styles.fieldCenter} aria-hidden="true"/>
          {starters.map((slot,i)=>{
            const selected=s.selections.find(x=>x.slotId===slot.id);
            const p=selected&&player(b,selected.cardId);
            const isPlace=s.phase==='captainPlacement'&&pending&&captainSlots(s,b,pending.id).includes(slot.id);
            const isChoose=s.phase==='starters'&&!s.offer&&!selected;
            const val=p&&cardView(b,p,slot.model);
            const chem=selected&&chemistry.players.find(x=>x.id===selected.instanceId);
            return <button key={slot.id} type="button" style={onPitch(placements[i])}
              data-rarity={p?.rarity}
              className={`${styles.fieldCard} ${p?styles.fieldFilled:''} ${isPlace||isChoose?styles.fieldAvailable:''} ${active===slot.id?styles.fieldTarget:''} ${focused===slot.id?styles.fieldFocused:''}`}
              disabled={!p&&!isPlace&&!isChoose}
              aria-label={`${i+1} ${slot.label}: ${p?displayName(b,p):isPlace?'Place captain':isChoose?'Draft player':'Empty'}`}
              onMouseEnter={()=>p&&setFocused(slot.id)}
              onFocus={()=>p&&setFocused(slot.id)}
              onClick={()=>p?(setFocused(slot.id),inspect(p.id)):isPlace?send({type:'placeCaptain',slotId:slot.id,revision:s.revision}):send({type:'target',slotId:slot.id,revision:s.revision})}>
              <span className={styles.fieldCardLabel}>{i+1} · {slot.label}</span>
              {p?<><div className={styles.fieldCardBody}><strong>{val?.ovr}</strong><span className={styles.fieldAvatar}>{displayName(b,p).split(' ').slice(0,2).map(n=>n[0]).join('')}</span></div>
                <b className={styles.fieldCardName}>{displayName(b,p)}</b>
                <span className={styles.fieldCardBottom}>{selected?.instanceId===s.captain?'★ CAPTAIN':val?.chemistryKind.toUpperCase()}
                  <span className={styles.chemDots} aria-label={`Chemistry ${chem?.points??0} of 3`}>
                    {[0,1,2].map(j=><i key={j} className={j<(chem?.points??0)?styles.dotActive:''}/>)}
                  </span>
                </span></>:<><strong className={styles.emptyNumber}>{isPlace||isChoose?'+':'—'}</strong><span className={styles.fieldEmptyCaption}>{isPlace?'PLACE CAPTAIN':isChoose?'DRAFT PLAYER':'EMPTY SLOT'}</span></>}
            </button>;
          })}
          <div className={styles.inGoalBottom}>BACK THREE · IN-GOAL</div>
        </div>
      </div>
      <p className={styles.pitchHint}>Select an empty position for five choices · Each starter has 0–3 chemistry diamonds · No chemistry lines</p>
      <div className={styles.replacementsHeader}><h3>REPLACEMENTS <span>{s.format==='xv'?'3 FRONT-ROW + 5 FLEXIBLE':'5 FLEXIBLE'}</span></h3></div>
      <div className={styles.benchRibbon}>{slots(s.format).filter(x=>x.bench).map(slot=>{
        const selected=s.selections.find(x=>x.slotId===slot.id);
        const p=selected&&player(b,selected.cardId);
        return <button key={slot.id} disabled={!p} onClick={()=>p&&inspect(p.id)}><span>{slot.label}</span>{p?<><b>{displayName(b,p)}</b><small>{Math.max(...p.positions.map(m=>cardView(b,p,m).ovr!))} OVR</small></>:<b>+ EMPTY</b>}</button>;
      })}</div>
    </section>
    <aside className={styles.arenaSidebar}>
      <span className={styles.pitchKicker}>TEAM MANAGEMENT</span>
      <h2>SQUAD OVERVIEW</h2>
      <div className={styles.sideMetric}><span>STARTERS</span><b>{filled.length}<small>/{starters.length}</small></b></div>
      <div className={styles.sideMetric}><span>TEAM CHEMISTRY</span><b>{teamChem}<small>/{maxChem}</small></b></div>
      <div className={styles.sideMetric}><span>COACH</span><b className={styles.coachMetric}>{coach?displayName(b,coach):'NOT SELECTED'}</b></div>
      <p className={styles.sidebarNote}>Chemistry counts everyone in their eligible starting position. Icons bridge leagues; Heroes strengthen their nation or league. Bench and rarity give no chemistry.</p>
      {focus&&focusChem&&<div className={styles.selectedPanel}>
        <span className={styles.pitchKicker}>PLAYER CHEMISTRY</span>
        <h3>{displayName(b,focus.card)}</h3>
        <p>{focus.slot.label} · {cardView(b,focus.card,focus.slot.model).ovr} OVR</p>
        <div className={styles.chemistryFocusDots} aria-label={`${focusChem.points} of 3 chemistry`}>
          {[0,1,2].map(j=><i key={j} className={j<focusChem.points?styles.dotActive:''}/>)}
          <b>{focusChem.points}/3</b>
        </div>
        <div className={styles.selectedConnections}>
          <div><b>Nation</b><span>{focusChem.nation} tier point(s)</span></div>
          <div><b>League</b><span>{focusChem.league} tier point(s)</span></div>
          <div><b>Club</b><span>{focusChem.club} tier point(s)</span></div>
          <div><b>Coach</b><span>{focusChem.coach} bonus (max 1)</span></div>
          <div><b>Rule</b><span>{focusChem.reason}</span></div>
        </div>
        <button onClick={()=>inspect(focus.card.id)}>FULL PROFILE ↗</button>
      </div>}
      <div className={styles.sideLegend}><span className={styles.pitchKicker}>CHEMISTRY GUIDE</span>
        <p><i className={styles.legendReady}/> Glowing: draft here</p>
        <p><i className={styles.legendPicked}/> Filled: player selected</p>
        <p><span className={styles.chemistryLegendDots}>◆ ◆ ◆</span> Three green diamonds: full chemistry</p>
      </div>
      <div className={styles.sideSmallprint}>Team chemistry: {teamChem}/{maxChem} · {round(chemistry.raw,1)}% · XV chemistry thresholds active.</div>
    </aside>
  </div>;
}
