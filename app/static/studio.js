(() => {
"use strict";
const dialog=$("#studio"), body=$("#toolBody");
const names={times:"Time records · Developer view",preset:"999% Me",world:"World & time",atlas:"Leonida map",health:"Save health",inventory:"Inventory",compare:"What changed?",backups:"Recovery copies",history:"Review changes",search:"Find anything"};
let generation=0, cleanup=()=>{};
let previousComparison=null;
let searchCache=null;
function studioStamp(){
  const fingerprint=state.sourceIdentity?.sha256?.slice(0,12).toUpperCase();
  return fingerprint?"SOURCE   /   "+fingerprint:"WHITESHARK";
}
function forgetComparison(){
  previousComparison=null;
  $("#returnCompare").hidden=true;
}
function pendingNotice(){
  if(state.pending.size)
    node(body,"p","Showing applied values. "+state.pending.size+" pending "+(state.pending.size===1?"change is":"changes are")+" excluded.","applied-notice");
}
$("#returnCompare").onclick=async()=>{
  const saved=previousComparison;
  if(!saved || state.applying || state.historyBusy || dialog.open)return;
  const seq=generation;
  try{
    const status=await api("/api/status?brief=1");
    if(previousComparison!==saved || generation!==seq || dialog.open || state.applying || state.historyBusy)return;
    if(saved.snapshot!==status.editor?.snapshot || saved.session!==status.editor?.session){
      forgetComparison();
      toast("The working copy changed. Compare again.",true);
      return;
    }
    forgetComparison();
    generation++;
    dialog.className="compare";
    $("#toolTitle").textContent=names.compare;
    $("#studioStamp").textContent=studioStamp();
    body.replaceChildren();
    pendingNotice();
    body.append(...saved.nodes);
    dialog.showModal();
    body.scrollTop=saved.top;
    saved.link.focus({preventScroll:true});
    saved.link.scrollIntoView({block:"nearest"});
  }catch(error){
    if(previousComparison===saved && error.code==="session_changed")forgetComparison();
    if(error.name!=="AbortError")toast(error.message,true);
  }
};
function node(parent,tag,text="",cls=""){
  const n=document.createElement(tag); n.className=cls; n.textContent=text; parent.append(n); return n;
}
const row=p=>node(p,"div","","s-row");
function button(p,text,handler,cls="secondary"){
  const b=node(p,"button",text,cls);
  b.type="button"; b.onclick=async ev=>{try{await handler(ev);}catch(error){toast(error.message,true); if(dialog.open)node(body,"p",error.message,"error");}};
  return b;
}
function select(p,label,options,change){
  const n=node(p,"select"); n.setAttribute("aria-label",label);
  for(const [k,v] of options) node(n,"option",v).value=k;
  n.onchange=change;return n;
}
function search(p,label,change){
  const i=node(p,"input");i.type="search";i.placeholder=label;i.setAttribute("aria-label",label);i.oninput=change;return i;
}
function saveAs(filename,data){
  const a=document.createElement("a");
  a.download=filename;a.href=URL.createObjectURL(new Blob([data],{type:"text/plain;charset=utf-8"}));
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
const post=(action,payload={})=>api("/api/studio/"+action,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
const get=action=>api("/api/studio/"+action);
const json=data=>JSON.stringify(data,null,2);
function details(parent,label,data){
  const d=node(parent,"details");node(d,"summary",label);node(d,"pre",typeof data==="string"?data:json(data));return d;
}
function jump(hit){
  const d=state.domains.find(x=>x.id===hit.area);
  if(!d)return;
  dialog.close();
  if(hit.characterPage)state.characterPage=hit.characterPage;
  if(hit.area==='garage'){
    state.garageTab=hit.group==='Garages'?(hit.done?1:2):0;
    state.fleetFilter="";
  }
  selectDomain(d,hit.tab);
  if(hit.sport)state.editGroup=hit.sport;
  if(hit.moneyGroup)state.editGroup=hit.moneyGroup;
  if(hit.travelGroup)state.editGroup=hit.travelGroup;
  if(hit.combatGroup)state.editGroup=hit.combatGroup;
  if(hit.hoop)state.reviewTarget={session:state.session,request:fieldRequest,hoop:hit.hoop,hoopField:hit.hoopField};
  const tab=d.subnav?.find(x=>x.id===hit.tab);
  if(hit.choice&&tab?.children){
    const idx=tab.children.findIndex(x=>x.id===hit.choice);
    if(hit.tab==="standouts"){
      const select=$("#tertiarySelect");
      if([...select.options].some(option=>option.value===hit.choice)){
        select.value=hit.choice;
        select.dispatchEvent(new Event("change"));
      }
    }else if(idx>=0) $("#carCategories").children[idx]?.click();
  }
  if(hit.query){
    $("#fieldSearch").value=hit.query;
    $("#searchButton").click();
  }
  if(hit.garageGuid)state.reviewTarget={session:state.session,request:fieldRequest,
    mode:"garage",path:hit.garageGuid,searchGarage:true};
  $(".field-panel").scrollIntoView({block:"start"});
}
function result(p,title,description){
  const line=node(p,"div","","s-result");
  const box=node(line,"div");node(box,"strong",title);node(box,"small",description);
  return line;
}
globalThis.updateStudio=()=>{
  if(previousComparison && (previousComparison.snapshot!==state.snapshot || previousComparison.session!==state.session))
    forgetComparison();
  if(searchCache && searchCache.snapshot!==state.snapshot)searchCache=null;
  $("#returnCompare").disabled=!!(state.applying||state.historyBusy);
  $("#redo").disabled=!state.canRedo||!!state.pending.size||state.applying||state.historyBusy;
  const b=$('[data-tool="history"]');
  b.textContent=state.pending.size?"Review · "+state.pending.size:"Changes";
  b.classList.toggle("changed",!!state.pending.size);
  for(const tool of document.querySelectorAll("[data-tool]")) tool.disabled=!!(state.applying||state.historyBusy);
};
$("#moreSaveTools").onclick=event=>{
  const button=event.currentTarget;
  const open=button.closest(".toolbelt").classList.toggle("tools-open");
  button.setAttribute("aria-expanded",String(open));
};
$("#switchSave").onclick=()=>{
  if(state.applying||state.historyBusy)return;
  if(state.pending.size){toast("Apply or discard pending changes before switching saves.",true);$("#reviewBlocked").focus();return;}
  const fingerprint=state.sourceIdentity?.sha256?.slice(0,12).toUpperCase();
  if((state.hasHistory||state.canRedo)&&!confirm(([state.sourceName,fingerprint].filter(Boolean).join(" · "))+" has edit history. Download any changes you want to keep. Opening another save starts a new undo history. Continue to the file picker?")){
    $("#switchSave").focus();
    return;
  }
  $("#saveFile").value="";
  $("#selectedFile").textContent="No file selected";
  $("#openError").textContent="";
  $("#returnEditor").hidden=false;
  $("#editorPanel").hidden=true;
  $("#openPanel").hidden=false;
  $("#openPanel").scrollIntoView();
};
$("#returnEditor").onclick=()=>{
  $("#editorPanel").hidden=false;
  $("#openPanel").hidden=true;
  $("#switchSave").focus();
};
$("#redo").onclick=async()=>{
  if(state.pending.size||state.historyBusy||state.applying)return;
  state.historyBusy=true;$("#editorPanel").inert=true;refreshApplyButton();
  try{
    const before=state.revision;
    const result=await post("redo",{snapshot:state.snapshot});
    await refreshStatus();await loadFields();
    historyNotice("Restored",result?.redone,before,state.revision);
  }
  catch(err){toast(err.message,true);}
  finally{state.historyBusy=false;$("#editorPanel").inert=false;refreshApplyButton();restoreHistoryFocus("#redo");}
};
async function open(tool,options={}){
  if(tool==="search"&&(!state.snapshot||state.applying||state.historyBusy))return;
  if(tool==="compare")forgetComparison();
  cleanup();cleanup=()=>{};
  const seq=++generation;
  dialog.className=tool;$("#toolTitle").textContent=names[tool];
  $("#studioStamp").textContent=studioStamp();
  if(!dialog.open)dialog.showModal();
  body.replaceChildren();body.scrollTop=0;
  node(body,"p",tool==="search"?"Building the local search index…":"Reading your working copy…");
  try{
    if(tool==="search"){
      body.replaceChildren();
      const {snapshot,session}=state;
      const stillCurrent=()=>generation===seq&&dialog.open&&state.session===session&&state.snapshot===snapshot;
      const addResults=browse([],tool,async hit=>{
        if(!stillCurrent())throw Error("The working copy changed. Open Find again.");
        const {editor}=await api("/api/status?brief=1");
        if(!stillCurrent())return;
        if(editor?.session!==session||editor.snapshot!==snapshot)
          throw Error("The working copy changed. Open Find again.");
        jump(hit);
      });
      const domains=state.domains.filter(d=>d.nav!==false);
      if(domains.some(d=>d.id==="character")){
        const shortcuts=[
          ["Wallet","Personal cash, accounts and stored cash","money pocket balance funds bank checking savings BuckMe pending stash Jason Lucia"],
          ["Vitals & training","Health, armour, strength, cardio, focus and weight","love relationship stamina melee special meter"],
          ["Skills","Individual skills and group targets","raise skills"],
          ["Profile & gear","Criminal profile, breaking points and vest","professional body armor"]
        ].map(([characterPage,detail,aliases])=>({area:"character",characterPage,label:"Character / "+characterPage,detail,aliases:"Jason Lucia "+aliases}));
        addResults(shortcuts,"Character");
      }
      if(domains.some(d=>d.id==="activities")){
        const sports=[
          ["Basketball","Hoops, shots, best streak and county totals","layups jump shots scored found hoop counters"],
          ["Pool","Opponents, tables and wins","billiards pool tables"],
          ["Gyms","Memberships and visits","gym membership fitness"],
          ["Mini golf","Courses, rounds and holes","minigolf"],
          ["Golf challenges","Courses, drives and holes","golf challenge"]
        ].map(([sport,detail,aliases])=>({area:"activities",tab:"sports",sport,label:"Sports / "+sport,detail,aliases}));
        addResults([...sports,{area:"activities",tab:"games",label:"Games / Arcade",detail:"Unlocks, play time and scores",
          aliases:"arcade games cabinet access"}],"Activities");
      }
      // Load cheat names first so an unlock question can be answered during indexing.
      const cache=searchCache?.snapshot===snapshot?searchCache:{snapshot,parts:new Map()};
      searchCache=cache;
      const unavailable=[];
      for(const d of [...domains.filter(d=>d.id==="cheats"),...domains.filter(d=>!["character","cheats"].includes(d.id))]){
        let part;
        try{
          part=cache.parts.get(d.id)??await get("search-"+d.id+"?snapshot="+encodeURIComponent(snapshot));
        }catch(error){
          if(!stillCurrent())return;
          if(["session_changed","stale_field"].includes(error.code))throw error;
          unavailable.push(d.title);
          continue;
        }
        if(!stillCurrent())return;
        if(d.id==="activities"){
          for(const hit of part){
            const hoop=hit.tab==="sports"&&/^Basketball hoop (\d+)$/i.exec(hit.label);
            if(hoop)Object.assign(hit,{hoop:hit.label,sport:"Basketball",query:"",aliases:"hoops scored found"});
          }
        }
        cache.parts.set(d.id,part);
        addResults(part,d.title);
      }
      addResults([],null);
      if(unavailable.length)node(body,"p","Search could not index "+unavailable.join(", ")+".","muted");
      return;
    }
    const snapshot=state.snapshot;
    const data=tool==="compare"?await post(tool,{id:options.id,data:options.data,snapshot}):await get(tool);
    if(generation!==seq)return;
    if(tool==="compare" && snapshot!==state.snapshot)throw Error("The working copy changed. Open Compare again.");
    if(tool==="atlas" && options.bottleSite){
      if(!bottleSites.some(p=>p.id===options.bottleSite))throw Error("Unknown bottle stop.");
      options={...options,scanId:options.bottleSite,shortlist:true,fromScan:true};
    }else if(tool==="atlas" && options.hideout){
      const matches=data.filter(p=>p.group==="Hideouts"&&p.id===options.hideout);
      if(matches.length!==1)throw Error("No unique hideout location for this save.");
      options={...options,shortlist:true};
    }else if(tool==="atlas" && options.scanId){
      const matches=data.filter(p=>p.tab==="waink-locations" && p.id===options.scanId);
      if(matches.length!==1)throw Error("No unique map entry for this scan.");
      options={...options,shortlist:true,fromScan:true};
    }else if(tool==="atlas" && options.cardKey){
      const matches=data.filter(p=>p.group==="Cards" && p.cardKey===options.cardKey);
      if(matches.length!==1)throw Error("No unique map entry for this card.");
      options={...options,card:matches[0].id,shortlist:true,fromCard:true};
    }else if(tool==="atlas"){
      const vehicles=await vehiclePins().catch(()=>{if(generation===seq)toast("Car locations unavailable. Other map layers remain available.",true);return [];});
      if(generation!==seq)return;
      data.push(...vehicles);
      if(options.vehicle&&!vehicles.some(v=>v.id===options.vehicle))throw Error("Vehicle location unavailable for this save.");
    }
    if(generation!==seq)return;
    body.replaceChildren();
    if(!options.restage&&tool!=="history"&&tool!=="atlas"&&tool!=="times")pendingNotice();
    if(tool==="compare" && options.data)options={id:options.id,fileName:options.fileName,selected:true};
    ({preset,atlas,world,times,inventory:browse,search:browse,health,compare,backups,history:review})[tool](data,tool,options);
  }catch(err){if(generation===seq)body.textContent=err.message;}
}
for(const b of document.querySelectorAll("[data-tool]"))b.onclick=()=>open(b.dataset.tool);
if($("#stuntOutside"))$("#stuntOutside").onclick=()=>open("history");
if($("#presetConflict"))$("#presetConflict").onclick=()=>open("history");
if($("#reviewBlocked"))$("#reviewBlocked").onclick=()=>open("history");
$("#closeStudio").onclick=()=>dialog.close();
dialog.onclose=()=>{
  // The browser queues close events. A fresh open already cleaned up the previous tool.
  if(dialog.open)return;
  generation++;cleanup();cleanup=()=>{};body.replaceChildren();
};
document.addEventListener("keydown",ev=>{
  if((ev.ctrlKey||ev.metaKey)&&ev.key.toLowerCase()==="k"&&!$("#editorPanel").hidden&&!state.applying&&!document.querySelector("dialog[open]")){
    ev.preventDefault();open("search");
  }
});
function stageTool(path,value,label,original,rewardPreferences,previewSha256,rewardNames){
  const item={mode:"studio",section:"studio",path,label,expected:state.revision,value:original};
  const key=pendingKey(item);
  if(original===value)state.pending.delete(key);
  else state.pending.set(key,{item,value,rewardPreferences,previewSha256,rewardNames});
  refreshApplyButton();dialog.close();toast("Review changes, then use Apply changes.");
}
function nextRangeOptions(parent,rows){
  if(!rows?.length)return;
  const section=node(parent,"section","","review-offers next-range-options");
  node(section,"h3","Available after Apply · "+rows.length);
  node(section,"p","This edit leaves these rewards unchanged. Reopen 999% Me after applying to choose them separately.");
  for(const row of rows){
    const line=node(section,"div");
    node(line,"strong",row.name);
    node(line,"span",row.kind);
  }
}

const portablePresetFormat="whiteshark-999-preset";
const portablePresetVersion=1;
const portablePresetLimit=65536;

function parsePortablePreset(text){
  let value;
  try{value=JSON.parse(text);}catch{throw Error("Choose a valid 999% Me JSON preset.");}
  const exact=(object,keys)=>object&&typeof object==="object"&&!Array.isArray(object)&&
    Object.keys(object).length===keys.length&&keys.every(key=>Object.hasOwn(object,key));
  if(!exact(value,["format","version","choices","rewards"])||value.format!==portablePresetFormat)
    throw Error("This file is not a 999% Me selection preset.");
  if(value.version!==portablePresetVersion)throw Error("This preset format version is unsupported.");
  if(!Array.isArray(value.choices)||!value.choices.length||value.choices.length>256||
     !value.choices.every(name=>typeof name==="string"&&name.length>0&&name.length<=180&&name===name.trim()&&
       !/[\u0000-\u001f\u007f]/.test(name))||new Set(value.choices).size!==value.choices.length)
    throw Error("Preset options must be unique, nonempty names.");
  if(!Array.isArray(value.rewards)||value.rewards.length>128||
     !value.rewards.every(entry=>exact(entry,["mode","grant"])&&typeof entry.mode==="string"&&
       /^[a-z][a-z0-9_]{0,80}$/.test(entry.mode)&&typeof entry.grant==="boolean")||
     new Set(value.rewards.map(entry=>entry.mode)).size!==value.rewards.length)
    throw Error("Reward choices must have unique identifiers and a true or false decision.");
  return value;
}

function preset(data,tool,{restage,rangeChoice}={}){
  if(data.revision!==state.revision)throw Error("Reload the current save before choosing a preset.");
  if(rangeChoice && (rangeChoice.revision!==data.revision || rangeChoice.working!==state.working ||
     rangeChoice.character!==data.rangeAwards?.character ||
     data.rangeAwards.rows.filter(r=>r.choice===rangeChoice.choice&&!r.granted).length!==1))
    throw Error("The award or active character changed. Reopen Shooting Ranges to review the current save.");
  const ready=()=>restage?state.pending.size===1 && restage.item.expected===state.revision &&
    state.pending.get(pendingKey(restage.item))===restage:!state.pending.size;
  if(!ready()){
    node(body,"p","Apply or discard your pending changes first. This preset gets its own undo step.");
    button(body,"Review pending changes",()=>open("history"));return;
  }
  const header=node(body,"div","","preset-banner");
  node(header,"small","WORKING COPY  /  "+data.target);
  const headline=node(header,"h3",data.completion==null?"Completion unavailable":data.completion.toFixed(2)+"% game completion");
  const baseline=headline.textContent;
  node(header,"p","Choose activities and discoveries. Story, random events, outfits and owned vehicles stay untouched.");
  const form=node(body,"div");
  if(restage)node(form,"p","Editing a staged selection. Your previous choices stay pending until you preview and replace them.");
  const controls=row(form), choices=[], seq=generation;
  const snapshot=state.snapshot, session=state.session, working=state.working;
  let previewing=false, importAwaiting=false;
  function currentPreset(){
    return generation===seq&&dialog.open&&state.working===working&&state.revision===data.revision&&
      state.session===session&&state.snapshot===snapshot&&ready();
  }
  async function checkPresetSource(){
    if(!currentPreset())throw Error("The working copy or pending selection changed. Reopen 999% Me.");
    const {editor}=await api("/api/status?brief=1");
    if(!currentPreset()||editor?.snapshot!==snapshot||editor.session!==session)
      throw Error("The working copy changed. Reopen 999% Me.");
  }
  let startingSelection;
  const canLeave=()=>restage?
    !startingSelection||selectionKey()===startingSelection||confirm("Discard these revisions? Your earlier preset will stay pending.") :
    !choices.some(x=>x.checked)||confirm("Leave 999% Me and discard your current selection?");
  // Guard user exits only. Staging and confirmed review links close programmatically.
  const guardExit=event=>{
    if(!canLeave()){
      event.preventDefault();
      event.stopImmediatePropagation();
    }
  };
  const closeButton=$("#closeStudio");
  closeButton.addEventListener("click",guardExit,true);
  dialog.addEventListener("cancel",guardExit);
  cleanup=()=>{
    closeButton.removeEventListener("click",guardExit,true);
    dialog.removeEventListener("cancel",guardExit);
  };
  const toggle=button(controls,"Select discoveries",()=>{
    const checked=bulk.some(x=>!x.checked);
    for(const box of bulk)box.checked=checked;
    update();
  });
  const count=node(controls,"strong");
  node(form,"small","Bulk selection covers vehicle and map discoveries only.","preset-scope");
  const portable=node(form,"section","","preset-portable");
  portable.setAttribute("aria-label","Portable presets");
  portable.hidden=!!rangeChoice;
  const portableActions=node(portable,"div","","preset-import-actions");
  const exportPreset=button(portableActions,"Export preset",async()=>{
    await checkPresetSource();
    if(form.hidden||previewing)return;
    const selected=choices.filter(choice=>choice.checked).map(choice=>choice.value);
    if(!selected.length)return;
    const rewards=Object.entries(rewardChoices()).map(([mode,grant])=>({mode,grant}));
    saveAs("999-percent-me-preset.json",JSON.stringify({format:portablePresetFormat,version:portablePresetVersion,
      choices:selected,rewards},null,2)+"\n");
  });
  const file=node(portableActions,"input");
  file.type="file";file.accept=".json,application/json";file.hidden=true;
  file.setAttribute("aria-label","999% Me preset file");
  const importPreset=button(portableActions,"Import preset",()=>file.click());
  const importStatus=node(portable,"p","","preset-import-status");
  importStatus.setAttribute("role","status");
  const importReview=node(portable,"section","","preset-import-review");
  importReview.hidden=true;
  let importRequest=0;
  file.onchange=async()=>{
    const selected=file.files[0];
    file.value="";
    if(!selected||previewing||form.hidden)return;
    const request=++importRequest;
    importAwaiting=true;
    action.disabled=true;
    importReview.hidden=true;
    importReview.replaceChildren();
    importStatus.textContent="Reading preset file…";
    try{
      if(!selected.size||selected.size>portablePresetLimit)throw Error("Choose a preset file no larger than 64 KB.");
      const contents=parsePortablePreset(await selected.text());
      await checkPresetSource();
      if(request!==importRequest||previewing||form.hidden)return;
      reviewImport(contents,request);
    }catch(error){
      if(request===importRequest&&seq===generation&&error.name!=="AbortError"){
        importAwaiting=false;
        importStatus.textContent=error.message+" Current choices kept.";
        update();
      }
    }
  };
  const reset=button(controls,"Clear selection",()=>{
    for(const choice of choices)choice.checked=false;
    for(const pref of preferences.values()){
      pref.chosen=pref.defaultOn;
      pref.master.dispatchEvent(new Event("change"));
    }
    for(const master of stunts.querySelectorAll("article > label input"))master.dispatchEvent(new Event("change"));
    update();
    toggle.disabled?shortcuts.querySelector("button")?.focus():toggle.focus();
  });
  const shortcuts=node(form,"nav","","preset-jump");
  shortcuts.setAttribute("aria-label","Preset sections");
  const basket=node(form,"section","","preset-basket");
  basket.hidden=true;
  const showPicked=button(shortcuts,"Selected",()=>{
    basket.hidden=!basket.hidden;
    showPicked.setAttribute("aria-expanded",String(!basket.hidden));
    drawPicked();
    if(!basket.hidden)basket.scrollIntoView({block:"start"});
  });
  showPicked.setAttribute("aria-expanded","false");
  function focusChoice(first){
    for(let p=first?.parentElement;p&&p!==form;p=p.parentElement)if(p.tagName==="DETAILS")p.open=true;
    (first||reset).focus({preventScroll:true});
    (first||reset).scrollIntoView({block:"center"});
  }
  function drawPicked(){
    const list=choices.filter(x=>x.checked);
    basket.replaceChildren();
    showPicked.disabled=!list.length;
    showPicked.textContent="Selected · "+list.length;
    showPicked.classList.toggle("picked",!!list.length);
    if(!list.length){basket.hidden=true;showPicked.setAttribute("aria-expanded","false");}
    if(basket.hidden)return;
    for(const [i,x] of list.entries()){
      const line=node(basket,"div","","preset-return");
      const info=node(line,"span",x.value+" · "+x.dataset.amount);
      for(const pref of preferences.values())if(pref.master===x)
        node(info,"small",(pref.check.checked?"Grant · ":"Skip · ")+pref.name);
      button(line,"Edit",()=>focusChoice(x)).setAttribute("aria-label","Review "+x.value);
      button(line,"Remove",()=>{
        if(x.disabled)return;
        x.checked=false;
        x.dispatchEvent(new Event("change",{bubbles:true}));
        const next=basket.children[Math.min(i,basket.children.length-1)];
        (next?.lastElementChild||shortcuts.querySelector("button:not(:disabled)"))?.focus();
      }).setAttribute("aria-label","Deselect "+x.value);
    }
  }
  const coverage=node(form,"section","","preset-coverage");
  coverage.setAttribute("aria-label","Preset coverage");
  const earned=node(form,"section","","earned-rewards");
  earned.hidden=true;
  const rewardLinks=[];
  const protection=node(form,"details");
  node(protection,"summary","Protected and unavailable progress");
  node(protection,"p","Excluded · Story, random events, 1010 murals, the Cheetah and Southside Storage.");
  node(protection,"p","Mission rewards kept for play · Wyman scans and rebuilds, Peewee gifts, Mud Club merch, Cal’s pub rewards and the cursed knife.");
  node(protection,"p","Outside bulk editing · Individual race wins, stunt challenges, mission scans and wardrobe. Their shared counters and mission triggers need separate checks.");
  const vehiclesTitle=node(form,"h3","Vehicle discoveries");
  node(form,"p","Adds confirmed base models to the compendium and updates linked counters. No ownership or driving history is added. Skipped models are restricted or unconfirmed.");
  const grid=node(form,"div","","preset-grid");
  function option(parent,g,description,amount){
    const card=node(parent,"article","","preset-choice");
    const label=node(card,"label"),box=node(label,"input");
    box.type="checkbox";box.disabled=!amount;box.value=g.name;box.dataset.amount=amount;
    box.onchange=update;
    if(amount)choices.push(box);
    else {
      box.remove();
      const done=g.items?g.saved===g.total:["Already unlocked","Already discovered","Already complete"].includes(g.reason);
      node(label,"b",done?"✓":"–",done?"preset-done":"");
      label.style.cursor="default";
    }
    node(label,"strong",g.name.replace(/^(Map|Animals) · /,""));
    node(label,"span",description);
    if(g.reason&&(!amount||!g.items))node(card,"small",g.reason);
    if(g.items?.length){
      const d=node(card,"details");node(d,"summary","View "+amount+" discoveries");
      node(d,"p",g.items.join(" · "));
    }
  }
  for(const g of data.groups){
    const skip=g.total-g.saved-g.items.length;
    option(grid,g,g.saved+"/"+g.total+" found"+(skip?" · "+skip+" skipped":""),g.items.length);
  }
  const species=data.animals||[];
  const animalTitle=node(form,"h3","Animal discoveries");
  const animalNote=node(form,"p","Mark missing animals as seen and update discovery counters. Other counts toward overall animal discoveries only. Examined, kills and catches stay unchanged.");
  const animals=node(form,"div","","preset-grid preset-animals");
  if(!species.length)animalTitle.hidden=animalNote.hidden=animals.hidden=true;
  for(const g of species)option(animals,g,g.saved+"/"+g.total+" seen"+(g.viaVariant?" · "+g.viaVariant+" via variant":""),g.items.length);
  const activitiesTitle=node(form,"h3","Activities");
  if(data.review?.checks?.length){
    const checks=node(form,"section","","preset-choice activity-checks");
    node(checks,"strong","Saved counters to check","caution");
    node(checks,"small","Open a record to compare it. These links leave your save unchanged.");
    const links=node(checks,"div","","sports-links");
    for(const entry of data.review.checks){
      button(links,entry.text,()=>{
        if(!canLeave())return;
        jump({area:entry.area||"activities",tab:entry.tab,choice:entry.choice,query:entry.query});
        if(entry.tab==="racing")state.raceView="records";
        if(entry.group)state.editGroup=entry.group;
      });
    }
  }
  node(form,"p","Choose medals and awards below. Personal bests, scores and mission triggers stay unchanged.");
  const activities=node(form,"div","","preset-grid preset-activities");
  const preferences=new Map();
  const medalSummaries=[];
  let rangeSelection;
  function linked(card,rows,note){
    const master=card.querySelector("input");
    if(!master&&!rows.length)return;
    const block=node(card,"div","","activity-rewards");
    node(block,"strong",master&&rows.length?"Optional rewards":"Reward status");
    const table=node(block,"div","","activity-lines");
    const sync=()=>{
      block.hidden=!!master&&!master.checked&&!rows.length;
      for(const pref of preferences.values()){
        if(pref.master!==master)continue;
        const {check}=pref;
        if(!master.checked&&!pref.defaultOn)pref.chosen=false;
        check.checked=master.checked&&pref.chosen;
        check.disabled=!master.checked;
        check.hidden=!master.checked;
        check.closest("label").classList.toggle("reward-inactive",!master.checked);
        pref.detail.textContent=master.checked?pref.projected:pref.saved;
        pref.instruction.hidden=master.checked;
      }
    };
    for(const r of rows){
      const linkedGrant=r.due&&master;
      const line=node(table,!r.reason||linkedGrant?"label":"div","","activity-line");
      const copy=node(line,"div");
      node(copy,"b",r.name);
      const detail=node(copy,"small",r.detail);
      if(r.projection&&rangeSelection){
        const projected=node(copy,"small",r.projection,"medal-projection");
        medalSummaries.push(()=>{projected.hidden=!rangeSelection.checked;});
      }
      if(!linkedGrant&&r.reason){
        node(line,"small",r.reason);
        continue;
      }
      const check=node(line,"input");
      check.type="checkbox";
      check.onchange=update;
      if(linkedGrant){
        const instruction=node(copy,"small","Select "+master.value+" to choose this reward.","reward-instruction");
        const pref={master,check,name:r.name,chosen:r.defaultOn!==false,defaultOn:r.defaultOn!==false,
          instruction,detail,saved:r.detail.replace(/(\d+) → (\d+)/,"$1 / $2"),
          projected:r.detail.replace(/(\d+)\/(\d+) gold/,"$1 → $2 gold")};
        check.onchange=()=>{pref.chosen=check.checked;update();};
        preferences.set(r.mode,pref);
      }else{
        node(copy,"small","Saved requirement met · optional unlock");
        check.value=r.name;
        check.dataset.amount=1;
        choices.push(check);
        if(!rewardLinks.length){
          earned.hidden=false;
          node(earned,"strong","Requirements met · reward flags off");
          node(earned,"small","Jump to a reward to review its saved requirement. You can unlock it without changing the activity results.");
        }
        const link=button(earned,"Review "+r.name,()=>{
          check.focus({preventScroll:true});
          line.scrollIntoView({block:"center"});
        });
        rewardLinks.push({link,check});
      }
    }
    if(note)node(block,"small",note);
    master?.addEventListener("change",()=>{sync();update();});
    sync();
  }
  const rangeReport=data.rangeAwards||{rows:[]};
  const recorded=rangeReport.rows.filter(r=>r.granted).length;
  function trialSummary(parent,events){
    if(!events?.length)return;
    const box=node(parent,"details","","trial-summary");
    node(box,"summary","Review "+events.length+" medal "+(events.length===1?"change":"changes"));
    for(const event of events){
      const line=node(box,"div");
      node(line,"strong",event.name);
      node(line,"span",event.medal+" → Gold");
      const kind=event.unit==="ms"?"Best time":"Best score";
      node(line,"small",event.best==null?"Best result unavailable":
        kind+" stays at "+formattedStat(event.unit,event.best));
    }
  }
  function showRangeAwards(card){
    const d=node(card,"details","","range-records");
    const recordedRows=[];
    node(d,"summary",!rangeReport.rows.length?"Range awards · Unavailable":"Range awards · "+recorded+"/"+rangeReport.rows.length+" recorded");
    if(rangeReport.reason)node(d,"p",rangeReport.reason);
    if(rangeReport.accessWarnings?.length){
      node(d,"p","Gold medals conflict with course records. Award edits leave access and finishes unchanged.","caution");
      for(const warning of rangeReport.accessWarnings)node(d,"small",warning,"caution");
    }
    if(rangeReport.character)node(d,"p","Experimental · Adds selected missing awards to "+rangeReport.character+" and updates the linked save flags. No weapons are placed in inventory. Verify in-game.");
    node(d,"small","Award history and flags are separate. Availability to buy is unknown.");
    if(rangeReport.rows.length && rangeReport.rows.every(r=>r.recordedFor)){
      const count=who=>rangeReport.rows.filter(r=>r.recordedFor.includes(who)).length;
      const both=rangeReport.rows.filter(r=>r.recordedFor.length===2).length;
      node(d,"small","Award history · Lucia "+count("lucia")+" · Jason "+count("jason")+" · Shared "+both+" (counted once)");
      if(recorded){
        const filters=node(d,"div","","award-filters");
        filters.setAttribute("role","group");
        filters.setAttribute("aria-label","Filter recorded awards");
        for(const [who,title,n] of [["","All",recorded],["lucia","Lucia",count("lucia")],["jason","Jason",count("jason")]]){
          const b=button(filters,title+" · "+n,()=>{
            for(const other of filters.children)other.setAttribute("aria-pressed",String(other===b));
            for(const [line,people] of recordedRows)line.hidden=!!who&&!people.includes(who);
          });
          b.setAttribute("aria-pressed",String(!who));
        }
        if(recorded<rangeReport.rows.length)node(d,"small","Only recorded awards are filtered. Missing awards stay visible.");
      }
    }
    if(rangeReport.wraps){
      const refs=node(d,"details");
      node(refs,"summary","Signature wraps · saved flags");
      node(refs,"p","Guide associations only. A missing flag record does not prove the wrap is locked.");
      for(const [course,wrap] of Object.entries(rangeReport.wraps)){
        const line=node(refs,"div","","range-record");
        const copy=node(line,"div");
        node(copy,"b",wrap.name);
        node(copy,"small",wrap.progress?wrap.progress.venue+" · "+course:course);
        if(wrap.progress)node(copy,"small",rangeProgressText(wrap.progress),"range-saved-tiers");
        if(wrap.recordedFor)node(copy,"small","Award history · "+(awardNames(wrap.recordedFor)||"No entry"));
        node(line,"span",wrap.status);
      }
    }
    for(const r of rangeReport.rows){
      const line=node(d,r.choice?"label":"div","","range-record");
      if(r.granted)recordedRows.push([line,r.recordedFor]);
      const copy=node(line,"div");
      node(copy,"b",r.name);
      node(copy,"small",r.kind[0].toUpperCase()+r.kind.slice(1)+" · "+r.enabled+"/"+r.total+(r.total===1?" flag enabled":" flags enabled"));
      if(r.missing)node(copy,"small",r.missing===1?"1 flag has no saved entry":r.missing+" flags have no saved entry");
      if(!r.granted && r.enabled===r.total)
        node(copy,"small",r.choice?"History only · All flags already enabled":"All flags enabled · No award history","caution");
      if(r.granted && r.enabled<r.total)
        node(copy,"small","Recorded award · Flags incomplete","caution");
      if(r.inventory){
        const badges=node(copy,"div","","range-ownership");
        for(const who of ["Lucia","Jason"]){
          const owned=r.inventory[who.toLowerCase()];
          const badge=node(badges,"span",who+" · "+(owned===true?"Owned":owned===false?"Not owned":"Unknown"));
          if(owned===true)badge.className="owned";
        }
        node(copy,"small","Shop availability unknown");
      }
      if(r.choice){
        const check=node(line,"input");
        check.type="checkbox";check.value=r.choice;check.dataset.amount="1";
        check.onchange=update;
        check.setAttribute("aria-label","Grant "+r.name);
        choices.push(check);
      }else node(line,"span",r.granted?"Recorded · "+(r.recordedFor?awardNames(r.recordedFor):r.owner):"Unrecorded",
        r.granted?"award-recorded":"");
    }
  }
  function medalChange(breakdown,i){
    const saved=breakdown.medals?.[i];
    return saved?saved+" → Gold":"Gold";
  }
  function skippedDifficulties(parent,skipped){
    if(!skipped?.length)return;
    const d=node(parent,"details","","range-skipped");
    node(d,"summary",skipped.length+(skipped.length===1?" skipped difficulty":" skipped difficulties")+" · unchanged");
    const venues=new Map();
    for(const course of skipped){
      const [venue,...parts]=course.split(" · ");
      if(!venues.has(venue)){
        const group=node(d,"section");
        node(group,"h4",venue);
        venues.set(venue,group);
      }
      node(venues.get(venue),"p",parts.join(" · "));
    }
  }
  const recordCount=(g,label)=>g.unknown?g.saved+" confirmed "+label+" · "+g.unknown+" unknown":g.saved+"/"+g.total+" "+label;
  for(const g of data.activities||[]){
    option(activities,g,recordCount(g,"gold"),g.amount);
    const card=activities.lastElementChild;
    const racing=g.name==="Race Challenges";
    if(g.amount){
      card.querySelector("strong").textContent=racing?"Complete Race Challenges":"Complete eligible Shooting Ranges";
      const master=card.querySelector("input"),score=card.querySelector("label span");
      if(!racing)rangeSelection=master;
      score.setAttribute("aria-live","polite");
      medalSummaries.push(()=>{
        score.textContent=(master.checked?g.saved+" → "+(g.saved+g.amount):g.saved)+"/"+g.total+" gold";
      });
    }
    if(racing){
      node(card,"small","Medals and counters only. No run times or mission unlocks. Map medal persistence is unverified.");
      trialSummary(card,g.events);
    }
    else if(g.breakdown?.access){
      const {access,courses}=g.breakdown;
      node(card,"small",access.played+" open with finishes · "+access.unplayed+" open with no finishes · "+access.locked+" locked · "+access.unknown+" unknown");
      node(card,"small",g.amount+(g.amount===1?" difficulty eligible":" difficulties eligible")+" for gold");
      if(courses.length){
        const d=node(card,"details");
        node(d,"summary","Courses to promote");
        courses.forEach((label,i)=>{
          const row=node(d,"p");
          node(row,"span",label);
          node(row,"small",medalChange(g.breakdown,i));
        });
      }
      skippedDifficulties(card,g.breakdown.skipped);
    }
    if(racing)linked(card,data.rewards,"");
  }
  if(data.ammo?.length){
    const ammo=node(activities,"section","","preset-choice");
    node(ammo,"strong","Shooting range cheats");
    node(ammo,"small","Checks saved medals before this preview. Each choice changes only its menu flag. Ammo, inventory and trackers stay unchanged.");
    linked(ammo,data.ammo);
  }
  if(data.rangeAwards)showRangeAwards(node(activities,"section","","preset-choice award-panel"));
  for(const [name,reason] of [["Races","The game shows 40 venue slots. Individual save records are counted separately."],["Drone Races","Route prerequisites and third-race unlocks need verification."],["Gangs","Edit individual hideouts and review linked loot before applying."]]){
    option(activities,{name,reason},"Review only",0);
    const card=activities.lastElementChild;
    card.classList.add("review-activity");
    const grid=node(card,"dl","","drone-progress");
    const metric=(label,value,total)=>{
      node(grid,"dt",label);
      node(grid,"dd",value==null?"Unknown":total==null?value:value+" / "+total);
    };
    if(name==="Gangs"&&data.review?.gangs){
      const g=data.review.gangs;
      metric("Hideouts found",g.found,g.total);
      metric("Cleared",g.cleared,g.total);
      metric("Saved loot taken",g.recorded?g.taken:null,g.recorded);
      node(card,"small","Only recorded loot slots count here."+(g.bonus?" Bonus hideout listed separately in Gangs.":""));
    }
    if(name==="Races"&&data.review?.races){
      const r=data.review.races;
      metric("Records entered",r.entered,r.total);
      metric("Records won",r.won,r.total);
      metric("Saved win counter",r.counter);
      metric("Completion credit",r.credit==null?null:r.credit+"%");
    }
    if(name==="Drone Races"){
      const d=data.drones||{};
      metric("Venues found",d.found,d.venues);
      metric("Routes flown",d.flown,d.total);
      metric("Par beaten",d.par,d.total);
      metric("Map results",d.present===false?"No records":d.results,d.present?d.known:null);
      metric("Venue fees paid",d.listed?d.paid:null,d.listed);
      metric("Saved route counter",d.counter);
      metric("Completion credit",d.credit==null?null:d.credit+"%");
      if(d.missing)node(card,"small",d.missing+" fee records missing");
      if(d.consistent===false)node(card,"small","Route counters disagree with the individual results.");
    }
    const [area,tab]=name==="Gangs"?["gangs",undefined]:["activities",name==="Races"?"racing":"top-fun-drones"];
    button(card,"View "+name,()=>{
      if(!canLeave())return;
      jump({area,tab});
    });
  }
  if(data.review?.sports?.length){
    const sports=node(form,"details","","preset-choice sports-review");
    const alerts=data.review.sports.filter(r=>r.count==null || ("counter" in r && r.count!==r.counter));
    node(sports,"summary","Sports · Review saved progress"+(alerts.length?" · "+alerts.length+" to check":""));
    node(sports,"small","These links open individual records. This preset leaves Sports unchanged.");
    const grid=node(sports,"div","","sports-links");
    for(const entry of data.review.sports){
      const link=button(grid,"",()=>{
        if(!canLeave())return;
        jump({area:"activities",tab:"sports"});
        state.editGroup=entry.group;
      });
      node(link,"span",entry.label);
      node(link,"strong",entry.count==null?"Unknown":entry.count+" / "+entry.total,entry.count==null?"caution":"good");
      if("counter" in entry && entry.count!==entry.counter)
        node(link,"small","Saved counter · "+(entry.counter??"Unknown"),"caution");
    }
  }
  if(data.review?.robberies?.length){
    const report=node(form,"details","","preset-choice sports-review robbery-review");
    node(report,"summary","Robberies · "+data.review.robberies.length+" categories");
    node(report,"small","Open a category to edit it. The preset leaves robberies unchanged. Fully hit counters and individual location flags can differ.");
    const grid=node(report,"div","","sports-links");
    for(const entry of data.review.robberies){
      const link=button(grid,"",()=>{
        if(canLeave())jump({area:"robberies",tab:entry.tab});
      });
      node(link,"span",entry.label);
      if(entry.total==null){
        node(link,"strong",entry.robbed??"Unknown");
        node(link,"small","Total robberies · No location target");
        continue;
      }
      node(link,"strong",(entry.counter??"—")+" / "+entry.total);
      node(link,"small","Fully hit counter · "+(entry.robbed??"Unknown")+" total robberies");
      node(link,"small",entry.recorded==null?"Location flags unavailable":
        entry.full+" fully hit · "+entry.recorded+" recorded · "+entry.mapped+" mapped");
      const missing=entry.total-entry.mapped-entry.story;
      if(missing||entry.story)node(link,"small",[
        entry.story?"Manual only · "+entry.story+" story location (counters only)":"",
        missing>0?missing+" unmapped":""
      ].filter(Boolean).join(" · "),"caution");
    }
  }
  const rewardChoices=()=>Object.fromEntries([...preferences].filter(([,v])=>v.master.checked).map(([k,v])=>[k,v.check.checked]));
  const selectionKey=()=>JSON.stringify([choices.filter(x=>x.checked).map(x=>x.value),rewardChoices()]);
  const map=node(form,"details","","preset-choice");
  const remaining=data.places.filter(g=>!g.reason);
  node(map,"summary","Map discoveries · "+remaining.length+" of "+data.places.length+" categories available");
  node(map,"p","Reveals all remaining locations in each selected category. Does not grant shop items or complete activities.");
  const places=node(map,"div","","preset-grid");
  for(const g of data.places)option(places,g,g.saved+"/"+g.total+" found",g.reason?0:g.total-g.saved);
  const scansTitle=node(form,"h3","WAiNK · post-story");
  node(form,"p","Optional · Adds only missing named scans at the save time. No changes to totals, mission scans, tags, billboards, underwater discoveries or 1010 murals.");
  const scans=node(form,"div","","preset-grid");
  for(const g of data.scans){
    option(scans,g,recordCount(g,"scanned"),g.items.length);
    if(g.rewards?.length)linked(scans.lastElementChild,g.rewards);
  }
  const stuntsTitle=node(form,"h3","Stunts · completion only");
  for(const issue of (data.stunts||[]).flatMap(g=>g.differences||[])){
    button(form,issue.text+" · Review",()=>{
      if(!canLeave())return;
      jump({area:"activities",tab:"stunts",choice:issue.tab});
      if(issue.label)state.reviewCounter=issue.label+" counter";
    });
  }
  node(form,"p","Each choice covers the whole group, including locations hidden by search or map filters. Missing landings and flights count once. Linked counters and game completion update. Existing runs, challenges and par times stay untouched.");
  if(data.stunts?.some(g=>g.rewards?.length))globalThis.cheatContextBanner(form,data.cheatContext);
  const stunts=node(form,"div","","preset-grid");
  // Only compare against an actual list page of the same activity in this save.
  const listedStunts=visibleStuntIds();
  function outsideList(g){
    if(state.selectedDomain!=="activities" || state.selectedSubnav!=="stunts" ||
       g.activity!==state.selectedTertiary || !g.locationIds)return 0;
    return g.locationIds.filter(id=>!listedStunts.has(id)).length;
  }
  for(const g of data.stunts||[]){
    option(stunts,g,recordCount(g,"completed")+(g.reason?"":" · "+(g.total-g.saved)+" to change"),g.reason?0:g.total-g.saved);
    linked(stunts.lastElementChild,g.rewards||[],"No vehicle or sponsor grants.");
  }
  const bulk=choices.filter(x=>grid.contains(x)||places.contains(x));
  const sections=[
    ["Vehicles",vehiclesTitle,grid],...(species.length?[["Animals",animalTitle,animals]]:[]),["Activities",activitiesTitle,activities],
    ["Map",map.querySelector("summary"),places],["WAiNK",scansTitle,scans],["Stunts",stuntsTitle,stunts]
  ].map(([label,title,panel])=>{
    if(title.tagName!=="SUMMARY")title.tabIndex=-1;
    const link=button(shortcuts,label,()=>{
      if(panel===places)map.open=true;
      title.focus({preventScroll:true});
      title.scrollIntoView({block:"start"});
    });
    const badge=node(link,"span");
    const options=choices.filter(x=>panel.contains(x)).length;
    node(link,"small",options?options+(options===1?" option":" options"):"Review only");
    return {panel,badge};
  });
  const trackedRewards=[...data.rewards,...(data.ammo||[]),...[...data.scans,...(data.stunts||[])].flatMap(g=>g.rewards||[])];
  const trackedGroups=[...data.groups,...species,...data.places,...data.scans,...(data.stunts||[]),...(data.activities||[])];
  const completed=recorded+trackedGroups.reduce((n,g)=>n+g.saved,0)+trackedRewards.filter(g=>g.reason==="Already unlocked").length;
  const total=rangeReport.rows.length+trackedGroups.reduce((n,g)=>n+g.total,0)+trackedRewards.length;
  const eligible=choices.reduce((n,x)=>n+Number(x.dataset.amount),0)+preferences.size;
  const skipped=total-completed-eligible;
  const coverageText=eligible+" eligible · "+completed+" already complete · "+skipped+" skipped across "+total+" catalog entries";
  function showCoverage(panel,buckets,explanation){
    const meter=node(panel,"div","","coverage-meter");
    meter.setAttribute("aria-hidden","true");
    for(const [label,n,key] of buckets){
      const stat=node(panel,"div","","coverage-"+key);
      node(stat,"strong",String(n));
      node(stat,"span",label);
      node(meter,"i","","coverage-"+key).style.flexGrow=String(Math.max(0,n));
    }
    node(panel,"small",explanation);
  }
  showCoverage(coverage,[["Complete",completed,"saved"],["Eligible",eligible,"available"],["Skipped",skipped,"skipped"]],
    total+" tracked entries · One option can change several entries. Linked rewards count separately.");
  const knownOptions=new Map([...trackedGroups,...trackedRewards].map(entry=>[entry.name,entry]));
  const knownRewards=new Map(trackedRewards.map(entry=>[entry.mode,entry]));
  const awardNamesByChoice=new Map(rangeReport.rows.map(award=>["Range award · "+award.name,award]));
  function reviewImport(contents,request){
    const active=rangeReport.character;
    const recipient=active?active.charAt(0).toUpperCase()+active.slice(1):null;
    const selected=new Set();
    const eligibleOptions=[], unavailableOptions=[];
    for(const name of contents.choices){
      const candidate=knownOptions.get(name);
      const award=awardNamesByChoice.get(name);
      if(choices.filter(choice=>choice.value===name).length!==1){
        unavailableOptions.push([name,candidate?.reason||(
          award?.granted?"Award already recorded":award||candidate?"Unavailable for this save":"Unrecognized option")]);
        continue;
      }
      selected.add(name);
      eligibleOptions.push([name,award?"Active character on this save · "+recipient:""]);
    }
    const importedRewards=new Map();
    for(const {mode,grant} of contents.rewards){
      const pref=preferences.get(mode);
      const name=pref?.name||knownRewards.get(mode)?.name||mode;
      if(!pref||!selected.has(pref.master.value)){
        unavailableOptions.push([name,knownRewards.get(mode)?.reason||
          (pref?"Its activity is unavailable or unselected":"Linked reward unavailable")]);
        continue;
      }
      importedRewards.set(mode,grant);
      eligibleOptions.push([name,grant?"Grant":"Skip"]);
    }
    const newlyOff=[...preferences].filter(([mode,pref])=>selected.has(pref.master.value)&&!importedRewards.has(mode));
    for(const [,pref] of newlyOff)eligibleOptions.push([pref.name,"Skip · Not selected in the file"]);
    importStatus.textContent=selected.size+" eligible "+(selected.size===1?"option":"options")+" · "+
      unavailableOptions.length+" unavailable";
    importReview.hidden=false;
    node(importReview,"h4","Review imported choices");
    function bucket(entries,title,css,openByDefault){
      if(!entries.length)return;
      const group=node(importReview,"details","",css);
      group.open=openByDefault;
      node(group,"summary",title+" · "+entries.length);
      const list=node(group,"ul","","preset-import-list");
      for(const [name,note] of entries)node(list,"li",name+(note?" · "+note:""));
    }
    bucket(eligibleOptions,"Eligible options and reward decisions","preset-import-available",false);
    bucket(unavailableOptions,"Unavailable or unrecognized","preset-import-skipped",false);
    if(eligibleOptions.some(([,note])=>note.startsWith("Active character")))
      node(importReview,"p","Range awards on this save go to "+recipient+".");
    node(importReview,"small","Loading replaces the checkboxes in this form. Preview the changes before staging.");
    const actions=node(importReview,"div","","preset-import-actions");
    const cancel=button(actions,"Cancel import",()=>{
      ++importRequest;
      importAwaiting=false;
      importReview.hidden=true;
      importStatus.textContent="Import cancelled. Current choices kept.";
      update();
      importPreset.focus();
    });
    const use=button(actions,"Use eligible choices",async()=>{
      use.disabled=cancel.disabled=true;
      try{
        await checkPresetSource();
        if(request!==importRequest||previewing||form.hidden)return;
        for(const [mode,pref] of preferences)pref.chosen=importedRewards.get(mode)??false;
        for(const choice of choices)choice.checked=selected.has(choice.value);
        for(const master of new Set([...preferences.values()].map(pref=>pref.master)))master.dispatchEvent(new Event("change"));
        importAwaiting=false;
        update();
        importReview.hidden=true;
        importStatus.textContent=selected.size+" imported "+(selected.size===1?"option":"options")+" · "+
          unavailableOptions.length+" skipped. Preview when ready.";
        action.focus();
      }catch(error){
        if(request===importRequest&&seq===generation&&error.name!=="AbortError"){
          importAwaiting=false;
          importReview.hidden=true;
          importStatus.textContent=error.message+" Current choices kept.";
          update();
        }
      }finally{
        use.disabled=!selected.size;
        cancel.disabled=false;
      }
    });
    use.disabled=!selected.size;
  }
  const summary=node(body,"div","","preset-summary");
  const footer=node(body,"div","","preset-footer");
  const status=node(footer,"span");
  status.setAttribute("role","status");
  let reviewed=false, reviewedSelection, reviewedHash, rewardNames;
  const action=button(footer,"Preview changes",async()=>{
    const selected=choices.filter(x=>x.checked).map(x=>x.value);
    if(importAwaiting||!selected.length||!ready()||state.working!==working||state.revision!==data.revision)
      throw Error("Finish reviewing the import or reopen the preset to refresh the selection.");
    if(reviewed){
      action.disabled=true;
      try{await checkPresetSource();}
      finally{if(currentPreset())action.disabled=false;}
      if(reviewedSelection!==JSON.stringify([selected,rewardChoices()])){
        form.hidden=false;update();
        throw Error("Selection changed. Preview the new selection.");
      }
      stageTool("preset",selected,"999% Me",[],rewardChoices(),reviewedHash,rewardNames);
      $("#applyChanges").focus();
      return;
    }
    action.disabled=toggle.disabled=reset.disabled=true;
    previewing=true;
    exportPreset.disabled=importPreset.disabled=true;
    summary.replaceChildren();
    for(const x of choices)x.disabled=true;
    for(const {check} of preferences.values())check.disabled=true;
    const statusBefore=status.textContent;
    status.textContent="Checking a temporary copy…";
    try{
      const payload={working:state.working,revision:data.revision,rewardChoices:rewardChoices(),changes:[{mode:"studio",path:"preset",expected:data.revision,value:selected}]};
      const preview=await post("preview",payload);
      if(seq!==generation)return;
      if(typeof preview?.download?.sha256!=="string" || !/^[a-f0-9]{64}$/i.test(preview.download.sha256))
        throw Error("Preview incomplete. The download fingerprint is missing or invalid.");
      if(!Number.isSafeInteger(preview?.preserved?.records) || preview.preserved.records<0)
        throw Error("Preview incomplete. Story protection checks are missing.");
      if(!Array.isArray(preview.effects) || !preview.effects.every(effect=>typeof effect==="string"))
        throw Error("Preview incomplete. The list of changes could not be verified.");
      if(!Number.isSafeInteger(preview.preserved.markerFlags) || preview.preserved.markerFlags<0)
        throw Error("Preview incomplete. Map marker checks are missing.");
      if(["missionStats","optionalRecords","otherRecords"].some(k=>!Number.isSafeInteger(preview.preserved[k])||preview.preserved[k]<0))
        throw Error("Preview incomplete. Mission details are missing.");
      reviewedSelection=JSON.stringify([selected,rewardChoices()]);
      reviewedHash=preview.download.sha256;
      rewardNames=Object.fromEntries((preview.rewardOffers||[]).map(o=>[o.mode,o.name]));
      form.hidden=true;
      const single=selected.length===1&&rewardLinks.some(({check})=>check.checked);
      const directAward=rangeChoice && selected.length===1 && selected[0]===rangeChoice.choice;
      if(directAward){
        $("#toolTitle").textContent="Range award";
        header.hidden=true;
      }
      const heading=node(summary,"h3",directAward?rangeChoice.name+" · "+data.target:
        "Verified preview · "+(single?selected[0]:statusBefore));
      heading.tabIndex=-1;
      if(!directAward){
        const staging=choices.reduce((n,x)=>n+(x.checked?Number(x.dataset.amount):0),0)+
          Object.values(payload.rewardChoices).filter(Boolean).length;
        const excluded=eligible-staging;
        showCoverage(node(summary,"section","","preset-coverage"),
          [["Will stage",staging,"available"],["Complete",completed,"saved"],["Left out",excluded+skipped,"skipped"]],
          total+" tracked entries · "+excluded+" eligible but unselected · "+skipped+" unavailable or protected. Linked rewards count separately.");
      }
      const returnToChoice=first=>{
        form.hidden=false;update();
        focusChoice(first);
      };
      if(!directAward)button(summary,"Edit selection",()=>returnToChoice(choices.find(x=>x.checked)));
      if(restage)button(summary,"Keep earlier preset",()=>open("history"));
      const scope=node(summary,"details","","selection-scope");
      scope.hidden=!!directAward;
      node(scope,"summary","Review "+selected.length+" selected "+(selected.length===1?"option":"options"));
      for(const x of choices)if(x.checked){
        const line=node(scope,"div","","preset-return");
        node(line,"span",x.value+" · "+x.dataset.amount);
        button(line,"Edit",()=>returnToChoice(x)).setAttribute("aria-label","Edit "+x.value);
      }
      node(scope,"small","Entire preset catalog · "+coverageText);
      for(const g of data.stunts||[]){
        if(!selected.includes(g.name)||!g.locations?.length)continue;
        const detail=node(summary,"details","","stunt-scope");
        const hidden=outsideList(g);
        node(detail,"summary",g.name+" · whole group · "+g.locations.length+" to change"+(hidden?" · "+hidden+" outside current list page":""));
        if(g.unmapped)node(detail,"small",(g.locations.length-g.unmapped)+" mapped · "+g.unmapped+" not on map");
        node(detail,"p",g.locations.join(" · "));
        detail.open=g.locations.length<=5;
      }
      for(const offer of preview.rewardOffers||[]){
        const line=node(summary,"div","","preset-return");
        node(line,"span",offer.name+(rewardChoices()[offer.mode]===false?" · Skip":" · Grant")+" · review on Apply");
        const pref=preferences.get(offer.mode);
        if(pref?.master.checked)button(line,"Edit reward",()=>returnToChoice(pref.check))
          .setAttribute("aria-label","Edit reward "+offer.name);
      }
      for(const g of data.activities||[]){
        if(!selected.includes(g.name))continue;
        trialSummary(summary,g.events);
        if(!g.breakdown)continue;
        g.breakdown.courses.forEach((course,i)=>node(summary,"p",course+" · "+medalChange(g.breakdown,i)));
        skippedDifficulties(summary,g.breakdown.skipped);
      }
      nextRangeOptions(summary,preview.nextRangeOptions);
      const scanned=selected.filter(name=>name.startsWith("WAiNK · "));
      if(scanned.length)node(summary,"p",scanned.join(", "));
      const mapped=selected.filter(name=>name.startsWith("Map · "));
      if(mapped.length)node(summary,"p","Map categories · "+mapped.map(name=>name.slice(6)).join(", "));
      const totals=[],pages=[];
      for(const effect of preview.effects){
        if(effect.startsWith("Game completion · "))headline.textContent=effect;
        else if(data.groups.some(g=>effect.startsWith(g.name+" · ")))pages.push(effect);
        else if(!preview.rewardOffers?.some(r=>effect==="Unlock "+r.name))totals.push(effect);
      }
      for(const effect of totals)summary.insertBefore(node(summary,"div",effect,"preset-total"),summary.querySelector(".preset-coverage")||scope);
      if(preview.preserved){
        const proof=preview.preserved;
        const stage=proof.chapter?"Chapter "+proof.chapter:proof.completed?"Through chapter "+proof.completed:"Chapter unknown";
        const detail=node(summary,"section","","preset-preserved");
        node(detail,"strong","Story checks passed");
        node(detail,"p",stage+" · "+(proof.player||"Active character unknown")+" · "+proof.records+" story records unchanged");
        node(detail,"small",proof.optionalRecords+" optional records and "+proof.otherRecords+" uncategorized completion records unchanged.");
        node(detail,"small","Completion records, chapter tags, mission stats, card history"+(proof.ambient?", ambient objectives":"")+" and player spawn data match your working copy.");
        if(Number.isSafeInteger(proof.markerFlags))
          node(detail,"small",proof.markerFlags+" map marker records and discovery order unchanged. Category discovery is separate.");
        if(Number.isSafeInteger(proof.missionStats))
          node(detail,"small",proof.missionStats+" mission stat rows unchanged, including records for unfinished tasks.");
        node(detail,"small","Unverified · Current mission name and future mission triggers.");
        if(data.scans.some(g=>g.reason==="Requires completed story for bulk scans")){
          node(detail,"small","Skipped · Bulk WAiNK scans require a completed story. Mission rewards stay protected.");
        }
      }
      if(pages.length)node(summary,"small","DISCOVERIES BY CATEGORY");
      for(const effect of pages)node(summary,"div",effect);
      node(summary,"p",(restage?"Replace the earlier selection":"Stage this selection")+", then use Apply changes. One Undo reverses it. Download separately to export.");
      action.textContent=directAward?"Stage award":restage?"Replace staged preset":"Stage preset";
      status.textContent=restage?"Earlier preset still staged":"Preview only · nothing saved";
      body.scrollTop=0;
      heading.focus({preventScroll:true});
      reviewed=true;
    }catch(error){
      if(seq!==generation)return;
      form.hidden=false;
      update();
      const notice=node(summary,"p",error.message||"Preview failed. Please try again.","error");
      notice.setAttribute("role","alert");
      notice.tabIndex=-1;
      notice.focus({preventScroll:true});
      notice.scrollIntoView({block:"center"});
    }finally{
      previewing=false;
      exportPreset.disabled=!choices.some(choice=>choice.checked);
      importPreset.disabled=false;
      for(const x of choices)x.disabled=false;
      for(const {master,check} of preferences.values())check.disabled=!master.checked;
      action.disabled=false;toggle.disabled=!bulk.length;reset.disabled=false;
      if(!reviewed)status.textContent="Preview unavailable · selection kept";
    }
  },"");
  function update(){
    reviewed=false;reviewedHash=null;headline.textContent=baseline;summary.replaceChildren();
    const picked=choices.filter(x=>x.checked);
    drawPicked();
    for(const {link,check} of rewardLinks)link.textContent=(check.checked?"Selected · ":"Review ")+check.value;
    toggle.disabled=!bulk.length;
    toggle.textContent=bulk.length&&bulk.every(x=>x.checked)?"Clear discoveries":"Select discoveries";
    toggle.title="Vehicle and map discoveries only";
    reset.disabled=!picked.length;
    exportPreset.disabled=previewing||!picked.length;
    for(const refreshMedals of medalSummaries)refreshMedals();
    for(const {panel,badge} of sections){
      const size=picked.filter(x=>panel.contains(x)).length;
      badge.textContent=size?" · "+size:"";
      badge.parentElement.classList.toggle("picked",size>0);
    }
    const items=picked.reduce((n,x)=>n+Number(x.dataset.amount),0);
    const grants=Object.values(rewardChoices()).filter(Boolean).length;
    status.textContent=choices.length?items+(items===1?" item":" items")+" selected"+(grants?" + "+grants+(grants===1?" reward":" rewards"):""):"No eligible changes";
    const hidden=(data.stunts||[]).filter(g=>picked.some(x=>x.value===g.name)).reduce((n,g)=>n+outsideList(g),0);
    if(hidden)status.textContent+=" · "+hidden+" outside current list page";
    count.textContent=choices.length?choices.length+" options available":"All verified items are complete or skipped";
    action.textContent="Preview changes";action.disabled=importAwaiting||!picked.length;
  }
  if(restage){
    const saved=new Set(restage.value);
    if(choices.filter(x=>saved.has(x.value)).length!==saved.size)
      throw Error("Some staged options are unavailable. The earlier preset is still pending.");
    for(const [mode,pref] of preferences){
      const prior=restage.rewardPreferences?.[mode];
      if(typeof prior==="boolean")pref.chosen=prior;
    }
    for(const x of choices){
      if(!saved.has(x.value))continue;
      x.checked=true;
      x.dispatchEvent(new Event("change"));
      for(let el=x.parentElement;el&&el!==form;el=el.parentElement)
        if(el.tagName==="DETAILS")el.open=true;
    }
    startingSelection=selectionKey();
  }
  update();
  if(rangeChoice){
    const matches=choices.filter(x=>x.value===rangeChoice.choice);
    if(matches.length!==1||choices.some(x=>x.checked))throw Error("Could not isolate this award. No changes staged.");
    matches[0].checked=true;
    update();
    action.click();
  }
}
globalThis.styleRewardPanel=(list,info)=>{
  const panel=node(list,"article","","s-card style-rewards");
  node(panel,"h3","Magazine Styles");
  node(panel,"p","Hair and makeup are linked by group. The 17 tattoo magazines stay untouched so you can scan them in-game.");
  const catalog=node(panel,"div","","style-catalog");
  for(const g of info.groups){
    const detail=node(catalog,"details");
    const header=node(detail,"summary",g.name);
    node(header,"small",g.found+"/"+g.total+" scanned · "+(g.unlocked??"Unknown")+" unlocked");
    for(const r of g.rewards){
      const row=node(detail,"div","","style-item");
      node(row,"span",r.name);
      node(row,"small",r.unlocked==null?"Unknown":r.unlocked?"Unlocked":"Locked",r.unlocked?"style-owned":"");
    }
  }
  const repair=info.groups.every(g=>g.found===g.total);
  if(info.reason){node(panel,"p",info.reason);return;}
  const item={mode:"studio",section:"studio",path:"magazine_styles",label:"All linked magazines and styles",expected:state.revision,value:false};
  const key=pendingKey(item);
  const label=node(panel,"label","","s-row");
  const box=node(label,"input");
  box.type="checkbox";box.checked=state.pending.has(key);
  node(label,"strong",repair?"Unlock missing styles":"All linked magazines + styles");
  const effects=node(panel,"div","","style-effects");
  node(effects,"strong","Planned rewards · Experimental");
  for(const g of info.groups)node(effects,"p",g.name+" · "+(g.total-g.found)+" new scans · "+(g.total-g.unlocked)+" new unlocks");
  node(effects,"small","New scans use the save time and update collection totals. Existing scans and unlocked styles stay unchanged.");
  effects.hidden=!box.checked;
  box.onchange=()=>{
    effects.hidden=!box.checked;
    if(box.checked)state.pending.set(key,{item,value:true});
    else state.pending.delete(key);
    refreshApplyButton();
  };
};
function timeDisplay(r,value){
  if(!/^-?\d+$/.test(value))return "";
  const n=BigInt(value);
  if(r.group==="World clock" && r.label.startsWith("GameClock")){
    const key=r.label.slice(9);
    return key==="Month"?"Month "+(n+1n)+" · stored from zero":key+" · "+value;
  }
  if(r.units==="utc"||r.units==="game"){
    if(!n)return "Unset";
    if(n<0n||n>253402300799n)return "Outside calendar range";
    return new Date(Number(n*1000n)).toISOString().slice(0,19).replace("T"," ")+(r.units==="utc"?" UTC":" · game clock");
  }
  if(r.units==="s"||r.units==="ms"){
    const ms=r.units==="ms"?n:n*1000n;
    if(ms<0n)return "Unknown";
    const pad=n=>String(n).padStart(2,"0");
    return [ms/3600000n,ms/60000n%60n,ms/1000n%60n].map(pad).join(":")+(r.units==="ms"?"."+String(ms%1000n).padStart(3,"0"):"");
  }
  return "Raw · units or epoch unverified";
}
function times(records,tool,options={}){
  const summary=node(body,"div","","s-card");
  node(summary,"h3",$("#sourceName").textContent);
  node(summary,"p","Only explicit edits are staged. UTC is real time. Game dates and durations use separate clocks. Raw labels are research candidates. Editing event timers may affect missions.");
  const bar=row(summary);
  button(bar,"Edit linked clock",()=>open("world"));
  button(bar,"Export time inventory",()=>saveAs("time-records.json",json(records)));
  button(bar,"Review pending changes",()=>open("history"));
  const filters=node(body,"div","","time-filters");
  let page=0,group="Named";
  const size=30;
  const query=search(filters,"Search time records",()=>{
    if(group==="Named"&&query.value.trim())group=picker.value="All";
    page=0;draw();
  });
  const groups=["Named","All","Save time","World clock","Stats","Collectibles","Timestamps","Timers"];
  const named=r=>r.group==="Save time"||["totalplayingtimems","totalplayinggametimesec","longestplayingtimems","LastTimeOfDay"].includes(r.label);
  const picker=select(filters,"Time category",groups.map(k=>[k,k+" · "+(k==="All"?records.length:records.filter(r=>k==="Named"?named(r):r.group===k).length)]),()=>{group=picker.value;page=0;draw();});
  const subset=select(filters,"Collectible table",[["","Both tables"],["Unique","Unique"],["Infinite","Infinite"]],()=>{page=0;draw();});
  const presence=select(filters,"Stored time",[["","All values"],["set","Nonzero"],["zero","Zero"]],()=>{page=0;draw();});
  const pages=row(filters);
  const back=button(pages,"Previous",()=>{page--;draw();});
  const status=node(pages,"small");
  const next=button(pages,"Next",()=>{page++;draw();});
  const list=node(body,"div","","time-list");
  records.sort((a,b)=>groups.indexOf(a.group)-groups.indexOf(b.group));
  function draw(){
    const term=query.value.trim().toLowerCase();
    subset.hidden=group!=="Collectibles";
    const filtered=records.filter(r=>(group==="All"||group===r.group||group==="Named"&&named(r))&&
      (subset.hidden||!subset.value||r.hint.startsWith(subset.value))&&
      (!presence.value||(presence.value==="zero")===(r.value==="0"||r.value==="0.0"))&&(!term||
      [r.label,r.hint,r.value,r.section,r.path,timeDisplay(r,r.value)].join(" ").toLowerCase().includes(term)));
    const from=page*size;
    status.textContent=filtered.length?(from+1)+"–"+Math.min(from+size,filtered.length)+" of "+filtered.length:"No matches";
    back.disabled=page===0;next.disabled=from+size>=filtered.length;
    list.replaceChildren();
    for(const r of filtered.slice(from,from+size)){
      const line=node(list,"article","","time-line");
      const desc=node(line,"div");
      node(desc,"small",[r.group,r.hint].filter(Boolean).join(" · "));
      const friendly={RealWorldTimeStamp:"Save time",totalplayingtimems:"Total playtime",totalplayinggametimesec:"Game time in seconds",longestplayingtimems:"Longest play session",LastTimeOfDay:"In-game date and time"};
      node(desc,"strong",friendly[r.label]||r.label.replace(/([a-z])([A-Z])/g,"$1 $2"));
      if(friendly[r.label])node(desc,"small",r.label);
      const meta=node(desc,"details");
      node(meta,"summary","Storage · "+r.kind);
      node(meta,"code",r.section+" "+r.path);
      const editor=node(line,"div");
      const item={mode:"time_record",section:r.section,path:r.path,sectionName:r.group,label:r.label+(r.hint?" · "+r.hint:""),value:r.value};
      const key=pendingKey(item);
      const input=node(editor,"input");
      input.type="text";input.inputMode="numeric";input.readOnly=!!r.reason;
      input.value=state.pending.get(key)?.value??r.value;
      input.dataset.expected=JSON.stringify(r.value);
      input.setAttribute("aria-label",item.label);
      const formatted=node(editor,"small");
      const hint=node(editor,"small");
      let calendar;
      const steppers=[];
      const iso=n=>new Date(Number(BigInt(n)*1000n)).toISOString().slice(0,19);
      if(!r.reason && r.units==="utc"){
        const controls=node(editor,"div","","time-utc");
        calendar=node(controls,"input");
        calendar.type="datetime-local";
        calendar.step="1";
        calendar.min=iso(r.bounds[0]);
        calendar.max=iso(r.bounds[1]);
        calendar.setAttribute("aria-label",item.label+" UTC");
        calendar.onchange=()=>{
          if(!calendar.value||!calendar.validity.valid){
            calendar.value=input.validity.valid?iso(input.value):"";
            hint.textContent="Choose a UTC date inside the supported range.";
            return;
          }
          input.value=String(BigInt(Date.parse(calendar.value+"Z"))/1000n);
          input.oninput();
        };
        for(const [delta,label] of [[-1n,"−1s"],[1n,"+1s"]]){
          const step=button(controls,label,()=>{
            if(!input.validity.valid)return;
            const next=BigInt(input.value)+delta;
            if(next<BigInt(r.bounds[0])||next>BigInt(r.bounds[1]))return;
            input.value=next.toString();input.oninput();
          });
          steppers.push({step,delta});
          step.setAttribute("aria-label",item.label+" "+label);
        }
      }
      function display(error){
        if(calendar)calendar.value=error?"":iso(input.value);
        for(const {step,delta} of steppers){
          step.disabled=!!error || BigInt(input.value)+delta<BigInt(r.bounds[0]) || BigInt(input.value)+delta>BigInt(r.bounds[1]);
        }
        formatted.textContent=error?"":timeDisplay(r,input.value);
        hint.textContent=error||r.reason||(state.pending.has(key)?"Pending · saved "+r.value:"");
        hint.className=error?"error":"muted";
        input.setAttribute("aria-invalid",String(!!error));
        input.setCustomValidity(error||"");
      }
      display(state.pending.get(key)?.error);
      if(r.reason)continue;
      input.oninput=()=>{
        const [lo,hi]=r.bounds,value=input.value;
        const error=!/^\d{1,19}$/.test(value)||BigInt(value)<BigInt(lo)||BigInt(value)>BigInt(hi)?
          "Enter a whole value from "+lo+" to "+hi:"";
        if(!error&&BigInt(value)===BigInt(r.value))state.pending.delete(key);
        else state.pending.set(key,{item,input,value,error});
        refreshApplyButton();display(error);
      };
    }
  }
  if(options.path){
    const index=records.findIndex(r=>r.path===options.path&&r.section===options.section);
    if(index>=0){
      group=picker.value="All";
      page=Math.floor(index/size);
      draw();
      const target=list.children[index%size];
      target.scrollIntoView({block:"center"});
      target.querySelector("input").focus({preventScroll:true});
      return;
    }
    node(summary,"p","This record is no longer present.","error");
  }
  draw();
}
function ambientInteractions(parent,data){
  if(!data)return;
  const panel=node(parent,"details","","ambient-interactions");
  const groups=data.groups||[];
  const hasPending=groups.some(g=>g.rows.some(r=>r.control&&state.pending.has(pendingKey(r.control))));
  panel.open=hasPending;
  node(panel,"summary","World interaction records · "+groups.reduce((n,g)=>n+g.rows.length,0)+" named");
  if(data.problem){node(panel,"p",data.problem,"caution");return;}
  node(panel,"p","Experimental. Edit the saved membership of each list independently. Exhaustion, availability and discovery are separate records; changing them does not complete repairs, unlock garage access or advance the story.","muted");
  const tools=row(panel);
  const query=search(tools,"Search interactions",draw);
  const scope=select(tools,"Interaction list",[["all","All lists"],...groups.map(g=>[g.key,g.title])],draw);
  const bulk=button(tools,"Record matching missing",()=>{
    const chosen=matching().flatMap(g=>g.rows).map(r=>r.control).filter(item=>item&&item.value===false&&!state.pending.has(pendingKey(item)));
    for(const item of chosen)state.pending.set(pendingKey(item),{item,expected:item.expected,value:true,origin:{area:"world"}});
    refreshApplyButton();draw();
  });
  const count=node(panel,"p","","muted"),list=node(panel,"div","","ambient-lists");
  function matching(){
    const term=query.value.trim().toLowerCase();
    return groups.filter(g=>scope.value==="all"||scope.value===g.key).map(g=>({...g,rows:g.rows.filter(r=>(r.label+" "+g.title).toLowerCase().includes(term))})).filter(g=>g.rows.length);
  }
  function update(){
    const matches=matching().flatMap(g=>g.rows);
    const available=matches.filter(r=>r.control&&!r.value&&!state.pending.has(pendingKey(r.control))).length;
    count.textContent=`${matches.length} matching records · ${available} missing available to record`;
    bulk.disabled=!available;
  }
  function draw(){
    list.replaceChildren();
    for(const group of matching()){
      const card=node(list,"section","","ambient-list");
      node(card,"h4",group.title);
      node(card,"p",`${group.recorded} saved records · ${group.unknown} unnamed preserved`,"muted");
      for(const entry of group.rows){
        const line=node(card,"div","","ambient-row");
        const label=node(line,"label",entry.label),status=node(line,"small",entry.value?"Recorded":"Not recorded",entry.value?"good":"muted");
        if(entry.control){
          const input=inputFor(entry.control);
          input.setAttribute("aria-label",group.title+" · "+entry.label);
          label.append(input);bindPendingInput(input,entry.control);
          const refresh=()=>{const pending=state.pending.get(pendingKey(entry.control));status.textContent=pending?(pending.value?"Pending add":"Pending removal"):(entry.value?"Recorded":"Not recorded");update();};
          input.addEventListener("change",refresh);refresh();
        }else{node(line,"small",entry.reason,"caution");}
      }
    }
    update();
  }
  draw();
}
function tutorialPrompts(parent,data){
  if(!data)return;
  const panel=node(parent,"details","","ambient-interactions tutorial-prompts");
  panel.open=data.rows.some(r=>Object.values(r.controls).some(c=>state.pending.has(pendingKey(c))||state.reviewTarget?.path===c.path));
  node(panel,"summary",`Tutorial prompts · ${data.rows.length} named records`);
  if(data.problem){node(panel,"p",data.problem,"caution");return;}
  node(panel,"p","Manage saved tutorial availability and exhaustion. Prompt suppression and replay still need in-game confirmation. Existing escalation rows use observed paired choices and are excluded from bulk actions.","muted");
  if(data.unknown)node(panel,"p",data.unknown+" unidentified saved entries preserved.","muted");
  const tools=row(panel),query=search(tools,"Search tutorial prompts",reset);
  const scope=select(tools,"Tutorial filter",[["all","All prompts"],["unlocked","Unlocked"],["exhausted","Exhausted"],["available","Has membership controls"],["paired","Escalation records"]],reset);
  const actions=row(panel);
  const unlock=button(actions,"Unlock matching",()=>bulk("unlocked",true));
  const suppress=button(actions,"Suppress matching",()=>bulk("exhausted",true));
  const restore=button(actions,"Restore matching",()=>bulk("exhausted",false));
  const pager=row(panel),prev=button(pager,"Previous",()=>{offset-=10;draw();}),next=button(pager,"Next",()=>{offset+=10;draw();});
  const count=node(pager,"span","","muted");count.setAttribute("aria-live","polite");
  const table=node(node(panel,"div","","phone-table-wrap"),"table","","phone-table");
  const head=node(node(table,"thead"),"tr");
  for(const [name,width] of [["Prompt","62%"],["Unlocked","10%"],["Exhausted","10%"],["Escalation","18%"]]){
    const th=node(head,"th",name);th.scope="col";th.style.width=width;
  }
  const body=node(table,"tbody");let offset=0;
  const current=item=>state.pending.get(pendingKey(item))?.value??item.value;
  function matching(){
    const term=query.value.trim().toLowerCase();
    return data.rows.filter(r=>(r.name+" "+r.text).toLowerCase().includes(term)&&
      (scope.value==="all"||scope.value==="paired"&&r.paired||scope.value==="available"&&(r.controls.unlocked||r.controls.exhausted)||scope.value==="unlocked"&&r.unlocked||scope.value==="exhausted"&&r.exhausted));
  }
  function stage(item,value){
    const key=pendingKey(item);
    if(value===item.value)state.pending.delete(key);
    else state.pending.set(key,{item,value,expected:item.expected,origin:{area:"world"}});
    refreshApplyButton();
  }
  function bulk(group,value){
    for(const row of matching()){
      const item=row.controls[group];
      if(item&&current(item)!==value)stage(item,value);
    }
    draw();
  }
  function reset(){offset=0;draw();}
  function draw(){
    if(!panel.open)return;
    const matches=matching();
    offset=Math.max(0,Math.min(offset,Math.floor(Math.max(0,matches.length-1)/10)*10));
    body.replaceChildren();
    for(const entry of matches.slice(offset,offset+10)){
      const tr=node(body,"tr"),label=node(tr,"th",entry.name);label.scope="row";
      if(entry.text){
        const prompt=node(label,"small",entry.text.replace(/~[a-z]~/gi,"").replace(/~([^~]+)~/g,(_,token)=>"["+token.replace(/^INPUT_/,"").replaceAll("_"," ").toLowerCase()+"]"),"muted");
        prompt.style.display="block";prompt.style.marginTop="4px";prompt.style.fontWeight="400";
      }
      for(const field of ["unlocked","exhausted","level"]){
        const cell=node(tr,"td"),item=entry.controls[field];
        if(item){
          const input=inputFor(item);input.setAttribute("aria-label",item.label+" · "+entry.name);
          cell.append(input);
          input.onchange=()=>{stage(item,item.type==="boolean"?input.checked:Number(input.value));update();};
        }else node(cell,"span",field==="level"?(entry.level??"—"):(entry[field]?"Recorded":"—"),"muted");
      }
    }
    function update(){
      unlock.disabled=!matches.some(r=>r.controls.unlocked&&!current(r.controls.unlocked));
      suppress.disabled=!matches.some(r=>r.controls.exhausted&&!current(r.controls.exhausted));
      restore.disabled=!matches.some(r=>r.controls.exhausted&&current(r.controls.exhausted));
      prev.disabled=offset===0;next.disabled=offset+10>=matches.length;
      const pending=matches.reduce((n,r)=>n+Object.values(r.controls).filter(c=>state.pending.has(pendingKey(c))).length,0);
      count.textContent=(matches.length?`${offset+1}–${Math.min(offset+10,matches.length)} of ${matches.length} matching`:"No matching prompts")+` · ${pending} pending`;
    }
    update();
  }
  panel.addEventListener("toggle",draw);
  if(panel.open)draw();
}

function savedMedia(parent,data){
  if(!data)return;
  const panel=node(parent,"details","","ambient-interactions saved-media");
  node(panel,"summary","Saved media · Podcasts and displays");
  panel.open=[...state.pending.values()].some(p=>p.item.mode==="saved_media");
  const current=item=>state.pending.get(pendingKey(item))?.value??item.value;
  function stage(item,value){
    const key=pendingKey(item);
    if(value===item.value)state.pending.delete(key);
    else state.pending.set(key,{item,value,expected:item.expected,origin:{area:"world"}});
    refreshApplyButton();
  }
  function editor(cell,item,label,refresh){
    const input=inputFor(item);input.setAttribute("aria-label",label);cell.append(input);
    if(item.minimum!=null){input.type="number";input.min=item.minimum;input.max=item.maximum;input.step="any";}
    input.onchange=()=>{
      const value=item.type==="boolean"?input.checked:item.type==="string"?input.value:Number(input.value);
      if(item.minimum!=null&&(!input.value.trim()||!input.checkValidity()||!Number.isFinite(value))){
        state.pending.set(pendingKey(item),{item,value:input.value,input,error:"Enter seconds within the recorded duration.",expected:item.expected,origin:{area:"world"}});
        refreshApplyButton();return;
      }
      stage(item,value);if(refresh)refresh();
    };
    return input;
  }
  node(panel,"p","Saved playback and completion flags are independent. Reset clears elapsed and progress seconds while keeping the recorded duration. Display locations and channel eligibility are unverified.","muted");
  if(data.podcastProblem)node(panel,"p",data.podcastProblem,"caution");
  if(data.unknownEpisodes)node(panel,"p",data.unknownEpisodes+" unidentified episode records preserved.","muted");
  const podcast=node(panel,"section","","ambient-list");
  node(podcast,"h4","Podcasts");
  const tools=row(podcast);
  const scope=select(tools,"Podcast series",[["all","All series"],...data.series.map((g,i)=>[String(i),g.title])],draw);
  const finished=button(tools,"Finish matching episodes",()=>bulk(true)),clear=button(tools,"Clear matching finished",()=>bulk(false));
  const count=node(tools,"span","","muted");
  if(data.lastSeries){
    const last=row(podcast);node(last,"label","Last podcast series");editor(last,data.lastSeries,"Last podcast series");
  }
  const list=node(podcast,"div");
  function matching(){return data.series.filter((g,i)=>scope.value==="all"||scope.value===String(i));}
  function bulk(value){
    for(const g of matching())for(const episode of g.episodes)stage(episode.controls.finished,value);
    draw();
  }
  function update(){
    const episodes=matching().flatMap(g=>g.episodes),n=episodes.filter(r=>current(r.controls.finished)).length;
    count.textContent=`${n} / ${episodes.length} finished in draft`;
    finished.disabled=n===episodes.length;clear.disabled=n===0;
  }
  function draw(){
    list.replaceChildren();
    for(const group of matching()){
      const block=node(list,"section","","ambient-list");
      node(block,"h4",group.title);
      if(group.lastEpisode){
        const last=row(block);node(last,"span","Last played episode");editor(last,group.lastEpisode,group.title+" last played episode");
      }
      const table=node(node(block,"div","","phone-table-wrap"),"table","","phone-table");
      const head=node(node(table,"thead"),"tr");
      for(const name of ["Episode","Finished","Elapsed (s)","Progress (s)","Duration (s)","Reset"])node(head,"th",name).scope="col";
      const body=node(table,"tbody");
      for(const episode of group.episodes){
        const tr=node(body,"tr"),label=group.title+" · "+episode.label,controls=episode.controls;
        node(tr,"th",episode.label).scope="row";
        editor(node(tr,"td"),controls.finished,label+" finished",update);
        for(const field of ["elapsed","progress"]){
          const cell=node(tr,"td");
          if(controls.reset&&current(controls.reset))node(cell,"span","0","muted");
          else if(controls[field])editor(cell,controls[field],label+" "+field+" seconds");
          else node(cell,"span",String(episode[field]),"muted");
        }
        node(tr,"td",episode.duration?String(episode.duration):"—");
        const cell=node(tr,"td");
        if(controls.reset){
          const input=editor(cell,controls.reset,label+" reset progress");
          input.onchange=()=>{
            if(input.checked)for(const field of ["elapsed","progress"])if(controls[field])state.pending.delete(pendingKey(controls[field]));
            stage(controls.reset,input.checked);draw();
          };
        }else node(cell,"span","—","muted");
      }
    }
    update();
  }
  draw();
  const displays=node(panel,"section","","ambient-list");
  node(displays,"h4","Media displays");
  if(data.displayProblem)node(displays,"p",data.displayProblem,"caution");
  if(data.unknownDisplays)node(displays,"p",data.unknownDisplays+" unidentified displays preserved.","muted");
  const table=node(node(displays,"div","","phone-table-wrap"),"table","","phone-table");
  const head=node(node(table,"thead"),"tr");
  for(const name of ["Display","Power","Volume","Channel"])node(head,"th",name).scope="col";
  const body=node(table,"tbody");
  for(const display of data.displays){
    const tr=node(body,"tr");node(tr,"th",display.name).scope="row";
    for(const field of ["power","volume","channel"])editor(node(tr,"td"),display.controls[field],display.name+" "+field);
  }
}

function world(data,tool,options={}){
  const {clock}=data.world,f=data.fog;
  const time=[clock.hour,clock.minute,clock.second].map(x=>String(x).padStart(2,"0")).join(":");
  const grid=node(body,"div","","s-grid");
  const card=node(grid,"article","","s-card");
  node(card,"h3","In-game clock");
  node(card,"p",clock.day+" / "+clock.month+" / "+clock.year+" · "+time+" · Edits update the linked clocks together. The date stays unchanged.");
  const bar=row(card),input=node(bar,"input");input.type="time";input.step="1";input.value=time;input.setAttribute("aria-label","Time of day");
  const copies=data.clockReport;
  details(card,copies.match?"Three clock records agree":"Clock mismatch · inspect stored values",copies.entries);
  if(!copies.match)node(card,"p","Saved clocks disagree. Time edits are blocked. Other changes preserve the clocks.","error");
  input.disabled=!copies.match;
  const stageClock=button(bar,"Stage time",()=>{if(input.value)stageTool("clock",input.value.length===5?input.value+":00":input.value,"Time of day",time);});
  stageClock.disabled=!copies.match;
  const fog=node(grid,"article","","s-card");
  node(fog,"h3","Map discovery");
  node(fog,"p",f.problem||[f.named+" / "+f.knownNamed+" named regions revealed",f.cells+" / "+f.knownCells+" map cells revealed"].join(" · "));
  const visits=data.regionVisits||{};
  const recorded=Object.values(visits);
  node(fog,"p",recorded.length ? recorded.filter(v=>v.value===true).length+" / "+recorded.length+" recorded regions visited" : "No recorded visits available");
  const pendingBulk=()=>[...state.pending.values()].some(e=>e.item.mode==="studio"&&e.item.path==="fog");
  const pendingVisits=()=>[...state.pending.values()].some(e=>e.item.mode==="region_visit");
  let bulk;
  if(!f.problem && (f.missing || f.visitedMissing)){
    const changes=[];
    if(f.missing)changes.push("Reveal "+f.missing+(f.missing===1?" map entry":" map entries"));
    if(f.visitedMissing)changes.push("Mark "+f.visitedMissing+(f.visitedMissing===1?" region":" regions")+" visited");
    const label=changes.join(" · ");
    bulk=button(fog,"Stage · "+label,()=>{
      if(!pendingVisits()&&!pendingBulk())stageTool("fog","known",label);
    });
    node(fog,"p","Activity results stay unchanged.");
  }
  const eligible=f.problem?[]:f.namedRegions.filter(r=>!r.revealed&&visits[r.key]?.value===false&&r.keptCovered!=null);
  let leaveSelect,leaveButton,leavePreview;
  if(eligible.length){
    const trip=node(fog,"section","","map-final-trip");
    node(trip,"h4","Leave one region for a final trip");
    node(trip,"p","Choose a hidden, unvisited region. Other known regions and confirmed visits are completed. Some surrounding cells may remain covered; this is experimental.","muted");
    leaveSelect=select(trip,"Region to leave hidden",eligible.map(r=>[r.key,r.name]),updateTrip);
    if(eligible.some(r=>r.key===f.leaveDefault))leaveSelect.value=f.leaveDefault;
    leavePreview=node(trip,"p","","map-trip-preview");
    leaveButton=button(trip,"Stage final trip",()=>{
      const target=eligible.find(r=>r.key===leaveSelect.value);
      if(target&&!pendingVisits()&&!pendingBulk())stageTool("fog",{leave:target.key},"Leave "+target.name+" hidden and unvisited · "+target.keptCovered+" cells covered");
    });
    updateTrip();
  }
  function updateTrip(){
    const target=eligible.find(r=>r.key===leaveSelect.value);
    if(!target)return;
    leavePreview.textContent=`${f.knownNamed-1} / ${f.knownNamed} named regions revealed · ${f.knownCells-target.keptCovered} / ${f.knownCells} cells revealed · ${recorded.length-1} / ${recorded.length} recorded visits · ${target.keptCovered} cells remain covered`;
  }
  const conflict=node(fog,"p","","caution");
  conflict.setAttribute("role","status");
  ambientInteractions(body,data.ambientInteractions);
  tutorialPrompts(body,data.tutorialPrompts);
  savedMedia(body,data.savedMedia);
  node(body,"h3","Recorded region visits");
  node(body,"p","Visit edits change only the saved visit flags. Existing map visibility is preserved. Choose unvisited regions using the filter or change an individual checkbox.","muted");
  const controls=row(body);
  const filter=search(controls,"Search regions",draw);
  const visitFilter=select(controls,"Region visit filter",[["all","All regions"],["unvisited","Unvisited"],["visible","Revealed and unvisited"],["hidden","Hidden and unvisited"],["visited","Visited"]],draw);
  const bulkVisits=button(controls,"Mark matching unvisited visited",()=>{
    const chosen=matching().map(r=>visits[r.key]).filter(v=>v?.value===false&&!state.pending.has(pendingKey(v)));
    if(!chosen.length||pendingBulk())return;
    for(const item of chosen)state.pending.set(pendingKey(item),{item,expected:item.expected,value:true,description:"Unvisited → Visited · map visibility preserved",origin:{area:"world"}});
    refreshApplyButton();draw();
  });
  const matchReport=node(body,"p","","muted");
  const list=node(body,"div","","s-grid");
  function matching(){
    return f.namedRegions.filter(r=>{
      const value=visits[r.key]?.value;
      if(!r.name.toLowerCase().includes(filter.value.toLowerCase()))return false;
      switch(visitFilter.value){
        case "unvisited":return value===false;
        case "visible":return !f.problem&&r.revealed&&value===false;
        case "hidden":return !f.problem&&!r.revealed&&value===false;
        case "visited":return value===true;
        default:return true;
      }
    });
  }
  function refresh(){
    const bulkStaged=pendingBulk(), visitsStaged=pendingVisits();
    if(bulk)bulk.disabled=visitsStaged||bulkStaged;
    if(leaveButton){leaveButton.disabled=visitsStaged||bulkStaged;leaveSelect.disabled=visitsStaged||bulkStaged;}
    conflict.hidden=!bulkStaged&&!visitsStaged;
    conflict.textContent=bulkStaged?"Bulk map discovery is pending. Apply or discard it before editing individual visits.":
      visitsStaged?"Individual visits are pending. Apply or discard them before staging bulk map discovery.":"";
    const matches=matching(),available=matches.filter(r=>visits[r.key]?.value===false&&!state.pending.has(pendingKey(visits[r.key]))).length;
    bulkVisits.disabled=bulkStaged||!available;
    matchReport.textContent=`${matches.length} matching regions · ${available} unvisited available to mark`;
  }
  function draw(){
    list.replaceChildren();
    for(const r of matching()){
      const item=visits[r.key];
      const reveal=f.problem?"Map state unknown":r.revealed?"Revealed":"Hidden";
      const line=result(list,r.name,reveal+" · "+(item?(item.value?"Visited in save":"Unvisited in save"):"Visit unknown"));
      if(!item)continue;
      const control=node(line,"label","","region-visit-control"),source=inputFor(item);
      source.disabled=pendingBulk();
      source.setAttribute("aria-label",r.name+" · Visited");
      control.append(source,document.createTextNode("Visited"));
      const note=node(line.firstElementChild,"small","","pending-reward");
      const showPending=()=>{
        note.textContent=state.pending.has(pendingKey(item))?"Pending visit edit":"";
        note.hidden=!note.textContent;
      };
      bindPendingInput(source,item);
      source.addEventListener("change",()=>{showPending();refresh();});
      showPending();
    }
    refresh();
  }
  if(options.region && visits[options.region])filter.value=visits[options.region].recordName;
  draw();
  refresh();
  if(options.region)list.querySelector("input")?.focus();
}
// A newer chooser supersedes an older read even if the second file is rejected.
let importSequence=0;
function beginImport(source){
  const sequence=++importSequence, snapshot=state.snapshot, session=state.session;
  return ()=>sequence===importSequence && source.isConnected && state.snapshot===snapshot &&
    state.session===session && !state.applying && !state.historyBusy;
}
globalThis.vehicleStyle=(nav,car,page,redraw)=>{
  const prefix=car.guid+"/";
  const allowed=new Map();
  for(const [path,spec] of Object.entries(page.controls)){
    if(!path.startsWith(prefix)||!spec.options||typeof spec.options!=="object")continue;
    const k=path.slice(prefix.length);
    if(k==="finish"||/^mod\/[a-z0-9_]+$/.test(k))allowed.set(k,spec);
  }
  if(!allowed.size)return;
  const edited=()=>[...state.pending.values()].find(e=>e.item.mode==="garage" && e.item.path.startsWith(prefix));
  button(nav,"Save style",()=>{
    if(edited()&&!confirm("Export the last applied style for "+car.name+"? Pending changes will be excluded."))return;
    const parts={};
    for(const [k,spec] of allowed){
      if(Object.hasOwn(spec.options,spec.value))parts[k]=spec.value;
    }
    saveAs(car.name.replace(/[^a-z0-9]+/gi,"-")+".style.json",json({format:"whiteshark-style-1",model:car.model,parts}));
  });
  button(nav,"Load style",event=>{
    const conflict=edited();
    if(conflict)return alert("Apply or discard the pending "+conflict.item.label+" edit on "+(car.variant||car.name)+
      " before importing a style. Import keeps existing drafts and cannot merge into this vehicle.");
    const active=beginImport(event.currentTarget);
    const input=document.createElement("input");input.type="file";input.accept=".json";
    input.onchange=async()=>{
      try{
        const file=input.files[0];if(!file)return;
        if(file.size>32768)throw Error("Style file is too large.");
        const text=await file.text();
        if(!active()||edited())throw Error("The vehicle or save changed, or a newer import started. This file was skipped.");
        const x=JSON.parse(text);
        if(x.format!=="whiteshark-style-1"||!car.model||x.model!==car.model||!x.parts||typeof x.parts!=="object"||Array.isArray(x.parts))
          throw Error("Choose a style exported from the same model.");
        const preview=[],edits=[];
        for(const [k,v] of Object.entries(x.parts)){
          const spec=allowed.get(k);
          if(!spec||typeof v!=="string"||!Object.hasOwn(spec.options,v))throw Error("This build has incompatible options. Nothing staged.");
          const item={mode:"garage",section:"d3f59a5e",expected:page.expected,path:prefix+k,sectionName:car.variant||car.name,label:spec.label,value:spec.value};
          if(v!==spec.value){
            if(state.pending.has(pendingKey(item)))throw Error("Review existing changes to "+spec.label+" first.");
            const description=(spec.options[spec.value]||"Saved setting")+" → "+spec.options[v];
            preview.push(spec.label+" · "+description);
            edits.push({item,value:v,description,workshop:k.startsWith("mod/")});
          }
        }
        if(!edits.length)throw Error("No matching parts would change.");
        if(!confirm("Stage "+edits.length+" change"+(edits.length===1?"":"s")+" on "+(car.variant||car.name)+"? Registration, plate and cargo stay with this car. Linked paint or shop records may change.\n\n"+preview.join("\n")))return;
        for(const entry of edits)state.pending.set(pendingKey(entry.item),entry);
        refreshApplyButton();redraw();
      }catch(err){alert(err.message);}
    };
    input.click();
  });
};
globalThis.outfitIO=(who,s,stage,source)=>{
  if(!stage)return saveAs(who+"-outfit-"+s.number+".json",json({format:"whiteshark-pieces-1",who,kits:s.kits}));
  const active=beginImport(source);
  const input=document.createElement("input");input.type="file";input.accept=".json";
  input.onchange=async()=>{
    try{
      const file=input.files[0];if(!file)return;
      if(file.size>32768)throw Error("Outfit file is too large.");
      const text=await file.text();
      if(!active())throw Error("The outfit or save changed, or a newer import started. This file was skipped.");
      const x=JSON.parse(text);
      if(x.format!=="whiteshark-pieces-1"||x.who!==who||!Array.isArray(x.kits)||!x.kits.length||x.kits.length>128||
        !x.kits.every(k=>Array.isArray(k)&&k.length===2&&k.every(v=>typeof v==="string"&&/^[0-9a-f]{8}$/i.test(v))))
        throw Error("Choose a compatible "+who+" outfit file.");
      if(confirm(who+" · Slot "+s.number+" · "+s.name+"\n"+(s.empty?"Add ":"Replace this outfit with ")+x.kits.length+" pieces? Compatibility is checked on Apply."))stage(x.kits);
    }catch(err){toast(err.message,true);}
  };input.click();
};
function health(data){
  const seq=generation, snapshot=state.snapshot, session=state.session;
  let variants, lookup=0;
  async function checkOwners(message="The save changed. Reload before checking ownership."){
    const {editor}=await api("/api/status?brief=1");
    if(editor?.snapshot!==snapshot || editor.session!==session || state.snapshot!==snapshot || state.session!==session)
      throw Error(message);
  }
  async function loadOwners(){
    const records=await api("/api/fields?section=d3f59a5e&domain=weapons&subnav=variants&limit=500");
    await checkOwners();
    if(records.fields.length!==records.total)throw Error("Incomplete inventory. Open weapons to check the full list.");
    return records.fields;
  }
  function ownerList(card,who){
    const panel=node(card,"details","","health-variants");
    node(panel,"summary","Check "+who+"’s inventory");
    const list=node(panel,"div");
    panel.ontoggle=async()=>{
      if(!panel.open || list.dataset.ready)return;
      list.textContent="Checking inventory…";
      try{
        const records=await (variants??=loadOwners());
        if(seq!==generation || !dialog.open || !panel.isConnected)return;
        list.replaceChildren();
        const rows=[];
        for(const record of records){
          const owners=record.values.filter(v=>v.label===who);
          const item=owners.length===1?owners[0]:null;
          const known=item?.mode==="variant_owner" && item.verified===true && typeof item.value==="boolean";
          const pending=known && state.pending.get(pendingKey(item));
          if(known && item.value && !pending)continue;
          const line=node(list,"div","","health-variant");
          const info=[known?(item.value?"Owned":"Not owned"):who+" ownership unavailable"];
          if(item?.rangeAwardRecorded===true)info.push("Range award recorded");
          if(pending)info.push(pending.value?"Addition pending":"Removal pending");
          if(known && !item.readOnly){
            const evidence=node(line,"small",info.join(" · "));
            const link=button(line,record.label,async()=>{
              if(link.hasAttribute("aria-busy"))return;
              const attempt=++lookup;
              link.setAttribute("aria-busy","true");
              try{
                const fresh=await loadOwners();
                if(seq!==generation || !panel.isConnected || attempt!==lookup || !panel.open)return;
                const results=fresh.filter(r=>r.values.some(v=>v.path===item.path));
                const current=results.length===1?results[0].values.filter(v=>v.label===who):[];
                const owner=current.length===1?current[0]:null;
                if(!owner || owner.path!==item.path || owner.mode!==item.mode ||
                   owner.verified!==true || owner.readOnly || owner.value!==item.value){
                  variants=null;
                  link.textContent="Recheck "+record.label;
                  link.setAttribute("aria-label","Recheck "+who+" · "+record.label);
                  evidence.setAttribute("role","alert");
                  evidence.textContent=who+" ownership unavailable"+(item.rangeAwardRecorded===true?" · Range award previously recorded":"");
                  return;
                }
              }catch(error){
                if(seq===generation && panel.isConnected && attempt===lookup && panel.open){
                  const focused=document.activeElement===link;
                  list.setAttribute("role","alert");
                  list.textContent=error.message;
                  if(focused)panel.querySelector("summary").focus();
                  delete list.dataset.ready;
                  variants=null;
                }
                return;
              }finally{link.removeAttribute("aria-busy");}
              if(seq!==generation || !dialog.open || !panel.open || !link.isConnected || line.hidden)return;
              jump({area:"weapons",tab:"variants",query:record.label});
              state.reviewTarget={session,request:fieldRequest,path:item.path,mode:item.mode,healthOwner:who};
            });
            line.prepend(link);
            link.setAttribute("aria-label",who+" · "+record.label);
          }else{
            node(line,"strong",record.label);
            info.push(item?.hint||"Read only");
            node(line,"small",info.join(" · "));
          }
          rows.push(line);
        }
        if(!rows.length)node(list,"p","All variants owned. No pending ownership changes.");
        if(rows.length>6){
          const filter=search(list,"Find "+who+"’s variants",()=>{
            const term=filter.value.trim().toLowerCase();
            for(const line of rows)line.hidden=!line.textContent.toLowerCase().includes(term);
            empty.hidden=rows.some(line=>!line.hidden);
          });
          list.prepend(filter);
          const empty=node(list,"p","No matches. Try another name.");
          empty.hidden=true;
        }
        list.removeAttribute("role");
        list.dataset.ready="true";
      }catch(error){
        variants=null;
        if(seq===generation && panel.isConnected)list.textContent=error.message+" Close and reopen this list to retry.";
      }
    };
  }
  const options=[
    ["fix","Fix available",x=>!!(x.repair||x.rewardFix)],
    ["review","Review only",x=>x.status==="check"&&!(x.repair||x.rewardFix)],
    ["info","Information",x=>x.status!=="check"&&!(x.repair||x.rewardFix)]
  ];
  const controls=node(body,"div","","health-controls");
  const counts=node(body,"p","","health-counts");
  counts.setAttribute("role","status");
  node(body,"p","Save health checks saved links and unlocks. Equipability and shop visibility need in-game testing.");
  const sections=new Map();
  const tabs=new Map();
  const stageButtons=[];
  function inventoryChanges(preview){
    return [["rows",["Remove one exact duplicate inventory row","Remove {} exact duplicate inventory rows"]],
      ["items",["Remove one repeated item-list entry","Remove {} repeated item-list entries"]],
      ["orphans",["Remove one item row whose container is absent","Remove {} item rows whose containers are absent"]],
      ["reparented",["Reconnect one item row to its verified container","Reconnect {} item rows to their verified containers"]]]
      .filter(([key])=>preview?.[key]>0)
      .map(([key,[single,multiple]])=>preview[key]===1?single:multiple.replace("{}",String(preview[key])));
  }
  function repairAction(card,finding){
    const reward=finding.rewardFix;
    const path=reward?"health-reward/"+reward.mode:"repair/"+finding.repair;
    const name=reward?reward.label:finding.repair.charAt(0).toUpperCase()+finding.repair.slice(1);
    const item={mode:"studio",section:"studio",path,label:reward?"Unlock "+name:"Repair "+name+"’s inventory",expected:state.revision};
    const key=pendingKey(item);
    const changes=reward?["Unlock "+name+" in the saved reward list","Keep medals and race statistics as saved"]:inventoryChanges(finding.preview);
    const preview=node(card,"details","","health-fix-preview");
    node(preview,"summary",reward?"Review unlock changes":"Review inventory changes");
    const list=node(preview,"ul");
    for(const text of changes)node(list,"li",text);
    const note=node(card,"p","","health-stage-status");
    note.setAttribute("role","status");
    const stage=button(card,reward?"Stage unlock · "+name:"Stage inventory repair · "+name,async()=>{
      if(stage.disabled)return;
      stage.disabled=true;
      try{
        await checkOwners("The save changed. Open Save health again before staging a fix.");
        if(seq!==generation || !dialog.open || !card.isConnected)return;
        if(reason())return;
        state.pending.set(key,{item,value:reward?reward.mode:finding.repair,description:changes.join(" · ")});
        refreshApplyButton();
      }finally{
        update();
      }
    },"secondary health-stage");
    function reason(){
      if(state.pending.has(key))return "Staged · Review changes and use Apply.";
      if(reward){
        if(state.pending.has(pendingKey(reward)))return "An edit to this reward is already pending.";
        if([...state.pending.values()].some(draft=>draft.item.mode==="race_medal" &&
          (!draft.item.rewardGroup||draft.item.rewardGroup===reward.mode) && String(draft.value)!=="4"))
          return "Pending medal edits would remove a required gold.";
      }else if([...state.pending.values()].some(draft=>draft.item.mode==="studio" &&
        draft.item.path==="repair"&&draft.value===finding.repair)){
        return "An inventory repair for this character is already pending.";
      }
      return "";
    }
    function update(){
      const message=reason();
      note.textContent=message;
      note.hidden=!message;
      stage.disabled=!!message||state.applying||state.historyBusy;
    }
    stageButtons.push(update);
    update();
  }
  function show(key){
    for(const [id,panel] of sections)panel.hidden=!!key&&id!==key;
    for(const [id,tab] of tabs)tab.setAttribute("aria-pressed",String(id===key));
    for(const update of stageButtons)update();
    counts.textContent=key?options.find(([id])=>id===key)[1]+" · "+sections.get(key).dataset.count:
      options.map(([id,label])=>sections.get(id).dataset.count+" "+label.toLowerCase()).join(" · ");
  }
  tabs.set("",button(controls,"All · "+data.length,()=>show("")));
  for(const [key,label,test] of options){
    const items=data.filter(test);
    tabs.set(key,button(controls,label+" · "+items.length,()=>show(key)));
    const section=node(body,"section","","health-group health-group-"+key);
    section.dataset.count=String(items.length);
    sections.set(key,section);
    node(section,"h2",label);
    if(!items.length){node(section,"p","No findings in this group.","muted");continue;}
    const grid=node(section,"div","","s-grid health-grid");
    for(const x of items){
      const c=node(grid,"article","","s-card "+x.status+(key==="fix"?" health-suggestion":key==="review"?" health-review-only":""));
      node(c,"h3",x.title);node(c,"p",x.detail);
      if(key==="fix")repairAction(c,x);
      if(x.area==="activities" && x.tab==="racing-challenges" && ["Coal Roll","Red Headlights"].includes(x.title)){
        button(c,"Review "+x.title,()=>{
          jump({...x,query:x.title});
          state.reviewTarget={session,request:fieldRequest,reward:x.title};
        });
      }else if(x.rangeChoice){
        const recipient=x.rangeChoice.character==="jason"?"Jason":"Lucia";
        button(c,"Preview range award for "+recipient,()=>open("preset",{
          rangeChoice:{...x.rangeChoice,working:state.working}
        }));
      }else if(!x.unlinkedVehicles){
        button(c,x.reviewLabel||(x.status==="check"?"Review record":"Open "+x.area),()=>jump(x));
      }
      if(x.pickupReview?.length){
        const details=node(c,"details");
        node(details,"summary","Review "+x.pickupReview.length+" affected cards");
        node(details,"p","Use Record pickups for found cards in Collections to preview the repair.");
        const list=node(details,"ul","","missing-results");
        for(const entry of x.pickupReview){
          const row=node(list,"li");
          button(row,entry.label+" · "+entry.progress,()=>jump({...x,query:entry.label}));
        }
      }
      if(x.unlinkedVehicles){
        const links=node(c,"ul","","health-vehicle-links");
        for(const vehicle of x.unlinkedVehicles){
          const entry=node(links,"li");
          button(entry,"Review "+[vehicle.label,vehicle.plate].filter(Boolean).join(" · "),async()=>{
            await checkOwners("The save changed. Open Save health again before reviewing the vehicle.");
            if(seq===generation&&dialog.open&&entry.isConnected)jump({area:"garage",garageGuid:vehicle.guid});
          });
        }
      }
      if(x.area==="weapons" && x.tab==="variants" && /^(Lucia|Jason) · Variants$/.test(x.title))
        ownerList(c,x.title.split(" ")[0]);
    }
  }
  show("");
}
function browse(data,tool,openResult=jump){
  const stock=tool==="inventory";
  const controls=row(body);
  if(!stock)controls.classList.add("search-controls");
  const input=search(controls,stock?"Find an item, container or hash":"Search names and sections",refresh);
  const key=stock?"owner":"area";
  const groups=select(controls,"Group",[["","All"],...[...new Set(data.map(x=>x[key]))].map(s=>[s,s])],refresh);
  const status=node(body,"p","",stock?"":"search-status"),list=node(body,"div","",stock?"":"search-results");
  if(!stock)status.setAttribute("role","status");
  const rendered=new WeakMap();
  let shown=60;
  const more=button(body,"Show more",()=>{shown+=60;draw();});
  function refresh(){shown=60;draw();}
  function draw(appendOnly=false){
    const term=input.value.trim().toLowerCase();
    const unlock=!stock&&/^(?:how (?:do i|can i|to) )?unlock\s+(.+?)\s*\??$/i.exec(term);
    const question=unlock&&unlock[1].replace(/\b(?:the|cheats?|code|for)\b/gi," ").replace(/[?!.]+$/,"").trim();
    const cheatOnly=question&&/\bcheats?\b/i.test(unlock[1]);
    const words=(question||term).split(/\s+/);
    const filtered=data.filter(x=>{
      if(cheatOnly&&(x.area!=="cheats"||!x.query))return false;
      if(groups.value&&x[key]!==groups.value)return false;
      if(!stock && x.hoop && words.some(word=>/^\d+$/.test(word)&&!x.hoop.endsWith(" "+word)))return false;
      const haystack=(stock?[x.title,x.parent,x.item,x.slot,x.guid]:[x.label,x.detail,x.aliases]).join(" ").toLowerCase();
      return stock?haystack.includes(term):words.every(word=>haystack.includes(word));
    });
    const searchTerm=question||term;
    if(!stock&&searchTerm){
      const rank=x=>{
        const label=x.label.toLowerCase();
        return label===searchTerm?0:label.startsWith(searchTerm)?1:
          label.includes(searchTerm)?2:words.every(word=>label.includes(word))?3:4;
      };
      filtered.sort((a,b)=>rank(a)-rank(b));
    }
    const numbered=!stock&&hoopSearch(term);
    if(numbered&&/^(?:[1-9]\d?|100)$/.test(numbered.number)&&(!groups.value||groups.value==="activities")&&data.some(x=>x.sport==="Basketball"&&!x.hoop)){
      const hoop=numbered.label,hoopField=numbered.field;
      const index=filtered.findIndex(x=>x.hoop===hoop);
      if(index!==-1)filtered.splice(index,1);
      filtered.unshift({area:"activities",tab:"sports",sport:"Basketball",hoop,hoopField,label:hoop,detail:"Sports / Basketball · "+hoopField});
    }
    status.textContent=cheatOnly?(filtered.length?"Open a cheat to see its requirement and saved progress.":
      data.some(x=>x.area==="cheats")?"No matching cheat. Try its name.":"Looking up cheat requirements…"):
      filtered.length.toLocaleString()+(stock?" inventory entries · Select for technical details":" results");
    more.hidden=shown>=filtered.length;
    if(stock){
      if(!appendOnly)list.replaceChildren();
      for(const x of filtered.slice(list.childElementCount,shown))
        details(list,x.owner.toUpperCase()+"   /   "+x.title+(x.quantity!==""?"   × "+x.quantity:"")+(x.parent&&x.parent!==x.title?"   ·   "+x.parent:""),x);
    }else{
      const focused=document.activeElement;
      const visible=filtered.slice(0,shown).map(x=>{
        if(!rendered.has(x)){
          const row=result(document.createDocumentFragment(),x.label,x.detail);
          button(row,"Open",()=>openResult(x));
          rendered.set(x,row);
        }
        return rendered.get(x);
      });
      if(visible.some((row,index)=>list.children[index]!==row)||visible.length!==list.children.length){
        list.replaceChildren(...visible);
        if(list.contains(focused))focused.focus({preventScroll:true});
      }
    }
  }
  if(!stock)input.addEventListener("keydown",event=>{
    if(event.key!=="Enter"||!input.value.trim())return;
    event.preventDefault();
    list.querySelector("button")?.click();
  });
  draw();input.focus();
  const progress=node(controls,"small");
  return (part,name)=>{
    data.push(...part);
    if(part.length&&![...groups.options].some(o=>o.value===part[0].area))node(groups,"option",name).value=part[0].area;
    progress.textContent=name?"Indexing · "+name:"";
    draw(true);
  };
}
async function exportReview(panel,entries){
  const seq=generation;
  panel.textContent="Checking download…";
  try{
    const data=await get("export-review");
    if(seq!==generation || !panel.isConnected)return;
    if(data.snapshot!==state.snapshot || data.undo!==entries.length)
      throw Error("The active copy changed. Reload before downloading.");
    panel.replaceChildren();
    node(panel,"h3","Download copy · "+data.filename);
    if(/^SARC\d{4}$/.test(data.filename))
      node(panel,"small","Back up your slot first. If your browser adds (1), restore the exact name "+data.filename+" before import.");
    node(panel,"p",(data.working===data.original?"Matches original":"Edited copy")+" · "+data.undo+(data.undo===1?" undo step":" undo steps")+" · "+formatBytes(data.size));
    const hashes=node(panel,"details");
    node(hashes,"summary","Original "+data.original.slice(0,8)+" · Download "+data.download.slice(0,8));
    for(const key of ["original","working","download"])
      node(hashes,"p",key+" · "+data[key]).style.overflowWrap="anywhere";
    if(data.wallets===null)node(panel,"p","Wallet comparison unavailable.");
    for(const w of data.wallets||[]){
      node(panel,"strong",w.name+(w.accountKind?" · $":" · Wallet $")+formattedStat("money",w.before)+" → $"+formattedStat("money",w.after));
      node(panel,"small",w.accountKind?"Saved account balance":"Personal cash and linked totals");
    }
    if(entries.length)node(panel,"h4","Applied steps · in order");
    for(const entry of entries){
      const meta=entry.review;
      const description=meta?.preset.length?"999% Me · "+meta.preset.join(" · "):entry.label;
      const line=node(panel,"div","","export-step");
      node(line,"strong",description);
      if(entry.section==="batch" && Array.isArray(entry.to)){
        for(const edit of entry.to.filter(x=>x.path==="/variant_owner/batch")){
          for(const [name,owned] of Object.entries(edit.to))
            node(line,"div",name+" · "+(owned?"Added":"Removed")+" · Equip status unverified.");
        }
      }
      if(meta?.rewards.length){
        const groups=new Map();
        for(const r of meta.rewards){
          if(!groups.has(r.action))groups.set(r.action,[]);
          groups.get(r.action).push(r.name);
        }
        for(const [action,list] of groups)node(line,"div",action+" · "+list.length+" · "+list.join(", "));
      }
    }
    const actions=row(panel);
    button(actions,"Download copy",()=>$("#downloadLink").click());
    if(data.undo)button(actions,"Revert all to original",()=>{
      dialog.close();$("#revertButton").click();
    });
  }catch(error){if(seq===generation)panel.textContent=error.message;}
}
globalThis.openInventoryCapacityReview=capacityIssue=>open("history",{capacityIssue});
function review(entries,tool,options={}){
  renderInventoryCapacity(body,options.capacityIssue);
  if(!state.pending.size)exportReview(node(body,"section","","export-review"),entries);
  const lock=node(body,"label","","s-row");
  const box=node(lock,"input");box.type="checkbox";box.checked=!!state.protectOutfits;
  box.onchange=()=>{state.protectOutfits=box.checked;};
  node(lock,"span","Protect both characters’ current and saved outfit pieces during Apply");
  if(state.pending.size){
    const counts=node(body,"div","","review-counts");
    node(counts,"strong",state.pending.size+" pending · awaiting Apply");
    node(counts,"strong",entries.length+" applied · in working copy");
  }
  const pending=[...state.pending.values()];
  if(pending.length)node(body,"p","Download paused · "+state.downloadName+" · Apply or discard the pending edits first.");
  const hasPreset=pending.some(c=>c.item.mode==="studio"&&c.item.path==="preset");
  const mixed=pending.length>1&&hasPreset;
  const action=mixed?"999% Me + manual edits":hasPreset?"999% Me":"Manual edits";
  const target=$("#sourceName").textContent.replace(/^Working copy · /,"");
  if(pending.length)node(body,"h3",target+" · "+action);
  const invalid=pending.some(c=>c.error);
  if(invalid||mixed)node(body,"p",mixed?"Apply is paused. Discard 999% Me to keep your manual edits, or discard each manual edit to keep the preset. Nothing has been applied.":"Correct or discard invalid entries before previewing.","error");
  if(pending.length&&!invalid&&!mixed)button(body,"Preview effects before Apply",async()=>{
    const seq=generation;
    let data;
    try{data=await post("preview",{working:state.working,revision:state.revision,rewardChoices:[...state.pending.values()][0]?.rewardPreferences,changes:buildChanges([...state.pending.values()])});}
    catch(error){if(error.inventoryCapacity){await open("history",{capacityIssue:error.inventoryCapacity});return;}throw error;}
    if(seq!==generation)return;
    $("#toolTitle").textContent="Preview · nothing saved";
    body.replaceChildren();button(body,"Back to pending changes",()=>open("history"));
    node(body,"h3",target+" · "+action);
    if(state.protectOutfits){
      const changed=data.outfits?.filter(c=>c.current||c.slots);
      if(!changed || changed.length){
        const warning=node(body,"p",changed?
          "Outfit protection will block Apply for "+changed.map(c=>c.who).join(" and ")+". Remove the outfit edits or review protection under Back to pending changes.":
          "Outfit protection is on. The editor could not compare both characters’ outfits.","error");
        warning.setAttribute("role","alert");
      }
    }
    node(body,"p","Download copy · "+state.downloadName+" · Your original stays unchanged.");
    const exact=node(body,"details");
    exact.open=!hasPreset && pending.length<=3;
    node(exact,"summary",action==="999% Me"?"Selected categories":"Pending edits · "+pending.length);
    for(const c of pending){
      if(c.item.path==="preset")for(const entry of c.value)node(exact,"p",entry);
      else {
        const {title,change}=pendingDetails(c);
        node(exact,"p",title+" · "+change);
      }
    }
    compare(data);
  },"");
  for(const [key,c] of state.pending){
    const {title,change}=pendingDetails(c);
    const isPreset=c.item.mode==="studio"&&c.item.path==="preset";
    const oneAward=isPreset&&c.value.length===1&&c.value[0].startsWith("Range award · ");
    const line=oneAward?result(body,c.value[0],"Experimental · Award history and linked flags only"):
      isPreset?result(body,"999% Me · working copy only",c.value.join(" · ")):
      result(body,title,change);
    if(isPreset&&!mixed)button(line,"Edit staged selection",()=>open("preset",{restage:c}));
    const location=draftArea(c);
    if(location)node(line.firstElementChild,"small",location);
    if(c.reverting)node(line.firstElementChild,"small","Restore original value · Other applied edits stay in place.","pending-reward");
    const locate=hit=>{
      jump(hit);
      state.reviewTarget={session:state.session,request:fieldRequest,path:c.item.path,mode:c.item.mode||"",role:c.focusRole||c.item.role,
        wardrobeGroup:hit.wardrobeGroup};
    };
    if(c.item.equipmentUsage)
      button(line,"Go to equipment",()=>locate({area:"equipment",query:c.item.recordName}));
    if(c.item.mode==="additional_stat")
      button(line,"Go to statistic",()=>locate({area:c.item.additionalArea,tab:c.item.additionalTab}));
    if(c.item.mode==="last_mission")
      button(line,"Go to last mission",()=>locate({area:"story-recap",tab:c.origin?.tab||"prologue"}));
    if(c.item.missionTotal)
      button(line,"Go to mission total",()=>locate({area:"story-recap",tab:c.origin?.tab||"prologue"}));
    if(c.item.storyResult && c.origin?.area==="story-recap"){
      node(line.firstElementChild,"small","Editing this result leaves mission completion unchanged.");
      button(line,"Go to story record",()=>locate({area:"story-recap",tab:c.origin.tab,query:c.item.storyTitle}));
    }
    if(c.item.stuntLocation){
      const {choice,name}=c.item.stuntLocation;
      button(line,"Locate",()=>locate({area:"activities",tab:"stunts",choice,query:'"'+name+'"'}));
    }
    if(c.item.mode==="collection" && c.origin?.tab==="ahol-street-art")
      button(line,"Go to artwork",()=>locate({area:"collections",tab:"ahol-street-art",query:c.item.recordName}));
    if(c.item.mode==="collection_time" && c.origin?.tab)
      button(line,"Go to recorded time",()=>locate({area:"collections",tab:c.origin.tab,query:c.item.recordName}));
    if(c.item.mode==="scan" && c.origin?.tab==="waink-locations")
      button(line,"Go to scan",()=>locate({area:"collections",tab:"waink-locations",query:c.item.recordName}));
    if(c.item.rangeCheat)
      button(line,"Go to range reward",()=>locate({area:"activities",tab:"shooting-ranges"}));
    if(c.item.mode==="challenge_score" && c.origin?.area==="challenges")
      button(line,"Go to score",()=>locate({area:"challenges",tab:c.origin.tab}));
    if(c.item.challengeRewardTab)
      button(line,"Go to reward",()=>locate({area:"challenges",tab:c.item.challengeRewardTab}));
    if(c.item.mode==="cheat_extra")
      button(line,"Go to additional switch",()=>locate({area:"cheats",tab:"player"}));
    else if(c.item.cheatTab && c.item.recordName)
      button(line,"Go to cheat",()=>locate({area:"cheats",tab:c.item.cheatTab,query:c.item.recordName}));
    if(c.item.mode==="character")
      button(line,c.item.unit==="money"?"Go to wallet":"Go to field",()=>locate({area:"character"}));
    if((c.item.gameType||c.item.mode==="arcade_access"||c.item.mode==="arcade_script") && c.origin?.tab==="games")
      button(line,"Go to game",()=>locate({area:"activities",tab:"games"}));
    if(hoopWarning(c))node(line.firstElementChild,"small",hoopWarning(c)).className="caution";
    if(c.item.gameType && c.origin?.tab==="sports" && !c.item.hoopGroup && !c.item.poolGroup && !c.item.gear && !c.item.gymExercise)
      button(line,"Go to course",()=>{
        locate({area:"activities",tab:"sports"});
        state.editGroup=c.item.challengeGolf?"Golf challenges":"Mini golf";
      });
    if(c.item.mode==="consumption_stat")
      button(line,"Go to consumption",()=>locate({area:"stats",tab:"consumption"}));
    if(c.item.mode==="shop_stat")
      button(line,"Go to shop or venue",()=>locate({area:"stats",tab:"shops-venues",query:c.item.shopName}));
    if(c.item.mode==="money_stat")
      button(line,"Go to money history",()=>locate({area:"stats",tab:"money-history",query:c.item.moneyName,moneyGroup:c.item.moneyGroup}));
    if(c.item.mode==="favorite_stat")
      button(line,"Go to favorite",()=>locate({area:"stats",tab:"favorites"}));
    if(c.item.mode==="travel_stat")
      button(line,"Go to travel record",()=>locate({area:"stats",tab:"travel",query:c.item.recordName,travelGroup:c.item.travelGroup}));
    if(c.item.mode==="combat_stat")
      button(line,"Go to combat record",()=>locate({area:"stats",tab:"combat",query:c.item.recordName,combatGroup:c.item.combatGroup}));
    if(c.item.mode==="wanted_stat")
      button(line,"Go to wanted record",()=>locate({area:"stats",tab:"wanted",query:c.item.recordName}));
    if(c.item.mode==="region_visit")
      button(line,"Go to region",()=>open("world",{region:c.item.region}));
    if(c.item.shop&&c.item.ownOnly&&c.item.ownNote)
      node(line.firstElementChild,"small",c.item.ownNote,"pending-reward");
    if(c.item.mode==="gun_setup")
      button(line,"Go to gun setup",()=>locate({area:"weapons",tab:"guns"}));
    if(c.item.mode==="robbery"&&!c.item.operationScope&&c.origin?.area==="robberies")
      button(line,"Go to robbery",()=>locate({area:"robberies",tab:c.origin.tab}));
    if(c.item.mode==="driving_stat")
      button(line,c.item.respray?"Go to respray counter":"Go to driving record",()=>locate({area:"vehicles",tab:"driving-history"}));
    if(c.item.weaponExtra)
      button(line,"Go to weapon history",()=>locate({area:c.item.weaponExtraArea,tab:c.item.weaponExtraTab,query:c.item.recordName}));
    else if(c.item.gear)
      button(line,"Go to sports gear",()=>locate({area:"activities",tab:"sports",sport:"Sports gear"}));
    else if(c.item.mode==="weapon_stat" && c.origin?.tab)
      button(line,"Go to weapon history",()=>locate({area:"weapons",tab:c.origin.tab}));
    if(c.item.hoopGroup)
      button(line,({"Basketball":"Go to hoop","Hoop totals":"Go to hoop totals","Shots":"Go to shots"})[c.item.hoopGroup],()=>{
        locate({area:"activities",tab:"sports"});
        state.editGroup=c.item.hoopGroup;
      });
    if(c.item.poolGroup)
      button(line,({"Pool":"Go to opponent","Pool tables":"Go to table","Pool totals":"Go to pool totals"})[c.item.poolGroup],()=>{
        locate({area:"activities",tab:"sports"});
        state.editGroup=c.item.poolGroup;
      });
    if(c.item.mode==="gym_membership" || c.item.gymVisit || c.item.gymExercise)
      button(line,c.item.gymExercise?"Go to exercise records":"Go to gym",()=>{
        locate({area:"activities",tab:"sports"});
        state.editGroup="Gyms";
      });
    if(c.item.rangeTarget && c.origin?.tab==="shooting-ranges")
      button(line,"Go to course",()=>{
        const {key,difficulty}=c.item.rangeTarget;
        state.rangeLevels.set(key,difficulty);
        locate({area:"activities",tab:"shooting-ranges",choice:c.origin.choice});
      });
    if(c.item.mode==="range_counter")
      button(line,"Go to saved counter",()=>locate({area:"activities",tab:"shooting-ranges",
        choice:c.item.rangeCounterVenue}));
    if(c.item.droneGroup)
      button(line,({"Routes":"Go to route","Venues":"Go to venue","Overall":"Go to totals"})[c.item.droneGroup],()=>{
        locate({area:"activities",tab:"top-fun-drones"});
        state.editGroup=c.item.droneGroup;
      });
    if(c.origin?.area==="activities" && c.origin.tab==="racing-challenges")
      button(line,["coal_roll","red_headlights"].includes(c.item.mode)?"Go to reward":"Go to challenge",
        ()=>locate({area:"activities",tab:"racing-challenges"}));
    if(c.origin?.tab==="racing" && (c.item.raceVenue || c.item.raceGroup))
      button(line,c.item.raceGroup?"Go to race":"Go to venue",()=>{
        state.raceView=c.item.raceGroup?"records":"venues";
        locate({area:"activities",tab:"racing"});
        state.editGroup=c.item.raceGroup||null;
      });
    if(c.item.lootKey && c.origin?.area==="gangs"){
      node(line.firstElementChild,"small","Experimental slot ID edit · Leaves Taken, tasks and inventory unchanged.");
      button(line,"Go to loot slot",()=>locate({area:"gangs",tab:c.origin.tab,query:c.item.siteName}));
    }
    if(c.item.mode==="studied_stat"){
      node(line.firstElementChild,"small","Saved counter only · Individual discoveries stay unchanged.");
      button(line,"Go to discovery counter",()=>locate({area:c.item.studiedDomain,tab:c.item.studiedTab,choice:c.item.studiedChoice}));
    }
    if(c.item.operationScope && c.origin?.area){
      button(line,"Go to saved record",()=>locate({area:c.origin.area,tab:c.origin.tab}));
    }
    if(c.item.partnerSummary && c.origin?.area==="gangs"){
      node(line.firstElementChild,"small","With partner · All gangs");
      button(line,"Go to partner total",()=>locate({area:"gangs",tab:c.origin.tab}));
    }
    if(c.item.gangSummary && c.origin?.area==="gangs"){
      node(line.firstElementChild,"small","Gang total · Also adjusts All gangs. Individual hideouts stay unchanged.");
      button(line,"Go to gang total",()=>locate({area:"gangs",tab:c.origin.tab}));
    }
    if(c.item.hideoutLoot && c.origin?.area==="gangs")
      button(line,"Go to hideout",()=>locate({area:"gangs",tab:c.origin.tab}));
    if(c.item.mode==="gang_discovered" && c.origin?.area==="gangs"){
      node(line.firstElementChild,"small","Stats discovery only · Map and operation flags stay unchanged.");
      button(line,"Go to hideout",()=>locate({area:"gangs",tab:c.origin.tab,query:c.item.recordName}));
    }
    if(c.item.mode==="gang" && c.item.hideoutLoot)
      node(line.firstElementChild,"small","Hideout loot · Any available inventory rewards are reviewed separately.");
    if(c.item.mode==="wardrobe" && /^(lucia|jason)\/(pieces|slot|catalogue|copy)\//.test(c.item.path))
      button(line,"Go to outfit",()=>{
        Object.assign(state.wardrobeView,{group:"Saved outfits",edit:null});
        locate({area:"wardrobe",tab:c.item.path.split("/")[0]});
      });
    if(c.item.mode==="wardrobe" && /^(lucia|jason)\/item\//.test(c.item.path))
      button(line,"Go to clothing",()=>locate({area:"wardrobe",tab:c.item.path.split("/")[0],wardrobeGroup:c.origin?.wardrobe}));
    if(c.item.mode==="story_hair")
      button(line,"Go to story hair",()=>{
        Object.assign(state.wardrobeView,{group:"Story hair"});
        locate({area:"wardrobe",tab:"lucia"});
      });
    if(c.item.mode==="card" && c.item.recordName){
      node(line.firstElementChild,"small",c.value.found?"Adds or checks this edition’s pickup record.":
        "Clears collection progress. Respawns are unverified.");
      button(line,"Go to card",()=>locate({area:"collections",tab:"collectible-cards",query:c.item.recordName}));
    }
    if(c.item.mode==="variant_owner" && c.item.recordName)
      button(line,"Go to variant",()=>locate({area:"weapons",tab:"variants",query:c.item.recordName}));
    if(c.item.mode==="base_weapon_grant" && c.item.recordName && c.origin?.tab)
      button(line,"Go to weapon",()=>locate({area:"weapons",tab:c.origin.tab,query:c.item.recordName}));
    if(c.item.mode==="kit_collected" && c.item.recordName && c.origin?.tab){
      node(line.firstElementChild,"small","Kit flag only · Ownership, discovery and totals stay unchanged.");
      button(line,c.origin.tab==="variants"?"Go to variant":"Go to vehicle",
        ()=>locate({area:c.origin.area,tab:c.origin.tab,choice:c.origin.choice,query:c.item.recordName}));
    }
    if(c.origin?.area==="vehicles" && (c.item.mode==="memory_flag" || vehicleDiscoveryModes.has(c.item.mode)) && c.item.recordName)
      button(line,"Go to vehicle",()=>locate({area:"vehicles",tab:c.origin.tab,choice:c.origin.choice,query:c.item.recordName}));
    if(c.item.mode==="time_record"){
      const advanced=node(line.firstElementChild,"details");
      button(line,"Locate",()=>open("times",{section:c.item.section,path:c.item.path}));
      node(advanced,"summary","Storage path");
      node(advanced,"code",c.item.section+" "+c.item.path);
    }
    if(c.error)node(line.firstElementChild,"small",c.error,"error");
    if(isPreset){
      node(line.firstElementChild,"small","Staged selection · awaiting Apply");
      for(const [mode,grant] of Object.entries(c.rewardPreferences||{})){
        const name=c.rewardNames?.[mode];
        if(name)node(line.firstElementChild,"small",name+" · "+(grant?"Grant":"Skip"),"pending-reward");
      }
      for(const name of c.value.filter(v=>v.startsWith("Range award · ")))
        node(line.firstElementChild,"small","Experimental · "+name,"pending-reward");
    }
    const discard=button(line,mixed&&isPreset?"Discard 999% Me":"Discard",()=>{state.pending.delete(key);refreshApplyButton();renderFields();open("history");});
    if(c.item.shop && c.item.removable && c.value===false){
      const kit=c.item.path.slice(0,c.item.path.lastIndexOf("/")+1);
      const additions=pending.filter(p=>p.item.shop && p.value===true && p.item.path.startsWith(kit));
      if(additions.length>c.item.kitSpace){
        discard.disabled=true;
        node(line.firstElementChild,"small","Discard an addition to this kit first. It needs the space freed by the optic.","pending-reward");
      }
    }
  }
  if(pending.length&&!mixed&&!invalid)node(body,"p","Apply changes commits the list together. Undo reverses the whole batch.");
  node(body,"p","Undo and Revert all apply only to this session. Reopening an export starts a new session. Open your original backup to go back further.");
  node(body,"h3","Applied this session · "+entries.length);
  for(const x of entries.slice().reverse())details(body,x.label+" · "+x.at,x);
  button(body,"Compare with original",()=>open("compare"));
}
function markdownField(value){
  return String(value).replace(/[\r\n\u2028\u2029]+/g," ").replace(/[\\`*_~|<>\[\]#]/g,"\\$&");
}
function comparisonSource(options){
  return options.selected?"Selected save":options.id?"Recovery copy":"Originally loaded save";
}
function ownershipNote(entry){
  if(entry.group==="Gun setup"&&entry.ownNote)return entry.ownNote;
  return entry.group==="Weapon variants" && entry.before==="Not owned" && /^Owned(?: × \d+)?$/.test(entry.after)
    ? "Equip status unverified in-game" : "";
}
function progressMarkdown(entry){
  const note=ownershipNote(entry);
  return markdownField(entry.label+" · "+entry.before+" → "+entry.after+(entry.delta?" ("+entry.delta+")":"")+(note?" · "+note:""));
}
function progressComparison(data,options){
  const {rows,issues}=data.progress;
  const session=state.session,revision=state.revision,snapshot=state.snapshot;
  function offerRevert(parent,entry){
    if(options.selected||options.id||dialog.className!=="compare")return;
    const reason=entry.revertBlocked||(entry.revert&&state.pending.size?
      "Apply or discard pending edits before staging a revert.":!entry.revert&&({
        "Robbery flags":"Location flags need manual review.",
        "Robbery counts":entry.label.endsWith(" · Story event")?"Story event protected.":"No isolated counter edit verified.",
        "Robbery totals":"No isolated counter edit verified.",
        "Wallet":"Cash updates linked totals. Review in Wallet.",
        "Gun setup":"Review the matching weapon and parts in Gun setup."
      })[entry.group]);
    if(reason){
      node(parent,"small",reason,"caution");
      return;
    }
    const inverse=entry.revert;
    if(!inverse)return;
    const field=inverse.item;
    if(field?.mode!=="robbery"||field.type!=="integer"||field.readOnly||field.path!==entry.target||
       !entry.tab||!field.path.startsWith("/robbery/"+entry.tab+"/")||typeof inverse.value!=="string")return;
    const stage=button(parent,"Stage revert",async()=>{
      const seq=generation;
      stage.disabled=true;
      try{
        if(state.pending.size)throw Error("Apply or discard pending edits before staging a revert.");
        const status=await api("/api/status?brief=1");
        if(generation!==seq||!dialog.open||!stage.isConnected)return;
        if(state.applying||state.historyBusy||state.pending.size||state.revision!==revision||
           state.session!==session||status.editor?.session!==session||status.editor?.snapshot!==snapshot)
          throw Error("The working copy changed. Compare again.");
        const item={...field,recordName:entry.label};
        const input=inputFor(item);
        input.value=inverse.value;
        const value=parseInput(input);
        if(value!==inverse.value||value===String(item.value))throw Error("Compare again to verify this value.");
        const edit={item,input,value,reverting:true};
        state.pending.set(pendingKey(item),edit);
        edit.origin={area:"robberies",tab:entry.tab};
        edit.listFilter="";
        edit.listOffset=0;
        renderFields();
        refreshApplyButton();
        open("history");
      }finally{stage.disabled=false;}
    });
    stage.title="Restore "+entry.before+" in this field only. Review before Apply.";
  }
  function locateChange(parent,entry){
    if(!entry.target)return;
    const query=entry.label.split(" · ").slice(1).join(" · ");
    const destination={
      "Favorites":["Open favorite",{area:"stats",tab:"favorites"},"favorite_stat"],
      "Consumption":["Open consumption",{area:"stats",tab:"consumption"},"consumption_stat"],
      "Shops & venues":["Open shop or venue",{area:"stats",tab:"shops-venues",query:entry.label.split(" · ")[0]},"shop_stat"],
      "Money history":["Open money history",{area:"stats",tab:"money-history",query:entry.label.split(" · ")[0],
        moneyGroup:entry.label.split(" · ")[1]},"money_stat"],
      "Travel":["Open travel record",{area:"stats",tab:"travel",query:entry.label.split(" · ").slice(0,2).join(" · ")},"travel_stat"],
      "Combat":["Open combat record",{area:"stats",tab:"combat",query:entry.label.split(" · ").slice(0,-1).join(" · ")},"combat_stat"],
      "Additional Stats":["Open statistic",{area:entry.area,tab:entry.tab},"additional_stat"],
      "Last mission":["Open last mission",{area:"story-recap",tab:entry.tab||"prologue"},"last_mission"],
      "Story replay results":["Open replay result",{area:"story-recap",tab:entry.tab},entry.control,entry.role],
      "Mission totals":["Open mission total",{area:"story-recap",tab:"prologue"},"mission_total"],
      "Stunt counters":["Open stunt counter",{area:"activities",tab:"stunts",choice:entry.choice},""],
      "Stunt performance":["Open stunt record",{area:"activities",tab:"stunts",choice:entry.choice},"game_stat"],
      "Wanted history":["Open wanted record",{area:"stats",tab:"wanted",query:entry.label.split(" · ").slice(0,-1).join(" · ")},"wanted_stat"],
      "Contact totals":["Open sale counter",{area:"contacts"},"game_stat"],
      "Messages in Bottles":["Open message",{area:"collections",tab:"messages-in-bottles"},"game_stat"],
      "Animal history":["Open animal history",{area:"animals",tab:"other",query:"Animal history"},"game_stat"],
      "Animal statistics":["Open animal counter",{area:"animals",tab:entry.tab,query:entry.label.split(" · ")[0]},entry.control],
      "Driving stunts":["Open driving stunt",{area:"vehicles",tab:"driving-history"},"driving_stat"],
      "Driving history":["Open driving record",{area:"vehicles",tab:"driving-history"},"driving_stat"],
      "Resprays":["Open respray counter",{area:"vehicles",tab:"driving-history"},"driving_stat"],
      "Sports gear":["Open sports gear",{area:"activities",tab:"sports"},"weapon_stat"],
      "Equipment usage":["Open equipment",{area:"equipment",query:entry.label.split(" · ")[0]},"game_stat"],
      "Weapon-slot cosmetics":["Open slot cosmetics",{area:"weapons",tab:"guns"},"weapon_stat"],
      "Weapon history":["Open weapon history",entry.weaponExtra?
        {area:entry.area,tab:entry.tab,query:entry.recordName}:{area:"weapons",tab:entry.tab},entry.control],
      "Gun setup":["Open gun setup",{area:"weapons",tab:"guns"},"gun_setup"],
      "Gym visits":["Open visit",{area:"activities",tab:"sports"},""],
      "Gym memberships":["Open membership",{area:"activities",tab:"sports"},"gym_membership"],
      "Gym workouts":["Open gym record",{area:"activities",tab:"sports",sport:"Gyms"},"game_stat"],
      "Arcade access":["Open access",{area:"activities",tab:"games"},"arcade_access"],
      "Arcade save data":["Open arcade field",{area:"activities",tab:"games"},"arcade_script"],
      "Games":["Open game",{area:"activities",tab:"games"},"game_stat"],
      ...Object.fromEntries(["Mini golf","Golf challenges","Basketball","Shots","Hoop totals","Pool","Pool tables","Pool totals"]
        .map(group=>[group,["Open record",{area:"activities",tab:"sports"},"game_stat"]])),
      "Drone fees":["Open fee",{area:"activities",tab:"top-fun-drones"},"drone_fee"],
      "Completion counters":["Open totals",{area:"activities",tab:"top-fun-drones"},"game_stat"],
      "Drone venues":["Open venue",{area:"activities",tab:"top-fun-drones"},"game_stat"],
      "Drone routes":["Open route",{area:"activities",tab:"top-fun-drones"},"game_stat"],
      "Racing history":["Open racing history",{area:"activities",tab:"racing"},"game_stat"],
      "Race venues":["Open venue",{area:"activities",tab:"racing"},""],
      "Individual races":["Open race",{area:"activities",tab:"racing"},""],
      "Cheat access":["Open access flag",{area:"cheats",tab:"player"},"cheat_extra"],
      "Cheat unlocks":["Open cheat",{area:"cheats",tab:entry.tab},entry.control==="cheat_extra"?"cheat_extra":"cheat"],
      "Cheat trackers":["See related cheat",{area:"cheats",tab:entry.tab},"cheat"],
      "Challenge scores":["Open score",{area:"challenges",tab:entry.tab},"challenge_score"],
      "Challenge counters":["Open saved counter",{area:"challenges",tab:entry.tab},entry.control],
      "Additional bank records":["Open bank record",{area:"robberies",tab:entry.tab},"robbery"],
      "Additional gang records":["Open additional record",{area:"gangs",tab:entry.tab},"gang"],
      "Gang counters":["Open gang total",{area:"gangs",tab:entry.tab},"gang"],
      "Discovery counters":["Open discovery counter",{area:entry.area,tab:entry.tab,choice:entry.choice},"studied_stat"],
      "Loot slots":["Open loot slot",{area:"gangs",tab:entry.tab},"gang"],
      "Range medal counters":["Open saved counter",{area:"activities",tab:"shooting-ranges",choice:entry.venue},"range_counter"],
      "Range access counters":["Open saved counter",{area:"activities",tab:"shooting-ranges",choice:entry.venue},"range_counter"],
      "Shooting courses":[{highestmedal:"Open medal",bestscore:"Open best",timescompleted:"Open finishes",unlocked:"Open access"}[entry.control],
        {area:"activities",tab:"shooting-ranges",choice:entry.venue},
        {highestmedal:"range_medal",timescompleted:"range_completed"}[entry.control]||""],
      "Race rewards":["Open reward",{area:"activities",tab:"racing-challenges"},entry.control],
      "Race challenges":[{highestmedal:"Open medal",besttime:"Open time",bestscore:"Open score",game_stat:"Open jump height"}[entry.control],
        {area:"activities",tab:"racing-challenges"},{highestmedal:"race_medal",besttime:"trial_time",bestscore:"trial_score",game_stat:"game_stat"}[entry.control]],
      Ahol:["Open artwork",{area:"collections",tab:"ahol-street-art",query:entry.label},"collection"],
      "1010":["Open mural",{area:"collections",tab:"1010-murals",query:entry.label},"collection"],
      "Robbery totals":["Open total",{area:"robberies",tab:entry.tab},"robbery"],
      "Robbery history":["Open counter",{area:"robberies",tab:entry.tab},"robbery"],
      "Robbery details":["Open detail",{area:"robberies",tab:entry.tab},"robbery"],
      "Robbery counts":["Open counter",{area:"robberies",tab:entry.tab},"robbery"],
      Cards:["Open card",{area:"collections",tab:"collectible-cards",query},"card","found"],
      "Card inventory":["Open card",{area:"collections",tab:"collectible-cards",query},"card",entry.role],
      Wallet:["Open wallet",{area:"character"},"character"],
      "Wallet counters":["Open stored counter",{area:"character"},"character"],
      Character:["Open stat",{area:"character"},"character"],
      "Vinyl flags":["Open vinyl",{area:"vehicles",tab:"vinyls"},"vinyl"],
      "Vehicle parts":["Open part",{area:"garage"},"garage"],
      "Garage details":["Open vehicle",{area:"garage"},"garage"],
      "Garage slots":["Open vehicle",{area:"garage"},"garage"],
      "Base weapons":["Open inventory record",{area:"weapons",tab:entry.tab,query:query.split(" · ")[0]},"base_weapon"],
      "Weapon variants":["Open variant",{area:"weapons",tab:"variants",query},"variant_owner"]
    }[entry.group];
    if(!destination)return;
    const [caption,hit,mode,role]=destination;
    const link=button(parent,caption,()=>{
      if(state.session!==session||state.revision!==revision)throw Error("Compare again to open this record.");
      previousComparison={session,snapshot:state.snapshot,link,top:body.scrollTop,
        nodes:Array.from(body.children).filter(el=>!el.classList.contains("applied-notice"))};
      $("#returnCompare").hidden=false;
      if(mode==="garage")state.fleetFilter="";
      jump(hit);
      if(hit.tab==="sports")state.editGroup=entry.group.startsWith("Gym ")?"Gyms":entry.group;
      if(hit.tab==="top-fun-drones"){
        state.editGroup=entry.group==="Drone routes"?"Routes":entry.group==="Completion counters"?"Overall":"Venues";
      }
      if(entry.group==="Race venues"||entry.group==="Individual races"){
        state.raceView=entry.group==="Race venues"?"venues":"records";
        state.editGroup=entry.editGroup||null;
      }
      if(entry.group==="Shooting courses"){
        state.editGroup=entry.control==="unlocked"?"Range access":entry.control==="highestmedal"?"Courses":"Difficulty stats";
        if(entry.control==="highestmedal"){
          state.rangeLevels.set(entry.venue+"/"+entry.course,entry.tier);
        }
      }
      state.reviewTarget={session,request:fieldRequest,path:entry.target,mode,role,comparison:true};
    });
    link.title="Open in working copy · "+entry.label;
  }
  const panel=node(body,"section","","progress-compare");
  const prior=options.fileName || (options.id?"Recovery copy":"Originally loaded save");
  node(panel,"h3","Progress changes · "+rows.length);
  node(panel,"p",prior+" → "+state.downloadName+" (working copy)");
  if(rows.some(r=>r.revert||r.revertBlocked))
    node(panel,"p","Stage revert restores one independently edited robbery counter to its original value. Review it before Apply. Repeated edits, story counters and linked changes are excluded.","muted");
  const scope=node(panel,"details","","compare-scope");
  node(scope,"summary","What’s included?");
  node(scope,"p","Completion counters show saved gold totals and completion credit. Check individual medals under Race challenges and shop unlocks under Race rewards.");
  node(scope,"p","Shooting range awards show each character’s award history and the number of shared flags enabled. Missing flags have no saved entry. Check Weapon variants for actual ownership.");
  node(scope,"p","Compare includes consumption, driving history, weapon history and sports gear alongside collections, activities, gangs, robberies, cheat unlocks, wallets, weapons and garages. Check the raw comparison for protected mission counters and other fields.");
  node(scope,"p","Cheat access compares the chapter and shared flag separately. Trackers and individual flags include Super Jump, which is outside the 61 menu entries. These records cannot prove menu visibility or how the save was played.");
  node(scope,"p","Character compares editable stats, including health, Love, training, profiles and skills. Capacities show the bar first, followed by mirror, points and rank when they differ. Vest, armour and body repair actions are excluded.");
  node(scope,"p","Training details lists linked records separately. Stat levels start at 1 like the Character controls. Points, training meters, body values and appearance are saved numbers.");
  node(scope,"p","Story records and optional tasks are read only here. One mission can have several records. A missing completion record alone cannot tell you whether the mission is available. Unassigned events are excluded.");
  node(scope,"p","Robbery flags show what happened at a location. Counts track repeat visits and include a story event with no location flag. Totals are saved separately.");
  node(scope,"p","Base weapons count inventory entries. Ammo, equip status and range awards are separate. Parts require the same model and slot. Storage and exclusives show counts.");
  node(scope,"p","Gun setup compares the active kit and selectable fittings on the same physical gun for the same character. A missing copy is never counted as an attachment removal.");
  node(scope,"p","World pickup records are separate from card ownership. A missing record cannot predict respawns. Nearby map labels for unpaired props are hints.");
  if(rows.some(r=>r.group==="Map discovery"||r.group==="Ahol"))node(scope,"p","Ahol lists individual pickups. Map discovery counts the locations shown as discovered in the save. These numbers can differ.");
  if(rows.some(r=>r.group==="Vinyl flags"))node(scope,"p","Vinyl flags show saved settings. Check the vehicle shop for availability. Fitted liveries appear under Vehicle parts.");
  for(const issue of issues)node(panel,"p",issue,"caution");
  if(!rows.length)return;
  const tools=row(panel);
  const counts=new Map();
  for(const item of rows)counts.set(item.group,(counts.get(item.group)||0)+1);
  const group=select(tools,"Progress category",[["","All categories"],...[...counts].map(([key,n])=>[key,key+" · "+n])],reset);
  const term=search(tools,"Find a changed record",reset);
  const categories=node(panel,"details","","compare-scope");
  categories.hidden=counts.size<2;
  node(categories,"summary","Browse "+counts.size+" changed categories");
  const grid=node(categories,"div","","compare-grid");
  for(const [key,n] of [...counts].sort(([a],[b])=>a.localeCompare(b))){
    const b=button(grid,key,()=>{
      group.value=key;
      term.value="";
      categories.open=false;
      reset();
      group.focus();
    });
    node(b,"strong",String(n));
  }
  const clear=button(tools,"Clear filters",()=>{
    term.value="";group.value="";reset();term.focus();
  });
  const filtered=button(tools,"Download matches",()=>{
    const matches=matching();
    if(!matches.length)return;
    const lines=["# Progress changes","",matches.length+" of "+rows.length+" named changes · Applied values only",
      comparisonSource(options)+" → Working copy · "+data.before.slice(0,12)+" → "+data.after.slice(0,12),
      "Category · "+markdownField(group.value||"All categories"),
      "Search · "+markdownField(term.value.trim()||"No filter"),"",...issues.map(markdownField),""];
    for(const category of new Set(matches.map(item=>item.group))){
      lines.push("## "+markdownField(category),"");
      for(const entry of matches)if(entry.group===category)
        lines.push("- "+progressMarkdown(entry));
      lines.push("");
    }
    saveAs("progress.md",lines.join("\n"));
  });
  const summary=node(panel,"p","","muted");
  summary.setAttribute("role","status");
  const headings=node(panel,"div","","progress-columns");
  for(const name of ["Record","Before","Working copy"])node(headings,"strong",name);
  const list=node(panel,"div");
  const more=button(panel,"Show more changes",event=>{
    const start=list.childElementCount;
    draw(start);
    if(event.detail===0 || more.hidden){
      const first=list.children[start];
      if(first){
        first.tabIndex=-1;
        first.focus({preventScroll:true});
        first.scrollIntoView({block:"nearest"});
      }
    }
  });
  function reset(){draw(0);}
  function matching(){
    const text=term.value.trim().toLowerCase();
    return rows.filter(r=>(!group.value||r.group===group.value)&&
      [r.group,r.label,r.before,r.after].some(v=>v.toLowerCase().includes(text)));
  }
  function draw(start=0){
    const matches=matching();
    const limit=start+30;
    clear.hidden=!term.value&&!group.value;
    filtered.disabled=!matches.length;
    filtered.textContent="Download matches ("+matches.length+")";
    if(!start)list.replaceChildren();
    headings.hidden=!matches.length;
    summary.textContent=matches.length===1?"1 match":matches.length?"Showing "+Math.min(limit,matches.length)+" of "+matches.length:"No progress changes match this filter.";
    more.hidden=limit>=matches.length;
    for(const entry of matches.slice(start,limit)){
      const line=node(list,"div","","progress-diff");
      const location=node(line,"div");
      const parts=entry.label.split(" · ");
      const title=entry.group.startsWith("Card ")&&entry.label.includes(" card")?parts.splice(0).join(" · "):parts.pop();
      node(location,"strong",title);
      node(location,"small",[entry.group,...parts].join(" · "));
      if(entry.group==="Favorites" && entry.favoriteName){
        const from=entry.previousFavorite;
        node(location,"small",from && from!==entry.favoriteName?from+" → "+entry.favoriteName:entry.favoriteName);
      }
      const note=ownershipNote(entry);
      if(entry.countyCapacity && BigInt(entry.after)>BigInt(entry.countyCapacity))
        node(location,"small","Above "+entry.countyCapacity+" locations · Saved as entered.","caution");
      if(note)node(location,"div",note,"pending-reward");
      locateChange(location,entry);
      offerRevert(location,entry);
      const display=value=>value.replace(/^(\d{4}-\d\d-\d\d)T(?=\d\d:\d\d)/,"$1 ");
      node(line,"span",display(entry.before));
      node(line,"span","→ "+display(entry.after));
      if(entry.delta)node(line.lastElementChild,"small",entry.delta);
    }
  }
  draw();
}
function compare(data,tool,options={}){
  renderInventoryCapacity(body,data.inventoryCapacity);
  nextRangeOptions(body,data.nextRangeOptions);
  const undecided=(data.rewardOffers||[]).filter(o=>typeof data.rewardChoices?.[o.mode]!=="boolean");
  if(undecided.length){
    const offers=node(body,"section","","review-offers");
    node(offers,"h3","Optional rewards · "+undecided.length);
    node(offers,"p","This preview excludes these rewards. Choose them when you apply your edits.");
    for(const o of undecided){
      const line=node(offers,"div");
      node(line,"strong",o.name);
      node(line,"span",o.action==="Remove"?"Removal selected by default":o.action+" · "+(rewardDefault(o)?"On by default":"Off by default"),o.action==="Remove"?"caution":"");
      if(o.detail)node(line,"small",o.detail);
      else if(o.before!=null && o.after!=null)
        node(line,"small",o.mode==="nitrous"?"Stunt jumps · "+o.before+" → "+o.after+" / 50":
          o.group+" · "+o.before+" → "+o.after+" / "+o.needed+" gold");
    }
  }
  if(data.awards===null)node(body,"p","Inventory award comparison unavailable.");
  for(const entry of data.awards||[])
    node(body,"p",entry.name+" · Award IDs and counts "+entry.state,entry.state==="changed"?"caution":"");
  if(data.timeChanges?.length){
    const group=node(body,"details","","time-preview");
    group.open=true;
    node(group,"summary","Time records · "+data.timeChanges.length);
    for(const entry of data.timeChanges){
      node(group,"strong",entry.label);
      node(group,"p",JSON.stringify(entry.before)+" → "+JSON.stringify(entry.after));
      const advanced=node(group,"details");
      node(advanced,"summary","Storage path");
      node(advanced,"code",entry.path);
    }
  }
  if(data.download){
    const d=node(body,"details");
    node(d,"summary",(undecided.length?"Download if you skip all rewards":"Previewed download")+" · "+data.download.size.toLocaleString()+" bytes");
    node(d,"p","SHA-256 · "+data.download.sha256).style.overflowWrap="anywhere";
    node(d,"small","Keep a backup before replacing a slot. Changing a reward at confirmation changes the file.");
  }
  for(const note of data.effects||[])node(body,"p",note);
  for(const offer of data.rewardOffers||[]){
    const chosen=data.rewardChoices?.[offer.mode];
    if(typeof chosen!=="boolean")continue;
    const action=chosen===false?(offer.action==="Remove"?"Keep":"Skip"):offer.action;
    node(body,"p",action+" "+offer.name+(offer.detail?" · "+offer.detail:"")+" · reflected in this comparison");
  }
  const bar=row(body);
  button(bar,"Choose earlier save",event=>{
    const active=beginImport(event.currentTarget);
    const input=document.createElement("input");input.type="file";
    input.onchange=async()=>{
      const file=input.files[0];
      if(!file)return;
      try{
        if(file.size>7*1024*1024)throw Error("Select an individual save under 7 MB.");
        const data=await fileToBase64(file);
        if(active() && dialog.open)await open("compare",{data,fileName:file.name});
      }catch(err){if(active())toast(err.message,true);}
    };
    input.click();
  });
  button(bar,"Compare with original",()=>open("compare"));
  button(bar,"Research JSON",()=>saveAs("comparison.json",json(data)));
  button(bar,"Full changelog",()=>{
    const source=data.progress?comparisonSource(options)+" → Working copy · Applied values only":"Preview of proposed changes";
    const lines=["# Save comparison","",source,"",...(data.progress?.issues||[]).map(markdownField)];
    for(const x of data.progress?.rows||[])lines.push("- "+markdownField(x.group)+" · "+progressMarkdown(x));
    for(const c of data.changes)lines.push("- "+markdownField(c.section)+" · "+c.count+" raw differences");
    for(const x of data.items||[])lines.push("- "+markdownField(x.owner+" · "+x.change+" · "+x.title));
    saveAs("changes.md",lines.join("\n"));
  });
  node(body,"p",data.before.slice(0,12)+" → "+data.after.slice(0,12)+"   ·   "+data.changes.length+" of "+data.sections+" sections differ");
  if(data.progress)progressComparison(data,options);
  if(data.outfits){
    for(const c of data.outfits)node(body,"p",c.who.toUpperCase()+" · Current outfit "+(c.current?"changed":"unchanged")+" · "+c.slots+" saved slots changed");
  }else node(body,"p","Outfit comparison unavailable.");
  if(data.items===null)node(body,"p","Could not reliably match inventory IDs. Check raw data below.");
  else if(data.items.length){
    node(body,"h3",data.items.length+" inventory changes by character and ID");
    for(const x of data.items.slice(0,80))details(body,x.owner+" · "+x.change+" · "+x.title,x);
    if(data.items.length>80)node(body,"p","Additional items are in the JSON export.");
  }
  if(!data.changes.length){node(body,"p",data.before===data.after?"Byte-identical saves":"Section data matches. Container bytes differ.");return;}
  node(body,"p","Raw differences include array shifts. The first 400 per section are shown and exported. XOR shows changed bits for nonnegative integers.");
  const term=search(bar,"Filter paths",draw),list=node(body,"div");
  function draw(){
    list.replaceChildren();
    for(const c of data.changes){
      const rows=c.rows.filter(r=>(c.section+" "+r.path).toLowerCase().includes(term.value.toLowerCase()));
      if(!rows.length&&term.value)continue;
      details(list,c.section+"  ·  "+c.count,rows.map(r=>r.path+"\n"+r.before+" → "+r.after+(r.xor?"    XOR "+r.xor:"")).join("\n\n"));
    }
  }
  draw();
}
function backups(data){
  node(body,"p","Opening a backup starts a new working session. Export current edits first to keep them.");
  if(!data.length)node(body,"p","No dated backups found in this installation.");
  for(const x of data){
    const line=result(body,x.label,formatBytes(x.size)),bar=row(line);
    button(bar,"Compare",()=>open("compare",{id:x.id}));
    button(bar,"Open copy",async event=>{
      if(state.applying||state.historyBusy)return;
      if(state.pending.size)throw Error("Apply or discard pending changes first.");
      if((state.hasHistory||state.canRedo)&&!confirm("Open "+x.label+"? This starts a new session and clears Undo and Redo. Download any changes you want to keep first."))return;
      const source=event.currentTarget,close=$("#closeStudio");
      const prevent=ev=>ev.preventDefault();
      state.historyBusy=true;
      $("#editorPanel").inert=true;
      dialog.addEventListener("cancel",prevent);
      close.disabled=true;
      body.inert=true;
      $("#toolTitle").textContent="Opening recovery copy…";
      refreshApplyButton();
      try{
        await post("restore",{id:x.id,snapshot:state.snapshot});
        await openEditor();
        dialog.close();
      }finally{
        state.historyBusy=false;
        $("#editorPanel").inert=false;
        dialog.removeEventListener("cancel",prevent);
        close.disabled=false;
        body.inert=false;
        refreshApplyButton();
        if(dialog.open){
          $("#toolTitle").textContent=names.backups;
          source.focus();
        }else $("#switchSave").focus();
      }
    });
  }
}
let inspection=0;
$("#checkpoints").onchange=async ev=>{
  const seq=++inspection,files=[...ev.target.files];
  ev.target.value="";
  const report=$("#checkpointReport");report.replaceChildren();
  for(const f of files){
    try{
      if(f.size>7*1024*1024)throw Error("Select an individual save under 7 MB.");
      const data=await fileToBase64(f);
      if(seq!==inspection)return;
      const x=await post("inspect",{data});
      if(seq!==inspection)return;
      result(report,f.name,x.encrypted?[x.platform,x.slot,x.title,x.percent+"%",x.checksumOk?"Header verified":"Check header","Encrypted · header only"].join(" · "):
        x.platform+" · "+x.sections+" sections · "+x.fingerprint);
    }catch(e){if(seq!==inspection)return;node(report,"p",f.name+" · "+e.message);}
  }
};



// Saved summaries always come from the parsed record. Only detail inputs stage edits.
function prettyStat(v){
  if(v==null)return "—";
  const raw=String(v.value);
  if(v.unit==="ms"&&/^\d+$/.test(raw)){
    const sec=BigInt(raw)/1000n;
    return [sec>=3600n?sec/3600n+"h":"",sec>=60n?sec/60n%60n+"m":"",sec%60n+"s"].filter(Boolean).join(" ");
  }
  if(["money","dollars"].includes(v.unit))return "$"+formattedStat("money",raw);
  if(v.unit==="percent"&&typeof v.value==="number")return v.value<100&&v.value>=99.995?"<100%":v.value.toFixed(2).replace(/\.?0+$/,"")+"%";
  return raw+(v.unit&&!["count","sets","distance"].includes(v.unit)?" "+v.unit:"");
}
function editStat(parent,r,v){
  const {input,control}=renderRecordControl(v);
  if(input){
    input.setAttribute("aria-label",r.label+" · "+v.label);
    bindPendingInput(input,v);
  }
  parent.append(control);
  return input;
}
let selectedReader="All", inlineStats=true;
function dossier(parent,records){
  const pane=node(parent,"section","","dossier");
  const bar=row(pane);
  node(bar,"strong","Player stats");
  const view=button(bar,"",()=>{inlineStats=!inlineStats;paint();});
  const people=["All","Jason","Lucia"];
  const buttons=people.map(name=>button(bar,name,()=>{selectedReader=name;paint();}));
  const content=node(pane,"div");
  function paint(){
    view.textContent=inlineStats?"Compact view":"Edit in place";
    pane.classList.toggle("stats-inline",inlineStats);
    buttons.forEach((b,i)=>b.setAttribute("aria-pressed",String(people[i]===selectedReader)));
    const who=selectedReader==="All"?"Total":selectedReader;
    const cols=who==="Total"?["Total","Lucia","Jason"]:[who];
    content.replaceChildren();content.style.setProperty("--readers",cols.length);
    const highlights=node(content,"div","","dossier-highlights");
    const get=(r,label)=>r?.values.find(v=>v.label===label);
    for(const key of ["time_played","earned_buckme","workouts","stunts_total"]){
      const r=records.find(f=>f.key===key),v=get(r,who);
      if(!v)continue;
      const tile=button(highlights,"",()=>{
        const entry=Array.from(content.querySelectorAll(".dossier-entry")).find(el=>el.dataset.stat===key);
        if(!entry)return;
        entry.closest(".dossier-group").open=true;
        if(!inlineStats)entry.open=true;
        const input=entry.querySelector("input");
        entry.scrollIntoView({block:"center"});
        input?.focus({preventScroll:true});
      },"stat-shortcut");
      tile.setAttribute("aria-label","Edit "+r.label+" · "+who);
      node(tile,"small",r.label);node(tile,"strong",prettyStat(v));
    }
    const sections=new Map();
    for(const r of records){
      if(!cols.some(c=>get(r,c)))continue;
      const unit=r.values[0]?.unit;
      const category=r.statGroup || (unit==="ms"?"Time":unit==="money"?"Money":unit==="distance"?"Distance":
        unit==="percent"?"Progress":/^(times_wanted|stars_|evaded_|wanted_|busted|stolen|holdups|carjackings)/.test(r.key)?"Crime":
        /kills|shots|headshots|deaths/.test(r.key)?"Combat":"Activity");
      if(!sections.has(category))sections.set(category,[]);
      sections.get(category).push(r);
    }
    if(!sections.size)node(content,"p","No matching records for "+who+". Choose All to include shared stats.","muted");
    const entries=[];
    const review=node(content,"section","","stat-drafts");
    review.setAttribute("aria-label","Pending stats in this view");
    let previous=[];
    function reviewDrafts(){
      const changed=entries.filter(e=>state.pending.has(pendingKey(e.v)));
      if(changed.length===previous.length && changed.every((e,i)=>e===previous[i]))return;
      previous=changed;
      review.replaceChildren();
      review.hidden=!changed.length;
      if(review.hidden)return;
      node(review,"strong","Pending in this view · "+changed.length);
      for(const {input,v,r,d,section} of changed){
        const name=r.label+" · "+v.label;
        const line=node(review,"div");
        const reveal=()=>{
          section.open=true;
          if(!inlineStats)d.open=true;
          input.scrollIntoView({block:"center"});
          input.focus({preventScroll:true});
        };
        button(line,name,reveal);
        const original=v.type==="integer"?formattedStat(v.unit,v.value):input.dataset.expectedDisplay;
        const reset=button(line,"Restore "+original,()=>{
          input.value=original;
          if(input.type==="checkbox")input.checked=!!v.value;
          input.dispatchEvent(new Event("input",{bubbles:true}));
          reveal();
        });
        reset.setAttribute("aria-label","Restore "+name+" to "+original);
      }
    }
    review.hidden=true;
    const nav=node(content,"nav","","stat-jumps");
    nav.setAttribute("aria-label","Jump to stat group");
    for(const name of new Set(["Time","Money","Activity","Distance","Crime","Combat","Progress",...sections.keys()])){
      if(!sections.has(name))continue;
      const section=node(content,"details","","dossier-group");
      const items=sections.get(name);
      const shortcut=button(nav,name,()=>{
        section.open=true;
        heading.scrollIntoView({block:"start"});
        heading.focus({preventScroll:true});
      });
      node(shortcut,"span",String(items.length));
      const heading=node(section,"summary","","dossier-line");
      node(heading,"strong",name+" · "+items.length);
      for(const col of cols)node(heading,"span",col);
      section.open=!!state.query||sections.size===1||name==="Time";
      for(const r of items){
        const d=node(section,inlineStats?"div":"details","","dossier-entry");
        d.dataset.stat=r.key;
        const line=inlineStats?d:node(d,"summary","","dossier-line");
        const label=node(line,"span",r.label);
        const unit={ms:"HH:MM:SS.mmm",money:"Dollars",percent:"Percent",distance:"Metres"}[r.values[0]?.unit];
        if(inlineStats && unit)node(label,"small",unit);
        const area=inlineStats?d:node(d,"div","","stat-inputs");
        for(const c of cols){
          const v=get(r,c);
          if(!inlineStats)node(line,"span",prettyStat(v));
          if(v){
            const input=editStat(area,r,v);
            if(input)entries.push({input,v,r,d,section});
          }
          else node(area,"span","—","stat-absent").title="No saved value for "+c;
        }
        const pending=()=>label.classList.toggle("has-change",r.values.some(v=>state.pending.has(pendingKey(v))));
        area.addEventListener("input",pending);area.addEventListener("change",pending);
        pending();
        if(label.classList.contains("has-change"))d.open=section.open=true;
      }
    }
    renderDeathShortcut(nav);
    content.oninput=content.onchange=reviewDrafts;
    reviewDrafts();
  }
  paint();
}

const destinations={
  story:["story-recap"],optionaltasks:["story-recap","unassigned"],gangs:["gangs","","Hideouts"],
  bankjobs:["robberies","fleeca"],paydayloans:["robberies","payday"],smashngrabs:["robberies","jewelry"],
  stickups:["robberies","convenience"],kenton:["collections","kenton-treasures"],
  waink:["collections","waink-locations"],underwater:["collections","exploration"],
  magazines:["collections","exploration"],styles:["collections","exploration"],meditation:["collections","exploration"],
  cardsets:["collections","collectible-cards","Cards"],races:["activities","racing"],
  racechallenges:["activities","racing-challenges","Race challenges"],shootingranges:["activities","shooting-ranges"],
  videogames:["activities","games"],pool:["activities","sports"],minigolf:["activities","sports"],
  hoops:["activities","sports"],drones:["activities","top-fun-drones"],stunts:["activities","stunts"],
  challenges:["challenges"],bret:["contacts"],vehicles:["vehicles","cars","Cars"],
  animals:["animals"],weapons:["weapons"],standouts:["vehicles","standouts"]
};
let returnToChallenges=false;
function creditText({records,counter,target,percent}){
  const pct=prettyStat({unit:"percent",value:percent});
  const match=typeof percent==="number"&&counter!=null&&target>0&&Math.abs(percent-Math.min(100,100*counter/target))<.0001;
  return "Saved challenge credit "+(counter??"unknown")+" / "+target+
    (match?" ("+pct+")":" · Saved rate "+pct)+" · Completed records in save "+(records??"unknown");
}
globalThis.openSpaceScans=()=>jump({area:"collections",tab:"waink-locations",query:"C0-B8"});
globalThis.openCheatActivity=(panel,ranges)=>{
  button(panel,ranges?"Open Shooting Ranges":"Open race wins",()=>{
    jump({area:"activities",tab:ranges?"shooting-ranges":"racing"});
    if(!ranges)state.raceView="venues";
  });
};
globalThis.rangeCheatPanel=(parent,totals)=>{
  if(!totals.ammo?.length)return;
  const panel=node(parent,"section","","range-cheats");
  panel.setAttribute("aria-label","Shooting range cheats");
  for(const reward of totals.ammo){
    const box=node(panel,"div");
    box.dataset.medal=reward.medal;
    node(box,"strong",reward.name);
    const label=reward.medal+(reward.medal==="Gold"?"":" or better");
    const count=(totals.unknown?"At least ":"")+reward.count;
    node(box,"small",label+" · "+count+" saved · 25 needed");
    if(Number.isInteger(reward.count)&&reward.count>=0){
      const progress=node(box,"progress");
      progress.max=25;
      progress.value=Math.min(reward.count,25);
      progress.setAttribute("aria-label",reward.name+" · "+label);
      progress.setAttribute("aria-valuetext",count+" saved, 25 needed");
    }
    node(box,"small","Saved tracker · "+(reward.complete?"Complete":"Incomplete"));
    if(!reward.control){node(box,"small","Menu flag unavailable");continue;}
    const field={...reward.control,rangeCheat:true,recordName:reward.name};
    const line=node(box,"label");
    const tick=inputFor(field);
    tick.setAttribute("aria-label",reward.name+" · Unlock in Cheats");
    line.append(tick);
    node(line,"span","Unlock in Cheats");
    bindPendingInput(tick,field);
  }
  node(panel,"small","Both ranges combined. Finish the story to use cheats normally. Switches change only menu flags. Ammo, medals and trackers stay unchanged.");
};
globalThis.cheatDifferencesPanel=(parent,items)=>{
  if(items==null){
    node(parent,"small","Tracker comparison unavailable.","muted");
    return;
  }
  if(!items.length)return;
  const panel=node(parent,"details","","cheat-differences");
  node(panel,"summary","Menu flags and trackers differ · "+items.length+" across all categories");
  node(panel,"small","These records can change separately. Choose a name to inspect its saved requirement.");
  for(const on of [false,true]){
    const entries=items.filter(x=>x.enabled===on);
    if(!entries.length)continue;
    node(panel,"strong",on?"Flag on · Tracker incomplete":"Flag off · Tracker complete");
    const links=node(panel,"div");
    for(const entry of entries){
      button(links,entry.name,()=>jump({area:"cheats",tab:entry.tab,query:entry.name}));
    }
  }
};
globalThis.cheatContextBanner=(parent,c)=>{
  if(!c)return;
  const panel=node(parent,"section","","cheat-context");
  panel.setAttribute("aria-label","Saved cheat access");
  node(panel,"strong","Chapter "+(c.chapter??"unknown"));
  node(panel,"span","Shared access flag · "+(c.access==null?"Unknown":c.access?"On":"Off"));
  node(panel,"span","Cheat flags on · "+(c.enabled==null?"Unknown":c.enabled+"/"+c.total));
  const help=c.access===false&&c.enabled>0?
    "Individual flags can be on before the story ends. The menu may still be hidden. The save cannot tell us why.":
    "Finish the story to access Cheats normally. Flags alone cannot confirm what appears in-game.";
  node(panel,"small",help+" Menu switches leave the shared access flag unchanged.");
};
globalThis.challengeCreditBanner=(parent,credit)=>{
  const panel=node(parent,"section","","credit-banner");
  node(panel,"strong",creditText(credit));
  if(credit.counter!==credit.records)node(panel,"span","The totals differ. Individual credit cannot be determined from these numbers.","caution");
  if(credit.rewards?.length){
    const rewards=node(panel,"div","","challenge-milestones");
    for(const r of credit.rewards){
      const card=node(rewards,"div");
      node(card,"small",r.label+" · "+r.count+" completed · requires "+r.limit);
      node(card,"strong",r.name);
      node(card,"small",r.unlocked?"Saved menu · Unlocked":"Saved menu · Locked",r.unlocked?"reward-enabled":"");
      node(card,"small",r.trackerDone?"Saved tracker · Complete":"Saved tracker · Incomplete");
      if(r.control){
        const field={...r.control,challengeRewardTab:state.selectedSubnav,recordName:r.name};
        const line=node(card,"label","","spawn-toggle");
        node(line,"span","Unlock in Cheats");
        const input=inputFor(field);
        input.setAttribute("aria-label",r.name+" · Unlock in Cheats");
        line.append(input);
        bindPendingInput(input,field);
        if(r.count<r.limit)node(card,"small",(r.limit-r.count)+" below the listed requirement.");
      }
    }
  }
  if(credit.rewards?.some(r=>r.control))
    node(panel,"small","Switches change only the saved menu flags. Challenge history, trackers and garage vehicles stay unchanged.","spawn-help");
  button(panel,"Compare in Completion",()=>{
    returnToChallenges=true;
    jump({area:"stats",tab:"completion"});
  });
};
async function rangeNext(parent){
  const box=node(parent,"section","","range-next");
  box.setAttribute("aria-label","Shooting range checklist");
  node(box,"small","SHOOTING RANGES · SAVED ACCESS");
  const status=node(box,"p","Checking difficulty flags…");
  const revision=state.revision;
  try{
    const data=await api("/api/fields?section=3000010d&domain=activities&subnav=shooting-ranges&limit=100");
    if(!box.isConnected||revision!==state.revision)return;
    const value=(r,key)=>r?.values.find(f=>f.label===key)?.value;
    const groups=new Map(["Open with no finishes","Locked","Unknown","Open with finishes"].map(k=>[k,[]]));
    const [next,locked,unknown,finished]=groups.values();
    const seen=new Set();
    for(const r of data.fields){
      if(!r.course||seen.has(r.course))throw Error();
      seen.add(r.course);
      const course=data.menu.find(c=>c.access&&c.sectionName.toLowerCase()===r.venue&&c.label===r.label);
      const level=r.difficulty[0].toUpperCase()+r.difficulty.slice(1);
      const site=value(course?.access,"Range unlocked"),tier=value(course?.access,level);
      const count=value(r,"Times completed");
      const bucket=typeof site!=="boolean"||typeof tier!=="boolean"?unknown:
        r.accessState==="locked"&&!tier?locked:
        r.accessState==="played"&&site&&tier?finished:
        r.accessState==="unplayed"&&site&&tier?next:unknown;
      bucket.push({r,site,tier,level,count,course});
    }
    if(seen.size!==42)throw Error();
    status.remove();
    const tabs=row(box),list=node(box,"div");
    const controls=[];
    for(const [label,items] of groups){
      const trigger=button(tabs,items.length+" "+label,()=>{
        const expand=trigger.getAttribute("aria-expanded")!=="true";
        for(const b of controls)b.setAttribute("aria-expanded",String(expand&&b===trigger));
        list.replaceChildren();
        if(!expand)return;
        const back=()=>{trigger.click();trigger.focus();};
        const close=button(list,"Back to Completion",back);
        list.onkeydown=e=>{if(e.key==="Escape"){e.preventDefault();back();}};
        for(const {r,site,tier,level,count,course} of items){
          const d=node(list,"details");
          const title=node(d,"summary");
          const label=node(title,"span",r.label+" · "+level);
          node(label,"small",course?.sectionName||r.venue);
          if(r.photo){
            const image=node(d,"img");image.alt="Venue map";image.loading="lazy";image.src=r.photo;
            image.onerror=()=>image.remove();
          }
          const flag=f=>f===true?"Open":f===false?"Locked":"Unknown";
          node(d,"p",items===unknown?"Check venue, range, difficulty and finish records.":site===true&&tier===true?"Range and difficulty open":"Range "+flag(site)+" · Difficulty "+flag(tier));
          const number=n=>Number.isSafeInteger(n)&&n>=0?n:"Unknown";
          node(d,"p","Finishes "+number(count)+" · Cancellations "+number(value(r,"Times cancelled")));
          const venue=data.menu.find(c=>!c.access&&c.sectionName===course?.sectionName);
          if(venue?.accessMismatch)node(d,"small","Range counter "+value(venue,"Range counter")+" differs from saved access flags ("+value(venue,"Ranges unlocked")+").","caution");
        }
        (list.querySelector("summary")||close).focus();
      });
      controls.push(trigger);
      trigger.disabled=!items.length;
      trigger.setAttribute("aria-expanded","false");
    }
  }catch{
    status.textContent="Course access unavailable. Check Shooting Ranges under Activities.";
  }
}
function missingCars(parent){
  const box=node(parent,"details","","completion-check missing-cars");
  node(box,"summary","Missing cars & standouts");
  const note=node(box,"p");
  let loaded=false;
  box.ontoggle=async()=>{
    if(!box.open||loaded)return;
    loaded=true;
    const revision=state.revision;
    note.textContent="Reading vehicle discoveries…";
    try{
      const {pins,pages}=await vehicleCatalog();
      if(!box.isConnected||revision!==state.revision)return;
      note.textContent="Saved discoveries only. Community reports give possible locations. Spawns can vary.";
      const controls=row(box);
      const tab=select(controls,"Vehicle list",[["cars","Cars"],["standouts","Standouts"]],draw);
      const term=search(controls,"Find an exact variant or category",draw);
      const mapped=node(controls,"label"),check=node(mapped,"input");
      check.type="checkbox";check.onchange=draw;mapped.append(" Reported spots only");
      const count=node(box,"p");
      count.setAttribute("role","status");
      const uncertain=node(box,"details");
      const results=node(box,"div","","missing-results");
      function draw(){
        const page=pages[tab.value];
        const query=term.value.trim().toLowerCase();
        results.replaceChildren();
        uncertain.replaceChildren();
        const explanation=node(uncertain,"summary","Uncertain discoveries");
        let total=0,unknown=0;
        for(const r of page.fields){
          const found=r.values.find(v=>v.label==="Discovered")?.value;
          if(typeof found!=="boolean"||!vehicleIdentified(r)){
            unknown++;
            node(uncertain,"p",r.label+" · "+(typeof found!=="boolean"?"Missing or unreadable discovery flag":"Name pairing unverified"));
            continue;
          }
          if(found)continue;
          total++;
          if(!(r.label+" "+r.description).toLowerCase().includes(query))continue;
          const spots=pins.filter(p=>p.tab===tab.value&&p.label===r.label&&p.done===false);
          if(check.checked&&!spots.length)continue;
          const card=node(results,"article");
          if(r.photo){
            const pic=node(card,"img");pic.loading="lazy";pic.alt="";pic.src=r.photo;
            pic.onerror=()=>pic.remove();
          }
          const info=node(card,"div");
          node(info,"strong",r.label);
          node(info,"small",r.description);
          const requirement={
            "Wyman restoration reward":"Wyman restoration reward · Check restoration progress in Collections.",
            "Ultimate Edition kit":"Ultimate Edition kit · Entitlement unknown.",
            "Squalo model elimination":"Ultimate Edition reward · Identified by model elimination."
          }[r.pairingSource];
          if(requirement)node(info,"small",requirement,"car-condition");
          if(!spots.length)node(info,"small",requirement?"No reported spots for this variant":"Location and conditions unknown");
          else{
            node(info,"small","Availability in this chapter unknown.");
            const go=button(card,spots.length===1?"1 reported spot":spots.length+" reported spots",()=>{
              shortlistMap(go,{vehicle:spots[0].id});
            });
            go.setAttribute("aria-label",r.label+" · "+go.textContent);
          }
        }
        count.textContent=results.childElementCount+" shown of "+total+" missing · "+unknown+" unknown";
        uncertain.hidden=!unknown;
        explanation.textContent="Why "+unknown+" discoveries are uncertain";
      }
      draw();
    }catch{note.textContent="Vehicle checklist unavailable. Reopen to retry.";loaded=false;}
  };
}
globalThis.awardReturnButton=parent=>{
  const saved=state.awardReturn;
  if(saved?.session!==state.session || saved.returning)return;
  button(parent,"Back to "+saved.name+" award",()=>{
    saved.returning=true;
    jump(saved.origin||{area:"stats",tab:"completion"});
  });
};
globalThis.showRangeHistory=rangeHistory;
function rangeHistory(parent){
  const box=node(parent,"details","","completion-check range-history");
  const saved=state.awardReturn?.returning && state.awardReturn.session===state.session?state.awardReturn:null;
  node(box,"summary","Shooting awards & weapon ownership");
  const note=node(box,"p");
  let loaded=false;
  box.ontoggle=async()=>{
    if(!box.open||loaded)return;
    loaded=true;
    note.textContent="Reading award history…";
    try{
      const data=await get("range-history");
      if(!box.isConnected)return;
      if(data.revision!==state.revision)throw Error();
      const rows=data.rangeAwards?.rows;
      if(!rows?.length)throw Error();
      note.textContent="Award history records who received an award. Inventory shows current ownership. Shop availability is unknown.";
      const recorded=rows.filter(r=>r.granted).length;
      const full=rows.filter(r=>r.total>0&&r.enabled===r.total).length;
      node(box,"p","Recorded awards · "+recorded+"/"+rows.length+"   ·   All linked flags on · "+full+"/"+rows.length,"range-award-counts");
      const controls=row(box);
      const view=select(controls,"Evidence",[["history","Award history"],["inventory","Weapon inventory"]],draw);
      const person=select(controls,"Character",[["all","Both characters"],["jason","Jason"],["lucia","Lucia"]],draw);
      const filter=select(controls,"Result",[["all","All results"],["yes","Recorded"],["no","Unrecorded"],["unknown","Unknown"]],draw);
      const count=node(box,"p");
      count.setAttribute("role","status");
      const list=node(box,"div","","missing-results");
      function draw(){
        const inventory=view.value==="inventory";
        const yes=inventory?"Owned":"Recorded",no=inventory?"Not owned":"Unrecorded";
        filter.options[1].textContent=yes;
        filter.options[2].textContent=no;
        list.replaceChildren();
        const totals={yes:0,no:0,unknown:0};
        for(const r of rows){
          if(inventory&&r.kind!=="gun")continue;
          const names=r.recordedFor;
          const valid=Array.isArray(names)&&names.every(n=>["jason","lucia"].includes(n))&&r.granted===(names.length>0);
          const shared=valid&&names.includes("lucia")&&names.includes("jason");
          const people=person.value==="all"?["jason","lucia"]:[person.value];
          const entries=inventory?people.map(w=>[w,r.inventory?.[w]]):
            [[person.value,valid?(person.value==="all"?r.granted:names.includes(person.value)):null]];
          for(const [who,value] of entries){
            const key=value===true?"yes":value===false?"no":"unknown";
            totals[key]++;
            if(filter.value!=="all"&&filter.value!==key)continue;
            const d=node(list,"details");
            d.dataset.award=r.name;
            d.dataset.person=who;
            const label=who==="all"?"":who==="jason"?"Jason":"Lucia";
            const owner=inventory?label:shared?"Shared":key==="yes"?(names[0]==="jason"?"Jason":"Lucia"):label;
            const title=node(d,"summary",[r.name,owner,key==="yes"?yes:key==="no"?no:"Unknown"].filter(Boolean).join(" · "));
            if(r.kind==="gun"){
              const evidence=node(d,"table","","award-evidence");
              const head=node(node(evidence,"thead"),"tr");
              for(const label of ["Player","Award entry","Owned now"])node(head,"th",label).scope="col";
              const rows=node(evidence,"tbody");
              for(const character of people){
                const line=node(rows,"tr");
                node(line,"th",character==="jason"?"Jason":"Lucia").scope="row";
                for(const fact of [valid?names.includes(character):null,r.inventory?.[character]]){
                  const known=typeof fact==="boolean";
                  node(line,"td",known?(fact?"Yes":"No"):"Unknown",known&&fact?"present":"");
                }
              }
              node(d,"small","Applied save · Equipping this weapon still needs an in-game check.");
            }
            node(d,"p",inventory?"Source · Current weapon inventory":"Source · Shooting range award history");
            node(d,"p",r.enabled+" / "+r.total+" linked flags enabled in the save");
            if(valid&&r.inventory){
              for(const character of who==="all"?people:[who]){
                const owned=r.inventory[character];
                const recorded=names.includes(character);
                if(typeof owned!=="boolean"||owned===recorded)continue;
                node(d,"p",(character==="jason"?"Jason":"Lucia")+(recorded?
                  " · Award recorded, weapon not currently owned.":" · Weapon owned without a matching award entry."),"caution");
              }
            }
            if(!inventory&&key==="no")node(d,"p","An absent history entry does not establish a missing unlock.");
            const recipient=data.rangeAwards.character;
            if(!inventory&&valid&&!r.granted&&r.choice&&["jason","lucia"].includes(recipient)&&
               (who==="all"||who===recipient)){
              const character=recipient==="jason"?"Jason":"Lucia";
              node(d,"p","Experimental · Records this award for "+character+" and updates its linked flags. Weapon inventory stays unchanged.","caution");
              const rangeChoice={choice:r.choice,name:r.name,character:recipient,revision:data.revision,working:state.working};
              button(d,"Preview award for "+character,()=>open("preset",{rangeChoice}));
            }
            button(d,"Back to results",()=>{d.open=false;title.focus();});
            if(r.kind==="gun" && r.inventory)
              button(d,"Open weapon variant",()=>{
                const origin={area:state.selectedDomain,tab:state.selectedSubnav,choice:state.selectedTertiary,query:state.query};
                state.awardReturn={name:r.name,who,origin,session:state.session,view:view.value,person:person.value,filter:filter.value};
                jump({area:"weapons",tab:"variants",query:r.name});
              });
          }
        }
        count.textContent=totals.yes+" "+yes.toLowerCase()+" · "+totals.no+" "+no.toLowerCase()+" · "+totals.unknown+" unknown";
        if(!list.childElementCount)node(list,"p","No results for this filter.");
      }
      if(saved){
        view.value=saved.view;
        person.value=saved.person;
        filter.value=saved.filter;
      }
      draw();
      if(saved){
        const find=()=>[...list.children].find(d=>d.dataset.award===saved.name&&d.dataset.person===saved.who);
        if(!find()&&filter.value!=="all"){
          filter.value="all";
          draw();
          note.textContent="This award no longer matches the previous filter. Showing all results.";
        }
        const target=find();
        if(target){
          target.open=true;
          target.querySelector("summary").focus();
          target.scrollIntoView({block:"nearest"});
        }else note.textContent="The previous award is unavailable on this copy.";
        state.awardReturn=null;
      }
    }catch{note.textContent="Award evidence unavailable. Reopen to retry.";loaded=false;}
  };
  if(saved)box.open=true;
}
function storyResults(parent){
  const box=node(parent,"details","","completion-check story-results");
  node(box,"summary","Story results & medals");
  const note=node(box,"p");
  let loaded=false;
  box.ontoggle=async()=>{
    if(!box.open||loaded)return;
    loaded=true;
    note.textContent="Reading completed story records…";
    const revision=state.revision;
    try{
      const chapters=state.domains.find(d=>d.id==="story-recap").subnav.filter(t=>t.id!=="unassigned");
      const items=[];
      for(const chapter of chapters){
        const page=await api("/api/fields?section=5299e475&domain=story-recap&subnav="+chapter.id+"&limit=500");
        if(!box.isConnected||revision!==state.revision)return;
        if(page.total>page.fields.length)throw Error();
        for(const r of page.fields){
          (r.storyParts||[]).forEach((part,i)=>{
            if(!part.records.length)return;
            const rec=r.storyRecords?.[part.replay]||{};
            const time=r.values.find(v=>rec.timePath&&v.path===rec.timePath&&v.unit==="ms");
            const valid=time&&/^\d+$/.test(String(time.value));
            const title=r.label+(r.storyParts.length>1?" · Part "+(i+1):"");
            const result=valid?formattedStat("ms",time.value):time?"Unknown time":"No saved time";
            items.push({title,mission:r.label,chapter,rec,result,time});
          });
        }
      }
      note.textContent="Story parts with saved completion records. Story medal grades are unverified.";
      const controls=row(box);
      const chapter=select(controls,"Story chapter",[["","All chapters"],...chapters.map(t=>[t.id,t.title])],draw);
      const term=search(controls,"Find a story mission",draw);
      const count=node(box,"p");
      count.setAttribute("role","status");
      const list=node(box,"div","","missing-results");
      function draw(){
        list.replaceChildren();
        const query=term.value.trim().toLowerCase();
        const matches=items.filter(x=>(!chapter.value||chapter.value===x.chapter.id)&&x.title.toLowerCase().includes(query));
        const titles=new Set(matches.map(x=>x.mission));
        count.textContent=matches.length+" of "+items.length+" completed parts · "+titles.size+(titles.size===1?" title":" titles")+" · "+matches.filter(x=>x.time).length+" with time fields";
        for(const item of matches){
          const d=node(list,"details");
          const title=node(d,"summary");
          node(title,"strong",item.title);
          node(title,"span",item.result);
          node(d,"p",item.chapter.title+" · Completed");
          const rec=item.rec;
          node(d,"p",rec.medalCode==null?"No medal record":"Medal record present · grade unknown");
          if(rec.medalCode!=null||item.time){
            const raw=node(d,"details");
            node(raw,"summary","Advanced");
            for(const [name,value,path] of [["Medal",rec.medalCode,rec.medalPath],["Best time (ms)",item.time?.value,item.time?.path]]){
              if(value==null)continue;
              node(raw,"p",name+" · "+value);
              if(path)node(raw,"code","0635cbd9 · "+path,"story-path");
            }
          }
          button(d,"Back to results",()=>{d.open=false;title.focus();});
        }
      }
      draw();
    }catch{note.textContent="Story results unavailable. Reopen to retry.";loaded=false;}
  };
}
function shortlistMap(go,options){
  const list=go.closest(".missing-results");
  const scroll=list.scrollTop;
  const box=list.closest(".completion-check");
  // One same-document step per modal. Never serialize a save or card identity.
  const token=crypto.randomUUID?.()||String(performance.now());
  const leave=()=>{if(dialog.open)dialog.close();};
  try{
    history.pushState({shortlist:token},"");
    window.addEventListener("popstate",leave,{once:true});
  }catch{ /* History can be unavailable in an embedded preview. */ }
  dialog.addEventListener("close",()=>{
    window.removeEventListener("popstate",leave);
    if(history.state?.shortlist===token)history.back();
    if(dialog.open||!box.isConnected||!box.open)return;
    if(go.isConnected&&go.getClientRects().length){
      list.scrollTop=scroll;
      go.focus({preventScroll:true});
    }else{
      box.querySelector("summary").focus();
      toast("The selected entry is no longer visible. Check the current filters.");
    }
  },{once:true});
  open("atlas",{...options,shortlist:true});
}
function cardHunt(parent,track){
  const box=node(parent,"details","","completion-check card-hunt");
  node(box,"summary","Collectible cards · remaining locations");
  const note=node(box,"p");
  let loaded=false;
  box.ontoggle=async()=>{
    if(!box.open||loaded)return;
    loaded=true;
    note.textContent="Reading card records…";
    const revision=state.revision;
    try{
      const [page,atlas]=await Promise.all([
        api("/api/fields?section=e4fcc5fa&domain=collections&subnav=collectible-cards&limit=100"),
        get("atlas").catch(()=>[])
      ]);
      if(!box.isConnected||revision!==state.revision)return;
      const sets=page.fields;
      const cards=sets.flatMap(set=>set.detailRows.map(c=>{
        const sold=c.values.find(v=>v.role==="sold")?.value;
        const history=c.values.find(v=>v.role==="found");
        const flag=history?.value;
        const found=typeof sold==="boolean"&&(!sold||flag===true)?flag:null;
        const pins=atlas.filter(p=>p.group==="Cards"&&p.team===set.label&&p.label===c.label);
        const pin=pins.length===1&&pins[0].done===false?pins[0]:null;
        return {name:c.label,team:set.label,found,sold,pin,raw:history?.rawFlags,key:c.cardKey};
      }));
      if(cards.length!==480||sets.length!==18)throw Error();
      const left=cards.filter(c=>c.found===false);
      const sold=cards.filter(c=>c.found===true&&c.sold);
      const found=cards.filter(c=>c.found===true&&!c.sold);
      const unknown=cards.filter(c=>typeof c.found!=="boolean");
      const complete=sets.filter(s=>cards.filter(c=>c.team===s.label).every(c=>c.found===true)).length;
      note.textContent=left.length+" remaining · "+found.length+" found · "+sold.length+" sold · "+unknown.length+" unknown";
      node(box,"small",complete+" / 18 confirmed sets · Sold cards count toward discovery. World pickups can differ.");
      const counter=track?.values.find(v=>["Counter","Linked counter"].includes(v.label))?.value;
      if(counter!=null&&String(complete)!==String(counter)){
        const info=node(box,"details");
        node(info,"summary","Set counter differs");
        node(info,"p","Saved counter "+counter+" · Confirmed sets "+complete+". No adjustment made.");
      }
      const controls=row(box);
      const team=select(controls,"Card team",[["","All sets"],...sets.map(s=>[s.label,s.label])],draw);
      const mode=select(controls,"Card evidence",[["left","Remaining"],["map","Remaining with pins"],["none","Remaining without pins"],["found","Found, unsold"],["sold","Sold"],["unknown","Unknown"]],draw);
      const searchBox=search(controls,"Find card or colour",draw);
      const count=node(box,"p");
      count.setAttribute("role","status");
      const results=node(box,"div","","missing-results");
      function draw(){
        results.replaceChildren();
        const source=({unknown,sold,found})[mode.value]||left;
        const query=searchBox.value.trim().toLowerCase();
        for(const c of source){
          if(team.value&&c.team!==team.value||!c.name.toLowerCase().includes(query))continue;
          if(mode.value==="map"&&!c.pin||mode.value==="none"&&c.pin)continue;
          const item=node(results,"article");
          const text=node(item,"div");
          node(text,"strong",c.name);
          node(text,"small",c.team);
          if(c.found===true)node(text,"small",c.sold?"Sold":"Found, unsold");
          else if(c.found!==false){
            node(text,"small","Excluded from remaining cards and confirmed sets.");
            const details=node(text,"details");
            node(details,"summary","Advanced");
            if(c.key)node(details,"code","Card · "+c.key);
            node(details,"p",!Array.isArray(c.raw)?"Discovery flag unavailable":!c.raw.length?"Missing history slot":
              (c.raw.length>1?"Duplicate slots · flags ":"Unverified flag · ")+c.raw.join(", "));
          }
          else if(!c.pin)node(text,"small",atlas.length?"No matching map pin":"Map unavailable");
          else{
            if(c.pin.sites?.length>1)node(text,"small",c.pin.sites.length+" sites · choose on the map");
            showCardDirections(text,c.name,cardDirections(c.pin));
            const go=button(item,c.pin.pickupVerified?"Recorded pickup location":"Reported location",()=>{
              shortlistMap(go,{card:c.pin.id});
            });
            go.setAttribute("aria-label",c.name+" · "+c.team+" · "+go.textContent);
          }
        }
        count.textContent=results.childElementCount+" shown of "+source.length;
        if(!results.childElementCount&&mode.value==="left"&&unknown.length){
          button(count,"Inspect unknown · "+unknown.length,()=>{
            team.value=searchBox.value="";
            mode.value="unknown";draw();mode.focus();
          });
        }
      }
      draw();
    }catch{note.textContent="Card records unavailable. Reopen to retry.";loaded=false;}
  };
}
function completion(parent,records){
  const pane=node(parent,"section","","finish");
  const get=(r,label)=>r?.values.find(v=>v.label===label);
  const overall=records.find(r=>r.track==="overall");
  const pct=r=>get(r,"Percentage");
  if(overall){
    const hero=node(pane,"div","","finish-hero");
    const text=node(hero,"div");
    node(text,"small","GAME COMPLETION");
    node(text,"strong",prettyStat(pct(overall)));
    node(text,"span","Saved percentage · map coverage is separate");
    const actions=row(hero);
    button(actions,"Jump to tracks",()=>{
      (pending.getAttribute("aria-pressed")==="true"?pending:all).focus({preventScroll:true});
      filters.scrollIntoView({block:"start"});
    });
    const options=node(actions,"details");
    node(options,"summary","Edit percentage");
    editStat(options,overall,pct(overall));
    const checks=node(pane,"div","","completion-checks");
    checks.addEventListener("keydown",ev=>{
      if(ev.key!=="Escape"||ev.defaultPrevented||!ev.target.closest(".story-results .missing-results,.range-history .missing-results"))return;
      const current=ev.target.closest("details[open]");
      if(!current||current.classList.contains("completion-check"))return;
      ev.preventDefault();
      ev.stopPropagation();
      current.open=false;
      current.querySelector("summary").focus();
    });
    rangeNext(checks);
    rangeHistory(checks);
    missingCars(checks);
    cardHunt(checks,records.find(r=>r.track==="cardsets"));
    storyResults(checks);
  }
  const filters=row(pane);
  const all=button(filters,"All tracks",()=>filter(false));
  const pending=button(filters,"Open & unknown",()=>filter(true));
  node(filters,"small","Expand a track to inspect saved values. Vehicle locations are community reports.","muted");
  const groups=[];
  function filter(remaining){
    const visible=groups.filter(([,done])=>!done||!remaining).length;
    $("#fieldTotal").textContent=visible+" of "+groups.length+" tracks";
    all.setAttribute("aria-pressed",String(!remaining));pending.setAttribute("aria-pressed",String(remaining));
    for(const [el,done] of groups)el.hidden=remaining&&done;
  }
  for(const r of records){
    if(r===overall||!r.track)continue;
    const actual=get(r,"Actual in save")||get(r,"Category sum"),counter=get(r,"Linked counter")||get(r,"Counter");
    const rate=pct(r),numeric=typeof rate?.value==="number",goal=r.target;
    const value=actual||counter;
    const count=value&&/^\d+$/.test(String(value.value))?BigInt(value.value):null;
    const limit=goal?BigInt(r.fullCredit||goal):null;
    const partial=r.bounded||["styles","magazines"].includes(r.track);
    const groupConflict=(r.challengeGroups||r.stuntGroups)?.some(g=>g.records==null||g.counter!=null&&g.counter!==g.records);
    const flagMismatch=r.robberyGroups&&r.robberyGroups.flagsConsistent===false;
    const mismatch=groupConflict||!r.cardAudit&&!r.bonusStore&&!r.bounded&&actual&&counter&&String(actual.value)!==String(counter.value);
    const unavailable=!!r.partialResults||(["races","stunts","shootingranges"].includes(r.track)&&!actual);
    const unknown=unavailable||!!r.collectionCredit&&!numeric||!!r.robberyGroups&&(r.robberyGroups.total==null||r.robberyGroups.aggregate==null);
    const stuntTotal=r.stuntGroups?.reduce((n,g)=>n+g.total,0);
    const remainingStunts=stuntTotal&&actual?stuntTotal-actual.value:null;
    const separate=r.track==="standouts";
    const exact=count!==null&&limit!==null&&!partial&&!mismatch&&!unknown&&!separate;
    const disagrees=exact&&numeric&&((rate.value>=100)!==(count>=limit));
    const done=numeric&&rate.value>=100&&!mismatch&&!flagMismatch&&!unknown&&!disagrees&&!remainingStunts;
    const format=n=>r.measure==="dollars"?"$"+formattedStat("money",n):String(n);
    const track=node(pane,"article","","finish-track");
    groups.push([track,done]);
    const d=node(track,"details");
    const summary=node(d,"summary");
    const label=node(summary,"span","","finish-label");
    node(label,"strong",r.label.replace("Bret'S","Bret’s").replace("Waink","WAiNK"));
    const note=r.robberyGroups?`Category sum ${r.robberyGroups.total??"Unknown"} · Aggregate ${r.robberyGroups.aggregate??"Unknown"} · Target ${goal}${flagMismatch?" · Location flags differ":""}`:
      r.track==="challenges"?creditText({records:actual?.value,counter:counter?.value,target:goal,percent:rate?.value})+(mismatch?" · Check values":""):mismatch?"Records "+(actual?.value??"unknown")+" · Counter "+(counter?.value??"unknown")+(groupConflict?" · Compare categories":" · Check mismatch"):
      unknown?"Unverified requirement":separate?"Outside the 100% checklist":
      r.kentonAudit?"Sites fully sold "+(r.kentonAudit.sold??"unknown")+" / "+r.kentonAudit.sites+" · Set counter "+(counter?.value??"unknown")+" · Target "+goal:
      r.cardAudit?"Teams found "+count+" / "+r.cardAudit.teams+" · Target "+goal+" · Set counter "+(counter?.value??"unknown"):
      r.bonusStore?"Required "+count+" / "+limit+" · Illegal Goods Store bonus +1":
      r.bounded?"Estimated range "+count+"–"+r.upper+" · target "+limit:
      partial?"Partial mapping · "+(actual?actual.value+" identified":"count unknown"):
      r.track==="optionaltasks"&&exact?"Menu "+count+" / "+goal+" · Full credit at "+limit:
      exact?(actual?"Saved records":"Counter")+" · "+format(count)+" / "+format(limit):
      r.collectionCredit&&numeric?"Checklist target "+goal+" · Saved percentage":
      r.track==="story"?"Story progress only":limit?"Target "+format(limit)+" · count unknown":"Count unknown";
    const partialNote=r.partialResults&&r.partialResults.verified+" verified of "+r.partialResults.total+" · "+r.partialResults.unknown+" unknown";
    node(label,"small",partialNote||(unavailable?"Records not available in this save":note),mismatch||unknown||flagMismatch?"caution":"muted");
    if(remainingStunts!=null){
      node(label,"small","Working copy · "+actual.value+" / "+stuntTotal+" individual results · "+remainingStunts+" remaining","muted");
      const {edits,delta}=stagedStunts();
      if(edits)node(label,"small","Pending · "+(BigInt(actual.value)+BigInt(delta))+" / "+stuntTotal+
        " after Apply · Result edits leave reward flags and game credit unchanged","caution");
    }
    const bar=node(summary,"span","","finish-meter");
    if(numeric&&!unavailable){
      const meter=node(bar,"progress");
      meter.max=100;meter.value=Math.max(0,Math.min(100,rate.value));
      meter.setAttribute("aria-label",r.label+" saved percentage");
    }
    node(bar,"b",unavailable?"—":(r.track==="stunts"?"Game credit ":"")+prettyStat(rate));
    const remainingLabel=node(summary,"span",disagrees?"Check values":mismatch?"Check values":flagMismatch?"Check map flags":exact?(count>=limit?"Target met":format(limit-count)+" left"):
      done?"100% saved":mismatch?"Check values":separate&&actual?actual.value+" found":"View details","finish-left");
    const fields=node(d,"div","","finish-fields");
    if(unavailable)remainingLabel.textContent=r.partialResults?"Partial":"Unavailable";
    if(remainingStunts)remainingLabel.textContent=remainingStunts+" remaining";
    let aggregateInput;
    for(const v of r.values){const input=editStat(fields,r,v);if(v===counter)aggregateInput=input;}
    if(r.robberyGroups){
      const audit=r.robberyGroups,section=node(fields,"section","","challenge-audit robbery-group-audit");
      node(section,"strong",`Category sum ${audit.total??"Unknown"} · Saved aggregate ${audit.aggregate??"Unknown"}`);
      const table=node(section,"table");table.setAttribute("aria-label",r.label+" category breakdown");
      const head=node(node(table,"thead"),"tr");for(const h of ["Category","Saved count","Location flags"])node(head,"th",h).scope="col";
      const rows=node(table,"tbody");
      for(const member of audit.members){
        const tr=node(rows,"tr"),label=node(tr,"th",member.label);label.scope="row";
        if(member.hint)node(label,"small",member.hint,"muted robbery-member-note");
        node(tr,"td",member.counter??"Unknown");
        node(tr,"td",member.flags??"Unknown",member.consistent===false?"caution":"muted");
      }
      node(section,"p",audit.flagsConsistent===false?"Saved location flags differ from some category counters. The category sum remains exact.":audit.flagsConsistent===true?"Mapped location flags agree with the category counters.":"Location flag agreement is unverified.",flagMismatch?"caution":"muted");
      if(audit.control&&counter&&aggregateInput&&audit.control.path===counter.path){
        button(section,"Use category sum",()=>{
          aggregateInput.value=String(audit.control.value);aggregateInput.dispatchEvent(new Event("input"));
          const draft=state.pending.get(pendingKey(counter));
          if(draft){draft.robberySum=audit.control.expected;draft.description="Use exact category sum · "+audit.control.value;refreshApplyButton();}
        });
        node(section,"p","Stages the aggregate count only. Category counters, location flags and completion percentage stay independent.","muted");
      }
    }
    if(r.collectionCredit){
      const {caption,found,total}=r.collectionCredit;
      const section=node(fields,"section","","challenge-audit");
      node(section,"strong",`${caption} · ${found??"Unknown"} / ${total}`);
      node(section,"p",`Checklist target ${goal}. The editable cached percentage is independent of these saved records and radio flags.`);
    }
    if(disagrees)node(fields,"small","The saved percentage and count disagree on completion.","caution");
    if(mismatch)node(fields,"small",r.robberyGroups?"The saved aggregate and category sum disagree.":"Records and counters disagree. No correction has been applied.","caution");
    if(r.saleEarnings){
      const {Total,Jason,Lucia}=r.saleEarnings;
      const section=node(fields,"section","","challenge-audit");
      node(section,"strong","Sale earnings · "+(Total??"unknown"));
      node(section,"p","Jason "+(Jason??"unknown")+" · Lucia "+(Lucia??"unknown"));
    }
    if(r.kentonAudit){
      const {found,sold,sites,ocio}=r.kentonAudit;
      const section=node(fields,"section","","challenge-audit");
      node(section,"strong","Sites fully found "+(found??"unknown")+" / "+sites+" · Fully sold "+(sold??"unknown")+" / "+sites);
      node(section,"p","N.S. del Ocio doubloons "+(ocio??"unknown")+" / 10 · The set counter and completion percentage are stored separately. Changing either leaves treasure records untouched.");
    }
    if(r.cardAudit){
      const {found,total,saved}=r.cardAudit;
      const section=node(fields,"section","","challenge-audit");
      node(section,"strong","Found including sold · "+(found??"unknown")+" / "+total+" · Card counter "+(saved??"unknown"),found===saved?"":"caution");
      node(section,"p","Teams count when all their cards have been found. The separate set counter can stay at zero even with every team complete. Changing it does not add cards.");
    }
    if(r.gangAudit){
      const {flags,extra,saved}=r.gangAudit;
      const section=node(fields,"section","","challenge-audit");
      node(section,"strong","All gang locations · "+flags+" cleared · Saved counter "+(saved??"unknown"),flags===saved?"":"caution");
      if(extra)node(section,"p",extra+" cleared outside the 39 required hideouts.");
    }
    if(r.rangeAudit){
      const {checked,issues}=r.rangeAudit;
      const section=node(fields,"section","","challenge-audit");
      node(section,"strong",checked?"Medal counters · "+(checked-issues.length)+" of "+checked+" match":"Medal counters unavailable");
      for(const issue of issues)node(section,"p",issue,"caution");
      node(section,"p","Gold also counts toward silver and bronze. Each course difficulty can contribute up to three medals.");
    }
    if(r.raceEvidence){
      const {venues,capacity,credit,wins,total}=r.raceEvidence;
      const section=node(fields,"section","","challenge-audit");
      node(section,"p","Winning records "+(wins??"unknown")+" / "+total+" · Venue credit "+(credit??"unknown")+" / "+capacity+" · Completion target "+goal);
      node(section,"p","Venue credit caps each saved count at the number of races in that menu. Individual records can include extra wins. Editing a counter leaves those records unchanged.");
      const table=node(section,"table");
      table.setAttribute("aria-label","Saved race wins by venue");
      const head=node(node(table,"thead"),"tr");
      for(const h of ["Venue","Unique wins","Menu credit"])node(head,"th",h).scope="col";
      const tbody=node(table,"tbody");
      for(const venue of venues){
        const tr=node(tbody,"tr");
        button(node(tr,"td"),venue.label,()=>{
          state.raceView="venues";
          jump({area:"activities",tab:"racing",query:venue.label});
        });
        node(tr,"td",venue.counter??"—",venue.counter>venue.capacity?"caution":"muted");
        node(tr,"td",(venue.credit??"—")+" / "+venue.capacity);
      }
      if(r.raceEvidence.totals?.length){
        const totals=node(section,"table");
        totals.setAttribute("aria-label","All attempts including repeat races");
        const header=node(node(totals,"thead"),"tr");
        for(const h of ["All attempts","By race","By venue"])node(header,"th",h).scope="col";
        const body=node(totals,"tbody");
        for(const {label,individual,venue} of r.raceEvidence.totals){
          const row=node(body,"tr");
          node(row,"th",label).scope="row";
          const different=individual!=null && venue!=null && individual!==venue;
          for(const n of [individual,venue])node(row,"td",n==null?"Unknown":BigInt(n).toLocaleString("nl-BE"),different?"caution":"");
        }
        node(section,"p","These totals include repeat races. The game stores race and venue counters separately. A difference alone cannot identify a missing race.");
      }
    }
    if(r.stuntGroups?.length){
      const section=node(fields,"section","","challenge-audit");
      const total=r.stuntGroups.reduce((n,g)=>n+g.total,0);
      node(section,"p","Completion needs "+goal+" of "+total+" stunts. Map pins track par times and challenges separately.");
      const table=node(section,"table");
      table.setAttribute("aria-label","Saved stunts by group");
      const head=node(node(table,"thead"),"tr");
      for(const h of ["Checklist","Records","Counter","Map pins"])node(head,"th",h).scope="col";
      const tbody=node(table,"tbody");
      for(const g of r.stuntGroups){
        const tr=node(tbody,"tr");
        button(node(tr,"td"),g.label,()=>jump({area:"activities",tab:"stunts",choice:g.choice}));
        node(tr,"td",(g.records??"—")+" / "+g.total+(g.unknown?" · "+g.unknown+" unknown":""));
        node(tr,"td",g.counter??"—",g.records===g.counter?"muted":"caution");
        const map=node(tr,"td");
        if(!g.mapped)map.textContent="Not on map";
        else button(map,g.mapped+" / "+g.total,()=>open("atlas",{todo:g.choice==="base"?"BASE jumps":"Stunt jumps"}));
        if(g.runs!=null && g.runCounter!=null && g.runs!==g.runCounter)
          node(section,"p",g.label+" · Total runs including repeats · "+g.runs+" across individual records · "+g.runCounter+" saved in the group counter.","caution");
        if(g.remaining?.length){
          const reveal=(parent,entry)=>button(parent,entry.label+(entry.mapped?"":" · Not on map"),()=>
            jump({area:"activities",tab:"stunts",choice:g.choice,query:'"'+entry.label+'"'}));
          if(g.remaining.length===1){
            const entry=g.remaining[0];
            reveal(section,entry);
            if(remainingStunts===1){
              remainingLabel.replaceChildren();
              button(remainingLabel,"1 remaining",()=>jump({area:"activities",tab:"stunts",
                choice:g.choice,query:'"'+entry.label+'"'}));
            }
          }
          else {
            const more=node(section,"details","","stunt-remaining");
            node(more,"summary",g.label+" · "+g.remaining.length+" remaining");
            more.ontoggle=()=>{
              if(more.open&&!more.querySelector("button"))for(const entry of g.remaining)reveal(more,entry);
            };
          }
        }
      }
    }
    if(r.challengeGroups?.length){
      if(returnToChallenges){
        returnToChallenges=false;
        d.open=true;
        requestAnimationFrame(()=>{
          if(summary.isConnected){
            summary.focus({preventScroll:true});
            summary.scrollIntoView({block:"center"});
          }
        });
      }
      const section=node(fields,"section","","challenge-audit");
      const total=r.challengeGroups.reduce((n,g)=>n+g.total,0);
      const note="The menu lists "+total+" challenges. The completion target is "+goal+".";
      const matches=numeric&&counter?.value!=null&&goal&&Math.abs(rate.value-Math.min(100,100*counter.value/goal))<0.0001;
      node(section,"p",note+(matches?" The saved percentage matches the counter of "+counter.value+".":""));
      const table=node(section,"table");
      table.setAttribute("aria-label","Saved challenges by category");
      const head=node(node(table,"thead"),"tr");
      for(const h of ["Checklist","Records","Counter","Status"])node(head,"th",h).scope="col";
      const rows=node(table,"tbody");
      for(const g of r.challengeGroups){
        const tr=node(rows,"tr");
        const link=button(node(tr,"td"),g.label,()=>jump({area:"challenges",tab:g.tab}));
        link.setAttribute("aria-label","Open "+g.label+" challenges");
        node(tr,"td",g.records+" / "+g.total);
        node(tr,"td",g.counter??"—");
        const result=g.counter==null?"Unknown":g.records===g.counter?"Match":"Different";
        node(tr,"td",result,result==="Match"?"muted":"caution");
      }
    }
    if(r.values.some(v=>v.path&&state.pending.has(pendingKey(v))))d.open=true;
    const dest=destinations[r.track];
    if(dest){
      const [area,tab,map]=dest;
      const actions=node(track,"div","","finish-actions");
      if(map){
        const b=button(actions,"To-do map",()=>open("atlas",{todo:map}));
        b.setAttribute("aria-label","To-do map · "+r.label);
      }
      const b=button(actions,"Checklist",()=>{
        const groups={magazines:"Magazines, Books & Comics",meditation:"Meditation",styles:"Magazine Styles",hoops:"Basketball",minigolf:"Mini golf",pool:"Pool"};
        jump({area,tab});
        if(groups[r.track])state.editGroup=groups[r.track];
      });
      b.setAttribute("aria-label","Checklist · "+r.label);
      if(exact&&!disagrees&&count<limit){
        const destination=actions.querySelector("button");
        const shortcut=button(summary,remainingLabel.textContent+" ›",event=>{
          event.preventDefault();
          event.stopPropagation();
          destination.click();
        },"finish-left remaining-link");
        shortcut.setAttribute("aria-label",remainingLabel.textContent+" · "+destination.getAttribute("aria-label"));
        shortcut.title=map?"Open the To-do map":"Open the checklist";
        remainingLabel.remove();
      }
    }
  }
  filter(false);
}
globalThis.statsScreen=(list,rows)=>state.selectedSubnav==="completion"?completion(list,rows):dossier(list,rows);

const routeMemory=new Map();
let vehicleCache;

function routeState(){
  const fingerprint=state.sourceIdentity?.sha256;
  const key=/^[a-f0-9]{64}$/.test(fingerprint||"")?"whiteshark-editor:atlas:v1:"+fingerprint:null;
  const id=key||state.session||state.working;
  const previous=routeMemory.get(id);
  let stored,storage=Boolean(key);
  if(storage){
    try{stored=localStorage.getItem(key);}catch{storage=false;}
  }
  if(previous&&(!storage||previous.stored===stored))return previous;
  let saved=null;
  try{if(stored&&stored.length<=2000000)saved=JSON.parse(stored);}catch{}
  const token=value=>typeof value==="string"&&value.length>0&&value.length<=512;
  const ids=new Set(Array.isArray(saved?.ids)?saved.ids.filter(token):[]);
  const sites=new Map(Array.isArray(saved?.sites)?
    saved.sites.filter(pair=>Array.isArray(pair)&&pair.length===2&&pair.every(token)):[]);
  const view=saved?.view;
  const valid=view&&["term","group","status","team"].every(field=>typeof view[field]==="string"&&view[field].length<=512)
    &&Array.isArray(view.hidden)&&view.hidden.every(token)
    &&[view.cx,view.cy,view.scale].every(Number.isFinite)&&view.scale>0&&view.scale<=2;
  const record={key,stored,ids,sites,view:valid?view:null,storage,conflict:false,persistedStops:ids.size};
  routeMemory.set(id,record);
  return record;
}

function retainRoute(record){
  if(!record.storage||record.conflict)return;
  try{
    const updated=JSON.stringify({ids:[...record.ids],sites:[...record.sites],view:record.view});
    if(updated===record.stored)return;
    if(localStorage.getItem(record.key)!==record.stored){
      record.conflict=true;
      return;
    }
    localStorage.setItem(record.key,updated);
    record.stored=updated;
    record.persistedStops=record.ids.size;
  }catch{record.storage=false;}
}
function vehicleIdentified(row){
  return !row.inferred&&!row.unverified;
}
async function vehiclePins(){return (await vehicleCatalog()).pins;}
function vehicleCatalog(){
  const stamp=state.working+"|"+state.revision;
  if(vehicleCache?.stamp===stamp)return vehicleCache.promise;
  const promise=Promise.all([api("/atlas/cars.json"),...["cars","standouts"].map(tab=>
    api("/api/fields?section=dbf71c51&domain=vehicles&subnav="+tab+"&limit=500"))]).then(([source,cars,standouts])=>{
    const pins=[];
    for(const [tab,page] of Object.entries({cars,standouts})){
      const rows=page.fields;
      for(const row of rows){
        if(!vehicleIdentified(row)||row.pairingSource==="Squalo model elimination")continue;
        const key=row.label.toLowerCase();
        if(rows.filter(x=>x.label.toLowerCase()===key).length!==1)continue;
        const matches=source.filter(x=>x.tab===tab&&x.name.toLowerCase()===key);
        if(new Set(matches.map(x=>x.vid)).size!==1)continue;
        const discovery=row.values.find(v=>v.label==="Discovered");
        const discovered=discovery?.value;
        const discoveryKey=vehicleDiscoveryModes.has(discovery?.mode)?pendingKey(discovery):null;
        const category=row.description.split(" · ")[0];
        const peers=discoveryKey?rows.filter(x=>x.description.split(" · ")[0]===category):[];
        const states=peers.map(x=>x.values.find(v=>v.label==="Discovered")?.value);
        const savedGroup=states.length&&states.every(x=>typeof x==="boolean")?
          category+" · "+states.filter(Boolean).length+"/"+states.length+" saved":"";
        for(const m of matches)pins.push({id:m.id,x:m.x,y:m.y,label:row.label,group:"Cars",area:"vehicles",tab,
          query:row.label,photo:row.photo,discoveryKey,savedGroup,choice:tab==="cars"?row.description.split(" · ")[0].toLowerCase():"",
          done:typeof discovered==="boolean"?discovered:null,detail:(tab==="cars"?"Base vehicle":"Standout")+" · "+row.description+" · Discovery applies to the car across all spots."});
      }
    }
    return {pins,pages:{cars,standouts}};
  }).catch(err=>{if(vehicleCache?.stamp===stamp)vehicleCache=null;throw err;});
  vehicleCache={stamp,promise};return promise;
}
let hideoutPins;
globalThis.linkHideoutSpot=async(header,name,record)=>{
  const normalize=s=>s.toLowerCase().replace(/[^a-z0-9]/g,"");
  hideoutPins??=api("/atlas/pins.json").then(points=>{
    const pins=new Map();
    for(const pin of points.filter(p=>p.group==="gang-operation")){
      const label=pin.label.split(": ").at(-1).split(" (")[0];
      const id=normalize(({"Nova Auto Junkyard":"M7 Compound","M7 Weed Grow":"Weed Grow"})[label]||label);
      pins.set(id,pins.has(id)?null:pin);
    }
    return pins;
  }).catch(()=>{hideoutPins=null;return new Map();});
  const pin=(await hideoutPins).get(normalize(record.label));
  if(!pin||!name.isConnected)return;
  const show=()=>open("atlas",{hideout:pin.key});
  const link=button(name,"Show on map",show,"spot-link");
  link.setAttribute("aria-label","Show on map · "+record.label);
  if(record.photo)return;
  const map=button(header,"",show,"site-map");
  map.setAttribute("aria-label","Map preview · "+record.label);
  header.prepend(map);
  const x=(pin.x+16384)/1024,y=(16384-pin.y)/1024;
  for(let i=Math.floor(x-.39);i<=Math.floor(x+.39);i++){
    for(let j=Math.floor(y-.24);j<=Math.floor(y+.24);j++){
      const img=new Image();
      img.alt="";
      img.style.left=Math.round(48+(i-x)*128)+"px";
      img.style.top=Math.round(29+(j-y)*128)+"px";
      img.onerror=()=>img.remove();
      img.src="/atlas/3/3,"+j+","+i+".jpg";
      map.append(img);
    }
  }
  header.dispatchEvent(new Event("hideoutmapready",{bubbles:true}));
};
globalThis.linkScanSpot=(parent,row)=>{
  const b=button(parent,"Show on map",()=>open("atlas",{scanId:row.scanPath.slice(6)}),"spot-link");
  b.setAttribute("aria-label","Show on map · "+row.label);
};
function cardSiteDirections(pin,site=null){
  const directions=value=>typeof value==="string"?value.trim():"";
  return directions(site?.directions)||(!site||site===pin.sites?.[0]?directions(pin.directions):"");
}
function cardDirections(pin){
  return pin.sites?.length?pin.sites.map(site=>cardSiteDirections(pin,site)):[cardSiteDirections(pin)];
}
function showCardDirections(parent,label,directions){
  if(!directions.some(Boolean))return;
  const details=node(parent,"details","","card-directions");
  node(details,"summary","Where to look").setAttribute("aria-label","Where to look · "+label);
  if(directions.length===1){
    node(details,"p",directions[0],"card-pickup-clue");
    return;
  }
  const sites=node(details,"ol");
  for(const [i,clue] of directions.entries()){
    const item=node(sites,"li");
    node(item,"strong","Site "+(i+1));
    node(item,"p",clue||"Pickup directions unavailable.","card-pickup-clue");
  }
}
let cardPhotoIndex;
function cardLocationPhotos(){
  // Share one lookup across teams. Retain only location metadata, never save flags.
  if(!cardPhotoIndex)cardPhotoIndex=get("atlas").then(points=>{
    const pins=new Map();
    for(const p of points)if(p.group==="Cards" && p.cardKey){
      pins.set(p.cardKey,pins.has(p.cardKey)?null:{
        url:p.photo,sites:p.sites?.length||1,verified:p.pickupVerified,confidence:siteEvidence(p)[0],directions:cardDirections(p)
      });
    }
    return pins;
  }).catch(()=>{cardPhotoIndex=null;return new Map();});
  return cardPhotoIndex;
}
globalThis.linkCardSpot=(parent,row)=>{
  const b=button(parent,"Show on map",()=>open("atlas",{cardKey:row.cardKey}),"spot-link");
  b.setAttribute("aria-label","Show on map · "+row.label+" · "+row.editGroup);
  cardLocationPhotos().then(points=>{
    const p=points.get(row.cardKey);
    if(!parent.isConnected || !p)return;
    const hint=(p.verified?"Recorded pickup":"Reported location")+" · "+p.confidence+" confidence";
    if(p.sites>1)b.textContent+=" · "+p.sites+" sites";
    if(!row.photo && p.url?.startsWith("/atlas/photos/")){
      const tile=photoTile(parent.parentElement,{label:row.label,description:hint,photo:p.url});
      parent.before(tile);
      node(parent,"small",hint,"muted card-spot-note");
    }
    showCardDirections(parent,row.label,p.directions);
  });
};
globalThis.linkVehicleSpot=(parent,row)=>{
  const tab=state.selectedSubnav;
  if(!["cars","standouts"].includes(tab))return;
  vehiclePins().then(pins=>{
    if(!parent.isConnected)return;
    const matches=pins.filter(p=>p.tab===tab&&p.label===row.label);
    if(!matches.length)return;
    const b=button(parent,"Show on map"+(matches.length>1?" · "+matches.length:""),()=>{
      const selected=routeState().view?.selected;
      return open("atlas",{vehicle:(matches.find(x=>x.id===selected)||matches[0]).id});
    },"spot-link");
    b.setAttribute("aria-label","Show on map · "+row.label);
  }).catch(()=>{});
};
const marks={"Cars":"◆","Cards":"▣","Hideouts":"▲","Stunt jumps":"★","BASE jumps":"▼","Race challenges":"⚑","Garages":"⌂","Landmarks":"●","Sculptures":"✦","Curiosities":"⬟","Peewees Billboards":"▤"};
const cardEvidence={
  high:["High","#62df91"],medium:["Medium","#ffe16b"],low:["Low","#ff983e"],unknown:["Unverified","#aab5c5"]
};
function siteEvidence(site){
  return cardEvidence[site.confidence]||cardEvidence.unknown;
}
// Source route uses marker 006 for its first stop. Map order is independent of STAT order.
const bottleSites=[
  [6,-1975,-4660,"Northernmost stop"],[5,-2538,-5101,"X −2538"],
  [4,-2835,-5472,"X −2835"],[3,-2868,-5636,"X −2868"],
  [2,-3144,-5962,"Blue wrecked boat"],[1,-3746,-5866,"South island · East side of the hill"]
].map(([n,x,y,note],i)=>({id:"bottle-site-"+n,group:"Bottle sites",area:"collections",tab:"messages-in-bottles",
  x,y,label:"Stop "+(i+1)+" · "+note,detail:"X "+x+" / Y "+y+" · Message number unverified",done:null,
  photo:"/atlas/photos/message-bottle-00"+n+".webp"}));
globalThis.bottleLocations=parent=>{
  const head=row(parent);
  node(head,"h3","Bottle route");
  button(head,"Map all six",()=>open("atlas",{bottles:true}),"secondary");
  node(parent,"p","Route order is for travel. The save does not confirm which message belongs at each stop.","muted");
  const gallery=node(parent,"div","","bottle-locations");
  for(const site of bottleSites){
    const cell=node(gallery,"div");
    photoTile(cell,{label:site.label,photo:site.photo,description:site.detail});
    node(cell,"strong",site.label);
    button(cell,"Show on map",()=>open("atlas",{bottleSite:site.id,bottles:true}),"spot-link");
  }
};
function atlas(data,tool,options){
  if(state.domains.some(d=>d.id==="collections" && d.subnav?.some(t=>t.id==="messages-in-bottles")))
    data=data.concat(bottleSites);
  const target=data.find(p=>p.id===(options.card||options.vehicle||options.scanId||options.hideout));
  if(options.shortlist){
    if(!target||(!options.fromCard && !options.fromScan && !options.hideout && target.done!==false))throw Error("This discovery is no longer open.");
    data=options.card||options.fromScan||options.hideout?[target]:data.filter(p=>p.tab===target.tab&&p.label===target.label&&p.group==="Cars"&&p.done===false);
  }
  const isPending=p=>p.discoveryKey&&state.pending.get(p.discoveryKey)?.value===true;
  const routeData=routeState();
  const saved=!options.shortlist?routeData.view:null;
  const route=routeData.ids;
  const unavailable=new Set();
  let initialized=false;
  const session=state.session;
  const stopKey=p=>p.worldSite?p.id:p.group==="Cards"&&p.cardKey?"card:"+p.cardKey:p.id;
  const pickupState=site=>site.worldRecord==="Pickup recorded"?"recorded":site.worldRecord==="No pickup record"?"none":"unknown";
  const pickupLabels={recorded:"Pickup recorded",none:"No pickup record",unknown:"Unknown"};
  // Keep the card identity stable when changing its route destination.
  function setSite(pin,site){
    pin.site=site;
    pin.x=site.x;pin.y=site.y;pin.photo=site.photo;
    pin.pickupVerified=site.pickupVerified===true;
    pin.confidence=site.confidence;
  }
  function chooseRouteSite(pin,site){
    const key=stopKey(pin);
    routeData.sites.set(key,site.id);
    unavailable.delete(key);
    if(pin.sites?.length>1)setSite(pin,site);
    retainRoute(routeData);
  }
  for(const pin of data)if(pin.group==="Cards"){
    const key=stopKey(pin);
    const id=routeData.sites.get(key);
    const sites=pin.sites?.length?pin.sites:[pin];
    const preferred=sites.find(site=>site.id===id);
    if(id&&!preferred)unavailable.add(key);
    if(sites.length>1)setSite(pin,preferred||sites[0]);
  }
  const cardProgress=pin=>pin.done===true?(pin.sold?"Sold":"Found"):pin.done===false?"Not found":"Collection unknown";
  const worldByCard=new Map(data.filter(p=>p.group==="Cards").map(pin=>[pin,
    (pin.sites||[pin]).map((site,index)=>({...pin,...site,
      id:"world:"+pin.cardKey+":"+site.id,site,worldSite:true,siteNumber:index+1,
      detail:[pin.team||pin.detail.split(" · ")[0],"Collection: "+cardProgress(pin)].filter(Boolean).join(" · "),collectionLabel:cardProgress(pin),done:null,discoveryKey:null,
      pickupState:pickupState(site)}))]));
  const worldSites=[...worldByCard.values()].flat();
  // Collection routes keep one stop per card; world results and stops use exact sites.
  const points=()=>routeOnly?filtered:filtered.flatMap(pin=>pin.site&&!pin.worldSite?
    pin.sites.map(s=>s===pin.site?pin:{...pin,...s,id:s.id,site:s,card:pin}):pin);
  function cardTotals(rows){
    const sites=rows.reduce((n,p)=>n+(p.sites?.length||1),0);
    return rows.length+(rows.length===1?" card":" cards")+" · "+sites+(sites===1?" site":" sites");
  }
  let routeOnly=false;
  const lootCache=new Map();
  async function showLoot(pin,box){
    try{
      const section=state.domains.find(d=>d.id==="gangs").sections[0];
      if(!lootCache.has(pin.tab)) lootCache.set(pin.tab,api("/api/fields?section="+encodeURIComponent(section)+"&domain=gangs&subnav="+encodeURIComponent(pin.tab)));
      const page=await lootCache.get(pin.tab);
      const record=[...page.fields,page.menu?.[0]?.bonus].find(f=>f?.label===pin.label);
      const slots=record?.values.find(v=>v.loot)?.loot;
      if(!Array.isArray(slots))throw Error();
      if(!slots.length){box.textContent="No loot slots recorded for this hideout in the save.";return;}
      box.replaceChildren();
      node(box,"strong","Key loot taken · "+slots.filter(v=>v.taken===true).length+"/"+slots.length);
      for(const v of slots)node(box,"div",(v.taken===true?"✓ ":v.taken===false?"○ ":"? ")+v.name+(v.inferred?" (unverified)":""),v.taken===false?"missing":"");
    }catch{lootCache.delete(pin.tab);box.textContent="Loot details unavailable";}
  }
  const toolbar=row(body);
  toolbar.classList.add("atlas-filters");
  if(options.shortlist)button(toolbar,options.fromCard?"Back to cards":options.hideout?"Back to hideout":options.bottles?"Back to bottles":options.fromScan?"Back to scans":"Back to shortlist",()=>dialog.close());
  const hiddenGroups=new Set(saved?.hidden||[]);
  const input=search(toolbar,"Find a place or item",filter);
  input.maxLength=512;
  const groups=[...new Set(data.map(p=>p.group))].sort();
  const group=select(toolbar,"Map category",[["","All mapped locations"],...groups.map(g=>[g,g+" · "+data.filter(p=>p.group===g).length])],()=>{hiddenGroups.clear();filter();});
  const status=select(toolbar,"Progress",[["open","Open"],["unconfirmed","Open + unknown"],["all","All states"],["done","Completed"],["unknown","Unknown"]],filter);
  for(const key of ["unfinished","retry","sold","unsold"])status.add(new Option("",key));
  function stuntStatus(p){
    const base=p.group==="BASE jumps";
    if(!base&&p.group!=="Stunt jumps")return "";
    const task=base?"Par":"Challenge";
    const result=p.finished===true?(base?"Landed":"Jumped"):
      p.finished===false?(p.discovered===true?"Discovered":p.discovered===false?"Undiscovered":"Unfinished"):"Result unknown";
    return result+" · "+task+(p.done===true?(base?" beaten":" completed"):p.done===false?" open":" unknown");
  }
  if(!data.some(p=>p.done===false))status.value=data.some(p=>p.done==null)?"unknown":"all";
  $("#toolTitle").textContent=options.shortlist?target.label:"Leonida map · "+$("#sourceName").textContent.replace(/^Working copy · /,"");
  const count=node(toolbar,"strong");
  const team=select(toolbar,"Card set",[["","All sets"],...[...new Set(data.filter(p=>p.group==="Cards").map(p=>p.detail.split(" · ")[0]))].sort().map(v=>[v,v])],filter);
  team.hidden=true;
  const cardMode=select(toolbar,"Card map mode",[["collection","Collection"],["world","World pickups"]],filter);
  cardMode.classList.add("card-atlas-mode");
  const pickupFilter=select(toolbar,"World pickup record",[["all","All records"],...Object.entries(pickupLabels)],filter);
  pickupFilter.classList.add("card-pickup-filter");
  const pickupCounts=node(toolbar,"div","","card-pickup-counts");
  pickupCounts.setAttribute("role","status");
  const pickupNote=node(toolbar,"small","A missing record does not show whether a card is available in-game.","card-pickup-note");
  const tools=row(body);
  tools.classList.add("route-tools");
  if(options.shortlist){
    tools.hidden=input.hidden=group.hidden=status.hidden=true;
    node(toolbar,"small",options.card?target.team:options.hideout?target.detail:options.fromScan?target.group:"Reported spots · spawn conditions unverified");
  }
  let returnPin=saved?.returnPin;
  const routeBtn=button(tools,"My route",()=>{
    if(!routeOnly){
      returnPin=selected?.id??filteredPin;
      routeOnly=true;filter();
    }else{
      routeOnly=false;filter();
      const previous=byId.get(returnPin);
      if(previous&&filtered.includes(previous)){
        choose(previous,false);
        list.querySelector("button.selected")?.focus({preventScroll:true});
      }else if(previous){
        showFilteredPin(previous);
      }
      returnPin=undefined;
      rememberMap();
    }
  });
  const addVisible=button(tools,"Add results",()=>{
    for(const pin of filtered)route.add(stopKey(pin));
    filter();
  });
  const byId=new Map([...data,...worldSites].map(p=>[p.id,p]));
  const byStop=new Map([...data,...worldSites].map(p=>[stopKey(p),p]));
  const stops=()=>Array.from(route,id=>unavailable.has(id)?null:byStop.get(id)).filter(Boolean);
  let hideCompleted=!!saved?.hideCompleted;
  const stopNumbers=new Map();
  const hideDone=button(tools,"Hide completed",()=>{
    hideCompleted=!hideCompleted;
    const prior=selected;
    filter();
    if(filtered.includes(prior))choose(prior,false);
    hideDone.focus();
  });
  const isRouteTarget=p=>p.done===false||p.worldSite;
  const nextOpen=button(tools,"Next open stop",()=>{
    const start=filtered.indexOf(selected)+1;
    const next=filtered.slice(start).concat(filtered.slice(0,start)).find(isRouteTarget);
    if(!next)return;
    choose(next,true);
    list.querySelector("button.selected")?.scrollIntoView({block:"nearest"});
    nextOpen.focus({preventScroll:true});
  });
  const order=button(tools,"Nearest first",()=>{
    const pending=stops();
    if(pending.length!==route.size)return;
    let start=selected&&route.has(stopKey(selected))?selected:pending[0];
    route.clear();
    while(pending.length){
      const dist=p=>Math.hypot(p.x-start.x,p.y-start.y);
      start=pending.reduce((a,b)=>dist(a)<=dist(b)?a:b);
      route.add(stopKey(start));pending.splice(pending.indexOf(start),1);
    }
    routeOnly=true;filter();
  });
  order.title="Start at the selected stop or the first stop. Uses straight-line distance, without road directions.";
  const exportList=button(tools,"Save checklist",()=>{
    const items=routeOnly?[...route].map(id=>({pin:byStop.get(id),missing:unavailable.has(id)||!byStop.has(id)})):
      filtered.map(pin=>({pin}));
    const source=state.sourceIdentity?.sha256;
    const lines=items.flatMap(({pin,missing},index)=>{
      if(missing)return [(index+1)+". [?] "+(pin?pin.group+" / "+pin.label:"Unavailable location"),"   Saved route site unavailable."];
      const marker=pin.worldSite?"[site]":pin.done===true?"[x]":pin.done===false?"[ ]":"[?]";
      const site=pin.site||pin.sites?.[0]||pin;
      const evidence=pin.group==="Cards"?
        [(site.pickupVerified?"Location verified on a research run":"Reported location"),"Confidence "+siteEvidence(site)[0],
          Number.isInteger(site.observations)?site.observations+" confirmed pickup(s)":""].filter(Boolean).join(" · "):
        pin.group==="Cars"?"Reported vehicle location":"Mapped location";
      const directions=pin.group==="Cards"?cardSiteDirections(pin,pin.site||pin.sites?.[0]):pin.directions;
      return [(index+1)+". "+marker+" "+pin.group+" / "+pin.label,
        pin.detail?"   "+pin.detail:"",
        "   "+(pin.site?"Site "+(pin.worldSite?pin.siteNumber:pin.sites.indexOf(pin.site)+1)+"/"+(pin.sites?.length||1)+" · ":"")+"X "+site.x+" / Y "+site.y+" · "+evidence,
        pin.group==="Cards"?"   World pickup in this save: "+pickupLabels[pickupState(site)]:"",
        directions?"   Where to look: "+directions:""].filter(Boolean);
    });
    saveAs("Leonida-checklist.txt",["Source: "+state.sourceName, "Source ID: "+(source||"Unavailable"),
      (items.some(({pin})=>pin?.worldSite)?"Mapped stops":"Applied progress")+" · "+items.length+" locations",
      "Stop order and map coordinates", "",...lines].join("\r\n"));
  });
  const clear=button(tools,"Clear route",()=>{
    route.clear();routeData.sites.clear();unavailable.clear();routeOnly=false;hideCompleted=false;returnPin=undefined;
    for(const pin of data)if(pin.group==="Cards"&&pin.sites?.length>1)setSite(pin,pin.sites[0]);
    filter();
  });
  clear.classList.add("route-clear");
  const hint=node(tools,"small","Select a pin to start a route.");
  const persistence=node(tools,"small","","route-storage");
  persistence.setAttribute("role","status");
  const frame=node(body,"div","","atlas-frame");
  const side=node(frame,"div","","map-side");
  const layers=node(side,"div","","map-layers");
  if(options.shortlist)layers.hidden=true;
  const placePanel=node(side,"details","","atlas-places");
  placePanel.hidden=!!options.shortlist;
  node(placePanel,"summary","Interior place references");
  node(placePanel,"p","Source coordinates only. These references do not establish an entrance, accessibility or save progress.","muted");
  const placeTools=row(placePanel);
  const placeSearch=search(placeTools,"Find a place",()=>{placeOffset=0;updatePlaces();});
  const placeFilter=select(placeTools,"Place label filter",[["all","All places"],["named","English labels"],["unnamed","Unlabelled places"]],()=>{placeOffset=0;updatePlaces();});
  placeFilter.value="named";
  const plotLabel=node(placePanel,"label");
  const plotPlaces=node(plotLabel,"input");plotPlaces.type="checkbox";plotPlaces.setAttribute("aria-label","Plot matching places");
  plotLabel.append(" Plot matching places");
  const placePages=row(placePanel),placePrev=button(placePages,"Previous",()=>{placeOffset-=8;updatePlaces();});
  const placeCount=node(placePages,"small","","muted");placeCount.setAttribute("aria-live","polite");
  const placeNext=button(placePages,"Next",()=>{placeOffset+=8;updatePlaces();});
  const placeResults=node(placePanel,"div","","atlas-place-results");
  let placeData=null,placeLoading=false,placeOffset=0,placeMatches=[],placeSelected=null,placeHits=[];
  const placeName=s=>s.label||"Unlabelled place";
  function updatePlaces(){
    if(!placeData)return;
    const term=placeSearch.value.trim().toLowerCase();
    placeMatches=placeData.filter(s=>(placeFilter.value==="all"||(placeFilter.value==="named")===!!s.label)&&
      (placeName(s)+" "+s.x+" "+s.y+" "+s.z).toLowerCase().includes(term));
    placeOffset=Math.max(0,Math.min(placeOffset,Math.floor(Math.max(0,placeMatches.length-1)/8)*8));
    placeResults.replaceChildren();
    for(const site of placeMatches.slice(placeOffset,placeOffset+8)){
      const b=button(placeResults,placeName(site),()=>focusPlace(site));
      node(b,"small",`X ${site.x} · Y ${site.y} · Z ${site.z}`);
      b.classList.toggle("selected",site===placeSelected);
    }
    placeCount.textContent=placeMatches.length?`${placeOffset+1}–${Math.min(placeOffset+8,placeMatches.length)} of ${placeMatches.length}`:"No matching places";
    placePrev.disabled=placeOffset===0;placeNext.disabled=placeOffset+8>=placeMatches.length;redraw();
  }
  async function loadPlaces(){
    if(placeData||placeLoading)return;
    placeLoading=true;placeCount.textContent="Loading place references…";
    try{
      const source=await api("/atlas/interior-sites.json");
      if(disposed)return;
      if(!Array.isArray(source))throw Error("Invalid place catalogue");
      placeData=source.filter(s=>typeof s.label==="string"&&[s.x,s.y,s.z].every(Number.isFinite));
      updatePlaces();
    }catch(error){placeCount.textContent="Place references unavailable";}
    finally{placeLoading=false;}
  }
  placePanel.addEventListener("toggle",()=>{
    if(placePanel.open)loadPlaces();
    else{plotPlaces.checked=false;if(placeSelected){placeSelected=null;popup.replaceChildren();}redraw();}
  });
  plotPlaces.onchange=redraw;
  const confidenceKey=node(side,"details","","card-confidence-key");
  node(confidenceKey,"summary","Card location confidence");
  const confidenceNote=node(confidenceKey,"small","The dot rates location confidence.");
  for(const [key,reason] of Object.entries({high:"Repeated pickups",medium:"One matched pickup",low:"Reported site",unknown:"Unverified or conflicting"})){
    const [label,tint]=cardEvidence[key];
    const legendLine=node(confidenceKey,"small");
    node(legendLine,"strong","● "+label).style.color=tint;
    legendLine.append(" · "+reason);
  }
  const variants=pins=>new Set(pins.filter(p=>p.group==="Cars"&&p.done===false).map(p=>p.tab+"|"+p.label)).size;
  const top=row(layers);
  button(top,"Show all",()=>isolate("",false));
  const carsOnly=button(top,"Cars only",()=>isolate("Cars"));
  carsOnly.disabled=!groups.includes("Cars");
  const layerPanel=node(layers,"details","","atlas-categories");
  layerPanel.open=!target&&!saved?.group;
  const layerTitle=node(layerPanel,"summary","Map layers");
  const lines=node(layerPanel,"div");
  let filteredPin;
  const notice=node(side,"div","","map-return");
  notice.setAttribute("role","status");
  notice.hidden=true;
  const empty=node(side,"div","","map-empty");
  const closed=new Set();
  const list=node(side,"div","","atlas-list");
  function isolate(g,todo){
    layerPanel.open=!g;side.scrollTop=0;hiddenGroups.clear();routeOnly=false;group.value=g;team.value=input.value="";
    if(todo!==undefined)status.value=todo?"open":"all";
    filter();
  }
  function layerMenu(){
    lines.replaceChildren();

    for(const g of groups){
      const bucket=data.filter(p=>p.group===g);
      const left=bucket.filter(p=>p.done===false).length;
      const unknown=bucket.filter(p=>p.done==null).length;
      const visible=group.value?group.value===g:!hiddenGroups.has(g);
      const line=node(lines,"div","",visible?"layer on":"layer");
      const label=node(line,"span",marks[g]+"  "+g);
      label.title=bucket.length+" locations";
      if(g==="Cars")node(label,"small",left+" spots left · "+variants(bucket)+" variants left");
      const progress=button(line,String(left)+(unknown?" + "+unknown+"?":""),()=>{
        status.value=unknown?(left?"unconfirmed":"unknown"):"open";
        isolate(g);
      },"remain");
      progress.title=left+" open spots · "+unknown+" unknown";
      progress.setAttribute("aria-label",g+" · "+progress.title);
      const toggle=button(line,visible?"Hide":"Show",()=>{
        routeOnly=false;
        if(group.value){for(const x of groups)if(x!==group.value)hiddenGroups.add(x);group.value="";}
        if(visible)hiddenGroups.add(g);else hiddenGroups.delete(g);
        filter();
      });
      toggle.setAttribute("aria-label",(visible?"Hide ":"Show ")+g);
      const only=button(line,"Only",()=>isolate(g));
      only.setAttribute("aria-label","Show only "+g);
    }
    layerTitle.textContent="Map layers · "+(group.value||((groups.length-hiddenGroups.size)+" of "+groups.length))+" visible";
    top.title="Counts show open spots and unknown states. Unmapped objectives stay in their checklists.";
  }
  const view=node(frame,"div","","atlas-view");
  const canvas=node(view,"canvas");canvas.setAttribute("aria-label","Leonida · pan by dragging, zoom with the wheel or buttons");
  const ctx=canvas.getContext("2d");
  const controls=node(view,"div","","atlas-zoom"),popup=node(view,"div","","atlas-popup");
  button(controls,"+",()=>zoom(1));button(controls,"−",()=>zoom(-1));button(controls,"Fit",fit);
  function reset(){
    hiddenGroups.clear();routeOnly=false;input.value=group.value=team.value="";
    status.value="all";cardMode.value="collection";pickupFilter.value="all";filter();
  }
  button(controls,"Reset map",reset);
  const recover=button(view,"Pins outside view · Show pins",fit,"atlas-recover");
  recover.hidden=true;
  const credit=node(body,"p","Gold = open · Mint = complete · Grey = unknown. Unmapped objectives stay in their checklists. BASE requires par, stunts require the challenge. Locations from the local GTABase catalogue. ","atlas-credit");
  const guideCredit=node(credit,"a","Card research and photos · Informant");guideCredit.href="https://map.informant.gg/";guideCredit.target="_blank";guideCredit.rel="noopener";
  credit.append(" · ");
  const link=node(credit,"a","GTA VI Map Tiles © GTADB.ORG and contributors");link.href="https://map.gtadb.org";link.target="_blank";link.rel="noopener";
  const license=node(credit,"a"," · CC BY 4.0");license.href="https://creativecommons.org/licenses/by/4.0/";license.target="_blank";license.rel="noopener";
  node(credit,"span"," · Local subset with progress overlay.");
  let w=0,h=0,cx=0,cy=0,scale=.02,selected=null,filtered=[],drag=null,raf=0,disposed=false,fitted=true;
  const images=new Map();
  let manifest=null,hitTargets=[];
  api("/atlas/tiles.json").then(keys=>{manifest=new Set(keys);redraw();}).catch(()=>{manifest=false;redraw();});
  const color=p=>isPending(p)?"#cbabff":p.done===true?"#5ef2d4":p.done===false?"#ffc04c":"#95a8c0";
  const xy=p=>[w/2+(p.x-cx)*scale,h/2-(p.y-cy)*scale];
  function redraw(){if(!raf&&!disposed)raf=requestAnimationFrame(draw);}
  function draw(){
    raf=0;
    ctx.fillStyle="#308fae";ctx.fillRect(0,0,w,h);
    // Keep the overview visible while more detailed tiles arrive.
    const target=Math.min(4,Math.max(0,Math.ceil(Math.log2(scale*32))));
    for(let level=0;level<=target;level++){
    const tile=8192/(2**level),size=tile*scale;
    const left=w/2+(-16384-cx)*scale,top=h/2-(16384-cy)*scale;
    for(let i=Math.floor(-left/size);i<(w-left)/size;i++){
      for(let j=Math.floor(-top/size);j<(h-top)/size;j++){
        const key=level+"/"+level+","+j+","+i+".jpg";
        if(manifest===null||(manifest&&!manifest.has(key))) continue;
        let img=images.get(key);
        if(!img && level!==0 && level!==target)continue;
        if(!img){
          img=new Image();images.set(key,img);img.onload=redraw;
          img.onerror=()=>{img.onerror=null;img.src="/atlas/ocean.jpg";};
          img.src="/atlas/"+key;
        }
        if(img.complete&&img.naturalWidth)ctx.drawImage(img,Math.floor(left+i*size),Math.floor(top+j*size),Math.ceil(size)+1,Math.ceil(size)+1);
      }
    }
    }
    if(images.size>220)for(const k of [...images.keys()].slice(0,80))images.delete(k);
    let visible=0;
    const cells=new Map();
    for(const p of points()){
      const [x,y]=xy(p);if(x<0||x>w||y<0||y>h)continue;
      visible++;
      const key=scale<.32&&!routeOnly?Math.floor(x/43)+","+Math.floor(y/43):(p.site?.id||p.id);
      if(!cells.has(key))cells.set(key,{items:[],x:0,y:0});
      const cell=cells.get(key);cell.items.push(p);cell.x+=x;cell.y+=y;
    }
    hitTargets=[];
    for(const cell of cells.values()){
      cell.x/=cell.items.length;cell.y/=cell.items.length;
      const near=scale<.32&&!routeOnly&&hitTargets.find(t=>Math.hypot(cell.x-t.x,cell.y-t.y)<41);
      if(near)near.items.push(...cell.items);
      else hitTargets.push(cell);
    }
    ctx.textAlign="center";ctx.textBaseline="middle";
    for(const cell of hitTargets){
      const {items}=cell,n=items.length;
      const {x,y}=cell;
      const shade=color(items.find(p=>p.done===false)||items.find(p=>p.done==null)||items[0]);
      const radius=n>1?Math.min(18,12+Math.log2(n)):10;
      ctx.beginPath();ctx.arc(x,y,radius,0,Math.PI*2);ctx.fillStyle="#091827";ctx.fill();
      ctx.strokeStyle=shade;ctx.lineWidth=2;ctx.stroke();
      ctx.fillStyle=shade;ctx.font=n>1?"bold 12px Segoe UI":"bold 14px Segoe UI Symbol";
      ctx.fillText(n>1?String(n):marks[items[0].group]||"●",x,y);
      if(n===1 && items[0].group==="Cards" && !routeOnly)confidenceDot(items[0],x,y);
    }
    if(route.size&&routeOnly){
      const path=filtered.filter(isRouteTarget);
      ctx.save();ctx.beginPath();
      path.forEach((p,i)=>i?ctx.lineTo(...xy(p)):ctx.moveTo(...xy(p)));
      ctx.strokeStyle="#10253a";ctx.lineWidth=4;ctx.stroke();
      ctx.setLineDash([6,4]);ctx.strokeStyle="#fff";ctx.lineWidth=2;ctx.stroke();
      ctx.restore();
      ctx.font="bold 11px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
      filtered.forEach(p=>{
        const [x,y]=xy(p);if(x<0||x>w||y<0||y>h)return;
        ctx.beginPath();ctx.arc(x,y,12,0,Math.PI*2);ctx.fillStyle="#101b32";ctx.fill();
        ctx.strokeStyle=color(p);ctx.lineWidth=2;ctx.stroke();
        ctx.fillStyle="white";ctx.fillText(String(stopNumbers.get(p)),x,y);
        if(p.group==="Cards")confidenceDot(p,x,y);
      });
    }
    placeHits=[];
    if(placePanel.open){
      for(const site of plotPlaces.checked?placeMatches:placeSelected?[placeSelected]:[]){
        const [x,y]=xy(site);if(x<0||x>w||y<0||y>h)continue;
        if(site===placeSelected)continue;
        ctx.fillStyle="#c5a3ff";ctx.fillRect(x-2,y-2,4,4);
        placeHits.push({site,x,y});
      }
      if(placeSelected){
        const [x,y]=xy(placeSelected);
        ctx.strokeStyle="#fff";ctx.lineWidth=4;ctx.beginPath();ctx.arc(x,y,10,0,Math.PI*2);ctx.stroke();
        ctx.strokeStyle="#caadff";ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x-15,y);ctx.lineTo(x+15,y);ctx.moveTo(x,y-15);ctx.lineTo(x,y+15);ctx.stroke();
        placeHits.push({site:placeSelected,x,y});
      }
    }
    recover.hidden=visible>0||!filtered.length||!!placeSelected;
    if(selected){
      const [x,y]=xy(selected);ctx.beginPath();ctx.arc(x,y,11,0,Math.PI*2);ctx.strokeStyle="white";ctx.lineWidth=3;ctx.stroke();
    }
  }
  function confidenceDot(p,x,y){
    ctx.beginPath();ctx.arc(x+10,y-10,5,0,Math.PI*2);
    ctx.fillStyle=siteEvidence(p)[1];ctx.fill();
    ctx.strokeStyle="#091827";ctx.lineWidth=1.5;ctx.stroke();
  }
  function fit(){
    fitted=true;
    const basis=points();
    if(!basis.length){redraw();rememberMap();return;}
    const xs=basis.map(p=>p.x),ys=basis.map(p=>p.y);
    cx=(Math.min(...xs)+Math.max(...xs))/2;cy=(Math.min(...ys)+Math.max(...ys))/2;
    const inset=Math.min(h/3,controls.offsetTop+controls.offsetHeight);
    scale=Math.min(.55,Math.max(1,w-54)/Math.max(100,Math.max(...xs)-Math.min(...xs)),Math.max(1,h-54-inset)/Math.max(100,Math.max(...ys)-Math.min(...ys)));
    cy+=inset/(2*scale);
    redraw();
    rememberMap();
  }
  function zoom(step,x=w/2,y=h/2){
    fitted=false;
    const next=Math.max(.012,Math.min(2,scale*1.6**step));
    cx+=(x-w/2)*(1/scale-1/next);cy-=(y-h/2)*(1/scale-1/next);
    scale=next;redraw();rememberMap();
  }
  function routeAction(bar,p){
    const id=stopKey(p);
    const stopButton=button(bar,route.has(id)?"Remove stop":"Add stop",()=>{
      if(route.has(id))route.delete(id);else route.add(id);
      if(routeOnly){
        routeOnly=route.size>0;
        filter();
        (routeOnly?routeBtn:input).focus({preventScroll:true});
      }
      else {
        syncTools();choose(p,false);
        popup.querySelector(".route-stop")?.focus({preventScroll:true});
      }
    });
    stopButton.classList.add("route-stop");
    if(options.shortlist&&route.has(id))node(popup,"small","In My route · Open Leonida map to review your stops.");
  }
  function choose(p,focus){
    placeSelected=null;
    if(p?.card){
      chooseRouteSite(p.card,p.site);
      p=p.card;
    }
    if(p){filteredPin=undefined;notice.hidden=true;}
    selected=p;popup.replaceChildren();
    for(const [i,b] of [...list.querySelectorAll("button")].entries()){
      b.classList.toggle("selected",filtered[i]===p);
      if(!focus&&filtered[i]===p){
        const section=b.closest("details");
        if(section)section.open=true;
        b.scrollIntoView({block:"nearest"});
      }
    }
    if(!p){redraw();rememberMap();return;}
    if(focus){fitted=false;scale=Math.max(scale,.2);cx=p.x;cy=p.y-h*.14/scale;}
    if(p.photo&&typeof p.photo==="string"&&(p.photo.startsWith("/photos/")||p.photo.startsWith("/atlas/photos/"))){
      const pic=node(popup,"img");pic.src=p.photo;pic.alt=p.label;
      pic.onclick=()=>pic.classList.toggle("expanded");
    }
    node(popup,"h3",p.label);
    const doneLabel=({"Cars":"Discovered","Cards":"Found","Hideouts":"Cleared","BASE jumps":"Par beaten","Stunt jumps":"Challenge completed","Garages":"Unlocked","Race challenges":"Gold"})[p.group]||"Scanned";
    const stage=stuntStatus(p);
    const detail=stage?p.detail.split(" · ").filter(s=>!["Discovered","Jumped","Landed"].includes(s)).join(" · "):p.detail;
    node(popup,"p",[p.group,p.worldSite?"Site "+p.siteNumber+" · "+pickupLabels[p.pickupState]:
      stage||(p.done===true?doneLabel:p.done===false?"Open":"Unknown"),detail].filter(Boolean).join(" · "));
    if(p.group==="Cards"){
      const location=p.site||p;
      const clue=cardSiteDirections(p,p.site||(p.sites?.length===1?p.sites[0]:null));
      if(clue){
        const directions=node(popup,"div","","card-popup-directions");
        node(directions,"strong","Where to look");
        node(directions,"p",clue,"card-pickup-clue");
      }
      const [level,tint]=siteEvidence(location);
      const confidence=node(popup,"p","● "+level+" location confidence","card-confidence");
      confidence.style.color=tint;
      confidence.dataset.level=location.confidence||"unknown";
      const observed=location.observations;
      const source=location.pickupVerified?"Location matched to a research pickup":"Reported location";
      node(popup,"small",source+(Number.isInteger(observed)?" · "+observed+" confirmed pickup"+(observed===1?"":"s"):""));
      if(!p.worldSite)node(popup,"small","World pickup in this save · "+pickupLabels[pickupState(location)],"card-pickup-status");
      if(unavailable.has(stopKey(p))){
        node(popup,"p","The saved route site is unavailable.","muted");
        button(popup,"Use this site for route",()=>{
          chooseRouteSite(p,location);
          choose(p,true);
        });
      }
      if(p.site&&!p.worldSite){
        const switcher=select(popup,"Card location",p.sites.map((s,i)=>[s.id,"Site "+(i+1)+" · "+
          (s.pickupVerified?"Recorded":"Reported")+" · "+siteEvidence(s)[0]+" · "+Math.round(s.x)+", "+Math.round(s.y)]),()=>{
          const site=p.sites.find(s=>s.id===switcher.value);
          if(!site)return;
          chooseRouteSite(p,site);
          choose(p,true);
          popup.querySelector(".card-site").focus({preventScroll:true});
        });
        switcher.classList.add("card-site");
        switcher.value=p.site.id;
        node(popup,"small",(p.siteUncertain?"The location in this save is uncertain. ":"")+
          "Your route uses the selected site.");
      }
    }
    if(options.shortlist){
      if(!options.card&&!options.fromScan&&!options.hideout)node(popup,"p","Reported spot · spawn conditions unverified");
      if(options.hideout)showLoot(p,node(popup,"div","Reading loot…","map-loot"));
      else if(isPending(p))node(popup,"p","Discovery pending · still missing in save");
      const actions=row(popup);
      routeAction(actions,p);
      button(actions,"Dismiss",()=>choose(null,false));
      redraw();
      rememberMap();
      return;
    }
    if(isPending(p)){
      const pending=node(popup,"div","","atlas-pending");
      node(pending,"strong","Pending discovery · "+(p.savedGroup||"still open in save"));
      const actions=row(pending);
      const go=button(actions,"Go to Apply changes",()=>{
        dialog.close();
        $("#applyChanges").focus();
      });

      button(actions,"Cancel discovery",()=>{
        state.pending.delete(p.discoveryKey);
        refreshApplyButton();
        renderFields();
        const pos={cx,cy,scale};
        filter();({cx,cy,scale}=pos);choose(p,false);
        popup.querySelector("button")?.focus();
      });
    }
    if(p.group==="Hideouts")showLoot(p,node(popup,"div","Reading loot…","map-loot"));
    const bar=row(popup);
    routeAction(bar,p);
    const closePins=filtered.filter(other=>other!==p&&Math.hypot(other.x-p.x,other.y-p.y)*scale<15);
    if(closePins.length){
      const nearby=select(popup,"Overlapping pins",[["",closePins.length+" nearby · choose another"],...closePins.map((q,i)=>[String(i),q.group+" · "+q.label])],()=>{
        if(nearby.value!=="")choose(closePins[Number(nearby.value)],true);
      });
    }
    button(bar,p.group==="Cars"?"Open car":"Open in editor",()=>jump(p),"");button(bar,"Dismiss",()=>choose(null,false));redraw();rememberMap();
  }
  function focusPlace(site){
    selected=null;placeSelected=site;fitted=false;scale=Math.max(scale,.35);cx=site.x;cy=site.y-h*.14/scale;
    for(const b of list.querySelectorAll("button.selected"))b.classList.remove("selected");
    popup.replaceChildren();
    node(popup,"h3",placeName(site));
    node(popup,"p",`Reference site · X ${site.x} · Y ${site.y} · Z ${site.z}`,"place-coordinates");
    node(popup,"small","Catalogue reference. Entrance, access and progress are unverified.","place-note");
    const near=data.filter(p=>Number.isFinite(p.x)&&Number.isFinite(p.y))
      .map(pin=>({pin,distance:Math.hypot(pin.x-site.x,pin.y-site.y)})).sort((a,b)=>a.distance-b.distance).slice(0,3);
    if(near.length){
      const nearby=node(popup,"div","","place-nearby");
      node(nearby,"strong","Nearest mapped pins · XY distance");
      for(const {pin,distance} of near){
        const b=button(nearby,pin.label+" · "+Math.round(distance)+" units",()=>{
          placeSelected=null;cardMode.value="collection";isolate(pin.group,false);choose(pin,true);
        });
        b.setAttribute("aria-label","Open nearby pin "+pin.label);
      }
    }
    updatePlaces();redraw();rememberMap();
  }
  function syncTools(){
    const available=stops().length,missing=route.size-available;
    toolbar.hidden=routeOnly;
    layers.hidden=!!options.shortlist||routeOnly;
    routeBtn.textContent=routeOnly?"Back to results":"My route · "+route.size;
    routeBtn.disabled=!route.size;
    hideDone.hidden=nextOpen.hidden=!routeOnly;
    hideDone.textContent=hideCompleted?"Show completed":"Hide completed";
    hideDone.disabled=!hideCompleted&&!filtered.some(p=>p.done===true);
    nextOpen.textContent=filtered.some(p=>p.worldSite)?"Next route stop":"Next open stop";
    nextOpen.disabled=!filtered.some(isRouteTarget);
    addVisible.hidden=routeOnly;
    addVisible.disabled=routeOnly||!filtered.some(p=>!route.has(stopKey(p)));
    clear.disabled=!route.size;order.disabled=available<2||!!missing;
    exportList.textContent=routeOnly?"Save full route":"Save checklist";
    exportList.disabled=routeOnly?!route.size:!filtered.length;
    hint.textContent=routeOnly?"Lines connect open stops and selected world sites · no road directions":route.size?"Open My route to see numbered stops across filters.":"Select a pin or add all results.";
    if(missing&&!options.shortlist)hint.textContent+=" "+missing+" unavailable stops kept in the route.";
    for(const el of [input,group,status,team,cardMode,pickupFilter])el.disabled=routeOnly;
  }
  function filter(){
    notice.hidden=true;filteredPin=undefined;
    confidenceKey.hidden=!(options.card || group.value==="Cards");
    const term=input.value.trim().toLowerCase();
    team.hidden=options.shortlist||group.value!=="Cards";
    layerMenu();
    const scope=data.filter(p=>!hiddenGroups.has(p.group)&&(team.hidden||!team.value||p.detail.split(" · ")[0]===team.value)&&(!group.value||group.value===p.group)&&
      (p.label+" "+p.detail+" "+p.group).toLowerCase().includes(term));
    const remaining=scope.filter(p=>p.done===false).length;
    const completed=scope.filter(p=>p.done===true).length;
    const unknown=scope.length-remaining-completed;
    const base=group.value==="BASE jumps", stunt=base||group.value==="Stunt jumps";
    const cards=group.value==="Cards";
    const world=cards&&cardMode.value==="world"&&!routeOnly;
    cardMode.hidden=!cards||routeOnly;
    status.hidden=world||!!options.shortlist;
    pickupFilter.hidden=pickupCounts.hidden=pickupNote.hidden=!world;
    confidenceNote.textContent=world?"The dot rates location confidence separately from the save record.":"The dot rates location confidence. The ring shows collection progress.";
    const worldScope=world?scope.flatMap(p=>worldByCard.get(p)||[]):[];
    if(world){
      const totals={recorded:0,none:0,unknown:0};
      for(const site of worldScope)totals[site.pickupState]++;
      for(const opt of pickupFilter.options)opt.textContent=opt.value==="all"?"All records · "+worldScope.length:pickupLabels[opt.value]+" · "+totals[opt.value];
      pickupCounts.replaceChildren();
      for(const [key,label] of Object.entries(pickupLabels))node(pickupCounts,"span",label+" · "+totals[key],"pickup-"+key);
    }
    const extra={unfinished:p=>p.finished===false,retry:p=>p.finished===true&&p.done===false,
      sold:p=>p.done===true&&p.sold===true,unsold:p=>p.done===true&&p.sold===false};
    const labels=stunt?{unfinished:base?"Not landed":"Not jumped",retry:base?"Landed · par open":"Jumped · challenge open"}:
      cards?{sold:"Sold",unsold:"Found, unsold"}:{};
    if(extra[status.value]&&!labels[status.value])status.value="open";
    const counts={open:remaining,unconfirmed:remaining+unknown,done:completed,unknown,all:scope.length};
    for(const opt of status.options){
      if(extra[opt.value]){
        opt.hidden=opt.disabled=!labels[opt.value];
        if(labels[opt.value])opt.textContent=labels[opt.value]+" · "+scope.filter(extra[opt.value]).length;
        continue;
      }
      const task=base?"Par":"Challenge";
      opt.hidden=opt.disabled=opt.value==="unconfirmed"&&!unknown&&status.value!=="unconfirmed";
      opt.textContent=({open:stunt?task+" open":"Open",unconfirmed:"Open + unknown",all:"All states",done:stunt?(base?"Par beaten":"Challenge completed"):"Completed",unknown:"Unknown"})[opt.value]+" · "+counts[opt.value];
    }
    $("#studioStamp").textContent=remaining+" open  /  "+completed+" completed  /  "+unknown+" unknown · mapped spots";
    if(cards)$("#studioStamp").textContent=remaining+" open / "+scope.filter(extra.unsold).length+" found / "+scope.filter(extra.sold).length+" sold / "+unknown+" unknown · mapped cards";
    if(stunt)$("#studioStamp").textContent=scope.filter(p=>p.finished===true).length+(base?" landed  /  ":" jumped  /  ")+completed+(base?" par beaten":" challenges completed")+" · "+scope.length+" mapped";
    if(state.pending.size)$("#studioStamp").textContent+=" · "+state.pending.size+(state.pending.size===1?" pending edit":" pending edits")+" excluded from counts";
    filtered=scope.filter(extra[status.value]||(p=>status.value==="all"||(status.value==="unconfirmed"&&p.done!==true)||status.value===(p.done===true?"done":p.done===false?"open":"unknown"))).sort((a,b)=>a.label.localeCompare(b.label));
    if(world){
      filtered=worldScope.filter(p=>pickupFilter.value==="all"||p.pickupState===pickupFilter.value).sort((a,b)=>a.label.localeCompare(b.label));
      $("#studioStamp").textContent=filtered.length+" / "+worldScope.length+" mapped pickup sites";
    }
    if(routeOnly){
      filtered=stops();
      stopNumbers.clear();
      [...route].forEach((id,index)=>{if(!unavailable.has(id)&&byStop.has(id))stopNumbers.set(byStop.get(id),index+1);});
      const sites=filtered.filter(p=>p.worldSite).length;
      const open=filtered.filter(p=>p.done===false).length,done=filtered.filter(p=>p.done===true).length;
      const progress=filtered.length-sites;
      $("#studioStamp").textContent=["Route",progress?open+" open / "+done+" completed / "+(progress-open-done)+" unknown":"",
        sites?sites+(sites===1?" world site":" world sites"):""].filter(Boolean).join(" · ");
      if(hideCompleted)filtered=filtered.filter(p=>p.done!==true);
    }
    syncTools();
    count.textContent=world?filtered.length+(filtered.length===1?" site":" sites"):cards&&!routeOnly?cardTotals(filtered):group.value==="Cars"&&!routeOnly?
      remaining+(remaining===1?" spot":" spots")+" left · "+variants(scope)+(variants(scope)===1?" variant":" variants")+" left":filtered.length+" / "+(stunt&&!routeOnly?scope.length:data.length)+(data.length===1?" pin":" pins");
    empty.replaceChildren();
    empty.hidden=!!filtered.length;
    if(!filtered.length||group.value||term||routeOnly)layerPanel.open=false;
    side.scrollTop=0;
    selected=null;placeSelected=null;popup.replaceChildren();list.replaceChildren();
    if(!filtered.length&&routeOnly){
      const available=stops().length;
      node(empty,"p",available?"All available stops are completed. Choose Show completed to review them.":
        "The saved stops are unavailable in this map.");
    }else if(!filtered.length&&world){
      node(empty,"p","No mapped card sites match this filter.");
      if(worldScope.length)button(empty,"Show all records",()=>{pickupFilter.value="all";filter();pickupFilter.focus();});
      else button(empty,"Clear search",()=>{input.value=team.value="";filter();input.focus();});
    }else if(!filtered.length){
      const uncertain=status.value==="open"&&unknown>0;
      node(empty,"p",uncertain?"No confirmed open pins. "+unknown+" with unknown progress.":stunt?"No remaining pins in this view. Check Stunts for records without a map pin.":scope.length&&completed===scope.length&&status.value==="open"?
        (completed===1?"This location is complete.":"All "+completed+" linked locations in this selection are complete.")+" Unpaired records stay in the editor.":
        "No linked locations match these filters.");
      if(uncertain)button(empty,"Show unknown",()=>{status.value="unknown";filter();status.focus();});
      if(scope.length)button(empty,"Show all states",()=>{status.value="all";filter();});
      else button(empty,"Clear filters",reset);
    }
    if(!routeOnly)filtered.sort((a,b)=>a.group.localeCompare(b.group));
    let lastGroup,holder=list;
    for(const p of filtered){
      if(!routeOnly&&p.group!==lastGroup){
        lastGroup=p.group;
        const section=node(list,"details","","atlas-section");
        const bucket=filtered.filter(x=>x.group===p.group);
        const total=world?bucket.length+(bucket.length===1?" site":" sites"):p.group==="Cards"?cardTotals(bucket):bucket.length+(bucket.length===1?" spot":" spots");
        node(section,"summary",marks[p.group]+"  "+p.group+" · "+total,"pin-heading");
        section.open=!!term||!!group.value||!closed.has(p.group);
        section.ontoggle=()=>{
          if(section.isConnected&&!term&&!group.value){
            if(section.open)closed.delete(p.group);else closed.add(p.group);
          }
        };
        holder=section;
      }
      const b=button(holder,(routeOnly?stopNumbers.get(p)+". ":"")+p.label,()=>choose(p,true));
      if(p.worldSite){
        b.classList.add("world-card-site");
        b.dataset.pickupState=p.pickupState;
      }
      b.style.borderLeft="3px solid "+color(p);
      if(p.group==="Cards"&&!routeOnly){
        const locations=p.worldSite?[p.site]:p.sites||[p];
        const evidence=node(b,"small","","card-location-grades");
        locations.forEach((site,i)=>{
          const [label,tint]=siteEvidence(site);
          const caption=p.worldSite?"Site "+p.siteNumber:locations.length>1?"Site "+(i+1):"Location";
          node(evidence,"span",caption+" · "+label).style.color=tint;
        });
      }
      node(b,"small",p.worldSite?(routeOnly?"Site "+p.siteNumber:p.collectionLabel)+" · "+pickupLabels[p.pickupState]:stuntStatus(p)||p.group+" · "+(isPending(p)?"Pending · open":p.done===true?(p.group==="Cars"?"Discovered":p.group==="Cards"?(p.sold?"Sold":"Found"):"Complete"):p.done===false?"Open":"Unknown"));
    }
    fit();
  }
  canvas.onwheel=ev=>{ev.preventDefault();zoom(-Math.sign(ev.deltaY)*.45,ev.offsetX,ev.offsetY);};
  canvas.ondblclick=ev=>zoom(2,ev.offsetX,ev.offsetY);
  canvas.onpointerdown=ev=>{canvas.setPointerCapture(ev.pointerId);drag=[ev.offsetX,ev.offsetY,cx,cy];};
  canvas.onpointermove=ev=>{
    if(!drag)return;
    if(Math.hypot(ev.offsetX-drag[0],ev.offsetY-drag[1])>=5)fitted=false;
    cx=drag[2]-(ev.offsetX-drag[0])/scale;cy=drag[3]+(ev.offsetY-drag[1])/scale;redraw();
  };
  canvas.onpointercancel=()=>{drag=null;};
  canvas.onpointerup=ev=>{
    if(drag&&Math.hypot(ev.offsetX-drag[0],ev.offsetY-drag[1])<5){
      let nearest=null,best=19;
      for(const cell of hitTargets){
        const dist=Math.hypot(cell.x-ev.offsetX,cell.y-ev.offsetY);
        if(dist<best){nearest=cell;best=dist;}
      }
      for(const hit of placeHits){
        const dist=Math.hypot(hit.x-ev.offsetX,hit.y-ev.offsetY);
        if(dist<8&&dist<best){best=dist;nearest=hit;}
      }
      if(nearest?.site){focusPlace(nearest.site);drag=null;return;}
      if(nearest?.items.length>1){
        cx+=(nearest.x-w/2)/scale;cy-=(nearest.y-h/2)/scale;
        choose(null,false);zoom(3);
      }else choose(nearest?.items[0]||null,false);
    }
    drag=null;
    rememberMap();
  };
  function resize(){
    const dock=window.matchMedia("(max-width:850px)").matches?frame:view;
    if(popup.parentNode!==dock)dock.append(popup);
    const changed=w!==view.clientWidth||h!==view.clientHeight;
    w=view.clientWidth;h=view.clientHeight;
    const ratio=window.devicePixelRatio||1;
    canvas.width=w*ratio;canvas.height=h*ratio;ctx.setTransform(ratio,0,0,ratio,0,0);
    if(initialized&&changed&&routeOnly&&fitted)fit();
    else redraw();
  }
  const obs=new ResizeObserver(resize);obs.observe(view);resize();filter();
  function showFilteredPin(pin){
    filteredPin=pin.id;
    const progress=pin.worldSite?pickupLabels[pin.pickupState]:pin.done===true?"completed":pin.done===false?"open":"unknown";
    notice.textContent=pin.label+" · "+progress+" · hidden by current filters";
    notice.hidden=false;
    if(!filtered.length&&empty.querySelector("button"))empty.querySelector("p")?.remove();
    (routeOnly?routeBtn:pin.worldSite?pickupFilter:status).focus({preventScroll:true});
    rememberMap();
  }
  function restoreMap(){
    hiddenGroups.clear();
    for(const g of saved.hidden)if(groups.includes(g))hiddenGroups.add(g);
    input.value=saved.term;
    group.value=groups.includes(saved.group)?saved.group:"";
    if([...status.options].some(option=>option.value===saved.status))status.value=saved.status;
    team.value=saved.team;
    cardMode.value=saved.cardMode==="world"?"world":"collection";
    pickupFilter.value=[...pickupFilter.options].some(option=>option.value===saved.pickupFilter)?saved.pickupFilter:"all";
    routeOnly=saved.routeOnly&&route.size>0;filter();
    fitted=!!saved.fitted;
    if(fitted&&routeOnly)fit();
    else ({cx,cy,scale}=saved);
    const pin=byId.get(saved.selected);
    choose(pin&&filtered.includes(pin)?pin:null,false);
    if(pin&&!selected)return showFilteredPin(pin);
    (list.querySelector("button.selected")||empty.querySelector("button")||input).focus({preventScroll:true});
  }
  if(options.shortlist){
    isolate(target.group,!options.fromCard&&!options.fromScan&&!options.hideout);
    choose(target,true);
    toolbar.querySelector("button").focus();
  }else if(target){
    if(saved)restoreMap();
    if(selected!==target){
      const reveal=()=>{
        hiddenGroups.clear();routeOnly=false;group.value="Cars";status.value="all";input.value=target.label;
        filter();choose(target,true);
        if(saved){
          const back=button(toolbar,"Back to previous map",()=>{back.remove();restoreMap();});
          back.focus();
        }
      };
      if(saved&&!filtered.includes(target)){
        const show=button(toolbar,"Reveal "+target.label+" outside filters",()=>{show.remove();reveal();});
        show.focus();
      }else if(saved){
        choose(target,true);
        list.querySelector("button.selected")?.focus();
      }else reveal();
    }
  }else if(options.bottles){
    isolate("Bottle sites",false);
    choose(bottleSites[0],true);
    fit();
  }else if(options.todo && groups.includes(options.todo)){
    isolate(options.todo,true);
  }else if(saved)restoreMap();
  if(target&&selected===target&&isPending(target))popup.querySelector(".atlas-pending button")?.focus({preventScroll:true});
  initialized=true;
  announcePersistence();
  function announcePersistence(){
    const unsavedClear=!route.size&&!routeData.storage&&routeData.persistedStops>0;
    persistence.hidden=!route.size&&!routeData.conflict&&!unsavedClear;
    persistence.textContent=routeData.conflict?"Another tab saved a newer route. Reopen the map to use it.":
      unsavedClear?"The route was cleared in this tab. The browser could not save the change.":
        routeData.storage?"Route saved on this browser":"Route kept until this tab closes";
  }
  function rememberMap(){
    if(!initialized||session!==state.session)return;
    if(!options.shortlist)routeData.view={hidden:[...hiddenGroups],term:input.value,group:group.value,status:status.value,
      team:team.value,cardMode:cardMode.value,pickupFilter:pickupFilter.value,cx,cy,scale,selected:selected?.id??filteredPin,routeOnly,returnPin,hideCompleted,fitted};
    retainRoute(routeData);
    announcePersistence();
  }
  cleanup=()=>{
    disposed=true;obs.disconnect();cancelAnimationFrame(raf);images.clear();};
}
})();


// Workspace navigation and image inspection never stage save edits.
(()=>{
  const icons={
    stats:"M4 20V10h3v10zM11 20V4h3v16zM18 20v-7h3v7z",
    character:"M8 7a4 4 0 1 0 8 0 4 4 0 1 0-8 0M4 21a8 7 0 0 1 16 0Z",
    wardrobe:"M8 3Q12 10 16 3L22 7 19 12 17 10V21H7V10L5 12 2 7Z",
    vehicles:"M3 18V11L6 5H18L21 11V18ZM4 11H20M6 14H8M16 14H18M5 18V20M19 18V20",
    garage:"M3 21V8L12 3 21 8V21H17V11H7V21ZM7 14H17M7 17H17",
    weapons:"M4 12a8 8 0 1 0 16 0 8 8 0 1 0-16 0M12 2V7M12 17V22M2 12H7M17 12H22M12 12h.1",
    animals:"M8 13Q12 7 16 13L19 18Q19 22 12 20Q5 22 5 18ZM3 10a1.5 2 0 1 0 3 0 1.5 2 0 1 0-3 0M7 5a1.5 2 0 1 0 3 0 1.5 2 0 1 0-3 0M14 5a1.5 2 0 1 0 3 0 1.5 2 0 1 0-3 0M18 10a1.5 2 0 1 0 3 0 1.5 2 0 1 0-3 0",
    equipment:"M3 7H21V20H3ZM8 7V4H16V7M3 12H21M10 12V14H14V12",
    collections:"M4 5H16V21H4ZM8 2H20V17M8 10H12M8 14H12",
    activities:"M2 12H7L10 4 14 20 17 12H22",
    contacts:"M5 3H20V21H5ZM3 8H7M3 15H7M11 9a2 2 0 1 0 4 0 2 2 0 1 0-4 0M10 16Q13 11 16 16",
    gangs:"M3 5L12 9 21 5V17L12 21 3 17ZM3 11L12 15 21 11",
    robberies:"M5 10V8a6 6 0 0 1 12-1M4 10H20V21H4ZM12 14V17",
    challenges:"M7 3H17V9a5 5 0 0 1-10 0ZM7 5H3Q3 12 8 11M17 5H21Q21 12 16 11M12 14V20M8 21H16",
    "story-recap":"M3 4Q9 3 12 6Q15 3 21 4V20Q15 19 12 21Q9 19 3 20ZM12 6V21",
    cheats:"M13 2L4 14H11L10 22 20 9H13Z",
    atlas:"M2 5L9 2 15 5 22 2V19L15 22 9 19 2 22ZM9 2V19M15 5V22",
    search:"M3 10a7 7 0 1 0 14 0 7 7 0 1 0-14 0M15 15L22 22"
  };
  function decorate(el,path){
    if(!path||el.querySelector("svg"))return;
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("viewBox","0 0 24 24");svg.setAttribute("aria-hidden","true");
    const line=document.createElementNS(svg.namespaceURI,"path");
    line.setAttribute("d",path);svg.append(line);el.prepend(svg);
  }
  function focusDesk(enabled){
    document.body.classList.toggle("focused",enabled);
    const button=$("#focusDesk");
    button.setAttribute("aria-pressed",String(enabled));
    button.textContent=enabled?"Show navigation":"Expand";
    button.title=enabled?"Return to the normal layout":"Hide navigation and expand the editor";
    window.scrollTo(0,0);
  }
  $("#focusDesk").onclick=()=>focusDesk(!document.body.classList.contains("focused"));
  document.addEventListener("keydown",ev=>{
    if(ev.key==="Escape"&&!document.querySelector("dialog[open]")&&document.body.classList.contains("focused"))focusDesk(false);
  });
  const nav=$("#domainList");
  const paint=()=>{
    for(const b of nav.children){
      decorate(b,icons[b.dataset.area]);
      b.title=b.querySelector("strong").textContent;
      if(b.classList.contains("active"))b.setAttribute("aria-current","page");
    }
  };
  new MutationObserver(paint).observe(nav,{childList:true});paint();
  for(const id of ["atlas","search"])decorate($('[data-tool="'+id+'"]'),icons[id]);
  const file=$("#fileDetails");
  document.addEventListener("click",ev=>{if(!file.contains(ev.target)||ev.target.closest("#advancedButton"))file.open=false;});
  document.addEventListener("keydown",ev=>{if(ev.key==="Escape")file.open=false;});
  const list=$("#fieldList"), viewer=$("#photoViewer"), large=$("#photoLarge");
  const views=new Map();
  function layout(){
    const available=!!list.querySelector("table.visual-records");
    $(".layout-options").hidden=!available;
    const gallery=available&&(views.get(state.selectedDomain)??(["vehicles","animals"].includes(state.selectedDomain)&&window.innerWidth>=1100?"gallery":"table"))==="gallery";
    list.classList.toggle("gallery-mode",gallery);
    $("#galleryView").setAttribute("aria-pressed",String(gallery));
    $("#listView").setAttribute("aria-pressed",String(!gallery));
  }
  $("#galleryView").onclick=()=>{views.set(state.selectedDomain,"gallery");layout();};
  $("#listView").onclick=()=>{views.set(state.selectedDomain,"table");layout();};
  function summary(){
    const previous=$("#saveMetrics");
    if(state.selectedDomain!=="stats"||state.selectedSubnav!=="all-stats"||!list.querySelector("table,.dossier")||state.query){
      previous?.remove();return;
    }
    const group=document.createElement("section");
    group.id="saveMetrics";group.setAttribute("aria-label","Saved completion counters");
    for(const [key,name] of [["overall_pct","Overall"],["story_pct","Story"],["styles_pct","Styles"]]){
      const metric=state.fields.find(v=>v.key===key)?.values.find(v=>v.label==="Total"&&v.unit==="percent");
      if(!Number.isFinite(metric?.value))continue;
      const tile=document.createElement("div");
      const ring=document.createElement("span");
      ring.style.setProperty("--fill",Math.max(0,Math.min(100,metric.value))+"%");
      const label=document.createElement("strong");
      label.textContent=name;
      const value=document.createElement("b");
      value.textContent=metric.value.toLocaleString(undefined,{maximumFractionDigits:2})+"%";
      tile.append(ring,label,value);group.append(tile);
    }
    previous?.remove();
    if(group.children.length)list.before(group);
  }
  new MutationObserver(()=>{layout();summary();}).observe(list,{childList:true});
  let images=[],index=0,opener=null;
  const photoTarget=".item-photo [data-caption][role=button]";
  function unavailable(){
    const item=images[index];
    if(!item)return;
    fit();
    large.hidden=true;
    $("#photoZoom").disabled=true;
    $("#photoMissing").hidden=false;
    $("#photoMissing").textContent=[item.dataset.detail,"Photo unavailable. Close to return to the record."].filter(Boolean).join(" · ");
  }
  large.onerror=unavailable;
  function fit(){
    viewer.classList.remove("original");$("#photoZoom").textContent="Original size";
    large.parentElement.scrollTo(0,0);
  }
  function show(n){
    index=(n+images.length)%images.length;
    const item=images[index];
    $("#photoName").textContent=item.dataset.caption;
    large.hidden=false;
    $("#photoMissing").hidden=true;
    $("#photoZoom").disabled=false;
    if(item.src)large.src=item.src;
    else {large.removeAttribute("src");unavailable();}
    $("#photoPosition").textContent=(index+1)+" / "+images.length;
    $("#photoPrev").disabled=$("#photoNext").disabled=images.length<2;
    fit();
  }
  function inspect(img){
    images=[...list.querySelectorAll(photoTarget)].filter(x=>x.getClientRects().length);
    if(!images.includes(img))return;
    opener=img.closest(".item-photo");
    show(images.indexOf(img));viewer.showModal();
  }
  for(const type of ["click","keydown"])list.addEventListener(type,ev=>{
    if(!ev.target.matches(photoTarget)||(type==="keydown"&&!["Enter"," "].includes(ev.key)))return;
    ev.preventDefault();ev.stopPropagation();inspect(ev.target);
  },true);
  $("#photoNext").onclick=()=>show(index+1);
  $("#photoPrev").onclick=()=>show(index-1);
  $("#photoClose").onclick=()=>viewer.close();
  viewer.onclose=()=>{
    images=[];large.removeAttribute("src");
    const target=opener?.querySelector("[data-caption][role=button]");
    opener=null;
    if(target?.isConnected && target.getClientRects().length){
      target.focus({preventScroll:true});
      target.scrollIntoView({block:"nearest",inline:"nearest"});
    }
  };
  viewer.onclick=e=>{if(e.target===viewer)viewer.close();};
  $("#photoZoom").onclick=large.onclick=()=>{
    const full=viewer.classList.toggle("original");
    $("#photoZoom").textContent=full?"Fit image":"Original size";
    if(!full)fit();
  };
  viewer.onkeydown=ev=>{
    if(["ArrowLeft","ArrowRight"].includes(ev.key)){
      ev.preventDefault();show(index+(ev.key==="ArrowLeft"?-1:1));
    }
  };
})();

// Filter the rendered checklist without recreating or discarding pending inputs.
globalThis.recordChecklist=(parent,table,body,fields,primary)=>{
  if(state.selectedSubnav==="stunts" && state.stuntFilters)return;
  const flamingos=fields[0]?.editGroup==="Cocaine Flamingos";
  const flag=flamingos?"Destroyed":state.selectedSubnav==="stunts"?
    (state.selectedTertiary==="base"?"Par time beaten":state.selectedTertiary==="jumps"?"Jumped with challenge":"Flight completed"):
    primary||(["vehicles","animals","weapons"].includes(state.selectedDomain)?"Discovered":null);
  if(!flag||!fields.length)return;
  const facts=fields.map(row=>{
    const v=row.values.find(v=>v.label===flag);
    if(flamingos)return v?.value===5?true:v?.value===0?false:null;
    if(state.selectedDomain==="animals" && flag==="Discovered" && v?.readOnly && v.value==="Seen via variant")return true;
    return v?.type==="boolean"?v.value:null;
  });
  if(!facts.some(x=>typeof x==="boolean"))return;
  const remaining=facts.filter(x=>x===false).length;
  const unknown=facts.filter(x=>typeof x!=="boolean").length;
  const bar=document.createElement("div");
  bar.className="checklist-tools";
  if(state.selectedDomain==="vehicles") bar.vehicleMatches=()=>true;
  if(state.selectedDomain==="weapons") bar.weaponMatches=()=>true;
  if(state.selectedDomain==="animals") bar.animalMatches=()=>true;
  const text=document.createElement("span");
  text.textContent=flag+" · "+facts.filter(v=>v===true).length+" / "+facts.length+" in this list";
  const summary=parent.querySelector(".readonly-value.good");
  if(summary?.textContent===flag+" · "+facts.filter(v=>v===true).length+" of "+facts.length)
    bar.append(summary);
  else bar.append(text);
  let current;
  function option(label,test,vehicleMatches){
    const b=document.createElement("button");
    b.type="button";b.className="secondary";b.textContent=label;
    b.onclick=()=>{
      current?.setAttribute("aria-pressed","false");
      current=b;b.setAttribute("aria-pressed","true");
      if(state.selectedDomain==="vehicles") bar.vehicleMatches=vehicleMatches||(()=>true);
      if(state.selectedDomain==="weapons") bar.weaponMatches=vehicleMatches||(()=>true);
      if(state.selectedDomain==="animals"){
        const allowed=new Set(fields.filter((row,i)=>test(facts[i],i)).map(row=>row.animalKey));
        bar.animalMatches=row=>allowed.has(row.animalKey);
      }
      Array.from(body.children).filter(r=>!r.matches(".weapon-history,.gun-setup")).forEach((r,i)=>{
        r.hidden=!test(facts[i],i);
        for(let detail=r.nextElementSibling;detail?.matches(".weapon-history,.gun-setup");detail=detail.nextElementSibling){
          const selector=detail.classList.contains("gun-setup")?".gun-setup-link":".weapon-history-link";
          detail.hidden=r.hidden||r.querySelector(selector)?.getAttribute("aria-expanded")!=="true";
        }
      });
      if(state.selectedSubnav==="stunts")refreshStuntNotice();
    };
    bar.append(b);return b;
  }
  current=option("All",()=>true);current.setAttribute("aria-pressed","true");
  const discovered=row=>row.values.find(v=>v.label==="Discovered")?.value;
  option(remaining+" remaining",v=>v===false,row=>discovered(row)===false).disabled=!remaining;
  if(unknown)option(unknown+" unknown",v=>typeof v!=="boolean",row=>typeof discovered(row)!=="boolean");
  if(state.selectedDomain==="animals" && flag==="Discovered"){
    const extra=Array.from(body.querySelectorAll(".animal-extra-stats"));
    if(extra.length){
      const toggle=document.createElement("button");
      toggle.className="secondary";
      toggle.type="button";
      const update=()=>{toggle.textContent=extra.every(d=>d.open)?"Collapse extra stats":"Expand extra stats";};
      toggle.onclick=()=>{
        const open=extra.some(d=>!d.open);
        for(const d of extra)d.open=open;
        update();
      };
      for(const d of extra)d.addEventListener("toggle",update);
      update();
      bar.append(toggle);
    }
    const filters=[
      ["Seen only",f=>["Seen","Seen via variant"].includes(f.animalStatus)],
      ["Examined",f=>["Examined","Examined via variant"].includes(f.animalStatus)],
      ["Via variant",f=>f.animalViaVariant===true],
      ["Variants to examine",f=>f.animalVariants?.some(v=>v.control.value===false)],
      ["Study details",f=>f.animalStudy?.some(v=>v.weapon||v.habitat||v.valueTier)],
    ];
    for(const [label,match] of filters){
      const count=fields.filter(match).length;
      if(count)option(label+" · "+count,(_,i)=>match(fields[i]));
    }
  }
  if(state.selectedDomain==="vehicles" && flag==="Discovered"){
    const driven=row=>row.values.find(v=>v.label==="Driven")?.value;
    const garageModels=new Set(state.vehicleGarage?.cars?.map(c=>c.model));
    const addScope=(name,match)=>{
      const count=fields.filter(match).length;
      if(count)option(name+" · "+count,(_,i)=>match(fields[i]),match);
    };
    addScope("Found, not driven",row=>driven(row)===false);
    addScope("Driven",row=>driven(row)===true);
    addScope("In garage inventory",f=>f.garageModel&&garageModels.has(f.garageModel));
    addScope("Missing kit",f=>f.values.some(v=>v.mode==="kit_collected"&&v.value===false));
  }
  if(state.selectedDomain==="weapons" && fields.some(r=>r.values.some(v=>v.weaponRecord))){
    const inventory=fields.map(row=>row.values.filter(v=>v.weaponRecord));
    const addFilter=(title,match)=>{
      const count=inventory.filter(match).length;
      if(count)option(title+" · "+count,(_,i)=>match(inventory[i]),row=>match(row.values.filter(v=>v.weaponRecord)));
    };
    for(const who of ["Lucia","Jason"]){
      addFilter("Absent for "+who,items=>items.some(v=>v.label===who && v.inventoryCount===0));
    }
    addFilter("Multiple entries",items=>items.some(v=>v.inventoryCount>1));
    addFilter("Inventory unknown",items=>items.some(v=>v.inventoryCount==null));
  }
  if(state.selectedDomain==="weapons"&&state.selectedSubnav==="variants"){
    const missing=row=>row.values.some(v=>v.mode==="kit_collected"&&v.value===false);
    const count=fields.filter(missing).length;
    if(count)option("Missing kit · "+count,(_,i)=>missing(fields[i]),missing);
    const history=row=>Object.values(row.variantAwards||{}).some(v=>v.control);
    const missingHistory=fields.filter(history).length;
    if(missingHistory)option("Missing award history · "+missingHistory,(_,i)=>history(fields[i]),history);
  }
  parent.append(bar);

};

// Only use real controls, so pending edits and the normal apply/undo path stay shared.
globalThis.unlockActions=(list,targets)=>{
  if(!targets.length)return;
  const bar=document.createElement("div");
  bar.className="checklist-tools unlock-tools";
  const gold=targets[0].medal;
  const animals=targets[0].item.mode==="animal_discovery";
  const vehicles=vehicleDiscoveryModes.has(targets[0].item.mode);
  const standouts=targets[0].item.mode==="standout_discovery";
  const scope=gold?"race medals":animals?"animal discoveries":targets[0].item.mode==="cheat"?"cheat flags":"vehicle discoveries";
  const make=(parent,label,run)=>{
    const b=document.createElement("button");
    b.type="button";b.className="secondary unlock-action";b.textContent=label;
    b.onclick=run;parent.append(b);return b;
  };
  const eligible=t=>!t.input.disabled&&!state.pending.has(pendingKey(t.item))&&!t.row.hidden;
  function stage(group){
    const choices=group.filter(eligible);
    if(!choices.length)return;
    const noun=choices.length===1?(gold?"race medal":animals?"animal discovery":scope==="cheat flags"?"cheat flag":"vehicle discovery"):scope;
    const message=["Stage "+choices.length+" "+noun+"?",...choices.map(t=>t.name),
      gold?"Sets medals to Gold. Times and scores stay unchanged.":animals?
        "Marks these animals as seen and updates discovery counters. Examined and individual statistics stay unchanged.":scope==="vehicle discoveries"?
        (standouts?"Adds the compendium flag. Driven, counters, garage inventory and kits stay unchanged.":
          "Discovery counters update too. Driven stays unchanged."):"Only the listed flags will change.",
      "Review with Apply changes before saving."];
    if(!confirm(message.join("\n")))return;
    for(const t of choices){
      if(t.medal)t.input.value="4";else t.input.checked=true;
      t.input.dispatchEvent(new Event("change",{bubbles:true}));
    }
    refresh();
  }
  const all=vehicles||animals?null:make(bar,"",()=>stage(targets));
  const help=document.createElement("span");
  help.textContent="Verified "+scope+" in this list only";
  bar.append(help);
  const filters=list.lastElementChild;
  if(animals&&filters?.classList.contains("checklist-tools"))filters.addEventListener("click",refresh);
  if(!vehicles && !animals && filters?.classList.contains("checklist-tools")){
    filters.addEventListener("click",refresh);
    filters.append(bar);
  }else if(!vehicles && !animals) list.append(bar);
  function refresh(){
    let n=0;
    for(const t of targets){
      t.action.disabled=!eligible(t);
      if(animals||vehicles){
        const staged=state.pending.has(pendingKey(t.item));
        const photo=t.row.querySelector(".item-photo");
        if(photo)photo.dataset.staged=staged?"yes":"no";
        t.action.textContent=staged?"Staged":animals?"Discover":"Unlock";
        t.action.classList.toggle("staged",staged);
        t.action.title=staged?"Untick discovery on the photo to cancel":t.action.textContent+" · "+t.name;
      }
      if(!t.action.disabled)n++;
    }
    if(all){
      all.disabled=!n;
      all.textContent=(gold?"Unlock all gold":animals?"Discover all":"Unlock all")+" · "+n;
    }
  }
  for(const t of targets){
    t.action=make(t.caption,gold?"Unlock gold":"Unlock",()=>stage([t]));
    t.action.title=t.action.textContent+" · "+t.name;
    t.input.addEventListener("change",refresh);
  }
  refresh();
};
