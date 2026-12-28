"use strict";
/* RoamGate embedded deterministic engine — port of src/roamgate/core.py + replay.py.
   Loaded by demo pages so the static bundle works with zero backend. */
const LOCALES = {
  en: { route_msg: "Head to {gate} ({zone}). Est. wait {wait} min (saves {saved} min).", offline_note: "Offline pass cached." },
  es: { route_msg: "Dirígete a {gate} ({zone}). Espera est. {wait} min (ahorras {saved} min).", offline_note: "Pase sin conexión guardado." },
  pt: { route_msg: "Vá para {gate} ({zone}). Espera est. {wait} min (economiza {saved} min).", offline_note: "Passe offline salvo." },
  fr: { route_msg: "Allez à {gate} ({zone}). Attente est. {wait} min (gain de {saved} min).", offline_note: "Pass hors ligne enregistré." },
  de: { route_msg: "Gehe zu {gate} ({zone}). Gesch. Wartezeit {wait} Min. ({saved} Min. gespart).", offline_note: "Offline-Pass gespeichert." },
  ja: { route_msg: "{gate} ({zone}) へお進みください。待ち時間 約{wait}分（{saved}分短縮）。", offline_note: "オフラインパス保存済み。" },
};
const fmt = n => (+n).toFixed(1);
function waitMin(g){ if(!g.online || g.open_lanes<=0) return Infinity; return +(g.queue_length/(g.open_lanes*g.service_rate_per_lane_per_min)).toFixed(2); }
function hashToken(venue, fan, gate){
  // FNV-1a 64-bit -> 10 hex chars (deterministic offline QR fallback token)
  let h1=0x811c9dc5>>>0, h2=0x811c9dc5>>>0;
  const s = venue+":"+fan+":"+gate;
  for(let i=0;i<s.length;i++){ const c=s.charCodeAt(i); h1=Math.imul(h1^c,0x01000193)>>>0; h2=Math.imul(h2^(c+ i),0x01000193)>>>0; }
  return "RG-"+h1.toString(16).padStart(8,"0").toUpperCase()+h2.toString(16).padStart(8,"0").slice(0,2).toUpperCase();
}
function recommend({venue_id,fan_id,current_gate_id,gates,locale="en",requires_accessibility=false,offers=null,walk_penalty_min=1.5}){
  const lang = LOCALES[locale]?locale:"en";
  const map = Object.fromEntries(gates.map(g=>[g.gate_id,g]));
  const cur = map[current_gate_id];
  const baseline = cur? waitMin(cur): Infinity;
  const cands = gates.filter(g=>g.online && g.open_lanes>0 && (!requires_accessibility || g.accessibility_lane));
  if(!cands.length) throw new Error("No eligible online gates available.");
  const eff = g => +(waitMin(g) + (g.gate_id===current_gate_id?0:walk_penalty_min)).toFixed(2);
  const best = cands.reduce((a,b)=> eff(a)<=eff(b)?a:b);
  const bestTotal = eff(best);
  const saved = baseline===Infinity?0.0:Math.max(0,+(baseline-bestTotal).toFixed(2));
  const L = LOCALES[lang];
  let msg = L.route_msg.replace("{gate}",best.gate_id).replace("{zone}",best.zone).replace("{wait}",fmt(waitMin(best))).replace("{saved}",fmt(saved));
  msg += " " + L.offline_note;
  let offer=null;
  if(offers) for(const o of offers){
    if(o.zone===best.zone && o.min_wait_trigger_min<=waitMin(best) && waitMin(best)<=o.max_wait_trigger_min){
      offer={offer_id:o.offer_id,category:o.category,title:(o.title_by_locale[lang]||o.title_by_locale.en||o.offer_id),redemption_code:o.redemption_code};
      break;
    }
  }
  return {fan_id,locale:lang,recommended_gate_id:best.gate_id,estimated_wait_min:waitMin(best),time_saved_min:saved,
    fallback_offline_qr_token:hashToken(venue_id||"demo-bowl",fan_id,best.gate_id),message:msg,contextual_offer:offer};
}
function rebalance(gates, spare_staff=2){
  const work = gates.filter(g=>g.online).map(g=>({...g}));
  const actions=[];
  for(let i=0;i<Math.max(0,spare_staff);i++){
    if(!work.length) break;
    const worst = work.reduce((a,b)=> waitMin(a)>=waitMin(b)?a:b);
    const before = waitMin(worst);
    worst.open_lanes += 1;
    actions.push({gate_id:worst.gate_id,action:"open_lane",new_open_lanes:worst.open_lanes,wait_before_min:before,wait_after_min:waitMin(worst)});
  }
  return actions;
}
/* 60k replay port — mirrors roamgate/replay.py exactly */
function arrivalWave(total, dur){
  const w=[]; let sum=0;
  for(let t=0;t<dur;t++){ const x=Math.exp(-0.5*Math.pow((t-dur*0.55)/(dur*0.18),2)); w.push(x); sum+=x; }
  const arr=w.map(x=>Math.round(total*x/sum));
  arr[Math.floor(arr.length/2)] += total - arr.reduce((a,b)=>a+b,0);
  return arr;
}
function runReplay(cfg={}){
  const C={venue_id:"demo-bowl-60k",total_seats:60000,duration_min:90,outage_gate_id:"Gate-B",outage_start_min:35,outage_end_min:65,spare_staff:4,reroute_compliance:0.60,...cfg};
  const arrivals=arrivalWave(C.total_seats,C.duration_min);
  const shares={"Gate-A":0.34,"Gate-B":0.24,"Gate-C":0.22,"Gate-D":0.20};
  const offers=[
    {offer_id:"fnb-fastlane",category:"fnb",zone:"South",min_wait_trigger_min:0,max_wait_trigger_min:6,title_by_locale:{en:"10% off cold drinks — South Concourse",es:"10% desc. en bebidas — Zona Sur"},redemption_code:"SOUTH10"},
    {offer_id:"merch-express",category:"merch",zone:"West",min_wait_trigger_min:0,max_wait_trigger_min:6,title_by_locale:{en:"Express pickup at West Kiosk",es:"Recogida exprés en Quiosco Oeste"},redemption_code:"WESTFAST"},
  ];
  const makeGates=()=>[
    {gate_id:"Gate-A",zone:"North",open_lanes:10,queue_length:0,service_rate_per_lane_per_min:22.0,online:true},
    {gate_id:"Gate-B",zone:"East",open_lanes:8,queue_length:0,service_rate_per_lane_per_min:22.0,online:true},
    {gate_id:"Gate-C",zone:"South",open_lanes:9,queue_length:0,service_rate_per_lane_per_min:22.0,accessibility_lane:true,online:true},
    {gate_id:"Gate-D",zone:"West",open_lanes:9,queue_length:0,service_rate_per_lane_per_min:22.0,accessibility_lane:true,online:true},
  ];
  const step=(gates,minute,optimized)=>{
    const incoming=arrivals[minute];
    const outage=C.outage_start_min<=minute && minute<C.outage_end_min;
    let offlineTokens=0,offersShown=0,rerouted=0;
    gates.forEach(g=>{ g.online=!(outage&&g.gate_id===C.outage_gate_id); });
    const byId=Object.fromEntries(gates.map(g=>[g.gate_id,g]));
    for(const [gid,share] of Object.entries(shares)){
      const count=Math.round(incoming*share);
      if(!optimized){ byId[gid].queue_length+=count; continue; }
      if(byId[gid].online){
        const rec=recommend({venue_id:C.venue_id,fan_id:`m${minute}-${gid}`,current_gate_id:gid,gates,locale:(minute%2===0?"es":"en"),offers});
        if(rec.recommended_gate_id!==gid && waitMin(byId[rec.recommended_gate_id])+1.5<waitMin(byId[gid])){
          const shift=Math.round(count*C.reroute_compliance);
          byId[rec.recommended_gate_id].queue_length+=shift;
          byId[gid].queue_length+=count-shift;
          rerouted+=shift; if(rec.contextual_offer) offersShown+=shift;
        } else byId[gid].queue_length+=count;
      } else {
        offlineTokens+=count;
        const rec=recommend({venue_id:C.venue_id,fan_id:`offline-m${minute}-${gid}`,current_gate_id:gid,gates,locale:"en",offers});
        const shift=Math.round(count*C.reroute_compliance);
        byId[rec.recommended_gate_id].queue_length+=shift;
        byId[gid].queue_length+=count-shift;
        rerouted+=shift;
      }
    }
    const boost={};
    if(optimized) for(const a of rebalance(gates,C.spare_staff)) boost[a.gate_id]=(boost[a.gate_id]||0)+1;
    const waits=[];
    for(const g of gates){
      const lanes=g.open_lanes+(boost[g.gate_id]||0);
      if(g.online){
        const processed=Math.round(lanes*g.service_rate_per_lane_per_min);
        g.queue_length=Math.max(0,g.queue_length-processed);
        waits.push(g.queue_length/(lanes*g.service_rate_per_lane_per_min));
      } else {
        const processed=Math.round(g.open_lanes*g.service_rate_per_lane_per_min*(optimized?0.55:0.15));
        g.queue_length=Math.max(0,g.queue_length-processed);
        waits.push(g.queue_length/Math.max(1.0,g.open_lanes*g.service_rate_per_lane_per_min*0.55));
      }
    }
    return {avg_wait_min:waits.reduce((a,b)=>a+b,0)/waits.length,peak_wait_min:Math.max(...waits),rerouted,offline_tokens:offlineTokens,offers_shown:offersShown};
  };
  const bg=makeGates(), og=makeGates();
  let bAvg=0,oAvg=0,bPeak=0,oPeak=0,totR=0,totOff=0,totOff2=0;
  for(let m=0;m<C.duration_min;m++){
    const b=step(bg,m,false), o=step(og,m,true);
    bAvg+=b.avg_wait_min; oAvg+=o.avg_wait_min;
    bPeak=Math.max(bPeak,b.peak_wait_min); oPeak=Math.max(oPeak,o.peak_wait_min);
    totR+=o.rerouted; totOff+=o.offline_tokens; totOff2+=o.offers_shown;
  }
  bAvg/=C.duration_min; oAvg/=C.duration_min;
  const r2=x=>Math.round(x*100)/100;
  return {venue_id:C.venue_id,total_seats:C.total_seats,duration_min:C.duration_min,
    outage_window_min:[C.outage_start_min,C.outage_end_min],outage_gate_id:C.outage_gate_id,
    baseline_avg_wait_min:r2(bAvg),roamgate_avg_wait_min:r2(oAvg),
    avg_wait_reduction_pct:bAvg>0?Math.round(((bAvg-oAvg)/bAvg)*1000)/10:0,
    baseline_peak_wait_min:r2(bPeak),roamgate_peak_wait_min:r2(oPeak),
    peak_wait_reduction_pct:bPeak>0?Math.round(((bPeak-oPeak)/bPeak)*1000)/10:0,
    fans_rerouted:totR,offline_qr_tokens_issued:totOff,contextual_offers_triggered:totOff2,
    baseline_remaining_queue:bg.reduce((a,g)=>a+g.queue_length,0),
    roamgate_remaining_queue:og.reduce((a,g)=>a+g.queue_length,0),
    engine:"embedded-js"};
}
