class PendingEdits extends Map {
  set(key,edit){
    if(edit.item && !["studio","time_record","region_visit"].includes(edit.item.mode) && state.selectedDomain){
      const page=edit.input?.closest?.(".crew-panel")?.dataset?.page;
      edit.origin??={area:state.selectedDomain,tab:state.selectedSubnav,page,choice:state.selectedTertiary,
        wardrobe:edit.item.mode==="wardrobe"?state.wardrobeView?.group:undefined,
        garage:state.selectedDomain==="garage"?state.garageTab||0:undefined,
        section:state.selectedDomain==="advanced"?state.selectedSection:undefined};
      const current=edit.origin.area===state.selectedDomain&&edit.origin.tab===state.selectedSubnav;
      edit.listFilter??=current?$("#fieldSearch")?.value?.trim()||"":"";
      edit.listOffset??=current?state.offset:0;
    }
    return super.set(key,edit);
  }
}
const state = {
  sections: [],
  domains: [],
  selectedDomain: null,
  selectedSubnav: null,
  selectedTertiary: null,
  selectedSection: null,
  fields: [],
  offset: 0,
  limit: 100,
  total: 0,
  pending: new PendingEdits(),
  rangeLevels: new Map(),
};

const $ = (selector) => document.querySelector(selector);

function toast(message, isError = false) {
  const element = $("#toast");
  element.textContent = message;
  element.className = `toast visible${isError ? " error" : ""}`;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => {
    element.className = "toast";
  }, 2600);
}

async function api(path, options = {}) {
  options={...options,headers:{...options.headers,"X-Editor":"local"}};
  const session=state.requests;
  if(state.session)options={...options,headers:{...options.headers,"X-Editor-Session":state.session}};
  const opening=["/api/open","/api/open-upload","/api/status","/api/sections"].includes(path);
  const deadline=opening?new AbortController():null;
  const abort=()=>deadline.abort();
  const timer=opening?setTimeout(abort,30000):null;
  if(opening)session?.signal.addEventListener("abort",abort,{once:true});
  let response,payload;
  try{
    response=await fetch(path,{...options,signal:deadline?.signal||options.signal||session?.signal});
    payload=await response.json();
  }catch(error){
    if(deadline?.signal.aborted&&!session?.signal.aborted)
      throw new Error("The local editor took too long to respond. Reload to check which save is active before trying again.");
    throw error;
  }finally{
    if(opening){
      clearTimeout(timer);
      session?.signal.removeEventListener("abort",abort);
    }
  }
  if(session!==state.requests)throw new DOMException("Previous save closed","AbortError");
  if (!response.ok) {
    const stalePlan=payload.error==="stale_field" && ["/api/studio/apply","/api/studio/preview"].includes(path);
    if(payload.error==="session_changed" || stalePlan){
      const notice=$("#sessionWarning");
      notice.hidden=false;
      const message=stalePlan?"The save or preview changed. Reload and preview again before applying.":payload.detail;
      notice.textContent=message+(state.pending.size?" Your pending edits are still here. Reloading discards them.":"");
    }
    throw Object.assign(new Error(payload.detail || payload.error || "Request failed"),{code:payload.error,inventoryCapacity:payload.inventoryCapacity});
  }
  return payload;
}

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.addEventListener("load", () => resolve(String(reader.result).split(",", 2)[1]));
    reader.addEventListener("error", () => reject(reader.error || new Error("Could not read file")));
    reader.readAsDataURL(file);
  });
}

async function openEditor(resuming=false) {
  historyNames.clear();
  state.session=null;
  $("#sessionWarning").hidden=true;
  state.requests?.abort();
  state.requests=new AbortController();
  ++fieldRequest;
  state.fieldRead=null;
  state.fields=[];
  state.menu=[];
  state.consumptionHistory=[];
  state.weaponExtras=[];
  state.studiedCounters=[];
  state.domains=[];
  state.sections=[];
  state.total=0;
  state.offset=0;
  state.selectedSection=null;
  $("#fieldList").replaceChildren();
  $("#domainList").replaceChildren();
  $("#subnavList").replaceChildren();
  $("#fieldSearch").value="";
  state.snapshot=null;
  $("#openPanel").hidden = true;
  $("#editorPanel").hidden = false;
  state.pending.clear();
  state.wardrobeView=null;
  state.awardReturn=null;
  state.reviewTarget=null;
  state.characterPage=null;
  state.garageTab=0;
  state.fleetFilter="";
  state.garageSelection=new Set();
  state.vehicleGarage=null;
  state.vehicleSelection=new Set();
  state.weaponSelection=new Set();
  state.wardrobeSelection=new Set();
  state.animalSelection=new Set();
  state.collectionSelection=new Set();
  state.activityAutoSelection=new Set();
  state.challengeSelection=new Set();
  state.contactSelection=new Set();
  state.cardStatusFilter="All";
  state.equipmentSelection=new Set();
  state.equipmentFilter="all";
  state.rangeLevels.clear();
  state.protectOutfits=false;
  refreshApplyButton();
  await refreshStatus();
  await loadSections();
  if(!resuming)toast("Working copy created. Your original is unchanged.");
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(2)} MB`;
}

async function refreshStatus() {
  const { editor } = await api("/api/status");
  if (!editor) return;
  state.sourceName=editor.sourceName;
  state.sourceIdentity=editor.sourceIdentity;
  state.downloadName=editor.downloadName || editor.sourceName;
  const identity=editor.sourceIdentity;
  const fingerprint=identity?.sha256?.slice(0,12).toUpperCase();
  const release=identity?.sha256?.toLowerCase()==="584e2a1c8c21d12ec6cbe801bb375ee0ef32b67d219dac0f46bd8c2b9bbb0a6b"?
    "999% Story Save v1.0.2":"";
  let badge=$("#sourceRelease");
  if(!badge){
    badge=document.createElement("span");
    badge.id="sourceRelease";
    $("#sourceName").before(badge);
  }
  badge.hidden=!release;
  badge.textContent=release?"Source · "+release:"";
  badge.title="Identifies the original file. Working edits do not change this label.";
  const context=[identity?.chapter?"Chapter "+identity.chapter:
    identity?.completedChapter?"Chapter "+identity.completedChapter+" completed":null, identity?.lastMission].filter(Boolean).join(" · ");
  $("#sourceName").textContent=editor.sourceName;
  $("#sourceFingerprint").textContent=fingerprint?"Source "+fingerprint:"";
  $("#sourceFingerprint").hidden=!fingerprint;
  $("#sourceFingerprint").title=identity?.sha256||"";
  $("#sourceContext").textContent=context;
  $("#sourceContext").hidden=!context;
  $("#workingRevision").textContent="Working revision "+editor.revision.slice(0,12).toUpperCase();
  $("#workingRevision").title=editor.revision;
  $("#workingRevision").hidden=false;
  document.title=[release,editor.sourceName,fingerprint,"Whiteshark GTA VI"].filter(Boolean).join(" · ");
  const backup=$("#backupPath");
  if(backup){
    backup.hidden=!editor.backup;
    backup.textContent=editor.backup?"Original backed up to "+editor.backup:"";
  }
  $("#sectionCount").textContent = editor.sectionCount;
  $("#fieldCount").textContent = editor.fieldCount.toLocaleString();
  $("#historyCount").textContent = editor.historyCount;
  $("#workingSize").textContent = formatBytes(editor.size);
  state.canUndo=editor.canUndo;
  state.hasHistory=editor.historyCount>0;
  state.working = editor.working;
  state.revision = editor.revision;
  state.snapshot = editor.snapshot;
  state.session = editor.session;
  state.canRedo = editor.canRedo;
  refreshApplyButton();
  $("#downloadLink").hidden = false;
  globalThis.updateStudio?.();
}

async function loadSections() {
  const { sections } = await api("/api/sections");
  state.sections = sections;
  const { domains } = await api("/api/domains");
  state.domains = domains;
  renderDomains();
  const requested = new URLSearchParams(location.search).get("area");
  const initial = domains.find(domain => domain.nav !== false && domain.id === requested);
  if (domains.length) selectDomain(initial || domains[0], new URLSearchParams(location.search).get("tab"));
}

function renderDomains() {
  const list = $("#domainList");
  list.replaceChildren();
  for (const domain of state.domains) {
    if (domain.nav === false) continue;
    const button = document.createElement("button");
    button.className = `domain-button${state.selectedDomain === domain.id ? " active" : ""}`;
    button.innerHTML = `<strong>${escapeHtml(domain.title)}</strong>`;
    button.setAttribute("data-area",domain.id);
    addMenuCount(button, domain.menuCount);
    button.addEventListener("click", () => selectDomain(domain));
    list.append(button);
  }
  markPendingTabs();
}

function selectDomain(domain, requestedTab = null, initialQuery) {
  ++fieldRequest;
  state.fieldRead=null;
  state.selectedDomain = domain.id;
  document.body?.setAttribute("data-area",domain.id);
  state.selectedTertiary = null;

  $("#fieldSearch").value = "";
  renderTertiary(null);
  state.selectedSubnav = null;
  renderDomains();
  renderSubnav(domain);
  const select = $("#sectionSelect");
  select.hidden = domain.id !== "advanced";
  select.replaceChildren();
  const available = domain.sections
    .map((hash) => state.sections.find((section) => section.hash === hash))
    .filter(Boolean);
  if (!available.length) {
    state.selectedSection = null;
    state.fields = [];
    state.total = 0;
    state.offset = 0;
    $("#sectionTitle").textContent = domain.title;
    renderFields();
    const option = document.createElement("option");
    option.textContent = "No sections in this area";
    select.append(option);
    return;
  }
  for (const section of available) {
    const option = document.createElement("option");
    option.value = section.hash;
    option.textContent = section.name + " — " + section.fieldCount.toLocaleString() + " fields";
    select.append(option);
  }
  $("#sectionEyebrow").textContent = domain.title;
  $("#sectionTitle").textContent = domain.description;
  const firstSubnav = domain.subnav?.find(tab => tab.id === requestedTab) || domain.subnav?.[0];
  if (firstSubnav) {
    selectSubnav(firstSubnav,initialQuery);
  } else {
    selectSection(available[0]);
  }
}

function addMenuCount(button, count, scope = "") {
  if (!count && !(scope && count===0)) return;
  const badge = document.createElement("small");
  badge.className = "menu-count";
  badge.title = scope || "In-game menu total";
  badge.textContent = String(count);
  button.append(badge);
}

function renderSubnav(domain) {
  const list = $("#subnavList");
  list.dataset.domain = domain.id;
  list.replaceChildren();
  for (const item of domain.subnav || []) {
    const button = document.createElement("button");
    button.className = `subnav-button${state.selectedSubnav === item.id ? " active" : ""}`;
    button.textContent = item.title;
    button.setAttribute("aria-pressed", String(state.selectedSubnav === item.id));
    addMenuCount(button, item.menuCount);
    button.addEventListener("click", () => selectSubnav(item));
    button.dataset.tabId=item.id;
    list.append(button);
  }
  if(domain.id==="stats" && list.scrollWidth>list.clientWidth){
    const active=list.querySelector(".active");
    if(active)list.scrollLeft+=active.getBoundingClientRect().left-list.getBoundingClientRect().left
      -(list.clientWidth-active.offsetWidth)/2;
  }
  markPendingTabs();
}

function selectSubnav(item, initialQuery, vehicleFamily="") {
  state.selectedSubnav = item.id;
  state.vehicleFamily = item.id==="standouts" ? vehicleFamily : "";
  state.weaponShop = "";
  const savedSearch = state.selectedDomain === "wardrobe" ? state.wardrobeView?.pages?.[item.id]?.search : "";
  $("#fieldSearch").value = typeof initialQuery === "string" ? initialQuery : savedSearch || "";
  state.selectedTertiary = null;
  renderSubnav(state.domains.find((domain) => domain.id === state.selectedDomain));
  renderTertiary(item);
  const section = state.sections.find((value) => value.hash === item.section);
  if (section) selectSection(section);
}

const OTHER_VEHICLE_KITS = [
  {id:"kit-modifications", title:"Modifications"},
  {id:"kit-presets", title:"Presets"},
];

function renderTertiary(item) {
  // Keep existing working sessions usable until the Python server restarts.
  if (item?.id === "stunts" && !item.children?.length) {
    item = { ...item, children: [
      { id: "jumps", title: "Stunt Jumps" },
      { id: "bridges", title: "Under the Bridge" },
      { id: "knife", title: "Knife Flights" },
      { id: "base", title: "BASE Jumps" },
    ] };
  }
  const categories = $("#carCategories");
  categories.replaceChildren();
  categories.dataset.kind = item?.id === "shooting-ranges" ? "venues" : "categories";
  categories.hidden = !(item?.children?.length && item.id !== "standouts");
  if (!categories.hidden) {
    categories.setAttribute("aria-label", item.title + " categories");
    state.selectedTertiary = item.children[0].id;
    for (const child of item.children) {
      const button = document.createElement("button");
      button.className = "subnav-button";
      button.textContent = child.title;
      button.dataset.draftKey=state.selectedDomain+"/"+item.id+"/"+child.id;
      if (child.courseCount) {
        const count = document.createElement("small");
        count.className = "menu-count";
        count.textContent = child.courseCount + " courses";
        button.append(count);
      } else addMenuCount(button, child.menuCount);
      button.setAttribute("aria-pressed", String(child.id === state.selectedTertiary));
      button.addEventListener("click", () => {
        state.selectedTertiary = child.id;
        for (const sibling of categories.children) sibling.setAttribute("aria-pressed", String(sibling === button));
        $("#fieldSearch").value = "";
        selectSection(state.sections.find(section => section.hash === item.section));
      });
      categories.append(button);
    }
    markPendingTabs();
  }
  const list = $("#tertiaryList");
  const select = $("#tertiarySelect");
  renderVehicleFamilies([]);
  select.replaceChildren();
  list.hidden = !(state.selectedDomain === "vehicles" && state.selectedSubnav === "standouts"
    && item?.id === "standouts" && item.children?.length);
  if (list.hidden) return;
  for (const child of [{id: "", title: "All standouts"}, ...item.children]) {
    const option = document.createElement("option");
    option.value = child.id;
    option.textContent = child.target ? child.title + " · " + child.target : child.title;
    select.append(option);
  }
  const other=document.createElement("optgroup");
  other.label="Other saved kits";
  for(const {id,title} of OTHER_VEHICLE_KITS){
    const option=document.createElement("option");
    option.value=id;
    option.textContent=title;
    other.append(option);
  }
  select.append(other);
}

$("#tertiarySelect").addEventListener("change", () => {
  if (state.selectedDomain !== "vehicles" || state.selectedSubnav !== "standouts") return;
  state.selectedTertiary = $("#tertiarySelect").value;
  state.vehicleFamily = "";
  state.offset = 0;
  $("#fieldSearch").value = "";
  loadFields().catch(error => {if(error.name!=="AbortError")toast(error.message,true);});
});

function renderVehicleFamilies(families) {
  const select=$("#vehicleFamilySelect");
  const label=document.querySelector('label[for="vehicleFamilySelect"]');
  const visible=state.selectedDomain==="vehicles"&&state.selectedSubnav==="standouts"&&families.length>0;
  select.hidden=label.hidden=!visible;
  select.replaceChildren(new Option("All base models", ""));
  if(visible){
    for(const family of families)select.append(new Option(`${family.name} · ${family.count}`,family.key));
    select.value=state.vehicleFamily||"";
  }
}

$("#vehicleFamilySelect").addEventListener("change",()=>{
  state.vehicleFamily=$("#vehicleFamilySelect").value;
  state.offset=0;
  loadFields();
});

$("#advancedButton").addEventListener("click", () => {
  const advanced = state.domains.find(domain => domain.id === "advanced");
  if (advanced) selectDomain(advanced);
});

function selectSection(section) {
  state.editGroup = null;
  state.shopCategory = "";
  state.stuntFilter = "all";
  state.artFilter = "all";
  state.artCandidate = "";
  state.scanFilter = "all";
  $("#fieldList").scrollTop = 0;
  $("#fieldList").scrollLeft = 0;
  state.selectedSection = section.hash;
  state.limit = state.selectedSubnav === "stunts" ? 25 : state.selectedSubnav === "shops-venues" ? 50
    : state.selectedDomain === "advanced" ? 100 : 500;
  state.offset = 0;
  $("#sectionSelect").value = section.hash;
  const domain = state.domains.find((item) => item.id === state.selectedDomain);
  $("#sectionEyebrow").textContent = state.selectedSubnav === "shooting-ranges" ? "Activities / Shooting Ranges"
    : domain?.id === "advanced" ? section.hash : domain?.title || "Editor";
  const tab = domain?.subnav?.find(item => item.id === state.selectedSubnav);
  const category = tab?.id !== "standouts" && tab?.children?.find(child => child.id === state.selectedTertiary);
  $("#sectionTitle").textContent = domain?.id === "advanced" ? section.name
    : category?.courseCount ? category.title
    : category ? `${tab.title} · ${category.title}` : tab?.title || domain?.title;
  loadFields().catch(error => {if(error.name!=="AbortError")toast(error.message,true);});
}

let fieldRequest = 0;
// Older running editors return a combined list with a gang summary per group.
function groupLegacyHideouts(domain, payload) {
  if (!domain.subnav?.length && payload.menu?.length) {
    domain.subnav = payload.menu.map(group => ({
      id: group.label, title: group.label, section: state.selectedSection,
      menuCount: group.values.find(v => v.label === "Operations")?.value,
      legacy: true,
    }));
    state.selectedSubnav = domain.subnav[0].id;
    renderSubnav(domain);
  }
  const tab = domain.subnav?.find(t => t.id === state.selectedSubnav);
  if (!tab?.legacy) return;
  const group = payload.menu.find(g => g.label === tab.title);
  const cleared = group?.values.find(v => v.label === "Actual in save")?.value;
  $("#sectionTitle").textContent = tab.title;
  payload.fields = payload.fields.filter(row => row.description === tab.title);
  payload.total = payload.fields.length;
  payload.menu = [];
  payload.menuCount = tab.menuCount;
  payload.summary = cleared == null ? "" : `Hideouts cleared · ${cleared} of ${tab.menuCount}`;
}

async function loadFields() {
  refreshApplyLabel();
  if (!state.selectedSection) return;
  const request = ++fieldRequest;
  state.fieldRead={request};
  $("#fieldTotal").textContent="Loading…";
  $(".pagination").hidden=true;
  const slow=setTimeout(()=>{
    if(state.fieldRead?.request!==request || state.fieldRead.error)return;
    state.fieldRead.slow=true;
    renderReadNotice();
  },8000);
  try{
    await readFields(request);
  }catch(error){
    if(request!==fieldRequest || error.name==="AbortError")return;
    state.fieldRead={request,error};
    renderReadNotice();
  }finally{
    clearTimeout(slow);
  }
}

function renderReadNotice(){
  const {request,error}=state.fieldRead;
  const list=$("#fieldList");
  const box=document.createElement("section");
  box.className="field-read-notice";
  box.setAttribute("role",error?"alert":"status");
  const title=document.createElement("strong");
  title.textContent=error?"Couldn’t load these records":"Still loading records…";
  const detail=document.createElement("p");
  detail.textContent=error?.code?error.message:error?
    "Check that the local editor is still running.":"You can switch tabs or wait for the local editor.";
  if(state.pending.size)detail.textContent+=" Pending edits are still in Review.";
  box.append(title,detail);
  if(error?.code!=="session_changed"){
    const retry=document.createElement("button");
    retry.className="secondary";
    retry.type="button";
    retry.textContent="Retry loading records";
    retry.onclick=()=>{
      if(request!==fieldRequest)return;
      const target=state.reviewTarget;
      loadFields();
      if(target?.request===request)target.request=fieldRequest;
    };
    box.append(retry);
  }
  list.replaceChildren(box);
  $("#fieldTotal").textContent=error?"Unavailable":"Loading…";
  $(".pagination").hidden=true;
  refreshStuntNotice();
  refreshApplyLabel();
}

function hoopSearch(text,allowBare=false){
  const m=/^(?:(?:basketball\s+)?hoops?\s*)?#?\s*0*(\d+)(?:\s+(found|scored))?$/i.exec(text.trim());
  if(!m||(!allowBare&&!/hoop/i.test(text)))return null;
  return {number:m[1],label:"Basketball hoop "+m[1],field:m[2]?.toLowerCase()==="found"?"Found":"Scored"};
}

async function readFields(request){
  const query = ["character","garage","wardrobe"].includes(state.selectedDomain) ? "" : $("#fieldSearch").value.trim();
  const sports=state.selectedDomain==="activities"&&state.selectedSubnav==="sports";
  const specific=sports&&hoopSearch(query,sportGroup(state.editGroup)==="Basketball");
  const allHoops=sports&&/^hoops?$/i.test(query);
  const requestQuery=specific?specific.label:allHoops?"":query;
  const gangDomain = state.selectedDomain === "gangs" && state.domains.find(d => d.id === "gangs");
  const subnav = gangDomain && gangDomain.subnav?.[0]?.legacy ? "" : state.selectedSubnav;
  const choice = subnav === "shops-venues" ? state.shopCategory : state.selectedTertiary;
  $("#fieldList").replaceChildren();
  const payload = await api(
    `/api/fields?section=${encodeURIComponent(state.selectedSection)}&q=${encodeURIComponent(requestQuery)}&offset=${state.offset}&limit=${state.limit}&raw=${state.selectedDomain === "advanced"}&domain=${encodeURIComponent(state.selectedDomain || "")}&choice=${encodeURIComponent(choice || "")}&subnav=${encodeURIComponent(subnav || "")}`+
    (subnav==="stunts" ? "&stuntFilter="+encodeURIComponent(state.stuntFilter||"all") : "")+
    (subnav==="standouts" ? "&vehicleFamily="+encodeURIComponent(state.vehicleFamily||"") : "")+
    (subnav==="variants" ? "&weaponShop="+encodeURIComponent(state.weaponShop||"") : "")
  );
  if (request !== fieldRequest) return;
  renderVehicleFamilies(payload.vehicleFamilies||[]);
  if(specific||allHoops){
    state.editGroup="Basketball";
    payload.fields=payload.fields.filter(row=>specific?row.label===specific.label:sportGroup(row.editGroup)==="Basketball");
    payload.total=payload.fields.length;
    payload.menu=[];
  }
  if (gangDomain) groupLegacyHideouts(gangDomain, payload);
  if (state.selectedDomain === "vehicles" && payload.fields.some(row => !Array.isArray(row.values))) {
    state.fieldRead=null;
    state.fields = [];
    state.total = 0;
    renderFields();
    $("#fieldList").textContent = "This server returned raw vehicle data. Restart the editor to load vehicle names.";
    return;
  }
  state.fields = payload.fields;
  state.vehicleGarage = null;
  if (state.selectedDomain === "vehicles" && state.fields.some(f=>f.garageModel)) {
    try {
      const garage = await api("/api/fields?section=d3f59a5e&domain=garage");
      if (request !== fieldRequest) return;
      state.vehicleGarage = garage.fields[0];
    } catch {
      if (request !== fieldRequest) return;
    }
  }
  state.total = payload.total;
  state.menu = payload.menu || [];
  state.consumptionHistory = payload.consumptionHistory || [];
  state.weaponExtras = payload.weaponExtras || [];
  state.weaponCoupons = payload.weaponCoupons || null;
  state.weaponShopOffers = payload.weaponShopOffers || [];
  state.weaponCosmetics = payload.weaponCosmetics || [];
  state.missionLoadouts = payload.missionLoadouts || [];
  state.animalHistory = payload.animalHistory || [];
  state.huntingSales = payload.huntingSales || null;
  state.contactTotals = payload.contactTotals || [];
  state.phoneRecords = payload.phoneRecords || {};
  state.bankPayees = payload.bankPayees || null;
  state.socialFeed = payload.socialFeed || null;
  state.phoneCases = payload.phoneCases || null;
  state.studiedCounters = payload.studiedCounters || [];
  state.stuntTotals = payload.stuntTotals;
  state.stuntLiveries = payload.stuntLiveries || [];
  state.missionTotals = payload.missionTotals || [];
  state.lastMission = payload.lastMission || null;
  state.storyEvidence = payload.storyEvidence || null;
  state.helpGates = payload.helpGates || [];
  state.storyUnlocks = payload.storyUnlocks || [];
  state.encounterCooldowns = payload.encounterCooldowns || null;
  state.additionalStats = payload.additionalStats || [];
  state.medalTotals = payload.medalTotals;
  state.rangeWaivers = payload.rangeWaivers || null;
  state.raceTotals = payload.raceTotals;
  state.raceAccess = payload.raceAccess || null;
  state.stuntFilters = payload.stuntFilters;
  state.artStatus = payload.artStatus;
  state.ocioPickups = payload.ocioPickups || [];
  state.treasureUnlocks = payload.treasureUnlocks || [];
  state.radioFlags = payload.radioFlags || null;
  state.rewardDocuments = payload.rewardDocuments || null;
  state.visitLocations = payload.visitLocations || null;
  if(payload.stuntFilters)state.offset=payload.offset;
  state.droneTotals = payload.droneTotals;
  state.playTotals = payload.playTotals;
  state.gymExercises = payload.gymExercises;
  state.gymExerciseTimes = payload.gymExerciseTimes;
  state.gymActivity = payload.gymActivity;
  state.resprays = payload.resprays;
  state.drivingStunts = payload.drivingStunts;
  state.shopCategories = payload.shopCategories;
  state.weaponShops = payload.weaponShops||[];
  state.cheatExtras = payload.cheatExtras||[];
  state.cheatContext = payload.cheatContext;
  state.cheatDifferences = payload.cheatDifferences;
  // Keep the current working session and its Undo history on pre-confirmation servers.
  if (state.selectedSubnav === "racing-challenges") {
    for (const row of state.menu) {
      const field = row.values.find(v => v.mode === "red_headlights" || v.mode === "coal_roll");
      if (row.label === "Coal Roll") row.description = "Mud Club";
      if (!field) continue;
      field.label = "Reward";
      if (field.mode === "red_headlights" && field.options?.[15] !== undefined) {
        field.options[15] = "Unlocked";
        const status = row.values.find(v => v.label === "Actual in save");
        if (status && String(field.value) === "15") status.value = "Unlocked";
      }
    }
  }
  state.menuCount = payload.menuCount;
  state.query = query;
  state.summary = payload.summary || "";
  state.fieldRead=null;
  const review=state.reviewTarget;
  if(review?.mode==="gun_setup" && review.request===request && review.session===state.session){
    const row=state.fields.find(r=>r.gunSetups?.some(s=>setupFields(s).some(v=>v.path===review.path)));
    if(row?.editGroup)state.editGroup=row.editGroup;
  }
  if(review?.hoop && review.request===request && review.session===state.session){
    const row=state.fields.find(r=>r.editGroup==="Basketball" && r.label===review.hoop);
    const field=row?.values.find(v=>v.label===(review.hoopField||"Scored")&&v.path);
    if(field)Object.assign(review,{mode:field.mode,path:field.path});
    else{
      state.reviewTarget=null;
      toast("This hoop control is unavailable in this save.",true);
    }
  }
  if(review?.mode==="base_weapon" && review.request===request && review.session===state.session){
    const row=state.fields.find(r=>r.values?.some(v=>v.weaponRecord===review.path));
    if(row?.editGroup)state.editGroup=row.editGroup;
  }
  if((review?.mode==="weapon_stat" || (state.selectedDomain==="weapons" && (review?.mode==="kit_collected" ||
      (review?.comparison && review.mode===""))))
      && review.request===request && review.session===state.session){
    const row=state.fields.find(r=>r.weaponHistory?.some(v=>v.path===review.path) ||
      (r.gear || state.selectedDomain==="weapons") && r.values?.some(v=>v.path===review.path));
    if(row?.editGroup)state.editGroup=row.editGroup;
  }
  renderFields();
  refreshApplyLabel();
  refreshStuntNotice();
  if(state.reviewTarget){
    const target=state.reviewTarget;
    state.reviewTarget=null;
    if(target.request===request && target.session===state.session){
      if((target.comparison||target.searchGarage) && target.mode==="garage"){
        const guid=target.path.split("/")[0];
        const matches=[...document.querySelectorAll("#fieldList .garage-car")].filter(row=>row.dataset.vehicleId===guid);
        if(matches.length!==1){
          toast("No unique vehicle in the working copy.",true);
        }else{
          const head=matches[0].querySelector("summary");
          head.focus({preventScroll:true});
          head.click();
          if(target.path.includes("/")){
            const fields=[...document.querySelectorAll("dialog.garage[open] [data-garage-path]")].filter(n=>n.dataset.garagePath===target.path);
            if(fields.length===1 && !fields[0].disabled){
              const control=fields[0];
              control.closest(".studio-page")?.activateTab?.();
              for(let parent=control.parentElement;parent;parent=parent.parentElement)
                if(parent.tagName==="DETAILS")parent.open=true;
              control.focus({preventScroll:true});
              control.scrollIntoView({block:"center"});
            }else toast("Opened the vehicle. This field is unavailable.",true);
          }
        }
      }else if(target.comparison && target.mode==="base_weapon"){
        const records=[...document.querySelectorAll("#fieldList output[data-weapon-record]")].filter(
          el=>el.dataset.weaponRecord===target.path);
        if(records.length===1){
          records[0].focus({preventScroll:true});
          records[0].scrollIntoView({block:"center"});
        }else toast("No unique inventory record in this working copy.",true);
      }else if(target.reward){
        const panel=document.querySelector("#fieldList .reward-fix");
        const name=target.reward==="Coal Roll"?"coal_roll":"red_headlights";
        const choices=document.querySelectorAll('#fieldList [data-mode="'+name+'"]:enabled');
        const control=choices.length===1?choices[0]:panel;
        if(control){
          if(control===panel)control.tabIndex=-1;
          control.focus({preventScroll:true});
          control.scrollIntoView({block:"center"});
        }else toast(target.reward+" is unavailable in this save.",true);
      }else{
        const inputs=[...document.querySelectorAll("#fieldList [data-path], #fieldList [data-review-path][aria-pressed=true]")].filter(element=>
          (target.mode==="character" && element.dataset.reviewPath===target.path) ||
          element.dataset.path===target.path && element.dataset.mode===target.mode &&
          (!target.role || element.dataset.role===target.role));
        if(!inputs.length && target.comparison && target.mode==="card"){
          const matches=[...document.querySelectorAll("#fieldList tr[data-card-key]")].filter(row=>
            "/card/"+row.dataset.cardKey===target.path);
          if(matches.length===1){
            matches[0].tabIndex=-1;
            inputs.push(matches[0]);
            toast("This card is read only in the working copy.");
          }
        }
        if(inputs.length===1 && !((target.comparison||target.healthOwner) && inputs[0].disabled)){
          const input=inputs[0];
          for(let parent=input.parentElement;parent;parent=parent.parentElement)
            if(parent.tagName==="DETAILS")parent.open=true;
          input.focus({preventScroll:true});
          input.scrollIntoView({block:"center"});
        }else toast(target.comparison?"No unique editable field in this working copy.":target.healthOwner?target.healthOwner+" ownership unavailable. Recheck Save health.":"Could not locate a unique control. The edit is still pending.",true);
      }
    }
  }
  if(state.reviewCounter){
    const target=Array.from(document.querySelectorAll(".stunt-totals input")).find(i=>i.getAttribute("aria-label")===state.reviewCounter);
    state.reviewCounter=null;
    if(target){
      target.closest("details").open=true;
      target.focus();
    }
  }
  if(state.selectedSubnav==="stunts" && /^".+"$/.test(query) && state.total===1 && !document.activeElement?.closest?.("tr[data-stunt-id]")){
    const target=$("#fieldList tr[data-stunt-id]");
    if(target){
      target.tabIndex=-1;
      target.focus({preventScroll:true});
      target.scrollIntoView({block:"center"});
    }
  }
}

// Inclusive savings thresholds and catalogue base-rate values from award_flow_story000_bank_savings_interest.
const SAVINGS_TIERS=Object.freeze([[0,4999,0],[5000,99999,2000],[100000,499999,20000],
  [500000,999999,100000],[1000000,1999999,200000],[2000000,2000000,200000]]);
function savingsTier(value){
  if(!/^\d+$/.test(String(value)))return null;
  const amount=BigInt(value);
  const index=SAVINGS_TIERS.findIndex(([lower,upper])=>amount>=BigInt(lower)&&amount<=BigInt(upper));
  if(index<0)return null;
  const [lower,upper,baseRate]=SAVINGS_TIERS[index];
  return {tier:index+1,lower,upper,baseRate};
}
function savingsThresholds(minimum,maximum){
  return SAVINGS_TIERS.map(([lower])=>lower).filter(lower=>BigInt(lower)>=BigInt(minimum)&&BigInt(lower)<=BigInt(maximum));
}

function formattedStat(unit, value) {
  const raw = String(value);
  if (!/^[+-]?\d+$/.test(raw)) return raw;
  if (unit === "money" || unit === "dollars") {
    return String(BigInt(raw)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }
  if (unit !== "ms") return raw;
  const ms = BigInt(raw.replace(/^[+-]/, ""));
  const pad = (n, width = 2) => String(n).padStart(width, "0");
  return (raw.startsWith("-") ? "-" : "") + pad(ms / 3600000n) + ":" +
    pad(ms / 60000n % 60n) + ":" + pad(ms / 1000n % 60n) + "." + pad(ms % 1000n, 3);
}

// Keep the stored integers intact. A two-choice field is a switch only
// when both meanings are known, never just because its value is 0 or 1.
function switchCodes(field) {
  if (!field.options || Object.keys(field.options).length !== 2) return null;
  if (field.mode === "collection" && field.options[0] && field.options[5]) return ["0", "5"];
  if (["coal_roll", "red_headlights"].includes(field.mode) && field.options[13]) {
    const on = ["14", "15"].find(code => field.options[code]);
    if (on) return ["13", on];
  }
  return null;
}

function inputFor(field) {
  field.section ??= state.selectedSection;
  const codes = switchCodes(field);
  const input = document.createElement(field.options && !codes ? "select" : "input");
  if (field.options && !codes) {
    for (const [value, name] of Object.entries(field.options)) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = name;
      input.append(option);
    }
  }
  if (field.type === "boolean") {
    input.type = "checkbox";
    input.checked = Boolean(field.value);
  } else {
    input.value =
      field.type === "string" || field.type === "integer" || field.mode === "run_seconds" || field.mode === "travel_stat" || field.mode === "combat_stat" || field.mode === "challenge_score" || field.mode === "additional_stat"
        ? String(field.value)
        : JSON.stringify(field.value);
  }
  if (field.raceUnsigned) input.dataset.raceUnsigned = "1";
  if (field.gameType) input.dataset.gameType=field.gameType;
  if (field.lootKey) input.dataset.lootKey="1";
  if(field.mode==="arcade_script")input.dataset.arcadeMin=String(field.minimum);
  if(field.mode==="pocket_supply"){input.dataset.pocketCap=String(field.cap);if(field.collectiblePocket)input.dataset.collectiblePocket="1";}
  if (field.trialTime) input.dataset.trialTime = "1";
  if (field.unit) input.dataset.unit = field.unit;
  if (field.scale) input.dataset.scale = String(field.scale);
  input.dataset.type = field.type;
  input.dataset.mode = field.mode || "";
  if (field.maxBestMs != null) {
    input.dataset.maxBestMs = String(field.maxBestMs);
    input.title = "Optional target · " + (field.maxBestMs / 1000).toFixed(3) + " s, 1 ms below par";
  }
  input.dataset.path = field.path;
  if(field.role)input.dataset.role=field.role;
  input.dataset.expected = JSON.stringify(field.expected ?? field.value);
  input.dataset.expectedDisplay = displayValue(field, field.value);
  input.autocomplete = "off";
  if (field.type === "boolean") {
    input.className = "boolean-control";
  } else if (field.type === "integer") {
    input.inputMode = "numeric";
  } else if (field.type === "number") {
    input.inputMode = "decimal";
  }

  const pending = state.pending.get(pendingKey(field));
  if (codes) {
    input.type = "checkbox";
    input.className = "boolean-control";
    [input.dataset.off, input.dataset.on] = codes;
    input.checked = String(pending?.value ?? field.value) === codes[1];
    input.title = field.options[codes[1]];
    return input;
  }
  if (pending) {
    if (field.type === "boolean") input.checked = pending.value;
    else input.value = String(pending.value);
    input.setCustomValidity(pending.error || "");
  }
  if (field.type === "integer" && ["ms", "money", "dollars"].includes(field.unit)) {
    if (!pending?.error) input.value = formattedStat(field.unit, input.value);
    if (field.unit === "ms") {
      input.inputMode = "text";
      input.title = "Hours:minutes:seconds.milliseconds or whole milliseconds";
    } else {
      input.title = "Whole dollars, e.g. 12.345 or 12345";
    }
  }
  return input;
}

function displayValue(field, value) {
  if((field.mode==="challenge_score" || field.mode==="additional_stat") && field.type==="number"){
    const [whole,fraction=""]=String(value).split(".");
    const decimals=fraction.replace(/0+$/,"");
    return whole+(decimals?"."+decimals:"");
  }
  if(field.type==="integer" && /^[+-]?\d+$/.test(String(value)))return String(BigInt(value));
  if(field.mode==="travel_stat" || field.mode==="combat_stat")return String(value);
  return field.type === "integer" || field.mode === "run_seconds" ? String(value) : JSON.stringify(value);
}

function parseInput(input) {
  if (input.dataset.on) return input.checked ? input.dataset.on : input.dataset.off;
  const type = input.dataset.type;
  if (type === "string") return input.value;
  if (type === "boolean") {
    return input.checked;
  }
  const raw = input.value.trim();
  if(input.dataset.mode==="pocket_supply"){
    if(input.dataset.collectiblePocket){
      if(!/^\d{1,19}$/.test(raw))throw Error("Enter a positive whole quantity.");
      const quantity=BigInt(raw);
      if(String(quantity)===input.dataset.expectedDisplay)return String(quantity);
      if(quantity<1n||quantity>BigInt(input.dataset.pocketCap))throw Error("Enter a positive whole quantity within the saved integer range.");
      return String(quantity);
    }
    if(!/^\d{1,10}$/.test(raw))throw Error("Enter a whole quantity from 1 to "+input.dataset.pocketCap+".");
    const quantity=Number(raw);
    if(String(quantity)===input.dataset.expectedDisplay)return String(quantity);
    if(quantity<1||quantity>Number(input.dataset.pocketCap))throw Error("Enter a whole quantity from 1 to "+input.dataset.pocketCap+".");
    return String(quantity);
  }
  if (input.dataset.mode === "character") {
    if (input.dataset.unit === "money") {
      const dollars=raw.replace(/^\$\s*/,"");
      if (!/^(?:\d+|[1-9]\d{0,2}([.,])\d{3}(?:\1\d{3})*)$/.test(dollars))
        throw new Error("Use whole dollars like 12500, 12.500 or 12,500.");
      const amount=BigInt(dollars.replace(/[.,]/g,""));
      if(amount>BigInt(input.max))throw new Error("Wallet limit $"+formattedStat("money",input.max));
      return String(amount);
    }
    if (!/^[+-]?\d+(?:\.\d+)?$/.test(raw) || +raw < +input.min || +raw > +input.max)
      throw new Error("Choose a value from " + input.min + " to " + input.max);
  }
  if (type === "integer") {
    if(input.dataset.arcadeMin!=null && input.dataset.unit!=="ms"){
      const min=BigInt(input.dataset.arcadeMin);
      if(!/^-?[0-9]{1,10}$/.test(raw)||BigInt(raw)<min||BigInt(raw)>2147483647n)
        throw Error("Enter a whole number from "+min+" to 2147483647.");
      return String(BigInt(raw));
    }
    if(input.dataset.gameType && input.dataset.unit!=="ms"){
      if(input.dataset.lootKey && /^0x[0-9a-f]{1,8}$/i.test(raw))return String(BigInt(raw));
      const max={u8:255n,int16:32767n,int32:2147483647n,u32:4294967295n,int64:9223372036854775807n}[input.dataset.gameType];
      const money=["money","dollars"].includes(input.dataset.unit);
      if(money&&!/^(?:\d+|\d{1,3}(?:\.\d{3})+|\d{1,3}(?:,\d{3})+)$/.test(raw))throw Error("Enter whole dollars, e.g. 12.345");
      const digits=money?raw.replace(/[.,]/g,""):raw;
      if(!max || !/^\d+$/.test(digits) || BigInt(digits)>max)throw Error("Enter a whole number from 0 to "+max);
      return String(BigInt(digits));
    }
    const checkedTime=value=>{
      if(input.dataset.arcadeMin!=null && (value<0n || value>2147483647n))
        throw Error("Enter a time from zero to 2147483647 milliseconds.");
      if(input.dataset.trialTime && (value<0n || value>9223372036854775807n))
        throw new Error("Enter a nonnegative time within the 64-bit save range.");
      return String(value);
    };
    if (input.dataset.raceUnsigned) {
      const money = input.dataset.unit === "money";
      const valid = money ? /^(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)$/.test(raw) : /^[0-9]+$/.test(raw);
      if (!valid || BigInt(raw.replaceAll(".", "")) > 4294967295n)
        throw new Error("Enter a whole number from 0 to 4,294,967,295");
    }
    if (input.dataset.unit === "ms" && !/^[+-]?\d+$/.test(raw)) {
      const time = /^([+-]?)(\d+):([0-5]\d):([0-5]\d)(?:\.(\d{1,3}))?$/.exec(raw);
      if (!time) throw new Error("Enter HH:MM:SS.mmm or whole milliseconds");
      const [, sign, hours, minutes, seconds, fraction = ""] = time;
      const ms = ((BigInt(hours) * 60n + BigInt(minutes)) * 60n + BigInt(seconds)) * 1000n
        + BigInt(fraction.padEnd(3, "0"));
      return checkedTime(sign === "-" ? -ms : ms);
    }
    if (["money", "dollars"].includes(input.dataset.unit)) {
      if (!/^[+-]?(?:\d+|\d{1,3}(?:\.\d{3})+)$/.test(raw)) throw new Error("Enter whole dollars, e.g. 12.345");
      return String(BigInt(raw.replaceAll(".", "")));
    }
    if (!/^[-+]?\d+$/.test(raw)) throw new Error("Expected an integer");
    if(input.dataset.trialTime || input.dataset.arcadeMin!=null)return checkedTime(BigInt(raw));
    return raw;
  }
  if (type === "number") {
    if (input.dataset.mode === "travel_stat" || input.dataset.mode === "combat_stat" || input.dataset.mode === "challenge_score" || input.dataset.mode === "additional_stat") {
      if (!/^[0-9]{1,13}(?:\.[0-9]{1,6})?$/.test(raw)) throw Error("Enter a nonnegative value with up to six decimal places.");
      const [whole, fraction = ""] = raw.split(".");
      const integer = BigInt(whole);
      const decimals = fraction.replace(/0+$/, "");
      if (integer > 1000000000000n || (integer === 1000000000000n && decimals))
        throw Error("Value exceeds the saved field range.");
      return String(integer) + (decimals ? "." + decimals : "");
    }
    if(input.dataset.mode==="arcade_script" &&
       (!/^-?\d+(?:\.\d{1,6})?$/.test(raw)||!Number.isFinite(Math.fround(Number(raw)))))
      throw Error("Enter a number with up to six decimal places.");
    if(input.dataset.gameType==="float" && /\.\d{7}/.test(raw))
      throw Error("Use up to six decimal places.");
    if(input.dataset.gameType==="float" && input.dataset.unit!=="percent" &&
       (!/^\d+(?:\.\d+)?$/.test(raw) || !Number.isFinite(Math.fround(Number(raw)))))
      throw Error("Enter a nonnegative distance within the saved float range.");
    if(input.dataset.gameType==="float" && input.dataset.unit==="percent" && (!/^\d+(?:\.\d+)?$/.test(raw) || Number(raw)>100))
      throw Error("Enter an accuracy from 0 to 100.");
    if (input.dataset.mode === "run_seconds") {
      if (!/^[0-9]+(?:\.[0-9]{1,3})?$/.test(raw)) throw new Error("Enter seconds with up to three decimals");
      return raw;
    }
    const value = Number(raw);
    if (!raw || !Number.isFinite(value)) throw new Error("Expected a finite number");
    return value;
  }
  if (type === "null") return null;
  throw new Error("Unsupported field type");
}

// Group records within the loaded tab. Pending changes stay keyed by save path.
function isPoolGroup(name){
  return ["Pool","Pool tables","Pool totals"].includes(name);
}

function sportGroup(name){
  if(isPoolGroup(name))return "Pool";
  return ["Basketball","Hoop totals","Shots"].includes(name)?"Basketball":name;
}

function renderBasketball(list,rows){
  $(".pagination").hidden=true;
  const shots=rows.filter(r=>r.editGroup==="Shots");
  const totals=rows.filter(r=>r.editGroup==="Hoop totals");
  const hoops=rows.filter(r=>r.editGroup==="Basketball");
  $("#fieldTotal").textContent=state.query?rows.length+" matching records":hoops.length+" hoops";
  const panel=document.createElement("div");
  panel.className="pool-panel basketball-panel";
  list.append(panel);
  function section(title,cls,records){
    if(!records.length)return;
    const box=document.createElement("section");
    box.className=cls;
    const heading=document.createElement("h3");
    heading.textContent=title;
    box.append(heading);
    panel.append(box);
    for(const row of records)for(const v of row.values)if(v.path)v.hoopGroup=row.editGroup;
    return box;
  }
  const shotBox=section("Shots","basketball-shots",shots);
  if(shotBox){
    const grid=document.createElement("div");
    grid.className="pool-counters";
    shotBox.append(grid);
    for(const row of shots)for(const v of row.values){
      const {control,input,item}=renderRecordControl(v,row.label);
      grid.append(control);
      if(!input)continue;
      input.id="shot-"+grid.childElementCount;
      control.querySelector("label").htmlFor=input.id;
      input.setAttribute("aria-label",row.label+" · "+v.label);
      bindPendingInput(input,item);
    }
  }
  const areaBox=section("Hoop totals","basketball-totals",totals);
  if(areaBox){
    const mismatch=totals.filter(r=>r.hoopMismatch).map(r=>r.label);
    const note=document.createElement("p");
    note.className=mismatch.length?"caution":"muted";
    note.textContent=(mismatch.length?"Counters differ from saved flags for "+mismatch.join(", ")+". ":"")+
      "Counters are independent of individual hoops. County assignments come from guides.";
    areaBox.append(note);
    renderGroupedTable(areaBox,totals,"Area");
  }
  const hoopBox=section("Individual hoops","basketball-hoops",hoops);
  if(hoopBox){
    const note=document.createElement("p");
    note.className="muted";
    note.textContent="Actual in save shows Scored. Found and Scored can change independently. Map history stays unchanged.";
    hoopBox.append(note);
    renderGroupedTable(hoopBox,hoops,"Hoop");
  }
}

function renderPool(list,rows){
  $(".pagination").hidden=true;
  const opponents=rows.filter(r=>r.editGroup==="Pool");
  const tables=rows.filter(r=>r.editGroup==="Pool tables");
  const totals=rows.filter(r=>r.editGroup==="Pool totals");
  $("#fieldTotal").textContent=state.query?rows.length+" matching records":opponents.length+" opponents · "+tables.length+" tables";
  function add(parent,tag,cls,text=""){
    const node=document.createElement(tag);
    node.className=cls;
    node.textContent=text;
    parent.append(node);
    return node;
  }
  const panel=add(list,"div","pool-panel");
  function section(name,cls){
    const box=add(panel,"section",cls);
    add(box,"h3","",name);
    return box;
  }
  let serial=0;
  function edit(parent,row,v,label){
    const {control,input,item}=renderRecordControl({...v,poolGroup:row.editGroup},row.label);
    parent.append(control);
    const caption=control.querySelector("label");
    caption.textContent=label||v.label;
    if(!input)return;
    input.id="pool-control-"+serial++;
    caption.htmlFor=input.id;
    input.setAttribute("aria-label",row.label+" · "+v.label);
    bindPendingInput(input,item);
  }
  if(totals.length){
    const box=section("Statistics","pool-stats");
    const fields=add(box,"div","pool-counters");
    for(const row of totals)for(const v of row.values)edit(fields,row,v);
    add(box,"small","muted","Opponents defeated can exceed seven. Totals, wins and completion flags are saved separately.");
  }
  if(opponents.length){
    const box=section("Opponents","pool-opponents");
    const header=add(box,"div","pool-line pool-head");
    for(const text of ["Venue","Opponent flag","Wins"])add(header,"span","",text);
    for(const row of opponents){
      const line=add(box,"div","pool-line");
      add(line,"span","",row.label);
      for(const v of row.values)if(v.label!=="Actual in save")edit(line,row,v);
    }
  }
  if(tables.length){
    const flags=tables.map(row=>row.values.find(v=>v.label==="Completed")?.value);
    const box=section("Tables","pool-tables");
    const status=add(box.firstChild,"small","",flags.every(x=>typeof x==="boolean")?
      flags.filter(Boolean).length+"/"+flags.length+" completed in save":"Some results unknown");
    if(state.query)status.append(" · filtered");
    const grid=add(box,"div","pool-checks");
    for(const row of tables)for(const v of row.values)if(v.label==="Completed")edit(grid,row,v,row.label);
  }
}

function editGroups(list, rows, menu) {
  const tab = state.selectedSubnav;
  const groups = new Map();
  function add(name, row) {
    if(tab==="sports")name=sportGroup(name);
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push(row);
  }
  const query = (state.query || "").trim().toLowerCase();
  const matches = row => [row.label, row.description, row.editGroup].join(" ").toLowerCase().includes(query);
  if (state.selectedDomain === "stats" && tab === "completion") {
    for (const row of rows) {
      if (!row.detailRows) add("Completion", row);
      else for (const child of row.detailRows.filter(matches)) add("Cards", child);
    }
  } else if (state.selectedDomain === "collections") {
    for (const row of rows) {
      if (row.detailRows) {
        for (const child of row.detailRows.filter(matches)) add(child.editGroup, child);
      } else if (tab === "waink-locations") add(row.scanGroup || row.description, row);
      else if (tab === "exploration") add(row.editGroup || "Map discoveries", row);
      else if (row.editGroup) add(row.editGroup, row);
    }
    if (!query && (menu?.length || tab === "collectible-cards")) add("Overview", null);
    if(tab==="collectible-cards"){
      const cards=rows.flatMap(r=>r.detailRows||[]).filter(matches);
      if(cards.length && groups.size>1)groups.set("All teams",cards);
    }
  } else if (state.selectedDomain === "story-recap") {
    return rows;
  } else if (state.selectedDomain === "activities" && tab === "shooting-ranges" && menu?.length) {
    add("Courses", null);
    for (const row of rows) add("Difficulty stats", row);
    for (const course of menu) if(course.access)add("Range access",course.access);
  } else if (state.selectedDomain === "activities" && tab === "top-fun-drones") {
    for (const row of rows) add("Routes", row);
    if (menu?.length) add("Venues", null);
    if(state.droneTotals && (!query || droneMatches(state.droneTotals,query)))add("Overall",state.droneTotals);
  } else if (rows.some(r => r.editGroup)) {
    if (tab === "racing" && menu?.length) add("Race totals", null);
    for (const row of rows) add(row.editGroup || "Other", row);
    if (tab === "sports" && menu?.length) add("Sports totals", null);
  }
  if (!groups.size) return rows;
  if(state.selectedDomain==="weapons"&&tab==="variants"&&(state.weaponShop||query)&&groups.size>1)groups.set("All",rows);
  const requested=tab==="sports"?sportGroup(state.editGroup):state.editGroup;
  const current = groups.has(requested) ? requested : tab==="variants"&&groups.has("All")?"All":groups.keys().next().value;
  if(state.selectedDomain==="weapons"&&tab==="variants")state.editGroup=current;
  if (groups.size > 1) {
    const nav = document.createElement("nav");
    nav.className = "edit-groups";
    nav.setAttribute("aria-label", "Edit table");
    for (const [name, items] of groups) {
      const button = document.createElement("button");
      button.className = "subnav-button";
      button.textContent = name;
      button.setAttribute("aria-pressed", String(name === current));
      if (items[0] && !(tab==="sports" && name==="Pool")) {
        const isTrackGroup=state.selectedDomain==="stats"&&tab==="completion"&&name==="Completion";
        const countRows=tab==="sports"&&name==="Basketball"?items.filter(r=>r.editGroup==="Basketball"):items;
        if(countRows.length){
          addMenuCount(button,isTrackGroup?items.filter(r=>r.track!=="overall").length:countRows.length);
          button.children[0].title=isTrackGroup?"Tracks below the overall percentage":name==="Basketball"?"Individual hoops":"Records in this table";
        }
      }
      button.addEventListener("click", () => {
        state.editGroup = name;
        list.scrollTop = list.scrollLeft = 0;
        renderFields();
        refreshApplyLabel();
      });
      nav.append(button);
    }
    list.append(nav);
    if(state.selectedDomain==="collections")globalThis.requestAnimationFrame?.(()=>{
      const active=nav.querySelector('[aria-pressed="true"]');
      if(!active||!nav.isConnected||nav.scrollWidth<=nav.clientWidth)return;
      const rail=nav.getBoundingClientRect(), selected=active.getBoundingClientRect();
      if(selected.right>rail.right)nav.scrollLeft+=selected.right-rail.right;
      else if(selected.left<rail.left)nav.scrollLeft+=selected.left-rail.left;
    });
  }
  const selected = groups.get(current);
  if(tab==="top-fun-drones" && state.droneTotals){
    const overall=state.droneTotals;
    const panel=document.createElement("div");
    panel.className="medal-summary drone-summary";
    const d=overall.evidence||{};
    const credit="credit" in d?d.credit:overall.credit;
    const saved="counter" in d?d.counter:overall.values.find(v=>v.label==="Route counter")?.value;
    for(const [label,value] of [["Map results",d.present===false?"No records":d.known?d.results+"/"+d.known:"Unknown"],
      ["Venue fees paid",d.listed?d.paid+"/"+d.listed:"Unknown"],
      ["Saved route counter",saved??"Unknown"],
      ["Completion credit",credit==null?"Unknown":credit+"%"]]){
      const cell=document.createElement("span");
      cell.append(label+" ");
      const amount=document.createElement("b");
      amount.textContent=value;
      cell.append(amount);
      panel.append(cell);
    }
    const note=document.createElement("small");
    note.className="muted";
    note.textContent=(d.missing?d.missing+" fee records missing. ":"")+"Route edits leave map results, fees and counters unchanged.";
    panel.append(note);
    list.append(panel);
    if(overall.differences.length){
      const message=document.createElement("p");
      message.className="caution";
      message.textContent=overall.differences.join(" · ");
      list.append(message);
    }
  }
  if(tab==="shooting-ranges" && current!=="Range access"){
    const messages=new Set([...rows,...(menu||[])].flatMap(r=>r.values.flatMap(v=>Object.values(v.blockedMedals||{}).flat())));
    if(messages.size){
      const notice=document.createElement("div");
      notice.className="caution range-medal-warning";
      notice.textContent="Medal totals disagree. Choices that would overwrite these counters are disabled.";
      for(const text of messages){
        const line=document.createElement("div");
        line.textContent=text;
        notice.append(line);
      }
      list.append(notice);
    }
  }
  if(tab==="sports")playSummary(list,current);
  if(current==="Gyms" && selected[0]?.membershipInfo){
    const info=selected[0].membershipInfo;
    const note=document.createElement("p");
    note.className=info.reason?"caution":"muted";
    note.textContent="Membership documents · "+(info.owned??"Unknown")+" / 8 · Purchase counter · "+(info.counter??"Unknown")+". "+
      (info.reason?info.reason+". Membership additions are disabled. ":
        info.owned<8?"Adding a membership raises the purchase counter by one and leaves challenges unchanged. ":"")+
      "Used records a visit only. Muscle Sands is free.";
    list.append(note);
    for(const gym of selected)for(const v of gym.values)if(v.label==="Used")v.gymVisit=true;
  }
  if(current==="Range access"){
    const note=document.createElement("p");
    note.className="muted";
    note.textContent="Actual in save counts unlocked difficulties. Each tick edits one access flag. Counters, scores, medals and rewards are separate. Verify access in-game.";
    list.append(note);
  }
  if (current === "Courses") {
    if(!query && menu[0]?.accessMismatch){
      const note=document.createElement("p");
      note.className="caution";
      note.textContent="The range counter differs from the six saved flags. Review Range access before editing.";
      list.append(note);
    }
    if (!query) renderGroupedTable(list, menu.slice(0, 1));
    renderRangeCourses(list, query ? menu : menu.slice(1));
    return [];
  }
  if (!selected[0]) return current === "Overview" && tab === "collectible-cards" ? rows : menu;
  return selected;
}

function renderRaceAccess(list){
  const rows=state.raceAccess||[];if(!rows.length)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const panel=add(list,"details","","race-access");
  add(panel,"summary",`Race access · ${rows.filter(r=>r.state==="Unlocked").length} / ${rows.length} unlocked`);
  panel.open=rows.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path))||!!state.query;
  add(panel,"p","Edit the shared saved access flags. Results, scores, medals and rewards are separate. Actual event access after editing is unverified. Additional story-linked entries require individual selection.","muted");
  const tools=add(panel,"div","","listing-tools");const unlock=add(tools,"button","Unlock missing standard access","secondary");unlock.type="button";
  const status=add(tools,"span","","muted");status.setAttribute("aria-live","polite");
  const entries=[];
  const missing=()=>entries.filter(e=>e.row.bulk&&e.row.state==="Locked"&&!e.input.disabled&&!e.input.checked&&!state.pending.has(pendingKey(e.row.control)));
  function update(){
    unlock.disabled=!missing().length;
    status.textContent=`${missing().length} standard access flags missing · ${entries.filter(e=>state.pending.has(pendingKey(e.row.control))).length} pending`;
  }
  const table=add(add(panel,"div","","phone-table-wrap"),"table","","phone-table");
  const head=add(add(table,"thead"),"tr");for(const text of ["Venue or challenge","Saved access","Unlocked"])add(head,"th",text).scope="col";
  const body=add(table,"tbody");
  for(const row of rows){
    const tr=add(body,"tr"),label=add(tr,"th",row.label);label.scope="row";
    if(!row.bulk)add(label,"small","Individual only · May be story-linked","muted race-access-note");
    add(tr,"td",row.state,row.state==="Unlocked"?"good":"muted");const cell=add(tr,"td");
    if(!row.control){add(cell,"span","Unverified","muted");continue;}
    const item=row.control,input=inputFor(item);input.setAttribute("aria-label","Unlocked · "+row.label);cell.append(input);bindPendingInput(input,item);
    input.disabled=[...state.pending.values()].some(p=>p.item.mode!==item.mode&&p.item.section===item.section&&p.item.path===item.path);
    const labelStatus=add(cell,"small","","muted race-access-note");
    const refresh=()=>{labelStatus.textContent=state.pending.has(pendingKey(item))?(input.checked?"Unlock pending":"Lock pending"):input.disabled?"Other pending edit":"Saved";update();};
    input.addEventListener("change",refresh);entries.push({row,input});refresh();
  }
  unlock.onclick=()=>{for(const {input} of missing()){input.checked=true;input.dispatchEvent(new Event("change",{bubbles:true}));}update();};update();
}

function renderRacing(list) {
  function add(parent, tag, cls, text) {
    const el = document.createElement(tag);
    el.className = cls;
    if (text != null) el.textContent = text;
    parent.append(el);
    return el;
  }
  const query = (state.query || '').trim().toLowerCase();
  const venues = state.menu.filter(r => (r.label+" "+r.description).toLowerCase().includes(query));
  const rows = state.fields.filter(r => r.values);
  const individual = rows.length > 0 && (state.raceView === "records" || !venues.length);
  const nav = add(list,"nav","edit-groups race-nav");
  nav.setAttribute("aria-label","Racing view");
  for (const [view,title,count] of [["venues","Venue totals",venues.length],["records","Individual races",rows.length]]) {
    const button = add(nav,"button","subnav-button",title);
    button.type = "button";
    button.disabled = !count;
    button.setAttribute("aria-pressed",String(view === (individual ? "records" : "venues")));
    addMenuCount(button,count);
    button.addEventListener("click", () => {
      state.raceView = view;
      list.scrollTop = 0;
      renderFields();
      refreshApplyLabel();
      list.querySelector?.('.race-nav [aria-pressed="true"]')?.focus({preventScroll:true});
    });
  }
  $(".pagination").hidden = true;
  $("#fieldTotal").textContent = query ? "Filtered" : (state.menuCount || state.menu.length)+" venues";
  if(state.raceTotals){
    const r=state.raceTotals;
    const panel=add(list,"div","medal-summary race-summary");
    const count=(n,max)=>n==null?"Unknown":n+"/"+max;
    for(const [label,value] of [["Venue wins",count(r.venues,r.capacity)],["Records with wins",count(r.records,r.total)],
        ["Saved win counter",r.counter??"Unknown"],["Completion credit",r.credit==null?"Unknown":r.credit+"%"]]){
      add(add(panel,"span","",label+" "),"b","",value);
    }
    if([r.venues,r.records,r.counter,r.credit].includes(null))
      add(panel,"small","caution","Some records could not be verified.");
    else if(r.records!==r.counter)
      add(panel,"small","caution","Saved counter differs from the individual races. No automatic correction.");
    else if(r.venues!==r.records)
      add(panel,"small","muted","Venue totals use the 40 in-game slots. The save tracks 41 individual race records.");
  }
  const history=(state.raceTotals?.history || []).filter(v=>("Racing history "+v.label).toLowerCase().includes(query));
  if(history.length){
    const group=add(list,"section","race-history");
    group.setAttribute("aria-label","Saved racing history");
    for(const entry of history){
      const label=add(group,"label","");
      add(label,"span","",entry.label);
      const item={...entry,recordName:"Racing history"};
      const input=inputFor(item);
      input.setAttribute("aria-label",entry.label);
      label.append(input);
      bindPendingInput(input,item);
    }
    add(group,"small","","Separate history counters. The first count has no confirmed target. These edits leave venues and individual results unchanged.");
  }
  if (!venues.length && !rows.length) {
    if(!history.length)add(list,"p","muted","No matching venues or races.");
    return;
  }
  if (individual) {
    const picker=add(list,"label","course-picker","Jump to course");
    const course=add(picker,"select","");
    course.setAttribute("aria-label","Jump to course");
    course.add(new Option("Browse race groups",""));
    const indexed=rows.filter(r=>r.courseCode).sort((a,b)=>a.courseCode.localeCompare(b.courseCode));
    for(const r of indexed)course.add(new Option(r.courseCode+" · "+r.label,r.courseCode));
    picker.hidden=!indexed.length;
    const table=add(list,"div","race-course-table");
    function renderCourse(){
      table.replaceChildren();
      const selected=course.value?rows.filter(r=>r.courseCode===course.value):editGroups(table,rows,[]);
      renderGroupedTable(table,selected.map(r=>({...r,photo:null,
        description:[r.description,r.courseCode&&"Course "+r.courseCode].filter(Boolean).join(" · ")})), "Race");
    }
    course.onchange=renderCourse;
    add(list,"p","muted","Series numbers identify save records. Entered and Completed are separate counters. Editing a race leaves venue totals unchanged.");
    renderCourse();
    return;
  }
  add(nav,"span","muted","Venue totals and individual races are edited separately.");
  const layout = add(list,"div","race-layout");
  const grid = add(layout,"div","race-grid");
  const order = ["Unique races entered","Unique races won","Cash won","Total races entered","Races won","Races lost"];
  const labels = ["Unique entries","Unique wins","Cash won","Total entries","Wins","Losses"];
  const tiles = ["Hit 'n' Run VC","Animal Crackers","Gellhorn International Raceway",
                 "Boone Speedway","Ambrosia Raceway Park","Thrillbilly Mud Club"];
  for (const venue of venues) {
    const index = tiles.indexOf(venue.label);
    const card = add(grid,"section","race-card");
    card.setAttribute("aria-label",venue.label);
    const thumb = add(card,"div","race-photo");
    thumb.setAttribute("aria-hidden","true");
    if (index >= 0) {
      // Clip the six 414 x 232 regions of the supplied 2631 x 1478 menu.
      const x = [23,466,908][index%3], y = index<3 ? 235 : 493;
      thumb.setAttribute("style",`background-position:${100*x/(2631-414)}% ${100*y/(1478-232)}%`);
    }
    const header = add(card,"div","race-title");
    const [count,...routes] = (venue.description || "").split(" · ");
    const capacity = /^(\d+) races$/.exec(count)?.[1];
    if (capacity) add(header,"span","",count);
    add(header,"h3","",venue.label);
    add(header,"div","race-routes",routes.filter(t=>!t.startsWith("Saved ")).join(" · "));
    const extra=add(card,"details","race-extra");
    const summary=add(extra,"summary","","More counters");
    const counters=add(extra,"div","race-counter-grid");
    if(venue.completedCounter){
      const field={...venue.completedCounter,raceVenue:venue.label,raceUnsigned:true};
      const {control,input,item}=renderRecordControl(field,venue.label);
      counters.append(control);
      const comparison=add(extra,"small","race-comparison");
      const linked=rows.filter(r=>r.raceVenue===venue.label).map(r=>r.values.find(v=>v.label==="Completed"));
      const canCompare=capacity && String(linked.length)===capacity && linked.every(v=>v?.path);
      input.setAttribute("aria-label",venue.label+" · Races completed");
      bindPendingInput(input,item);
      const sync=()=>{
        const pending=state.pending.get(pendingKey(item));
        comparison.textContent="Independent of individual races.";
        if(canCompare){
          const staged=linked.map(v=>state.pending.get(pendingKey(v)));
          if(!pending?.error && !staged.some(x=>x?.error)){
            const total=linked.reduce((sum,v,i)=>sum+BigInt(staged[i]?.value??v.value),0n);
            const differs=total!==BigInt(pending?.value??field.value);
            comparison.dataset.different=String(differs);
            comparison.textContent=linked.length+" individual races total "+total+". "+(differs?"Counters differ and stay separate.":"Counters match.");
          }else comparison.textContent="Fix the invalid values to compare totals.";
        }
        summary.textContent="More counters · Completed "+field.value+(pending?" → "+(pending.error?"Invalid":pending.value):"")+
          (venue.results?" · Saved results":"");
      };
      input.addEventListener("input",sync);
      input.addEventListener("change",sync);
      sync();
    }else add(counters,"small","caution","Races completed · Unknown");
    for(const counter of venue.extraCounters||[]){
      if(!counter.path){
        add(counters,"small","caution",counter.label+" · Unknown");
        continue;
      }
      const {control,input,item}=renderRecordControl({...counter,raceVenue:venue.label,raceUnsigned:true},venue.label);
      input.setAttribute("aria-label",venue.label+" · "+counter.label);
      counters.append(control);
      bindPendingInput(input,item);
    }
    const stats = add(card,"div","race-stats");
    const readings=[],limits=[];
    const totalsNote=add(header,"small","race-warning");
    totalsNote.setAttribute("role","status");
    const reviewTotals=()=>{
      const read=i=>readings[i]?.()??null;
      const entries=read(0), victories=read(1), total=read(3), wins=read(4), losses=read(5);
      const notes=limits.filter(Boolean);
      if(entries!==null&&victories!==null&&victories>entries)notes.push("Unique wins exceed unique entries.");
      if(total!==null&&wins!==null&&losses!==null&&total!==wins+losses)
        notes.push("Wins + losses total "+(wins+losses)+" against "+total+" entries.");
      totalsNote.hidden=!notes.length;
      totalsNote.textContent=notes.join(" ");
    };
    for (const [i,name] of order.entries()) {
      const field = venue.values.find(v=>v.label===name);
      const cell = add(stats,"div","race-stat");
      const label = add(cell,"label","",labels[i]);
      if (!field) { add(cell,"output","","Unknown"); continue; }
      const {control,input,item} = renderRecordControl({...field,raceVenue:venue.label,raceUnsigned:true},venue.label);
      control.querySelector?.("label")?.remove();
      cell.append(control);
      if (input) {
        input.id = "race-"+state.menu.indexOf(venue)+"-"+i;
        label.htmlFor = input.id;
        input.setAttribute("aria-label",venue.label+" · "+name);
        bindPendingInput(input,item);
        const preview=add(cell,"small","race-delta");
        readings[i]=()=>{
          const staged=state.pending.get(pendingKey(item));
          const value=staged?.value??field.value;
          return !staged?.error&&/^\d+$/.test(String(value))?BigInt(value):null;
        };
        const refresh=()=>{
          const staged=state.pending.get(pendingKey(item));
          if(capacity&&i<2){
            const value=readings[i]();
            const excess=value!==null&&value>BigInt(capacity);
            limits[i]=excess?labels[i]+" · "+value+(staged?" pending":" saved")+" / "+capacity+" races.":"";
            cell.className=excess?"race-stat race-excess":"race-stat";
            label.title=limits[i];
          }
          reviewTotals();
          preview.hidden=!staged;
          preview.textContent=staged ? (staged.error ? "Invalid value" :
            formattedStat(item.unit,item.value)+" → "+formattedStat(item.unit,staged.value)) : "";
        };
        input.addEventListener("input",refresh);
        input.addEventListener("change",refresh);
        refresh();
      }
      if (capacity && i<2 && input) add(control,"span","race-max","/ "+capacity);
    }
    card.append(extra);
    if(venue.results){
      const {state:poolState,records}=venue.results;
      const block=add(extra,"section","race-milestones");
      add(block,"strong","","Saved results");
      if(poolState!=="present"){
        add(block,"p","muted",poolState==="absent"?"No result list in this save.":"Results could not be verified.");
      }else if(!records.length){
        add(block,"p","muted","No results recorded.");
      }else{
        add(block,"p","muted","Read only · One race can have several records. A finish and a DNF can both be saved.");
        const grid=add(block,"div","race-result-grid");
        for(const row of records){
          const item=add(grid,"div","race-result");
          add(item,"span","","Record "+row.index);
          if(row.state!=="verified")add(item,"small","caution","Unverified");
          else for(const place of row.places)add(item,"b",place==="DNF"?"caution":"",place);
        }
      }
      const best=venue.vcBest;
      if(best?.state==="available"&&best.records.length){
        const list=add(block,"div","race-best");
        add(list,"strong","","Best finishes");
        add(list,"small","muted","These positions have no verified link to specific races.");
        for(const row of best.records)add(list,"span","","Result "+row.index+" · "+(row.state==="verified"?row.place:"Unknown"));
      }else if(best&&best.state!=="available")add(block,"small","caution","Best finishes unavailable.");
    }
  }
}

function activityChanges(tab) {
  const drones = tab==="top-fun-drones";
  const mode = tab==="racing-challenges" ? "race_medal" : "range_medal";
  let count=0, finishes=0, best=0;
  for (const {item,value,error} of state.pending.values()) {
    if (error || (drones ? !item.droneRoute : item.mode!==mode)) continue;
    const from = String(item.value), to = String(value);
    const goal = drones ? "3" : "4";
    finishes += Number(to!=="0")-Number(from!=="0");
    best += Number(to===goal)-Number(from===goal);
    count++;
  }
  if (!count) return "";
  const signed=n=>n>0?"+"+n:String(n);
  const edits=count+(count===1?" edit":" edits");
  return "Pending · "+edits+" · "+(drones
    ? "Flown "+signed(finishes)+" · Par beaten "+signed(best)+" · Route edits leave counters, fees and map results unchanged."
    : "Gold "+signed(best)+(mode==="race_medal" ? " · Counter and credit stay unchanged. Review linked rewards on Apply." : " · Includes both ranges. Credit and award flags stay unchanged."));
}

function medalSummary(list,tab,totals) {
  const {gold,total,unknown,counter,credit}=totals;
  const races=tab==="racing-challenges";
  const panel=document.createElement("div");
  panel.className="medal-summary";
  const mismatch=!unknown && Number.isInteger(counter) && gold!==counter;
  const figures=[["Saved gold counter",counter??"Unknown"],
    ["Completion credit",Number.isFinite(credit)?String(credit)+"%":"Unknown"]];
  if(!races)figures.unshift(["Both ranges",unknown?gold+" verified gold · "+unknown+" unknown":gold+"/"+total+" gold"]);
  for(const [label,value] of figures){
    const metric=document.createElement("span");
    const number=document.createElement("b");
    number.textContent=value;
    metric.append(label+" ",number);
    panel.append(metric);
  }
  if(mismatch || unknown || counter==null || credit==null){
    const warning=document.createElement("small");
    warning.className="caution";
    warning.textContent=mismatch?"Saved counter differs from the medals. No automatic correction.":"Some records could not be verified.";
    panel.append(warning);
  }
  list.append(panel);
  if(!races){
    globalThis.rangeCheatPanel?.(list,totals);
    globalThis.showRangeHistory?.(list);
  }
}

function refreshActivityChanges() {
  const line=$("#activityChanges");
  if (!line?.dataset?.tab) return;
  line.textContent=activityChanges(line.dataset.tab);
  line.hidden=!line.textContent;
}

function playSummary(list,group){
  const key=({"Hoop totals":"Basketball","Shots":"Basketball","Pool tables":"Pool","Pool totals":"Pool"})[group]||group;
  const r=state.playTotals?.[key];
  if(!r)return;
  const label={Games:"Games started","Mini golf":"Courses completed",Pool:"Opponent flags",Basketball:"Hoops scored"}[key];
  const fraction=n=>n==null?"Unknown":n+"/"+r.size;
  const values=[[label,fraction(r.count)]];
  if(r.extra)values.push(["Completed",fraction(r.extra.completed)],["Unlocked",fraction(r.extra.access)]);
  values.push(["Saved counter",r.counter??"Unknown"],["Checklist target",r.threshold],
    ["Completion credit",r.credit==null?"Unknown":r.credit+"%"]);
  const panel=document.createElement("div");
  panel.className="medal-summary play-summary";
  for(const [name,value] of values){
    const cell=document.createElement("span");
    const amount=document.createElement("b");
    amount.textContent=value;
    cell.append(name+" ",amount);
    panel.append(cell);
  }
  const note=document.createElement("small");
  const unavailable=values.some(([,value])=>value==="Unknown");
  const early=r.credit===100&&r.count!=null&&r.count<r.threshold;
  note.className=unavailable||early?"caution":"muted";
  note.textContent=unavailable?"Some records could not be verified.":early?
    "Full credit is saved with fewer individual results than the target. No automatic changes.":
    "Whole activity in the working copy. Results, counters and credit are separate.";
  panel.append(note);
  list.append(panel);
  if(key==="Mini golf" && r.control){
    const {control,input,item}=renderRecordControl({...r.control},key);
    if(input){
      input.id="golf-course-counter";
      input.setAttribute("aria-label","Mini golf · Course counter");
      control.querySelector("label").htmlFor=input.id;
      control.classList.add("golf-counter");
      input.title="Changes the saved counter only. Course results and completion credit stay unchanged.";
      bindPendingInput(input,item);
      panel.insertBefore(control,note);
    }
  }
  for(const [i,row] of (r.history||[]).entries()){
    const bar=document.createElement("section");
    bar.className="cabinet-totals sport-history";
    bar.setAttribute("aria-label",key+" history · "+row.label);
    const heading=document.createElement("strong");
    heading.textContent=key==="Mini golf"?row.label:"All hoops";
    bar.append(heading);
    for(const [j,value] of row.values.entries()){
      const {control,input,item}=renderRecordControl({...value},row.label);
      bar.append(control);
      if(!input)continue;
      input.id="sport-history-"+i+"-"+j;
      control.querySelector("label").htmlFor=input.id;
      input.setAttribute("aria-label",row.label+" · "+value.label);
      if(value.hint)input.title=value.hint;
      bindPendingInput(input,item);
    }
    list.append(bar);
  }
  if(key!=="Games"||!r.controls)return;
  const strip=document.createElement("section");
  strip.className="cabinet-totals";
  strip.setAttribute("aria-label","All cabinets");
  const heading=document.createElement("strong");
  heading.textContent="All cabinets";
  const sum=document.createElement("small");
  sum.textContent="Individual times combined · "+(r.combined==null?"Unknown":formattedStat("ms",r.combined));
  const differs=[];
  for(const [index,v] of r.controls.entries()){
    const {control,input,item}=renderRecordControl({...v,trialTime:v.unit==="ms"},"All cabinets");
    strip.append(control);
    if(!input)continue;
    input.id="cabinet-total-"+index;
    input.setAttribute("aria-label","All cabinets · "+v.label);
    control.querySelector("label").htmlFor=input.id;
    bindPendingInput(input,item);
    const expected=[r.count==null?null:r.count>0,r.extra.completed==null?null:r.extra.completed>0,r.count,r.extra.completed,r.combined][index];
    if(expected!=null&&String(expected)!==String(v.value))differs.push(v.label);
  }
  const caption=document.createElement("div");
  caption.append(heading,sum);
  const guidance=document.createElement("small");
  guidance.textContent="Shared totals are saved separately. Editing a game leaves these five fields unchanged.";
  caption.append(guidance);
  strip.prepend(caption);
  if(differs.length){
    const note=document.createElement("small");
    note.className="caution";
    note.textContent="Differs from individual games · "+differs.join(", ")+". These values are saved separately.";
    strip.append(note);
  }
  list.append(strip);
  const panels=document.createElement("div");
  panels.className="arcade-scripts";
  arcadeScriptPanel(panels,"Cabinet scores",r.scores,"Saved cabinet order. Leaderboard locations are unknown. A score can exist with the level unlock flag off.");
  for(const [name,hint] of [
    ["Puzzle world","Position and heading apply only to the puzzle game. Flag bits and unknown values are experimental."],
    ["Puzzle slots","Existing array positions only. Slot names and the meaning of −1 are unverified."],
    ["Twin-stick shooter","Arcade weapon slots are separate from personal inventory. IDs and flag bits are experimental."]
  ])arcadeScriptPanel(panels,name,r.worlds?.filter(v=>v.scriptGroup===name),hint);
  if(panels.childElementCount)list.append(panels);
}

function arcadeScriptPanel(list,name,entries,help){
  if(!entries?.length)return;
  const query=$("#fieldSearch").value.trim().toLowerCase();
  if(query)entries=entries.filter(v=>(name+" "+v.label).toLowerCase().includes(query));
  if(!entries.length)return;
  const scores=document.createElement("details");
  scores.open=!!query;
  scores.className="cabinet-data "+(name==="Cabinet scores"?"cabinet-scores":"arcade-world");
  const title=document.createElement("summary");
  const hint=document.createElement("p");
  hint.className="muted";
  hint.textContent=help;
  const grid=document.createElement("div");
  grid.className="arcade-fields";
  scores.append(title,hint,grid);
  list.append(scores);
  for(const [index,v] of entries.entries()){
    const {control,input,item}=renderRecordControl({...v},name);
    grid.append(control);
    input.id="cabinet-"+name.replaceAll(" ","-")+"-"+index;
    input.setAttribute("aria-label",name+" · "+v.label);
    control.querySelector("label").htmlFor=input.id;
    bindPendingInput(input,item);
    if(state.pending.has(pendingKey(item)))scores.open=true;
  }
  const syncScores=()=>{
    const n=entries.filter(v=>state.pending.has(pendingKey(v))).length;
    const count=query?(entries.length===1?"1 match":entries.length+" matches"):
      name==="Cabinet scores"?entries.filter(v=>v.type==="integer").length+" saved scores":entries.length+" fields · Experimental";
    title.textContent=name+" · "+count+(n?" · "+n+" pending":"");
  };
  syncScores();
  grid.addEventListener("input",syncScores);
  grid.addEventListener("change",syncScores);
}

function renderGamePanels(list,games=state.fields,golf=false){
  const add=(parent,tag,cls,text="")=>{
    const el=document.createElement(tag);
    el.className=cls;el.textContent=text;parent.append(el);return el;
  };
  $(".pagination").hidden=true;
  $("#fieldTotal").textContent=games.length+" "+(golf?"course":"game")+(games.length===1?"":"s");
  if(!games.length){
    const hits=list.querySelectorAll(".arcade-scripts input").length;
    if(hits)$("#fieldTotal").textContent=hits+(hits===1?" arcade field":" arcade fields");
    else if(list.querySelector(".extra-weapon"))$("#fieldTotal").textContent="Weapon history";
    else add(list,"p","muted","No matching arcade games.");
    return;
  }
  const challenge=games[0]?.editGroup==="Golf challenges";
  add(list,"p","muted",challenge?"Course and full challenge flags are independent. Holes follow saved slot order. Longest drive and raw best times use unverified units. Zero is shown as saved.":
    golf?"Round totals and individual holes are independent. Zero is shown as saved. Hole numbering follows the 18 stored slots.":
    "Unlocked changes only the access flag. Started and Completed are separate. Cabinet scores and checklist credit stay unchanged.");
  const grid=add(list,"div",golf?"arcade-grid":"arcade-grid cabinets");
  const access=[];
  const marquees={
    "Tenebrae Lux":["beyond","Door to Beyond entered","Door to Beyond"],
    "Street Trash III Dezombifier (survivor)":["survivor","Highest level","Highest level"],
    "Time Jackers Rewind":["rewind","Chronos collected","Chronos"],
    "Bang for Your Buck":["buck","Average accuracy","Accuracy"]
  };
  for(const [index,game] of games.entries()){
    const card=add(grid,"article","arcade-game");
    const head=add(card,"header","");
    const marquee=!golf&&marquees[game.label];
    if(marquee){
      const [art,field,caption]=marquee;
      card.classList.add("cabinet",art);
      const saved=game.values.find(v=>v.label===field)?.value;
      const score=typeof saved==="boolean"?(saved?"Yes":"No"):
        saved==null||saved==="Unknown"?"Unknown":String(saved)+(field==="Average accuracy"?"%":"");
      add(head,"h3","",game.label.replace(" (survivor)",""));
      add(head,"small","cabinet-score",caption+"  ·  "+score);
    }else add(head,"h3","",game.label);
    const done=game.values.find(v=>v.label==="Completed")?.value;
    add(head,"span",done===true?"good":"muted",done===true?"Completed in save":done===false?"Incomplete in save":"Completion unknown");
    const base=add(card,"div","arcade-fields");
    const more=add(card,"details","");
    const heading=golf?"Course stats":"Game stats";
    const summary=add(more,"summary","",heading);
    summary.setAttribute("aria-label",game.label+" · "+heading);
    const extra=add(more,"div","arcade-fields");
    const sections=new Map();
    const search=$("#fieldSearch").value.trim().toLowerCase();
    function cabinetSection(group){
      if(sections.has(group))return sections.get(group);
      const details=add(card,"details","cabinet-section");
      if(group.startsWith("Unmapped"))details.classList.add("unmapped-flags");
      const caption=add(details,"summary","");
      const grid=add(details,"div","arcade-fields");
      const names=game.values.filter(x=>x.cabinetGroup===group);
      const facts=names.filter(x=>x.type==="boolean");
      const allFlags=facts.length===names.length;
      const hint=group.includes("Identifiers")?"Raw numeric references. Only use IDs verified for this game.":
        group==="Credits seen"?"Numbers identify saved credits. The order they appear in the game is unverified.":
        group==="Puzzles solved"?"These are puzzle results. A solved flag alone does not confirm a reward.":
        group.startsWith("Run and card")?"Stored slot order. Card names, bit meanings and the meaning of −1 are unverified. Edit on a spare copy.":
        group.includes("Unverified")?"One yes/no flag for this game. No per-run flags or link to a numeric score have been verified.":
        names.some(x=>x.qualifierId)?"These flags have no verified in-game names or order. The ID identifies the saved flag.":
        group.includes("Time held")?"The game’s unit for held duration is unverified.":"";
      if(hint)grid.before(Object.assign(document.createElement("small"),{textContent:hint,className:"muted"}));
      if(allFlags)grid.classList.add("cabinet-flags");
      const refresh=()=>{
        const pending=names.filter(x=>x.path&&state.pending.has(pendingKey(x))).length;
        caption.textContent=group+" · "+(allFlags?facts.filter(x=>x.value).length+"/"+names.length+" saved":names.length)
          +(pending?" · "+pending+" pending":"");
      };
      grid.addEventListener("input",refresh);
      grid.addEventListener("change",refresh);
      refresh();
      if(search&&[group,...names.map(x=>x.label)].some(t=>t.toLowerCase().includes(search)))details.open=true;
      sections.set(group,grid);
      return grid;
    }
    const ordered=Array.from(game.values.entries());
    if(!golf){
      ordered.sort(([,a],[,b])=>Number(b.label==="Unlocked")-Number(a.label==="Unlocked") ||
        Number(!!a.qualifierId)-Number(!!b.qualifierId));
      const credits=ordered.filter(([,v])=>v.cabinetGroup==="Credits seen");
      credits.sort(([,a],[,b])=>a.label.localeCompare(b.label,"en",{numeric:true}));
      let n=0;
      for(const [i,[,v]] of ordered.entries())if(v.cabinetGroup==="Credits seen")ordered[i]=credits[n++];
    }
    for(const [i,v] of ordered){
      if(v.label==="Actual in save")continue;
      const common=["Started","Completed","Unlocked","Play time","Full challenge","Best score"].includes(v.label);
      const {control,input,item}=renderRecordControl({...v,trialTime:v.unit==="ms"},game.label);
      const destination=v.cabinetGroup?cabinetSection(v.cabinetGroup):common?base:extra;
      if(v.qualifierId)add(control.querySelector("label"),"code","",v.qualifierId);
      destination.append(control);
      if(!input)continue;
      input.id="arcade-"+index+"-"+i;
      if(!golf&&item.mode==="arcade_access")access.push({item,input});
      control.querySelector("label").htmlFor=input.id;
      input.setAttribute("aria-label",game.label+" · "+v.label);
      if(v.unit==="ms")input.title="HH:MM:SS.mmm or whole milliseconds";
      if(v.unit==="ms" && String(v.value)==="0")
        add(control,"small","muted","Zero time recorded.");
      bindPendingInput(input,item);
      if(!common && (state.pending.has(pendingKey(item)) || (search&&v.label.toLowerCase().includes(search))))
        destination.parentElement.open=true;
    }
    more.hidden=!extra.childElementCount;
    if(game.holes){
      const holes=add(card,"details","golf-holes");
      if(challenge)holes.classList.add("challenge-holes");
      const title=add(holes,"summary","");
      title.setAttribute("aria-label",game.label+" · Individual holes");
      const fields=add(holes,"div","golf-scorecard");
      const sticky=add(fields,"div","score-sticky");
      add(sticky,"strong","",game.label);
      const header=add(sticky,"div","score-row score-head");
      add(header,"b","","Hole");
      for(const v of game.holes[0]||[])add(header,"span","",v.label.split(" · ").at(-1));
      for(const [n,pair] of game.holes.entries()){
        const row=add(fields,"div","score-row");
        add(row,"b","",String(n+1).padStart(2,"0"));
        for(const [j,v] of pair.entries()){
          const {control,input,item}=renderRecordControl({...v},game.label);
          row.append(control);
          if(!input)continue;
          input.id="golf-"+index+"-"+n+"-"+j;
          control.querySelector("label").htmlFor=input.id;
          input.setAttribute("aria-label",game.label+" · "+v.label);
          bindPendingInput(input,item);
          if(state.pending.has(pendingKey(item)))holes.open=true;
        }
      }
      const refresh=()=>{
        const n=game.holes.flat().filter(v=>v.path && state.pending.has(pendingKey(v))).length;
        title.textContent="Individual holes · "+game.holes.length+(n?" · "+n+" pending":"");
      };
      fields.addEventListener("input",refresh);
      refresh();
    }
    const badge=()=>{
      const count=[...extra.querySelectorAll("input[data-path]")].filter(el=>
        state.pending.has(pendingKey({path:el.dataset.path,section:state.selectedSection,mode:el.dataset.mode}))).length;
      summary.textContent=heading+" · "+extra.childElementCount+(count?" · "+count+" pending":"");
    };
    extra.addEventListener("input",badge);
    extra.addEventListener("change",badge);
    badge();
  }
  if(golf)return;
  const nav=document.createElement("section");
  nav.className="cabinet-nav";
  nav.setAttribute("aria-label","Arcade shortcuts");
  list.prepend(nav);
  const links=add(nav,"div","cabinet-links");
  for(const card of grid.children){
    const heading=card.querySelector("h3");
    const link=add(links,"button","secondary",heading.textContent);
    link.type="button";
    link.onclick=()=>{
      heading.tabIndex=-1;
      heading.focus({preventScroll:true});
      card.scrollIntoView({block:"start"});
    };
  }
  const preview=add(nav,"div","cabinet-preview");
  const status=add(preview,"span","muted");
  status.setAttribute("aria-live","polite");
  const unlock=add(preview,"button","secondary",games.length===4?"Unlock all games":"Unlock visible games");
  unlock.type="button";
  const ready=()=>access.filter(({item,input})=>!input.disabled&&!item.value&&!state.pending.has(pendingKey(item)));
  function update(){
    const available=ready();
    const pending=access.filter(({item})=>state.pending.has(pendingKey(item))).length;
    status.textContent=available.length+" to unlock · "+(games.length-available.length)+" skipped"+(pending?" ("+pending+" pending)":"");
    unlock.disabled=!available.length;
    unlock.title=available.map(({item})=>item.recordName).join(", ");
  }
  unlock.onclick=()=>{
    for(const {input} of ready())input.click();
    update();
  };
  grid.addEventListener("change",update);
  update();
}

function droneMatches(record,query){
  return [record.label,record.description,...record.values.map(v=>v.label)].join(" ").toLowerCase().includes(query);
}

function renderFavorites(list){
  const add=(parent,tag,cls,text="")=>{
    const node=document.createElement(tag);
    node.className=cls;
    node.textContent=text;
    parent.append(node);
    return node;
  };
  $(".pagination").hidden=state.total<=state.limit;
  $("#fieldTotal").textContent=state.total+" favorites";
  add(list,"p","muted","Choose a favorite seen in a save to set its ID and matching label together. Times and kills stay editable separately. Favorites do not grant ownership.");
  const filters=add(list,"div","drive-filters");
  function filterChoice(label,choices){
    const s=add(filters,"select","secondary");
    s.setAttribute("aria-label",label);
    s.add(new Option(label,""));
    choices.forEach(v=>s.add(new Option(v,v)));
    return s;
  }
  const group=filterChoice("All categories",new Set(state.fields.map(r=>r.favoriteGroup)));
  const owner=filterChoice("All players",["Total","Lucia","Jason"]);
  const scope=filterChoice("All favorites",["Set in save","Unset in save","Pending edits"]);
  const count=add(filters,"span","muted");
  count.setAttribute("role","status");
  const table=add(list,"div","favorite-list");
  const rows=state.fields.map((r,index)=>{
    const row=add(table,"section","favorite-row");
    const title=add(row,"div","favorite-title");
    const name=r.label+" · "+r.favoriteOwner;
    add(title,"strong","",name);
    add(title,"small","muted","Saved · "+r.favoriteName);
    const picture=add(title,"div","favorite-picture");
    const choice=add(row,"div","favorite-choice");
    const pick=add(choice,"select","secondary");
    pick.setAttribute("aria-label",name+" · Favorite");
    pick.add(new Option("Custom or unidentified",""));
    pick.options[0].disabled=true;
    const options=r.favoriteChoices||[];
    const ids=r.values.filter(v=>["favoriteid","favoritelabel"].includes(v.favoriteField));
    const metrics=add(row,"div","favorite-metrics");
    const advanced=add(choice,"details","favorite-details");
    add(advanced,"summary","","Edit identifiers");
    const inputs=new Map();
    for(const [i,v] of r.values.entries()){
      const {control,input,item}=renderRecordControl({...v},name);
      if(ids.includes(v))item.favoriteRow=r;
      (ids.includes(v)?advanced:metrics).append(control);
      if(!input)continue;
      input.id="favorite-"+index+"-"+i;
      input.setAttribute("aria-label",name+" · "+v.label);
      control.querySelector("label").htmlFor=input.id;
      bindPendingInput(input,item);
      inputs.set(v.favoriteField,input);
      if(ids.includes(v)&&v.path===state.reviewTarget?.path)advanced.open=true;
    }
    if(!ids.length){choice.hidden=true;return {r,row};}
    const choices=[...options];
    if(ids.some(v=>String(v.value)==="0") && ids.every(v=>String(v.value)==="0"))
      choices.unshift({name:"Unset in save",fields:Object.fromEntries(ids.map(v=>[v.favoriteField,"0"]))});
    choices.forEach((v,i)=>pick.add(new Option(v.name,String(i))));
    pick.disabled=!options.length || ids.some(v=>!inputs.has(v.favoriteField));
    const reset=add(choice,"button","secondary","Reset choice");
    reset.type="button";
    function refresh(){
      const match=choices.findIndex(opt=>ids.every(v=>opt.fields[v.favoriteField]===inputs.get(v.favoriteField)?.value));
      pick.value=match<0?"":String(match);
      const option=choices[match];
      if(picture.dataset.choice!==pick.value){
        picture.dataset.choice=pick.value;
        picture.replaceChildren();
        if(option?.photo)photoTile(picture,{label:option.name,description:name,photo:option.photo});
      }
      reset.hidden=!ids.some(v=>state.pending.has(pendingKey(v)));
    }
    function stage(fields){
      for(const v of ids){
        const input=inputs.get(v.favoriteField);
        if(!input)continue;
        input.value=String(fields?.[v.favoriteField]??v.value);
        input.dispatchEvent(new Event("input",{bubbles:true}));
      }
      refresh();
    }
    pick.onchange=()=>{if(pick.value!=="")stage(choices[Number(pick.value)].fields);};
    reset.onclick=()=>{stage();pick.focus();};
    advanced.addEventListener("input",refresh);
    refresh();
    return {r,row};
  });
  function filter(){
    let visible=0;
    for(const {r,row} of rows){
      const pending=r.values.some(v=>state.pending.has(pendingKey(v)));
      row.classList.toggle("has-edits",pending);
      row.hidden=Boolean((group.value&&group.value!==r.favoriteGroup)||(owner.value&&owner.value!==r.favoriteOwner)||
        (scope.value==="Pending edits"&&!pending&&!row.contains(document.activeElement))||
        (scope.value==="Set in save"&&r.favoriteName==="Unset")||(scope.value==="Unset in save"&&r.favoriteName!=="Unset"));
      if(!row.hidden)visible++;
    }
    count.textContent=visible+" of "+rows.length+" favorites";
  }
  filters.onchange=filter;
  table.addEventListener("input",filter);
  table.addEventListener("focusout",()=>setTimeout(filter,0));
  filter();
}

function renderConsumption(list){
  const query=state.query.trim().toLowerCase();
  const history=state.consumptionHistory.filter(r=>[r.description,r.label,...r.values.map(v=>v.label)].join(" ").toLowerCase().includes(query));
  const records=[...state.fields.filter(r=>r.description==="Totals"),...history,...state.fields.filter(r=>r.description!=="Totals")];
  const add=(parent,tag,cls,text="")=>{
    const node=document.createElement(tag);
    node.className=cls;
    node.textContent=text;
    parent.append(node);
    return node;
  };
  $(".pagination").hidden=state.total<=state.limit;
  $("#fieldTotal").textContent=(state.total+history.length)+" records";
  const guide=add(list,"div","drive-guide");
  add(guide,"span","muted","Shared and Total follow Lucia + Jason when the saved counts agree. Edit the total to override. Raw times have no confirmed unit.");
  if(state.query)add(guide,"button","secondary","Clear search").onclick=clearRecordFilter;
  const filters=add(list,"div","drive-filters");
  function select(name,choices){
    const el=add(filters,"select","secondary");
    el.setAttribute("aria-label",name);
    choices.forEach(([text,value])=>el.add(new Option(text,value)));
    return el;
  }
  const categories=[...new Set(records.map(r=>r.description))];
  const type=select("Consumption category",[["All categories",""],...categories.map(c=>[c,c])]);
  const scope=select("Consumption filter",[["All records",""],["Non-zero in save","saved"],["Pending edits","pending"]]);
  const count=add(filters,"span","muted");
  count.setAttribute("role","status");
  const table=add(list,"div","consumption-list");
  const rows=records.map((r,index)=>{
    const row=add(table,"section","consumption-row");
    if(r.historyGroup)row.classList.add("usage-history");
    if(r.values.some(v=>v.consumptionHistory && v.gameType==="int64"))row.classList.add("health-times");
    const title=add(row,"div","consumption-title");
    add(title,"strong","",r.label);
    add(title,"small","muted",row.classList.contains("health-times")?"Time in this state · raw":r.description);
    const order=["Lucia","Jason","Total"];
    const values=r.historyGroup?[...r.values].sort((a,b)=>order.indexOf(a.label)-order.indexOf(b.label)):r.values;
    for(const [i,v] of values.entries()){
      const name=r.description+" · "+r.label;
      const {control,input,item}=renderRecordControl({...v},name);
      row.append(control);
      if(!input)continue;
      input.id="consumption-"+index+"-"+i;
      input.setAttribute("aria-label",name+" · "+v.label);
      control.querySelector("label").htmlFor=input.id;
      bindPendingInput(input,item);
    }
    const [total,...owners]=[r.historyGroup?"Total":"Shared","Lucia","Jason"].map(label=>r.values.find(v=>v.label===label));
    if(total?.path && owners.every(v=>v?.path)){
      const note=add(title,"small","consumption-total");
      note.setAttribute("aria-live","polite");
      const reset=add(title,"button","secondary","Reset total");
      reset.type="button";
      reset.title="Remove the override. Linked counts will follow Lucia + Jason again.";
      reset.onclick=()=>{
        const input=row.querySelector("#consumption-"+index+"-"+values.indexOf(total));
        if(!input)return;
        input.value=String(total.value);
        input.dispatchEvent(new Event("input",{bubbles:true}));
        input.dispatchEvent(new Event("change",{bubbles:true}));
        input.focus();
      };
      function refresh(){
        const dirty=[total,...owners].some(v=>state.pending.has(pendingKey(v)));
        reset.hidden=!state.pending.has(pendingKey(total));
        note.textContent=dirty?projectedShared(total,owners,"After Apply · "):"";
        note.hidden=!note.textContent;
      }
      row.addEventListener("input",refresh);
      row.addEventListener("change",refresh);
      refresh();
    }
    const saved=r.values.some(v=>/^-?\d+$/.test(String(v.value))&&BigInt(v.value)!==0n);
    return {row,r,saved};
  });
  function filter(){
    let shown=0;
    for(const {row,r,saved} of rows){
      const pending=r.values.some(v=>v.path&&state.pending.has(pendingKey(v)));
      row.hidden=!!((type.value&&type.value!==r.description)||(scope.value==="saved"&&!saved)||
        (scope.value==="pending"&&!pending&&!row.contains(document.activeElement)));
      if(!row.hidden)shown++;
    }
    count.textContent=shown+" of "+rows.length+" records";
  }
  type.onchange=scope.onchange=()=>{filter();requestAnimationFrame(filter);};
  table.addEventListener("focusout",()=>{if(scope.value==="pending")setTimeout(filter,0);});
  filter();
}


function renderShopFilters(list) {
  if (!state.shopCategories?.length) return;
  const filter = document.createElement("div");
  filter.className = "shop-filter";
  const label = document.createElement("label");
  label.htmlFor = "shopCategory";
  label.textContent = "Category";
  const select = document.createElement("select");
  select.id = "shopCategory";
  select.append(new Option("All categories", ""));
  for (const category of state.shopCategories) select.append(new Option(category, category));
  select.value = state.shopCategory;
  select.onchange = () => {
    state.shopCategory = select.value;
    state.offset = 0;
    const loading = loadFields();
    const request = fieldRequest;
    loading.then(()=>{if (request===fieldRequest) $("#shopCategory")?.focus({preventScroll:true});});
  };
  const note = document.createElement("small");
  note.className = "muted";
  note.textContent = "Visits and robberies are saved separately. A dash means no verified counter.";
  filter.append(label, select, note);
  list.append(filter);
}

function renderVisitPlanner(list){
  const data=state.visitLocations;if(!data)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const bar=add(list,"section","","visit-plan-launch");
  add(bar,"strong","Shop visit planner");
  if(data.problem){add(bar,"small",data.problem,"muted");return;}
  const rows=data.rows;
  const visited=rows.filter(r=>r.value>0).length,unknown=rows.filter(r=>!r.control).length;
  add(bar,"span",`${visited} / ${rows.length} locations visited${unknown?` · ${unknown} unknown`:""}`,"muted");
  const launch=add(bar,"button","Plan visits","secondary");launch.type="button";
  launch.onclick=()=>{
    const revision=state.revision,selected=new Set();let offset=0;
    const dialog=add(document.body,"dialog","","visit-plan-dialog");dialog.setAttribute("aria-label","Shop visit planner");
    add(dialog,"h2","Shop visit planner");
    add(dialog,"p",`${rows.length} shop visit locations include shops and robberies. Mark unvisited locations as visited once or edit individual counts. Visits are independent of robberies, map flags and purchases.`,"muted");
    const filters=add(dialog,"div","","visit-plan-filters");
    const search=add(filters,"input");search.type="search";search.placeholder="Find a location";search.setAttribute("aria-label","Find a visit location");
    const category=add(filters,"select");category.setAttribute("aria-label","Visit category");category.add(new Option("All categories",""));
    for(const name of [...new Set(rows.map(r=>r.category))].sort())category.add(new Option(name,name));
    const status=add(filters,"select");status.setAttribute("aria-label","Visit status");
    for(const [v,n] of [["all","All locations"],["unvisited","Saved unvisited"],["visited","Saved visited"],["pending","Pending visits"],["selected","Selected locations"]])status.add(new Option(n,v));
    const tools=add(dialog,"div","","visit-plan-tools");
    function button(parent,label,fn){const b=add(parent,"button",label,"secondary");b.type="button";b.onclick=fn;return b;}
    const selectMatching=button(tools,"Select matching unvisited",()=>choose(matching()));
    const selectAll=button(tools,"Select all unvisited",()=>choose(rows));
    const clear=button(tools,"Clear selection",()=>{selected.clear();draw();});
    const summary=add(dialog,"p","","visit-plan-summary");summary.setAttribute("aria-live","polite");
    const table=add(add(dialog,"div","","visit-plan-scroll"),"table","","visit-plan-table");
    const head=add(add(table,"thead"),"tr");for(const h of ["Select","Location","Saved visits","Visit count"])add(head,"th",h).scope="col";
    const body=add(table,"tbody");const nav=add(dialog,"div","","visit-plan-tools");
    const prev=button(nav,"Previous",()=>{offset-=25;draw();});const pageCount=add(nav,"span","","muted");const next=button(nav,"Next",()=>{offset+=25;draw();});
    const actions=add(dialog,"div","","visit-plan-actions");
    button(actions,"Close",()=>dialog.close());
    const stage=button(actions,"Mark selected visited",()=>{
      if(state.revision!==revision||state.applying||state.historyBusy){summary.textContent="The working save changed. Close the planner and reload.";return;}
      for(const r of rows.filter(r=>selected.has(r.id)&&eligible(r))){
        const item=r.control;state.pending.set(pendingKey(item),{item,value:1,expected:item.expected,description:"Mark visited once",origin:{area:"stats",tab:"shops-venues"}});
      }
      dialog.close();refreshApplyButton();
    });
    const eligible=r=>r.control&&r.value===0&&!state.pending.has(pendingKey(r.control));
    const pending=r=>r.control&&state.pending.has(pendingKey(r.control));
    const matching=()=>rows.filter(r=>(!category.value||r.category===category.value)&&[r.name,r.category,r.route].join(" ").toLowerCase().includes(search.value.trim().toLowerCase())&&
      (status.value==="all"||status.value==="unvisited"&&r.value===0||status.value==="visited"&&r.value>0||status.value==="pending"&&pending(r)||status.value==="selected"&&selected.has(r.id)));
    function choose(scope){for(const r of scope)if(eligible(r))selected.add(r.id);draw();}
    function sync(){
      const chosen=rows.filter(r=>selected.has(r.id)&&eligible(r)).length;
      const drafts=rows.filter(pending).length;
      summary.textContent=`${visited} visited in save · ${rows.filter(r=>r.value===0).length} unvisited${unknown?` · ${unknown} unknown`:""} · ${drafts} pending · ${chosen} selected to mark visited`;
      selectMatching.disabled=!matching().some(r=>eligible(r)&&!selected.has(r.id));
      selectAll.disabled=!rows.some(r=>eligible(r)&&!selected.has(r.id));clear.disabled=!selected.size;stage.disabled=!chosen;
    }
    function draw(){
      const shown=matching();offset=Math.min(Math.max(0,offset),Math.max(0,Math.floor((shown.length-1)/25)*25));
      body.replaceChildren();
      for(const r of shown.slice(offset,offset+25)){
        const tr=add(body,"tr"),pick=add(add(tr,"td"),"input");pick.type="checkbox";pick.checked=selected.has(r.id);pick.disabled=!eligible(r);pick.setAttribute("aria-label","Select "+r.name);pick.onchange=()=>{if(pick.checked)selected.add(r.id);else selected.delete(r.id);sync();};
        const label=add(tr,"td");add(label,"strong",r.name);add(label,"small",r.category+" · "+r.route,"muted");
        add(tr,"td",r.value==null?"Unknown":String(r.value),r.value>0?"good":"muted");
        const cell=add(tr,"td");
        if(r.control){const input=inputFor(r.control);input.setAttribute("aria-label",r.name+" · Visits");cell.append(input);bindPendingInput(input,r.control);input.addEventListener("input",()=>{if(pending(r))selected.delete(r.id);pick.checked=selected.has(r.id);pick.disabled=!eligible(r);sync();});}
        else add(cell,"span","Unavailable","muted");
      }
      pageCount.textContent=shown.length?`${offset+1}–${Math.min(offset+25,shown.length)} of ${shown.length}`:"No matching locations";
      prev.disabled=offset===0;next.disabled=offset+25>=shown.length;sync();
    }
    search.oninput=category.onchange=status.onchange=()=>{offset=0;draw();};
    dialog.onclose=()=>{dialog.remove();renderFields();refreshApplyButton();};
    dialog.showModal();draw();
  };
}

function renderGymExercises(list) {
  if (state.gymActivity?.length) {
    const section = document.createElement("section");
    section.className = "gym-exercise-records gym-activity-records";
    const heading = document.createElement("h3");
    heading.textContent = "Gym activity";
    heading.id = "gymActivityHeading";
    section.setAttribute("aria-labelledby", heading.id);
    section.append(heading);
    renderGroupedTable(section, state.gymActivity, "Record");
    list.append(section);
  }
  const views = [["bests", "Bests and uses", state.gymExercises], ["times", "Exercise time", state.gymExerciseTimes]]
    .filter(([, , records])=>records?.length);
  if (!views.length) return;
  const section = document.createElement("section");
  section.className = "gym-exercise-records";
  const heading = document.createElement("h3");
  heading.id = "gymExerciseHeading";
  heading.textContent = "Exercise records";
  section.setAttribute("aria-labelledby", heading.id);
  section.append(heading);
  const nav = document.createElement("div");
  nav.className = "edit-groups";
  nav.setAttribute("role", "group");
  nav.setAttribute("aria-label", "Exercise records view");
  const content = document.createElement("div");
  const target = state.reviewTarget?.path;
  let selected = views.find(([, , rows])=>target && rows.some(row=>row.values.some(field=>field.path===target)))?.[0]
    || views.find(([id])=>id===state.gymExerciseView)?.[0] || views[0][0];
  const buttons = new Map();
  function draw() {
    content.replaceChildren();
    renderGroupedTable(content, views.find(([id])=>id===selected)[2], "Exercise");
    for (const [id, button] of buttons) button.setAttribute("aria-pressed", String(id===selected));
  }
  if (views.length>1) {
    for (const [id, label] of views) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "subnav-button";
      button.textContent = label;
      button.onclick = () => {
        state.gymExerciseView = selected = id;
        draw();
      };
      buttons.set(id, button);
      nav.append(button);
    }
    section.append(nav);
  }
  section.append(content);
  list.append(section);
  draw();
}

function renderCounterSection(list, rows, title, openKey, noteText="Total, Jason and Lucia are separate saved counters. A dash means the counter could not be verified.") {
  if (!rows?.length) return;
  const details = document.createElement("details");
  details.className = "respray-records";
  const summary = document.createElement("summary");
  const name = document.createElement("strong");
  name.textContent = title;
  const count = document.createElement("small");
  count.className = "muted";
  const fields = rows.flatMap(row=>row.values);
  const pendingCount = () => fields.filter(field=>state.pending.has(pendingKey(field))).length;
  const refresh = () => {
    const pending = pendingCount();
    count.textContent = (rows.length === 1 ? "1 saved category" : `${rows.length} saved categories`) + (pending ? ` · ${pending} pending` : "");
  };
  summary.append(name, count);
  details.append(summary);
  let built = false;
  function build() {
    if (built) return;
    built = true;
    const panel = document.createElement("div");
    panel.className = "respray-panel";
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = noteText;
    panel.append(note);
    renderGroupedTable(panel, rows, "Saved category");
    panel.addEventListener("input", refresh);
    panel.addEventListener("change", refresh);
    details.append(panel);
  }
  refresh();
  if (state.query || state[openKey] || pendingCount() || fields.some(field=>field.path===state.reviewTarget?.path)) {
    details.open = true;
    build();
  }
  details.addEventListener("toggle", () => {
    if (!state.query && details.isConnected) state[openKey] = details.open;
    if (details.open) build();
  });
  list.append(details);
}

function renderDrivingHistory(list) {
  const add=(parent,tag,cls,text="")=>{
    const node=document.createElement(tag);
    node.className=cls;
    node.textContent=text;
    parent.append(node);
    return node;
  };
  $(".pagination").hidden=true;
  const terms=(state.query||"").toLowerCase().split(/\s+/).filter(Boolean);
  const resprays=(state.resprays||[]).filter(row=>{
    const text=["resprays",row.label,row.description,...row.values.map(v=>v.label)].join(" ").toLowerCase();
    return terms.every(term=>text.includes(term));
  });
  $("#fieldTotal").textContent=state.total+" driving records"+(terms.length&&resprays.length?" · "+resprays.length+" respray "+(resprays.length===1?"category":"categories"):"");
  const maneuvers=(state.drivingStunts||[]).filter(row=>{
    const text=["Driving stunts",row.label,row.description,...row.values.map(v=>v.label)].join(" ").toLowerCase();
    return terms.every(term=>text.includes(term));
  });
  if(maneuvers.length && terms.length)$("#fieldTotal").textContent+=" · "+maneuvers.length+" driving stunts";
  renderCounterSection(list,maneuvers,"Driving stunts","drivingStuntsOpen",
    "These records cover all vehicles. Times and distances show saved values. Units are unconfirmed.");
  renderCounterSection(list, resprays, "Resprays", "respraysOpen");
  const bar=add(list,"div","drive-guide");
  if(state.fields.length)add(bar,"span","muted","Sort by saved values. Open a model to edit its history. Manage parked cars in Garage.");
  if(state.query){
    const reset=add(bar,"button","secondary","Clear filter");
    reset.type="button";
    reset.onclick=clearRecordFilter;
  }
  if(!state.fields.length && !resprays.length && !maneuvers.length)add(list,"p","muted","No matching vehicles, stunts or resprays.");
  if(!state.fields.length)return;
  const filters=add(list,"div","drive-filters");
  const variant=add(filters,"select","secondary");
  variant.setAttribute("aria-label","Vehicle variant");
  variant.add(new Option("All variants",""));
  for(const name of [...new Set(state.fields.map(r=>r.description))].sort())
    variant.add(new Option(name,name));
  const scope=add(filters,"select","secondary");
  scope.setAttribute("aria-label","Driving record filter");
  for(const [text,value] of [["All records",""],["Non-zero in save","nonzero"],["Owned now flag","owned"],["Driving time recorded","driven"],["Pending edits","pending"]])
    scope.add(new Option(text,value));
  const result=add(filters,"span","muted");
  result.setAttribute("role","status");
  const sort=add(filters,"select","secondary");
  sort.setAttribute("aria-label","Sort driving records");
  for(const [text,key] of [["Model name",""],["Most travel time","Travel time"],["Most driving · Jason","Jason · Driving time"],
    ["Most driving · Lucia","Lucia · Driving time"],["Longest distance","Distance"],["Fastest speed","Fastest speed"],["Most modifications","Modifications"]]){
    sort.add(new Option(text,key));
  }
  filters.insertBefore(sort,result);
  const cards=[];
  sort.onchange=()=>{
    const score=entry=>entry.scores.get(sort.value)??-1n;
    const sorted=cards.slice().sort((a,b)=>score(a)>score(b)?-1:score(a)<score(b)?1:a.index-b.index);
    for(const entry of sorted){
      entry.metric(sort.value);
      list.append(entry.details);
    }
  };
  function filter(){
    let shown=0;
    for(const entry of cards){
      const visible=(!variant.value||variant.value===entry.variant) &&
        (!scope.value||(scope.value==="pending"?entry.pending()>0:entry[scope.value]));
      entry.details.hidden=!visible;
      if(visible)shown++;
    }
    result.textContent=shown+" of "+cards.length+" records";
  }
  variant.onchange=scope.onchange=filter;
  for(const [index,record] of state.fields.entries()){
    const name=record.label+" · "+record.description;
    const details=add(list,"details","drive-card");
    const summary=add(details,"summary","drive-heading");
    if(record.photo)photoTile(summary,record);
    const title=add(summary,"span","drive-model");
    add(title,"strong","",record.label);
    add(title,"span","drive-variant",record.description);
    const status=add(title,"small","muted");
    const scores=new Map(record.values.filter(v=>v.path).map(v=>[v.label,
      v.type==="integer"?BigInt(v.value):v.value]));
    const owned=scores.get("Owned now")===true;
    const driven=["Jason · Driving time","Lucia · Driving time","Travel time"].some(k=>scores.get(k)>0n);
    const stat=add(summary,"span","drive-time");
    function metric(key){
      const v=record.values.find(v=>v.label===(key||"Travel time"));
      stat.textContent=v?.path?formattedStat(v.unit,v.value):"—";
      let small=title.querySelector(".drive-preview");
      if(!small)small=add(title,"small","drive-preview");
      small.textContent=key?key+" · "+stat.textContent:"";
      small.hidden=!key;
      stat.title=(key||"Travel time")+" · Saved"+(v?.unit==="ms"?" · HH:MM:SS.mmm":"");
    }
    metric("");
    const pending=()=>record.values.filter(v=>v.path&&state.pending.has(pendingKey(v))).length;
    const nonzero=record.values.some(v=>v.path && (v.type==="boolean"?v.value===true:
      v.type==="integer"?BigInt(v.value)!==0n:v.type==="number"&&v.value!==0));
    cards.push({details,variant:record.description,nonzero,pending,owned,driven,scores,index,metric});
    function refresh(){
      const count=pending();
      status.textContent=record.values.filter(v=>v.path).length+" fields"+(owned?" · Owned now":"")+(count?" · "+count+" pending":"");
      status.classList.toggle("good",!!count);
    }
    let built=false;
    function build(){
      if(built)return;
      built=true;
      const panel=add(details,"div","drive-panel");
      const sections=new Map();
      for(const [i,v] of record.values.entries()){
        if(!sections.has(v.drivingGroup)){
          const section=add(panel,"section","drive-section");
          add(section,"h4","",v.drivingGroup);
          if(v.drivingGroup==="Performance")add(section,"small","muted","Raw values · units unverified");
          sections.set(v.drivingGroup,section);
        }
        const {control,input,item}=renderRecordControl({...v},name);
        sections.get(v.drivingGroup).append(control);
        if(!input)continue;
        input.id="driving-"+index+"-"+i;
        input.setAttribute("aria-label",name+" · "+v.label);
        control.querySelector("label").htmlFor=input.id;
        if(v.unit==="ms")input.title="HH:MM:SS.mmm or whole milliseconds";
        bindPendingInput(input,item);
      }
      panel.addEventListener("input",refresh);
      panel.addEventListener("change",refresh);
      panel.addEventListener("focusout",()=>setTimeout(()=>{
        if(scope.value==="pending"&&!details.contains(document.activeElement))filter();
      },0));
    }
    refresh();
    details.ontoggle=()=>{if(details.open)build();};
    if(pending() || state.fields.length===1 || record.label.toLowerCase()===state.query?.toLowerCase()
       || record.values.some(v=>v.path===state.reviewTarget?.path && v.path)){
      build();
      details.open=true;
    }
  }
  filter();
}

function savedOperation(parent,title,hint,fields,slots=[],scope="gang"){
  const panel=document.createElement("details");
  panel.className="operation-record";
  const caption=document.createElement("summary");
  caption.textContent=title;
  const note=document.createElement("p");
  note.className="muted";note.textContent=hint;
  const grid=document.createElement("div");
  grid.className="partner-summary-grid";
  panel.append(caption,note,grid);
  function add(parent,field,name){
    if(!field)return;
    const c=renderRecordControl({...field,operationScope:scope},name);
    if(c.input){
      const label=name+" · "+field.label;
      c.input.setAttribute("aria-label",label);
      bindPendingInput(c.input,c.item);
      if(state.pending.has(pendingKey(c.item))||state.reviewTarget?.path===field.path)panel.open=true;
    }
    parent.append(c.control);
  }
  for(const f of fields)add(grid,f,title);
  if(slots.length){
    const help=document.createElement("small");
    help.textContent="Slot IDs are saved numbers. Zero means empty. Apply a nonzero item before marking it taken. To replace a taken item, clear Taken and apply first.";
    panel.append(help);
    const rows=document.createElement("div");rows.className="operation-slots";
    for(const slot of slots){
      const line=document.createElement("div");
      const heading=document.createElement("strong");
      const name="Slot "+slot.slot;
      heading.textContent=name+(slot.name?" · "+slot.name:"");
      line.append(heading);
      add(line,slot.item,title+" · "+name);
      add(line,slot.takenControl,title+" · "+name);
      rows.append(line);
    }
    panel.append(rows);
  }
  if(state.query && (scope==="robbery" || [title,...fields.map(f=>f.label)].join(" ").toLowerCase().includes(state.query.toLowerCase())))panel.open=true;
  parent.append(panel);
}

function renderGangTotals(list, header) {
  const panel = document.createElement("section");
  panel.className = "gang-summary";
  const title = document.createElement("h3");
  title.textContent = header.label + " · Saved totals";
  const grid = document.createElement("div");
  grid.className = "gang-summary-grid";
  for (const item of [...header.gangTotals, ...header.values]) {
    item.gangSummary = true;
    const {control, input} = renderRecordControl(item, header.label);
    if (input) {
      input.setAttribute("aria-label", header.label + " · " + item.label);
      bindPendingInput(input, item);
    }
    grid.append(control);
  }
  const hint = document.createElement("p");
  hint.className = "muted";
  hint.textContent = "Edits here also adjust All gangs by the same amount. Cleared affects checklist progress. Individual hideouts stay unchanged.";
  panel.append(title, grid, hint);
  if(header.extraTotals?.length)savedOperation(panel,"All gangs · Overall totals",
    "These values span all nine groups. Review linked changes before editing the same total separately.",header.extraTotals);
  if(header.partnerTotals?.length){
    const partner=document.createElement("details");
    partner.className="partner-summary";
    const caption=document.createElement("summary");
    caption.textContent="With partner · All gangs";
    const info=document.createElement("p");
    info.className="muted";
    info.textContent="Shared across all nine groups. These counters track partner runs separately.";
    const counters=document.createElement("div");
    counters.className="partner-summary-grid";
    for(const [i,entry] of header.partnerTotals.entries()){
      const {control,input,item}=renderRecordControl({...entry,partnerSummary:true},"With partner · All gangs");
      if(input){
        input.id="partner-total-"+i;
        input.setAttribute("aria-label","With partner · "+entry.label);
        control.querySelector("label").htmlFor=input.id;
        bindPendingInput(input,item);
        if(state.pending.has(pendingKey(item))||state.reviewTarget?.path===item.path)partner.open=true;
      }
      counters.append(control);
    }
    partner.append(caption,info,counters);
    panel.append(partner);
  }
  if(header.stiltHouse){
    const r=header.stiltHouse;
    savedOperation(panel,r.label+" · Extra save record",r.description,r.values,r.slotRecords);
  }
  const sites = document.createElement("h3");
  sites.textContent = "Hideouts";
  list.append(panel, sites);
}

function renderStudiedCounters(list) {
  const fields=(state.studiedCounters||[]).filter(f=>
    f.studiedDomain===state.selectedDomain && f.studiedTab===state.selectedSubnav);
  if(!fields.length)return;
  const panel=document.createElement("section");
  panel.className="studied-panel";
  const info=document.createElement("div");
  const title=document.createElement("strong");
  title.textContent="Saved discovery counters";
  const note=document.createElement("small");
  note.textContent="Changing a count won’t add or remove individual discoveries.";
  info.append(title,note);
  panel.append(info);
  const others=[];
  for(const field of fields){
    const label=document.createElement("label");
    const name=document.createElement("span");
    name.textContent=field.label;
    label.append(name);
    if(field.readOnly || !field.path){
      label.append("Unavailable");
    }else{
      const input=inputFor(field);
      input.setAttribute("aria-label",field.label+" · Saved counter");
      label.append(input);
      bindPendingInput(input,field);
    }
    if(!field.studiedChoice || field.studiedChoice===state.selectedTertiary)panel.append(label);
    else others.push(label);
  }
  if(others.length){
    const details=document.createElement("details");
    const summary=document.createElement("summary");
    summary.textContent=(panel.children.length===1?"Show category counters":"Other categories")+" · "+others.length;
    const grid=document.createElement("div");
    grid.append(...others);
    details.append(summary,grid);
    details.open=others.some(label=>{
      const input=label.querySelector("input");
      return input && (state.reviewTarget?.path===input.dataset.path ||
        fields.some(f=>f.path===input.dataset.path && state.pending.has(pendingKey(f))));
    });
    panel.append(details);
  }
  list.append(panel);
}

function renderAdditionalStats(list){
  const search=(state.query||"").trim().toLowerCase();
  let total=0;
  for(const [index,group] of (state.additionalStats||[]).entries()){
    const values=group.values.filter(v=>[group.label,v.recordName,v.label,group.description,v.options?.[v.value],v.options?.[state.pending.get(pendingKey(v))?.value]].join(" ").toLowerCase().includes(search));
    if(!values.length)continue;
    const add=(parent,tag,text="",cls="")=>{
      const el=document.createElement(tag);
      if(text)el.textContent=text;
      if(cls)el.className=cls;
      parent.append(el);
      return el;
    };
    const box=add(list,"details","","extra-stats");
    const header=add(box,"summary");
    add(header,"strong",group.label);
    const count=add(header,"span");
    const water=group.values.some(v=>v.statName==="timefullyinwater");
    if(water)add(box,"p","Water timers use the save’s raw units. Each timer is independent. The partial and full times can differ from the total when added together.","muted");
    else if(group.description)add(box,"p",group.description,"muted");
    const grid=add(box,"div","","extra-stats-grid");
    const rows=[];
    for(const [i,v] of values.entries()){
      const cell=add(grid,"div","","extra-stat-cell");
      const name=[...new Set([v.recordName,v.label].filter(x=>x&&x!==group.label))].join(" · ")||v.label;
      const title=add(cell,"label",name);
      const unit=v.unit==="money"||v.unit==="dollars"?"$":v.unit==="ms"?"Time":water&&v.gameType==="int64"?"Raw time":v.unit;
      if(unit)add(title,"small"," "+unit);
      if(v.readOnly||!v.path){
        add(cell,"span",v.displayValue??v.value??"Unavailable","muted");
      }else{
        const input=inputFor(v);
        title.htmlFor=input.id="extra-stat-"+index+"-"+i;
        input.setAttribute("aria-label",group.label+" · "+name);
        cell.append(input);
        bindPendingInput(input,v);
        const undo=add(cell,"button","Restore "+(v.options?.[v.value]??formattedStat(v.unit,v.value)),"secondary extra-restore");
        undo.type="button";
        undo.setAttribute("aria-label","Restore "+group.label+" · "+name);
        const revert=()=>{
          input.value=v.options?String(v.value):formattedStat(v.unit,v.value);
          input.dispatchEvent(new Event("input",{bubbles:true}));
          if(v.options)input.dispatchEvent(new Event("change",{bubbles:true}));
        };
        undo.onclick=()=>{revert();input.focus();};
        rows.push({cell,v,input,undo,revert});
      }
      if(v.hint)add(cell,"small",v.hint,"muted");
      if(v.lureInventory){
        const inventory=add(cell,"div","","lure-inventory-status");
        for(const [who,title] of [["lucia","Lucia"],["jason","Jason"]]){
          const number=v.lureInventory[who];
          const status=add(inventory,"small",title+" · "+inventoryPresence(number));
          status.dataset.present=String(number==null?"unknown":number>0);
        }
      }
    }
    const restore=add(box,"button","Restore visible values","secondary");
    restore.type="button";
    restore.setAttribute("aria-label","Restore visible values · "+group.label);
    const refresh=()=>{
      let n=0;
      for(const {cell,v,undo} of rows){
        const dirty=state.pending.has(pendingKey(v));
        undo.hidden=!dirty;
        cell.classList.toggle("changed",dirty);
        if(dirty)n++;
      }
      count.textContent=values.length+(values.length===1?" field":" fields")+(n?" · "+n+" pending":"");
      restore.hidden=!n;
    };
    restore.onclick=()=>{
      for(const {v,revert} of rows)if(state.pending.has(pendingKey(v)))revert();
      refresh();
    };
    box.addEventListener("input",refresh);
    box.addEventListener("change",refresh);
    refresh();
    box.open=group.label==="Fish caught by lure"||!!search||!restore.hidden||rows.some(({v})=>v.path===state.reviewTarget?.path);
    total+=values.length;
  }
  return total;
}

function renderDeathShortcut(list){
  const query=(state.query||"").trim();
  if(query && !/\b(?:death\w*|died|drown\w*|suicid\w*)\b/i.test(query))return;
  const tab=state.domains.find(domain=>domain.id==="stats")?.subnav?.find(item=>item.id==="combat");
  if(!tab)return;
  const link=document.createElement("button");
  link.type="button";
  link.className="secondary stats-death-shortcut";
  link.textContent="Edit deaths by cause";
  link.setAttribute("aria-label",link.textContent);
  link.onclick=()=>{
    selectSubnav(tab,query);
    state.editGroup="Deaths";
  };
  list.append(link);
}

function renderProgressionStats(list){
  const rows=state.fields.filter(r=>r.progressionTarget!=null);
  $(".pagination").hidden=true;
  $("#fieldTotal").textContent=rows.length+(state.query?" matching counters":" counters");
  $("#pageInfo").textContent=rows.length?rows.length+" counters":"0 results";
  const add=(parent,tag,text="",className="")=>{
    const node=document.createElement(tag);node.textContent=text;node.className=className;parent.append(node);return node;
  };
  const canonical=path=>String(path||"").replace(/\/(\d+)(?=\/|$)/g,(_,n)=>"/"+String(BigInt(n)));
  const physical=item=>canonical(item.sourcePath||item.path);
  const otherPending=item=>[...state.pending].some(([key,edit])=>
    key!==pendingKey(item)&&physical(item)===physical(edit.item));
  const pending=item=>state.pending.has(pendingKey(item))||otherPending(item);
  const display=(item,value)=>item.unit==="money"&&/^\d+$/.test(String(value))?"$"+formattedStat(item.unit,value):formattedStat(item.unit,value);
  const suggestion=(row,item)=>String(BigInt(item.value)>BigInt(row.progressionTarget)?item.value:row.progressionTarget);
  const eligible=row=>{
    const item=row.values[0];
    return item.path&&!item.readOnly&&!pending(item)&&/^\d+$/.test(String(item.value));
  };
  const panel=add(list,"section","","progression-stats-panel");
  const bar=add(panel,"header");
  add(bar,"h2","Progression counters");
  const auto=add(bar,"button","Auto-set visible","secondary");
  auto.setAttribute("aria-haspopup","dialog");
  const restore=add(bar,"button","Restore visible drafts","secondary");
  add(panel,"p","Saved gameplay totals and their requirement targets. Challenge totals also update matching tracker scores. Individual results stay separate. Fenced proceeds leave your sales history and cash balance unchanged.","muted");
  const summary=add(panel,"strong","","progression-stats-summary");
  summary.setAttribute("aria-live","polite");
  const scroll=add(panel,"div","","progression-stats-table");
  const table=add(scroll,"table","","editor-table");
  const head=add(add(table,"thead"),"tr");
  for(const label of ["Counter","Saved value","Target","New value","Requirement"])add(head,"th",label);
  const body=add(table,"tbody");
  const inputs=[];
  function refresh(){
    const available=rows.filter(r=>r.values[0].path&&!r.values[0].readOnly);
    const reached=available.filter(r=>BigInt(r.values[0].value)>=BigInt(r.progressionTarget)).length;
    const drafts=available.filter(r=>state.pending.has(pendingKey(r.values[0]))).length;
    summary.textContent=rows.length+" records · "+available.length+" editable · "+reached+" targets reached"+(drafts?" · "+drafts+" pending":"");
    auto.disabled=!rows.some(eligible);
    restore.disabled=!drafts;
    for(const entry of inputs){
      entry.button.disabled=otherPending(entry.item)||BigInt(entry.item.value)>=BigInt(entry.row.progressionTarget)&&
        !state.pending.has(pendingKey(entry.item));
    }
  }
  for(const row of rows){
    const item=row.values[0],tr=add(body,"tr"),label=add(tr,"td",row.label);
    add(label,"small",row.description,"muted");
    add(tr,"td",display(item,item.value));
    add(tr,"td",display(item,row.progressionTarget));
    const edit=add(tr,"td");
    if(item.readOnly||!item.path){
      add(edit,"small",item.hint||"Record unavailable","muted");
    }else{
      if(item.unit==="ms")item.trialTime=true;
      const input=inputFor(item);
      input.setAttribute("aria-label",row.label+" · Counter");
      edit.append(input);
      bindPendingInput(input,item);
      const button=add(edit,"button","Use target","secondary");
      button.setAttribute("aria-label","Use target for "+row.label);
      button.onclick=()=>{
        input.value=formattedStat(item.unit,suggestion(row,item));
        input.dispatchEvent(new Event("input",{bubbles:true}));
      };
      if(otherPending(item)){
        input.disabled=true;
        add(edit,"small","This saved field has a pending edit on another screen.","muted");
      }
      inputs.push({item,input,row,button});
      input.addEventListener("input",refresh);
      input.addEventListener("change",refresh);
    }
    const goals=add(tr,"td");
    for(const [amount,name] of row.progressionGoals)add(goals,"small",name+" · "+display(item,amount));
  }
  if(!rows.length)add(panel,"p","No matching progression counters.","muted");
  restore.onclick=()=>{
    for(const {item} of inputs)state.pending.delete(pendingKey(item));
    renderFields();refreshApplyButton();
  };
  auto.onclick=()=>openProgressionStatsPreview(rows,auto,{add,display,suggestion,eligible,pending});
  refresh();
}

function openProgressionStatsPreview(rows,opener,{add,display,suggestion,eligible,pending}){
  const revision=state.revision,session=state.session;
  const dialog=add(document.body,"dialog","","progression progression-stats-preview");
  dialog.setAttribute("aria-label","Auto-set progression counters");
  add(dialog,"h2","Auto-set visible counters");
  add(dialog,"p","Suggestions preserve higher saved values. Edit any proposed value or deselect a record before adding the changes.","muted");
  const status=add(dialog,"strong");status.setAttribute("aria-live","polite");
  const area=add(dialog,"div","","pg-rows"),preview=add(area,"table");
  const heading=add(add(preview,"thead"),"tr");
  for(const label of ["Select","Counter","Saved value","Proposed value"])add(heading,"th",label);
  const content=add(preview,"tbody");
  const footer=add(dialog,"footer");
  const cancel=add(footer,"button","Cancel","secondary");
  const stage=add(footer,"button","Add to changes (0)","primary");
  const proposed=[];
  function parse(entry){
    const value=parseInput(entry.input);
    const max={int32:2147483647n,u32:4294967295n,int64:9223372036854775807n}[entry.item.gameType];
    if(!/^\d+$/.test(String(value))||!max||BigInt(value)>max)
      throw Error("Enter a nonnegative whole number within the saved field range.");
    return String(BigInt(value));
  }
  function update(){
    let n=0,invalid=0;
    for(const entry of proposed){
      let value=null;
      try{value=parse(entry);entry.input.setCustomValidity("");entry.input.removeAttribute("aria-invalid");}
      catch(error){entry.input.setCustomValidity(error.message);entry.input.setAttribute("aria-invalid","true");}
      if(value!==null&&value===String(entry.item.value))entry.check.checked=false;
      entry.check.disabled=value===String(entry.item.value);
      if(entry.check.checked){if(value===null)invalid++;else n++;}
    }
    status.textContent=n+" changes · "+(rows.length-proposed.length)+" unavailable or pending"+(invalid?" · "+invalid+" invalid":"");
    stage.textContent="Add to changes ("+n+")";
    stage.disabled=!n||!!invalid;
  }
  for(const row of rows){
    const item=row.values[0],tr=add(content,"tr"),select=add(tr,"td");
    add(tr,"td",row.label);
    add(tr,"td",display(item,item.value));
    const cell=add(tr,"td");
    if(!eligible(row)){
      select.textContent="—";
      cell.textContent=pending(item)?"Pending edit":item.hint||"Unavailable";
      continue;
    }
    const check=add(select,"input");check.type="checkbox";
    check.setAttribute("aria-label","Select "+row.label);
    const input=inputFor(item);
    input.setAttribute("aria-label","Target for "+row.label);
    input.value=formattedStat(item.unit,suggestion(row,item));
    check.checked=suggestion(row,item)!==String(item.value);
    cell.append(input);
    const entry={row,item,input,check};proposed.push(entry);
    check.onchange=update;
    input.oninput=()=>{check.checked=true;update();};
  }
  cancel.onclick=()=>dialog.close();
  dialog.onclose=()=>{dialog.remove();opener.focus();};
  stage.onclick=()=>{
    if(state.session!==session||state.revision!==revision||state.applying||state.historyBusy){
      status.textContent="Save changed. Reopen this preview.";return;
    }
    try{
      const changes=proposed.filter(entry=>entry.check.checked).map(entry=>{
        if(pending(entry.item))throw Error("A selected field has a pending edit. Reopen the preview.");
        const value=parse(entry);
        return {key:pendingKey(entry.item),item:entry.item,value,
          expected:entry.item.expected??entry.item.value,
          description:entry.row.label+" · "+display(entry.item,entry.item.value)+" → "+display(entry.item,value),
          origin:{area:"stats",tab:"progression-counters"}};
      });
      for(const {key,...change} of changes)state.pending.set(key,change);
      dialog.close();renderFields();refreshApplyButton();
    }catch(error){status.textContent=error.message;}
  };
  update();dialog.showModal();
}

function renderFields() {
  const list = $("#fieldList");
  if(state.fieldRead){
    if(state.fieldRead.error || state.fieldRead.slow)renderReadNotice();
    return;
  }
  list.replaceChildren();
  if(state.selectedDomain==="stats"&&state.selectedSubnav==="progression-counters"){
    renderProgressionStats(list);
    return;
  }
  renderStudiedCounters(list);
  if(["challenges","cheats","collections","story-recap"].includes(state.selectedDomain)) progressionButton(list);
  if(state.selectedDomain==="story-recap"){renderStoryEvidence(list);renderHelpGates(list);renderStoryUnlocks(list);renderEncounterCooldowns(list);}
  const missionHits=state.selectedDomain==="story-recap"?renderLastMission(list)+renderMissionTotals(list):0;
  const cheatExtras=state.selectedDomain==="cheats"&&state.selectedSubnav==="player"?
    (state.cheatExtras||[]).filter(f=>[f.label,f.recordName,"Additional switches",f.path.endsWith("story-marker")?"Shared access flag Story marker":"Super Jump"].join(" ").toLowerCase().includes((state.query||"").trim().toLowerCase())):[];
  const allStats=state.selectedDomain==="stats"&&state.selectedSubnav==="all-stats";
  const statsExtras=allStats?document.createDocumentFragment():list;
  const extraCount=renderAdditionalStats(statsExtras);
  if(allStats&&(!globalThis.statsScreen||!state.fields.some(field=>field.values)))renderDeathShortcut(list);
  const games=state.selectedDomain==="activities"&&state.selectedSubnav==="games";
  const extraHits=extraCount+(games?0:renderExtraWeaponHistory(list))+missionHits+cheatExtras.length+renderSlotCosmetics(list)+renderAnimalHistory(list)+renderWeaponCoupons(list)+renderWeaponShopOffers(list)+renderRewardDocuments(list);
  if(state.selectedDomain==="vehicles" && state.selectedSubnav==="driving-history"){
    renderDrivingHistory(list);
    return;
  }
  if(state.selectedDomain==="vehicles" && (vehicleBulkTabs.has(state.selectedSubnav)||state.selectedSubnav==="vinyls"))
    renderVehicleBulk(list);
  if(state.selectedDomain==="weapons"&&state.selectedSubnav==="variants")renderWeaponShops(list);
  if(state.selectedDomain==="weapons" && weaponBulkTabs.has(state.selectedSubnav))
    {renderWeaponBulk(list);renderMissionLoadouts(list);}
  if(state.selectedDomain==="animals" && state.selectedSubnav==="hunting")renderHuntingSales(list);
  if(state.selectedDomain==="animals" && state.selectedSubnav)renderAnimalBulk(list);
  if(state.selectedDomain==="stats" && state.selectedSubnav==="favorites"){
    renderFavorites(list);
    return;
  }
  if(state.selectedDomain==='stats' && state.selectedSubnav==='consumption'){
    renderConsumption(list);
    return;
  }
  const shops = state.selectedDomain === "stats" && state.selectedSubnav === "shops-venues";
  if (shops) {renderShopFilters(list);renderVisitPlanner(list);}
  const moneyHistory = state.selectedDomain === "stats" && state.selectedSubnav === "money-history";
  if (moneyHistory) {
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = "Purchase counts track how often you paid. Changing a count leaves the dollar amount unchanged. Taxi and transport counts are shared with Travel.";
    list.append(note);
  }
  const travel = state.selectedDomain === "stats" && state.selectedSubnav === "travel";
  if (travel) {
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = "Distances use metres. Formatted times show hours:minutes:seconds.milliseconds. Raw speeds and theft times have no confirmed unit. Each counter is independent.";
    list.append(note);
  }
  if (state.selectedDomain === "stats" && state.selectedSubnav === "combat" && state.editGroup!=="Deaths") {
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = state.editGroup==="Weapon totals"
      ? "Lifetime weapon history. Accuracy changes only the selected column. Other characters, shots, hits, inventory, ammo and the weapon wheel stay unchanged."
      : "Combat counters are independent. Changing a value leaves other totals, accuracy and carried ammo unchanged. Raw times have no confirmed unit.";
    list.append(note);
  }
  if(games){
    playSummary(list,"Games");
    renderGamePanels(list);
    renderExtraWeaponHistory(list);
    return;
  }
  if (state.selectedDomain === "garage" && state.selectedSection) {
    $("#fieldTotal").textContent="";
    renderGarage(list);
    $(".pagination").hidden = true;
    return;
  }
  if (state.selectedDomain === "wardrobe" && state.selectedSection) {
    renderWardrobe(list);
    $(".pagination").hidden = true;
    return;
  }
  if (state.selectedDomain === "character" && state.selectedSection) {
    renderCharacter(list);
    $(".pagination").hidden = true;
    return;
  }
  if(state.selectedDomain==="activities"&&["racing","racing-challenges"].includes(state.selectedSubnav))renderRaceAccess(list);
  if (state.selectedDomain === "activities" && state.selectedSubnav === "racing" && state.menu?.length) {
    renderRacing(list);
    return;
  }
  const rangeSearch = state.selectedSubnav === "shooting-ranges" && state.query;
  const rewardSearch = state.selectedDomain === "activities" && state.selectedSubnav === "racing-challenges" && state.query;
  const droneSearch = state.selectedSubnav==="top-fun-drones" && state.query?.toLowerCase();
  const menu = droneSearch ? state.menu.filter(r=>droneMatches(r,droneSearch)) : rewardSearch ? (state.menu || []).filter(r =>
    [r.label, r.description, "reward", r.label === "Red Headlights" ? "Red LEDs Front Tint" : ""].join(" ").toLowerCase().includes(state.query.toLowerCase()))
    : rangeSearch ? state.menu.filter(r => state.fields.some(f => f.label === r.label)) : state.menu;
  const bonus = state.selectedDomain === "gangs" && menu?.[0]?.bonus;
  const showBonus = bonus && [bonus.label, bonus.description, bonus.valueLabel].join(" ")
    .toLowerCase().includes((state.query || "").trim().toLowerCase());
  if (state.selectedDomain === "gangs" && menu?.length) {
    if (menu[0].gangTotals) renderGangTotals(list,menu[0]);
    else renderGroupedTable(list, menu);
    if(menu[0].clearanceIssue){
      const warning=document.createElement("p");
      warning.className="caution";
      warning.textContent=menu[0].clearanceIssue+". Hideout clearance changes are paused until the counts agree.";
      list.append(warning);
    }
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = "Cleared sets all listed loot. Unchecking it resets linked pickups. Taken means collected. Leave it off if you opened a safe but left the loot inside. Edits update counts and matched tasks. Review rewards on Apply. Vehicles need an empty indoor garage space.";
    list.append(note);
  }
  const robbery = state.selectedDomain === "robberies" && menu?.[0]?.values.some(v => v.mode === "robbery");
  let historyMatches=0;
  if (robbery) {
    renderGroupedTable(list, menu, "Category");
    const category=list.querySelector("tbody .record-label strong");
    if(category){
      const tab=state.domains.find(d=>d.id==="robberies")?.subnav?.find(t=>t.id===state.selectedSubnav);
      const icons={
        atm:"M3 4h18v7H3z M6 8h12 M7 8v12h10V8 M12 12v4",
        bank:"M2 9l10-6 10 6H2z M5 12v7m5-7v7m4-7v7m5-7v7M2 21h20",
        store:"M4 3h16l2 7a3 3 0 0 1-5 2 3 3 0 0 1-5 0 3 3 0 0 1-5 0 3 3 0 0 1-5-2z M4 14v7h16v-7 M10 21v-5h4v5",
        jewelry:"M2 9l5-6h10l5 6-10 12z M2 9h20M12 21 8 9l4-6 4 6z"
      };
      const type=icons[state.selectedSubnav]?state.selectedSubnav:
        ["fleeca","shorefront","lombank","otherbank","payday"].includes(state.selectedSubnav)?"bank":"store";
      const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
      svg.setAttribute("viewBox","0 0 24 24");
      svg.setAttribute("aria-hidden","true");
      const path=document.createElementNS(svg.namespaceURI,"path");
      path.setAttribute("d",icons[type]);
      svg.append(path);
      category.classList.add("robbery-identity");
      category.textContent=tab?.title||category.textContent;
      category.prepend(svg);
    }
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = state.selectedSubnav === "atm" ? "Only category counters are mapped for ATMs."
      : "Edit counters and location ticks separately. Ticks leave totals and checklist progress unchanged. A dash means no editable record.";
    if(state.selectedSubnav==="fastfood")note.textContent+=" Hank’s Waffles is a story event. Leave its counters unchanged to preserve story progress.";
    list.append(note);
    historyMatches=renderRobberyDetails(list,menu[0].robberyDetails||[],menu[0].robberyHistory||[]);
    for(const bank of menu[0].bankRecords||[]){
      const terms=[bank.label,"Bank record","Slot","Taken","Item key",...bank.values.map(v=>v.label)].join(" ");
      if(!terms.toLowerCase().includes((state.query||"").trim().toLowerCase()))continue;
      savedOperation(list,bank.label+" · Bank record",bank.description,bank.values,bank.slotRecords,"robbery");
      historyMatches++;
    }
  }
  const equipment=state.selectedDomain==="equipment";
  const equipmentExtras=equipment?(menu||[]).filter(r=>r.values?.some(v=>v.equipmentUsage) &&
    [r.label,...r.values.map(v=>v.label),"Other equipment usage"].join(" ").toLowerCase().includes((state.query||"").trim().toLowerCase())):[];
  const extraInventory=equipment&&menu?.find(row=>row.extraInventory)?.extraInventory;
  const extraToolGrants=equipment&&menu?.find(row=>row.extraToolGrants)?.extraToolGrants;
  const keyClonerAccess=equipment&&menu?.find(row=>Object.hasOwn(row,"keyClonerAccess"))?.keyClonerAccess;
  const toolAccess=equipment&&menu?.find(row=>row.toolAccess)?.toolAccess;
  const physicalToolInventory=equipment&&menu?.find(row=>row.physicalToolInventory)?.physicalToolInventory;
  const pocketSupplies=equipment&&menu?.find(row=>row.pocketSupplies)?.pocketSupplies;
  const inventoryQuery=(state.query||"").trim().toLowerCase();
  const pocketMatches=pocketSupplies?.items?.filter(row=>[row.label,"Pocket supplies",row.experimental?"Experimental":""].join(" ").toLowerCase().includes(inventoryQuery))||[];
  const collectiblePocketMatches=pocketSupplies?.collectibles?.filter(row=>[row.label,"Pocket collectibles"].join(" ").toLowerCase().includes(inventoryQuery))||[];
  const showExtraInventory=extraInventory&&(!inventoryQuery||Object.entries(extraInventory).some(([who,{tools,carried}])=>
    ["Extra tools","Carried bag","Candy Cane Lure",...Object.keys(tools),...Object.keys(physicalToolInventory?.[who]||{}),carried.status,...(carried.contents||[]).map(item=>item.name)]
      .some(label=>label.toLowerCase().includes(inventoryQuery))));
  const hasMenu = !equipment && !robbery && state.selectedDomain !== "gangs" && state.selectedSection && menu?.length && (!state.query || rangeSearch || rewardSearch || droneSearch);
  const matchCount = state.total + historyMatches + equipmentExtras.length + Number(!!showExtraInventory) + pocketMatches.length + collectiblePocketMatches.length + extraHits + (rewardSearch || droneSearch ? menu.length : 0)+
    (droneSearch && state.droneTotals && droneMatches(state.droneTotals,droneSearch)?1:0);
  $("#fieldTotal").textContent = !state.selectedSection ? "" : state.query || (state.stuntFilters && state.stuntFilter!=="all")
    ? `${matchCount.toLocaleString()} matching ${matchCount === 1 ? "record" : "records"}`
    : state.selectedSubnav === "shooting-ranges" && hasMenu ? `${state.menu.length - 1} courses`
    : state.menuCount ? `${state.menuCount} in game` : `${state.total.toLocaleString()} records`;
  if (state.summary && state.selectedSection) {
    const summary = document.createElement("strong");
    summary.className = "readonly-value good";
    const activity=state.selectedDomain==="activities" &&
      ["top-fun-drones","racing-challenges","shooting-ranges"].includes(state.selectedSubnav);
    summary.textContent = (activity?"Working copy · ":"")+state.summary;
    const coverage=state.selectedDomain==="robberies"&&state.menu?.[0]?.locationCoverage;
    if(coverage)renderBranchCoverage(list,coverage);
    else list.append(summary);
    if(activity){
      if(state.medalTotals && state.selectedSubnav!=="top-fun-drones")
        medalSummary(list,state.selectedSubnav,state.medalTotals);
      const line=document.createElement("div");
      line.className="caution";
      line.id="activityChanges";
      line.dataset.tab=state.selectedSubnav;
      list.append(line);
      refreshActivityChanges();
    }
  }
  if (state.selectedDomain === "activities" && state.selectedSubnav === "stunts" && state.stuntTotals)
    {renderStuntLiveries(list);renderStuntTotals(list, state.stuntTotals);}
  if(state.selectedDomain==="activities" && state.selectedSubnav==="shooting-ranges"){
    renderRangeWaivers(list);
    const venue=state.menu.find(row=>row.rangeCounters?.length);
    if(venue)renderShootingCounters(list,venue.rangeCounters);
  }
  const records = list;
  if(state.selectedDomain==="weapons" && state.selectedSubnav==="variants" && state.awardReturn)
    globalThis.awardReturnButton?.(list);
  if(state.selectedDomain==="collections" && state.selectedSubnav==="messages-in-bottles"){
    renderCollectionBulk(list,state.fields);
    renderBottlePanel(list,state.fields,state.menu||[]);
    $(".pagination").hidden=true;
    return;
  }
  const groupedRows = state.fields.filter(field => field.values);
  let grouped = editGroups(list, groupedRows, hasMenu ? menu : []);
  const deathHistory=state.selectedDomain==="stats"&&state.selectedSubnav==="combat"&&grouped[0]?.editGroup==="Deaths";
  if(deathHistory){
    const note=document.createElement("p");
    note.className="muted combat-death-note";
    note.textContent="Each cause and character has its own saved count. Causes can overlap. Change Total deaths separately if needed.";
    list.append(note);
  }
  if(state.selectedDomain==="collections" && state.selectedSubnav==="waink-locations" && grouped[0]?.scanGroup)
    grouped=filterScans(list,grouped);
  if(state.artStatus && state.selectedSubnav==="ahol-street-art")
    grouped=filterStreetArt(list,grouped,state.artStatus);
  if(state.selectedDomain==="collections"){
    if(state.selectedSubnav==="kenton-treasures"){renderTreasureUnlocks(list);renderOcioPickups(list);}
    if(state.selectedSubnav==="exploration" && grouped.some(r=>r?.editGroup==="Music mix locations"))renderRadioFlags(list);
    renderCollectionBulk(list,grouped);
  }
  if(state.selectedDomain==="activities"&&["racing-challenges","top-fun-drones","stunts","shooting-ranges"].includes(state.selectedSubnav)&&
     (state.selectedSubnav!=="shooting-ranges"||grouped[0]?.difficulty))
    renderActivityAutoSet(list,state.selectedSubnav,activityAutoEntries(grouped,menu,state.selectedSubnav));
  if(state.selectedSubnav==="sports" && sportGroup(grouped[0]?.editGroup)==="Basketball"){
    renderBasketball(list,grouped);
    return;
  }
  if(state.selectedSubnav==="sports" && isPoolGroup(grouped[0]?.editGroup)){
    renderPool(list,grouped);
    return;
  }
  if(state.selectedSubnav==="sports" && grouped[0]?.holes){
    renderGamePanels(list,grouped,true);
    return;
  }
  if(state.selectedDomain==="stats"&&state.selectedSubnav==="completion"&&grouped.length&&!grouped.some(r=>r.track)){
    $("#fieldTotal").textContent=grouped.length+" cards";
  }
  if (hasMenu && grouped === groupedRows) {
    const rewards = state.selectedDomain === "activities" && state.selectedSubnav === "racing-challenges";
    const controls = [];
    renderGroupedTable(list, menu, rewards ? "Race reward" : undefined, controls);
    if (rewards) renderRewardFix(list, menu, controls);
  }
  if(grouped[0]?.styleInfo)globalThis.styleRewardPanel?.(list,grouped[0].styleInfo);
  if(state.selectedDomain==="cheats" || (state.selectedDomain==="challenges" && grouped[0]?.challengeCredit?.rewards?.some(r=>r.control)))
    globalThis.cheatContextBanner?.(list,state.cheatContext);
  if(cheatExtras.length){
    const panel=document.createElement("details");
    panel.className="cheat-extras";
    const title=document.createElement("summary");
    title.textContent="Additional switches · Outside the 61 menu entries";
    panel.append(title);
    for(const f of cheatExtras){
      const label=document.createElement("label");
      const input=inputFor(f);
      input.setAttribute("aria-label",f.label);
      const text=document.createElement("span");
      const name=document.createElement("strong");
      name.textContent=f.label;
      const hint=document.createElement("small");
      hint.textContent=f.path.endsWith("story-marker")?
        "Shared access flag only. Finish the story for normal menu access.":
        "Separate unlock flag. In-game availability is unverified.";
      const saved=document.createElement("small");
      saved.className="good";saved.textContent=f.value?"Saved on":"Saved off";
      text.append(name,hint,saved);
      label.append(input,text);
      panel.append(label);
      if(f.cheatExtra==="super-jump" && f.combo?.length){
        const info=document.createElement("section");
        info.className="jump-guide";
        info.setAttribute("aria-label","Super Jump requirements");
        const requirement=document.createElement("p");
        requirement.textContent="Listed requirement · "+f.condition;
        const metrics=document.createElement("dl");
        for(const [title,value] of [
          ["Tracker",f.trackerDone==null?"Unknown":f.trackerDone?"Complete":"Incomplete"],
          ["Stored score",f.savedTracker?.score??"Not recorded"],
          ["Drawbridge jumps",f.drawbridgeCounter??"Unknown"]
        ]){
          const box=document.createElement("div");
          const term=document.createElement("dt"),amount=document.createElement("dd");
          term.textContent=title;amount.textContent=value;
          box.append(term,amount);metrics.append(box);
        }
        info.append(requirement,metrics);
        cheatSequence(info,f,true);
        panel.append(info);
      }
      bindPendingInput(input,f);
      if(state.query||state.pending.has(pendingKey(f))||state.reviewTarget?.path===f.path)panel.open=true;
    }
    list.append(panel);
  }
  if(state.selectedDomain==="cheats")globalThis.cheatDifferencesPanel?.(list,state.cheatDifferences);
  if(state.selectedDomain==="challenges" && grouped[0]?.challengeCredit){
    globalThis.challengeCreditBanner?.(list,grouped[0].challengeCredit);
    const counters=grouped[0].challengeCredit.counters||[];
    if(counters.length){
      const grid=document.createElement("section");
      grid.className="cabinet-totals challenge-counters";
      for(const [i,entry] of counters.entries()){
        const {control,input,item}=renderRecordControl({...entry},entry.recordName||"Challenge counters");
        if(input){
          input.id="challenge-counter-"+i;
          input.setAttribute("aria-label",entry.label);
          control.querySelector("label").htmlFor=input.id;
          bindPendingInput(input,item);
        }
        grid.append(control);
      }
      const note=document.createElement("p");
      note.className="muted";
      note.textContent="Edit counters separately from completions. The overall counter also updates checklist credit.";
      grid.append(note);
      list.append(grid);
    }
  }
  const notices = {
    equipment: "Acquired updates Progress only. Usage and inventory stay separate. Raw time uses the save’s original units.",
    weapons: state.selectedSubnav === "variants" ? "The photo tick controls discovery. Tick a character to give the variant and its base weapon. Unticking removes their copies and customizations, sometimes a linked award. Kit collected is separate." :
      "Discovered tracks the collection. Owned means a saved inventory entry for that character. Ammo and equip status are separate.",
    vehicles: state.selectedSubnav === "standouts" && OTHER_VEHICLE_KITS.some(group=>group.id===state.selectedTertiary) ?
      "These kits are outside the Standout count. Kit collected changes only the collection flag. It leaves garage ownership and discovery unchanged. In-game names are unverified." :
      state.selectedSubnav === "standouts" && grouped.some(row=>row.values.some(v=>v.mode==="kit_collected")) ?
        "Kit collected changes only the collection flag. Garage ownership, Discovered, Driven and totals stay unchanged." : "",
    challenges: "Complete updates progress and counters. Counters alone leave completed objectives unchanged.",
    cheats: "Each switch changes one saved menu flag. Using a cheat in-game disables saving and trophies for that session.",
    "story-recap": "Expand a mission to see its tasks and saved results. A shared title can have several records. Editing results leaves story progress unchanged.",
    activities: state.selectedSubnav === "racing-challenges" ? "Finishing a gold set previews its reward before applying. Both unlocks were confirmed in-game. Look for Red Headlights under Front Tint → Red LEDs." :
      state.selectedSubnav === "top-fun-drones" ? "Par beaten includes a finish. Route and venue times, counters and map results are separate. Fee paid changes only the payment flag and leaves cash untouched." :
      state.selectedSubnav === "stunts" && grouped.some(row=>row.values.some(v=>v.mode==="stunt_run_value")) ?
        "Run value is a whole number with unverified units. Editing it leaves the BASE timer and completion unchanged." :
      ["stunts", "shooting-ranges"].includes(state.selectedSubnav) || (state.selectedSubnav==="sports" && grouped[0]?.editGroup) ? "" : "Individual stats and overall counters are separate.",
    collections: grouped.some(r => r.values.some(v => v.mode === "collection")) ?
      "Collection edits change the saved history only. Inventory, map and checklist totals stay unchanged. Clearing a record removes its timestamp." : ""
  };
  if(grouped[0]?.editGroup==="Cocaine Flamingos")notices.collections="Destroying the 50th collectible offers the Inflatable Flamingo spawn cheat on Apply. Garage and vehicle discovery stay unchanged.";
  if(grouped[0]?.editGroup==="Luxury Watches")notices.collections="Found records the pickup using save time. Review linked wardrobe items and 10 or 20 watch rewards on Apply. Clearing a pickup leaves owned items intact.";
  if (grouped.some(r => r.values.some(v => v.mode === "card"))) {
    notices[state.selectedDomain] = "Inbox J and L move cards to Jason and Lucia. Found cards get their mapped pickup record or pickup count when applied. Sold removes the card without paying cash. Clearing Found removes the inventory item and collection history. Respawns are unverified.";
    if(grouped.some(r=>r.values.some(v=>v.mode==="card"&&v.linkedLoot)))notices[state.selectedDomain]+=" Finding all 24 Flamingos cards offers the Bubblegum filter on Apply.";
  }
  if (grouped.some(r=>r.values.some(v=>v.mode==="place_discovery"))) {
    notices.collections="Discover all marks every remaining location in the selected category. Undo restores the previous map. Linked activities have their own controls.";
  }
  if (notices[state.selectedDomain]) {
    const hint = document.createElement("p");
    hint.className = "muted";
    hint.textContent = notices[state.selectedDomain];
    list.append(hint);
  }
  if (state.selectedDomain === "vehicles" && state.fields.some(field => field.inferred)) {
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = "Inferred names and pictures are matched by model and event. The exact display name is unconfirmed. Driven edits the saved preset.";
    list.append(note);
  }
  if (grouped.some(field => field.unverified && !field.scanGroup)) {
    const warning = document.createElement("p");
    warning.className = "muted";
    warning.textContent = state.selectedSubnav === "racing"
      ? "These race records have no verified venue. Numbers follow the save catalog. Check the stats before editing."
      : "Unverified pairings are random. Edits affect the underlying save record, which may belong to a different name.";
    records.append(warning);
  }
  if (state.selectedDomain === "collections" && state.selectedSubnav === "waink-locations" && groupedRows.length) {
    const note = document.createElement("p");
    note.className = "muted";
    const category=groupedRows.find(r=>r.scanGroup===state.editGroup)?.scanGroup || groupedRows[0].scanGroup;
    const description=category==="Peewees Billboards"?"One billboard county is inferred. ":
      ["Underwater","No Flusher Tags"].includes(category)?"Group and round identify these scans until exact locations are known. ":"";
    note.textContent = grouped[0] && !grouped[0].scanGroup ?
      "The five WAiNK groups cover 108 locations. Underwater scans are listed separately." :
      description+"Checking uses the save time. Clearing removes the timestamp.";
    if (grouped.some(row => row.values.some(v => v.mode === "scan" && v.linkedLoot)))
      note.textContent += " Completing the three C0-B8 scans offers a separate manual edit for Powdered Sugar. The in-game trigger is unverified.";
    records.append(note);
  }
  if (state.selectedDomain === "animals") {
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = ({
      hunting: "Sales and kills are separate from discovery. A dash means no matching counter.",
      fishing: "Largest catch is measured in kilograms.",
    })[state.selectedSubnav] || "";
    if(groupedRows.some(f=>f.discoverExamined)) note.textContent="Tick the photo to discover. Tick Examined to do both. "+note.textContent;
    if(groupedRows.some(f=>f.values?.some(v=>v.mode==="animal_stat_create")))
      note.textContent+="Missing counters display 0. Only a positive value creates a record. Creation is experimental.";
    if (note.textContent) list.append(note);
  }
  if(state.selectedDomain==="contacts" && !hasMenu){
    const query=(state.query||"").trim().toLowerCase();
    const totals=(state.contactTotals||[]).filter(r=>["Contact totals",r.label,...r.values.map(v=>v.label)].join(" ").toLowerCase().includes(query));
    renderContactBulk(list,contactBulkRows(state.fields,totals));
    if(totals.length){
      const section=document.createElement("section");
      section.className="race-history contact-totals";
      section.setAttribute("aria-label","Contact totals");
      for(const row of totals){
        let parent=section;
        if(row.contactHistoryPanel){
          parent=document.createElement("details");
          parent.className="contact-raul-history";
          parent.open=!!query||row.values.some(v=>state.pending.has(pendingKey(v)));
          const summary=document.createElement("summary");
          summary.textContent=row.label;
          parent.append(summary);
          section.append(parent);
        }
        for(const v of row.values){
          const label=document.createElement("label");
          label.textContent=row.contactHistoryPanel?v.label+(v.unit==="money"?" ($)":""):row.label+" · "+v.label;
          if(!v.readOnly){
            const input=inputFor(v);
            input.setAttribute("aria-label",row.label+" · "+v.label);
            label.append(input);
            bindPendingInput(input,v);
          }else label.append(" · "+v.value);
          parent.append(label);
        }
      }
      const help=document.createElement("small");
      help.textContent="Shared sale counters are independent of contact cards. The unidentified item has no confirmed in-game name.";
      section.append(help);
      list.append(section);
      if(query)$("#fieldTotal").textContent=(state.fields.length+totals.length)+" matching records";
    }
    const phoneMatches=renderPhoneRecords(list,state.phoneRecords,query)+renderSocialFeed(list,state.socialFeed,query)+renderPhoneCases(list,state.phoneCases,query)+renderBankPayees(list,state.bankPayees,query);
    if(state.fields.length)renderContacts(list,state.fields);
    else if(!totals.length&&!phoneMatches){
      const reset=document.createElement("button");
      reset.type="button";reset.textContent="No matches · Clear filter";reset.onclick=clearRecordFilter;
      list.append(reset);
    }
    $(".pagination").hidden = true;
    return;
  }
  if (!state.fields.length && !historyMatches && !equipmentExtras.length && !showExtraInventory && !pocketMatches.length && !extraHits && !showBonus && !(rewardSearch && hasMenu) && !(robbery && state.selectedSubnav === "atm")) {
    const empty=document.createElement("p");
    empty.className="muted";
    empty.textContent="No fields match this filter. ";
    if(state.query){
      const reset=document.createElement("button");
      reset.type="button";
      reset.textContent="Clear filter";
      reset.onclick=clearRecordFilter;
      empty.append(reset);
    }
    list.append(empty);
  }

  for (const field of state.fields) {
    if (field.values) {
      continue;
    }
    if (state.selectedDomain === "advanced") {
      list.append(renderFieldRow(field));
    }
  }
  if(state.selectedDomain==="challenges"&&!grouped.length)renderChallengeBulk(list,[],()=>true);
  if(state.selectedDomain==="cheats"&&!grouped.length)renderCheatBulk(list,()=>[]);
  if(state.selectedDomain==="story-recap"&&!grouped.length)renderStoryBulk(list,()=>[]);

  if (state.selectedDomain === "stats" && state.selectedSubnav === "wanted") {
    renderCounterSection(records, grouped.filter(row=>row.lifetimeCrime), "Lifetime crimes", "lifetimeCrimesOpen");
    const levels = grouped.filter(row=>!row.lifetimeCrime);
    if (levels.length) {
      const note = document.createElement("p");
      note.className = "muted";
      note.textContent = "History edits leave your current wanted level unchanged. Any level tracks stars gained and lost. Enter times as HH:MM:SS.mmm.";
      records.append(note);
      renderGroupedTable(records, levels, "Wanted level");
    }
  } else if (state.selectedDomain === "gangs" && grouped.some(row => row.taskRows)) {
    for (const row of grouped) renderHideout(records, row);
  } else if (state.selectedDomain==="stats" && grouped.length && globalThis.statsScreen &&
             (state.selectedSubnav==="all-stats" || grouped.some(r=>r.track))) {
    globalThis.statsScreen(records,grouped);
  } else if (state.selectedDomain==="story-recap" && grouped.length) {
    renderStoryRecords(records,grouped);
  } else if (grouped.length) renderGroupedTable(records, grouped, equipment ? "Equipment" : robbery ? "Location" : shops ? "Shop or venue"
    : moneyHistory ? (grouped[0].editGroup === "Contact sales" ? "Contact" : "Category") : deathHistory ? "Death record" : travel ? "Record" : undefined);
  if(travel && grouped.some(r=>r.values?.some(v=>v.theftTime)))bindTheftTimes(records,grouped);
  if(pocketMatches.length)renderPocketSupplies(records,pocketSupplies,pocketMatches,!!inventoryQuery);
  if(collectiblePocketMatches.length)renderCollectiblePockets(records,collectiblePocketMatches);
  if(showExtraInventory)renderExtraEquipmentInventory(records,extraInventory,!!inventoryQuery,extraToolGrants,physicalToolInventory,keyClonerAccess,toolAccess);
  if(equipmentExtras.length)renderGroupedTable(records,equipmentExtras,"Other equipment usage");
  if (state.selectedSubnav === "sports" && grouped[0]?.editGroup === "Gyms") renderGymExercises(records);
  if (showBonus) {
    renderHideout(records, bonus);
    if (state.query) $("#fieldTotal").textContent = state.total + " matching records + 1 bonus";
  }
  if(state.selectedDomain==="gangs"){
    const hideouts=showBonus?[...grouped,bonus]:grouped;
    if(state.domains.find(domain=>domain.id==="gangs")?.subnav?.some(tab=>!tab.legacy))renderGangBulk(list,hideouts);
    hideoutNavigation(list,hideouts);
  }
  const standard = state.fields.filter((field) => !field.values);
  if (state.selectedDomain !== "advanced" && standard.length) {
    renderStandardTable(list, standard);
  }
  if(state.selectedDomain==="challenges" && grouped[0]?.challengeCredit){
    const panels=list.querySelectorAll(".cheat-context,.credit-banner,.challenge-counters");
    if(panels.length){
      const link=document.createElement("button");
      link.type="button";
      link.className="secondary challenge-shortcut";
      link.textContent="Counters & rewards ↓";
      panels[0].before(link);
      const section=document.createElement("section");
      section.className="challenge-extras";
      section.tabIndex=-1;
      section.setAttribute("aria-label","Challenge counters and rewards");
      const back=link.cloneNode();
      back.textContent="Back to objectives ↑";
      back.onclick=()=>link.focus();
      link.onclick=()=>{section.focus({preventScroll:true});section.scrollIntoView({block:"start"});};
      section.append(back,...panels);
      list.append(section);
    }
  }
  if(allStats)list.append(statsExtras);

  const end = Math.min(state.offset + state.limit, state.total);
  $("#pageInfo").textContent = state.total ? `Records ${state.offset + 1}–${end} of ${state.total}` : missionHits?"See mission records":cheatExtras.length?"See additional switches":extraCount?"See saved statistics":extraHits?(state.selectedDomain==="animals"?"See animal history":"See weapon records"):historyMatches?"See robbery records":"0 results";
  $(".pagination").hidden = state.total <= state.limit;
  $("#prevPage").disabled = state.offset === 0;
  $("#nextPage").disabled = state.offset + state.limit >= state.total;
}

function planCheatBulk(rows,pending,desired=null){
  const raw=[...pending.values()].filter(edit=>!edit.item.mode).map(edit=>edit.item);
  const pathParts=path=>path.split("/").map(part=>/^\d+$/.test(part)?part.replace(/^0+(?=\d)/,""):part);
  const overlaps=(left,right)=>{
    const a=pathParts(left),b=pathParts(right);
    return a.slice(0,Math.min(a.length,b.length)).every((part,index)=>part===b[index]);
  };
  return rows.map(row=>{
    const base={name:row.label};
    const item=row.values.find(value=>["cheat","cheat_extra"].includes(value.mode));
    if(!item?.path||item.readOnly||typeof item.value!=="boolean")return {...base,reason:"No verified saved unlock flag"};
    const key=pendingKey(item);
    if(pending.has(key))return {...base,reason:"Already has a pending edit"};
    const wanted=desired===null?true:desired.get(key);
    if(typeof wanted!=="boolean")return {...base,reason:"No selected change"};
    if(item.value===wanted)return {...base,reason:wanted?"Already unlocked":"Already locked"};
    if(raw.some(edit=>String(edit.section).toLowerCase()===(item.unlockSection||item.section)&&edit.path&&
      [item.sourcePath,item.sourceIdPath].some(path=>path&&overlaps(path,edit.path))))
      return {...base,reason:"Apply the pending raw unlock record edit first"};
    const description="Unlock flag · "+(wanted?"Off → On":"On → Off");
    return {...base,key,description,change:{item:{...item,recordName:row.label,cheatTab:row.cheatTab},
      value:wanted,expected:item.expected??item.value,description,origin:{area:"cheats",tab:row.cheatTab}}};
  });
}

function renderCheatBulk(container,visibleRows){
  const add=(parent,tag,text="",className="")=>{
    const node=document.createElement(tag);
    node.textContent=text;
    if(className)node.className=className;
    parent.append(node);
    return node;
  };
  const title="Unlock cheats in bulk";
  const open=add(container,"button",title,"secondary cheat-bulk-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const revision=state.revision;
    const tab=state.selectedSubnav;
    const section=state.selectedSection;
    const categories=state.domains.find(domain=>domain.id==="cheats").subnav;
    const controller=new AbortController();
    const selected=new Set();
    const pages=new Map();
    const dialog=add(document.body,"dialog","","cheat-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    add(dialog,"p","Stage menu unlock flags. Trackers, gameplay stats, and the shared access switch stay as saved.","muted");
    const controls=add(dialog,"div","","cheat-bulk-controls");
    const scope=add(add(controls,"label","Scope "),"select");
    for(const [key,name] of [["current","Current filter"],["category","Current category"],
      ["all","All menu cheats"],["selected","Pick cheats"]])add(scope,"option",name).value=key;
    const choices=add(dialog,"div","","cheat-bulk-choices");
    const count=add(dialog,"p","","cheat-bulk-count");
    count.setAttribute("aria-live","polite");
    const detail=add(dialog,"details","","cheat-bulk-details");
    add(detail,"summary","Review changes and skips");
    const lines=add(detail,"ul");
    const actions=add(dialog,"div","","cheat-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{controller.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], generation=0, loading=true;
    const plan=()=>planCheatBulk(rows.filter(row=>scope.value!=="selected"||selected.has(row.label)),state.pending);
    function preview(){
      if(loading)return;
      const result=plan();
      const ready=result.filter(row=>row.change).length;
      count.textContent=ready+" to unlock · "+(result.length-ready)+" skipped";
      stage.disabled=!ready;
      lines.replaceChildren();
      if(detail.open)for(const row of result)add(lines,"li",row.name+" · "+(row.reason||row.description),row.reason?"muted":"");
    }
    function drawChoices(){
      for(const row of rows){
        const label=add(choices,"label","","cheat-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=selected.has(row.label);
        add(label,"span",row.label);
        tick.onchange=()=>{
          if(tick.checked)selected.add(row.label);
          else selected.delete(row.label);
          preview();
        };
      }
    }
    function read(id){
      if(!pages.has(id))pages.set(id,api(`/api/fields?section=${encodeURIComponent(section)}&domain=cheats&subnav=${encodeURIComponent(id)}&limit=100`,
        {signal:controller.signal}).then(payload=>{
        if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total)throw Error("The saved cheat flags could not be loaded.");
        return payload.fields;
      }).catch(error=>{pages.delete(id);throw error;}));
      return pages.get(id);
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      choices.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      count.textContent="Reading cheat flags…";
      try{
        const data=scope.value==="current"?visibleRows():scope.value==="category"?await read(tab):
          (await Promise.all(categories.map(category=>read(category.id)))).flat();
        if(controller.signal.aborted||request!==generation)return;
        rows=data;
        loading=false;
        if(!choices.hidden)drawChoices();
        preview();
      }catch(error){
        if(!controller.signal.aborted&&request===generation)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    detail.ontoggle=preview;
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".cheat-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function hasSavedLocationFlag(row){
  return row.hasLocationFlag===undefined?!row.description?.includes("No location flag"):row.hasLocationFlag===true;
}
function planChallengeBulk(entries,pending) {
  const drafts=[...pending.values()].filter(c=>c.item.mode==="challenge"&&c.value===true);
  const extra=new Map();
  const tally=tab=>drafts.filter(c=>(c.item.challengeTab||c.origin?.tab)===tab).length;
  const seen=new Set();
  let newCount=0;
  return entries.map(({row,tab,category})=>{
    const name=row.orderHint?row.description:row.label;
    const info={row,tab,category,name};
    const counters=row.challengeCredit?.counters||[];
    const overall=counters.find(c=>c.challengeCounter==="overall");
    const local=counters.find(c=>c.challengeCounter===tab);
    const target=row.values.find(f=>f.mode==="challenge");
    if(row.values.some(f=>f.label==="Actual in save"&&f.value==="Yes"))return {...info,reason:"Already completed"};
    if(!target?.path||target.readOnly||!row.challengeKey)return {...info,reason:"No verified completion control"};
    const key=pendingKey(target);
    if(pending.has(key))return {...info,reason:"Already pending"};
    if(row.challengeScores?.some(f=>f.path&&pending.has(pendingKey(f))))return {...info,reason:"Pending tracker edit kept"};
    if(!overall||!local)return {...info,reason:"Linked saved counter unavailable"};
    if([overall,local].some(f=>pending.has(pendingKey(f))))return {...info,reason:"Apply the pending counter edit separately"};
    if(seen.has(key))return {...info,reason:"Duplicate selection"};
    const reserved=extra.get(tab)||0;
    const max=2147483647;
    if(overall.value+drafts.length+newCount>=max||local.value+tally(tab)+reserved>=max)
      return {...info,reason:"Linked counter has no room for another completion"};
    seen.add(key);
    newCount++;
    extra.set(tab,reserved+1);
    return {...info,key,change:{item:{...target,recordName:name,challengeBulk:true},value:true,expected:false,
      description:"Complete objective",origin:{area:"challenges",tab}}};
  });
}

function renderChallengeBulk(parent,currentRows,include){
  const add=(node,tag,text="",className="")=>{
    const child=document.createElement(tag);
    child.textContent=text;
    if(className)child.className=className;
    node.append(child);
    return child;
  };
  const title="Review completions";
  const open=add(parent,"button",title,"secondary challenge-bulk-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const revision=state.revision;
    const tabs=state.domains.find(domain=>domain.id==="challenges")?.subnav||[];
    const current=tabs.find(tab=>tab.id===state.selectedSubnav);
    if(!current)return;
    const visible=currentRows.filter(include).map(row=>({row,tab:current.id,category:current.title}));
    const abort=new AbortController();
    state.challengeSelection??=new Set();
    const dialog=add(document.body,"dialog","","challenge-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    add(dialog,"p","Completing an objective clears its saved tracker and adds one to the linked counts. You can review eligible rewards when applying.","muted");
    const controls=add(dialog,"div","","challenge-bulk-controls");
    const scope=add(add(controls,"label","Scope "),"select");
    for(const [key,text] of [["current","Current category and filters"],["category","Whole category · "+current.title],
      ["all","All challenge categories"],["selected","Pick objectives"]])add(scope,"option",text).value=key;
    const manual=add(dialog,"section","","challenge-bulk-selection");
    const search=add(add(manual,"label","Find objectives to select "),"input");
    search.type="search";
    const choices=add(manual,"div","","challenge-bulk-choices");
    const count=add(dialog,"p","","challenge-bulk-count");
    count.setAttribute("aria-live","polite");
    const totals=add(dialog,"div","","challenge-bulk-totals");
    const review=add(dialog,"details","","challenge-bulk-details");
    add(review,"summary","Review changes and skips");
    const lines=add(review,"ul");
    const actions=add(dialog,"div","","challenge-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{abort.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], generation=0, loading=true;
    const requests=new Map();
    const plan=()=>planChallengeBulk(scope.value==="selected"?rows.filter(({row})=>state.challengeSelection.has(row.challengeKey)):rows,
      state.pending);
    const name=row=>row.orderHint?row.description:row.label;
    function preview(){
      if(loading)return;
      const all=plan();
      const changes=all.filter(entry=>entry.change);
      count.textContent=changes.length+" to complete · "+(all.length-changes.length)+" skipped";
      stage.disabled=!changes.length;
      lines.replaceChildren();
      if(review.open)for(const item of all)
        add(lines,"li",item.category+" · "+item.row.challengeNumber+" · "+item.name+" — "+(item.reason||"Complete objective"),item.reason?"muted":"");
      totals.replaceChildren();
      if(!changes.length)return;
      const queued=[...state.pending.values()].filter(c=>c.item.mode==="challenge"&&c.value===true);
      const groups=new Map();
      for(const entry of changes){
        if(!groups.has(entry.tab))groups.set(entry.tab,[]);
        groups.get(entry.tab).push(entry);
      }
      for(const [tab, group] of groups){
        const old=group[0].row.challengeCredit.counters.find(c=>c.challengeCounter===tab).value;
        const n=queued.filter(c=>(c.item.challengeTab||c.origin?.tab)===tab).length;
        add(totals,"div",group[0].category+" count · "+old+" → "+(old+n+group.length)+(n?" · "+n+" already pending":""));
      }
      const base=changes[0].row.challengeCredit.counters.find(c=>c.challengeCounter==="overall").value;
      add(totals,"div","Overall count · "+base+" → "+(base+queued.length+changes.length)+(queued.length?" · Includes pending":""));
    }
    function drawChoices(){
      choices.replaceChildren();
      const term=search.value.trim().toLowerCase();
      const matches=rows.filter(({row,category})=>[name(row),row.label,row.description,category].join(" ").toLowerCase().includes(term));
      for(const {row,category} of matches){
        const label=add(choices,"label","","challenge-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=state.challengeSelection.has(row.challengeKey);
        add(label,"span",category+" · "+row.challengeNumber+" · "+name(row));
        tick.onchange=()=>{
          if(tick.checked)state.challengeSelection.add(row.challengeKey);
          else state.challengeSelection.delete(row.challengeKey);
          preview();
        };
      }
      if(!matches.length)add(choices,"p","No matching objectives.","muted");
    }
    function read(tab){
      if(!requests.has(tab.id)){
        const params=new URLSearchParams({section:tab.section,domain:"challenges",subnav:tab.id,limit:500});
        requests.set(tab.id,api("/api/fields?"+params,{signal:abort.signal}).then(response=>{
          if(!Array.isArray(response.fields)||response.fields.length!==response.total||response.fields.some(r=>!r.challengeKey))
            throw Error("Challenge records could not be loaded.");
          return response.fields.map(row=>({row,tab:tab.id,category:tab.title}));
        }).catch(error=>{requests.delete(tab.id);throw error;}));
      }
      return requests.get(tab.id);
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      manual.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      totals.replaceChildren();
      count.textContent="Reading challenge records…";
      try{
        const selected=scope.value==="current"?visible:scope.value==="category"?await read(current):(await Promise.all(tabs.map(read))).flat();
        if(abort.signal.aborted||request!==generation)return;
        rows=selected;
        loading=false;
        if(!manual.hidden)drawChoices();
        preview();
      }catch(error){
        if(!abort.signal.aborted&&request===generation)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    search.oninput=drawChoices;
    review.ontoggle=preview;
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".challenge-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function challengeGuide(list,table,body,fields){
  table.classList.add("challenge-records");
  const rows=Array.from(body.rows);
  const controls=[];
  const nav=document.createElement("nav");
  nav.className="challenge-jump";
  nav.setAttribute("aria-label","Jump to objective");
  const names=document.createElement("select");
  names.className="challenge-names";
  names.setAttribute("aria-label","Jump to challenge by name");
  names.add(new Option("Find an objective by name…",""));
  names.onchange=()=>{
    const target=nav.children[names.selectedIndex-1];
    names.selectedIndex=0;
    target?.click();
  };
  let done=0;
  for(const [index,field] of fields.entries()){
    const row=rows[index];
    const heading=row.querySelector(".record-label strong");
    const number=document.createElement("span");
    number.className="objective-number";
    number.textContent=String(field.challengeNumber).padStart(2,"0");
    if(field.orderHint){
      heading.textContent=field.description;
      heading.nextElementSibling.textContent=field.label;
    }
    heading.prepend(number);
    const completed=field.values.some(v=>v.label==="Actual in save"&&v.value==="Yes");
    if(completed)done++;
    row.dataset.complete=String(completed);
    const check=row.querySelector('input[type="checkbox"]:enabled');
    if(check)controls.push(check);
    const jump=document.createElement("button");
    jump.type="button";
    jump.textContent=number.textContent;
    const caption=heading.textContent.slice(number.textContent.length);
    const option=new Option("",number.textContent);
    names.add(option);
    const render=()=>{
      const status=completed?"Complete":check?.checked?"Pending":"Remaining";
      jump.dataset.status=status;
      jump.title=jump.textContent+" · "+caption+" · "+status;
      option.textContent=jump.title;
      jump.setAttribute("aria-label",jump.title);
      row.dataset.staged=String(status==="Pending");
    };
    check?.addEventListener("change",render);
    render();
    jump.onclick=()=>{
      if(row.hidden)bar.querySelector("button").click();
      (check||heading).tabIndex=check?0:-1;
      (check||heading).focus({preventScroll:true});
      row.scrollIntoView({block:"center"});
    };
    nav.append(jump);
    if(field.challengeScores?.length){
      const scores=document.createElement("div");
      scores.className="challenge-scores";
      const tip=document.createElement("small");
      tip.textContent="Edits affect this tracker only. Completing the objective replaces it.";
      const reset=document.createElement("button");
      reset.type="button";reset.className="secondary";reset.textContent="Restore tracker";
      const changed=()=>reset.hidden=!field.challengeScores.some(v=>v.path&&state.pending.has(pendingKey(v)));
      const restore=[];
      for(const score of field.challengeScores){
        const c=renderRecordControl({...score},score.recordName||caption);
        if(c.input){
          c.input.id="objective-score-"+index+"-"+scores.childElementCount;
          c.input.setAttribute("aria-label",caption+" · "+score.label);
          c.control.querySelector("label").htmlFor=c.input.id;
          bindPendingInput(c.input,c.item);
          restore.push(()=>{
            if(!state.pending.has(pendingKey(c.item)))return;
            if(c.input.type==="checkbox")c.input.checked=score.value;
            else c.input.value=c.input.dataset.expectedDisplay;
            c.input.dispatchEvent(new Event("input",{bubbles:true}));
          });
        }
        scores.append(c.control);
        if(score.sourceStatPath&&score.expected?.[1]!=null){
          const fact=document.createElement("small");
          fact.className="challenge-source";
          fact.id="tracker-source-"+index+"-"+scores.childElementCount;
          fact.textContent="Saved Stats value · "+score.expected[1];
          c.input?.setAttribute("aria-describedby",fact.id);
          scores.append(fact);
        }
      }
      reset.onclick=()=>{for(const revert of restore)revert();changed();};
      scores.addEventListener("input",changed);
      scores.addEventListener("change",changed);
      scores.append(tip,reset);
      changed();
      heading.parentElement.append(scores);
    }
  }
  const bar=document.createElement("div");
  bar.className="challenge-guide";
  const progress=document.createElement("strong");
  progress.textContent="Completed · "+done+" / "+rows.length+(state.query?" shown":"");
  bar.append(progress);
  const action=(text,handler)=>{
    const button=document.createElement("button");
    button.type="button";button.className="secondary";button.textContent=text;
    button.onclick=handler;
    bar.append(button);
    return button;
  };
  if(done&&done<rows.length){
    const show=remaining=>{
      for(const row of rows)row.hidden=remaining&&row.dataset.complete==="true";
      all.setAttribute("aria-pressed",String(!remaining));
      left.setAttribute("aria-pressed",String(remaining));
    };
    const all=action("All",()=>show(false));
    const left=action("Remaining · "+(rows.length-done),()=>show(true));
    show(false);
  }
  const meter=document.createElement("div");
  meter.className="challenge-meter";
  meter.setAttribute("aria-hidden","true");
  for(const jump of nav.children){
    const segment=document.createElement("span");
    segment.className=jump.dataset.status;
    meter.append(segment);
  }
  bar.append(meter,names,nav);
  renderChallengeBulk(bar,fields,row=>!rows[fields.indexOf(row)]?.hidden);
  if(controls.length){
    const reset=action("",()=>{
      for(const input of controls)if(input.checked&&!input.disabled)input.click();
      sync();
    });
    function sync(){
      const selected=controls.filter(c=>c.checked&&!c.disabled).length;
      for(const [i,row] of rows.entries()){
        meter.children[i].className=row.dataset.complete==="true"?"Complete":
          row.dataset.staged==="true"?"Pending":"Remaining";
      }
      reset.hidden=!selected;
      reset.textContent="Restore "+selected+" pending";
      progress.textContent="Saved · "+done+" / "+rows.length+(state.query?" shown":"")+(selected?"  →  "+(done+selected)+" selected":"");
    }
    body.addEventListener("input",sync);
    body.addEventListener("change",sync);
    sync();
  }
  const hint=document.createElement("small");
  hint.textContent="Jump by name or number. Green means saved, teal means pending. Check full conditions in-game."+
    (done?" Completed entries lack their prior tracker. Undo restores changes made in this session.":"");
  bar.append(hint);
  list.append(bar);
}

function planRobberyBulk(rows, operation, threshold, pending){
  const flag=operation.type==="flag";
  return rows.map(row=>{
    const result={name:row.label, note:row.description};
    const item=row.values.find(value=>value.label===operation.label);
    if(!item?.path||item.readOnly)return {...result,reason:"No verified saved field for this action"};
    const newLocation=flag&&!hasSavedLocationFlag(row);
    if(newLocation&&(!operation.create||!operation.value||row.inferred))
      return {...result,reason:row.inferred?"Inferred branch · Bulk creation unavailable":"No saved location record"};
    const key=pendingKey(item);
    if(pending.has(key))return {...result,reason:"Already has a pending edit"};
    if(!flag&&threshold===null)return {...result,reason:"Enter a minimum count"};
    if(!flag&&BigInt(item.value)>=BigInt(threshold))return {...result,reason:"Saved count kept · "+item.value};
    const value=flag?operation.value:threshold;
    if(item.value===value)return {...result,reason:value?"Already checked":"Already unchecked"};
    const show=x=>flag?x?"On":"Off":String(x);
    const description=(newLocation?"Add location record · ":"")+operation.label+" · "+show(item.value)+" → "+show(value);
    return {...result,description,key,change:{item:{...item,recordName:row.label,robberyBulk:true,robberyCreate:newLocation},value,
      expected:item.value,description,origin:{area:"robberies",tab:row.robberyKey.split("/")[0]}}};
  });
}

function renderRobberyBulk(container,visibleRows,currentFlag){
  const add=(parent,tag,text="",className="")=>{
    const node=document.createElement(tag);
    node.textContent=text;
    if(className)node.className=className;
    parent.append(node);
    return node;
  };
  const title="Edit robbery locations in bulk";
  const open=add(container,"button",title,"secondary robbery-bulk-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const controller=new AbortController();
    const revision=state.revision;
    const tab=state.selectedSubnav;
    const section=state.selectedSection;
    const categories=state.domains.find(domain=>domain.id==="robberies").subnav;
    const selected=new Set();
    const pages=new Map();
    const dialog=add(document.body,"dialog","","robbery-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    const help=add(dialog,"p","","muted");
    const controls=add(dialog,"div","","robbery-bulk-controls");
    function select(label, options){
      const field=add(add(controls,"label",label+" "),"select");
      for(const [key,name] of options)add(field,"option",name).value=key;
      return field;
    }
    const field=select("Field",["Fully hit","Hit","Register","Safe","Vault","Robberies","Visits"].map(name=>[name,name]));
    field.value=currentFlag?.()||"Robberies";
    const action=select("Action",[["on","Check"],["off","Uncheck"]]);
    const scope=select("Scope",[["current","Current filter"],["category","Current category"],
      ["all","All categories"],["selected","Pick locations"]]);
    const minimum=add(controls,"label","Minimum count ");
    const input=add(minimum,"input");
    input.type="text";
    input.inputMode="numeric";
    const creating=add(controls,"label");
    const create=add(creating,"input");
    create.type="checkbox";
    add(creating,"span","Add verified missing location records");
    const choices=add(dialog,"div","","robbery-bulk-choices");
    const count=add(dialog,"p","","robbery-bulk-count");
    count.setAttribute("aria-live","polite");
    const details=add(dialog,"details","","robbery-bulk-details");
    add(details,"summary","Review changes and skips");
    const lines=add(details,"ul");
    const actions=add(dialog,"div","","robbery-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{controller.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], generation=0, loading=true;
    const threshold=()=>{
      const raw=input.value.trim();
      return /^\d{1,10}$/.test(raw)&&BigInt(raw)<=4294967295n?Number(raw):null;
    };
    const flag=()=>!['Robberies','Visits'].includes(field.value);
    const allowCreate=()=>flag()&&action.value==="on";
    const plan=()=>planRobberyBulk(rows.filter(row=>scope.value!=="selected"||selected.has(row.robberyKey)),
      {label:field.value,type:flag()?"flag":"count",value:action.value==="on",create:allowCreate()&&create.checked},threshold(),state.pending);
    function preview(){
      action.parentElement.hidden=!flag();
      creating.hidden=!allowCreate();
      minimum.hidden=flag();
      help.textContent=flag()?"Change only the selected flag. Adding records is optional and available for verified branches. The game may treat a new record differently from playing the location. Other flags and counters stay as saved.":
        "Raise matching branch counts to the minimum you enter. Higher counts, location flags, and category totals stay as saved.";
      if(loading)return;
      const valid=flag()||threshold()!==null;
      const result=plan();
      const ready=result.filter(row=>row.change).length;
      count.textContent=valid?ready+" to change · "+(result.length-ready)+" skipped":"Enter a whole number from 0 to 4,294,967,295.";
      stage.disabled=!valid||!ready;
      lines.replaceChildren();
      if(details.open)for(const row of result)add(lines,"li",[row.name,row.note,row.reason||row.description].filter(Boolean).join(" · "),row.reason?"muted":"");
    }
    function drawChoices(){
      for(const row of rows){
        const label=add(choices,"label","","robbery-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=selected.has(row.robberyKey);
        add(label,"span",[row.label,row.description||row.sectionName].filter(Boolean).join(" · "));
        tick.onchange=()=>{
          if(tick.checked)selected.add(row.robberyKey);
          else selected.delete(row.robberyKey);
          preview();
        };
      }
    }
    function read(id){
      if(!pages.has(id))pages.set(id,api(`/api/fields?section=${encodeURIComponent(section)}&domain=robberies&subnav=${encodeURIComponent(id)}&limit=200`,
        {signal:controller.signal}).then(payload=>{
        if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total||payload.fields.some(row=>!row.robberyKey))
          throw Error("The saved robbery locations could not be loaded.");
        return payload.fields;
      }).catch(error=>{pages.delete(id);throw error;}));
      return pages.get(id);
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      choices.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      count.textContent="Reading robbery locations…";
      preview();
      try{
        const data=scope.value==="current"?visibleRows():scope.value==="category"?await read(tab):
          (await Promise.all(categories.map(category=>read(category.id)))).flat();
        if(controller.signal.aborted||request!==generation)return;
        rows=data;
        loading=false;
        if(!choices.hidden)drawChoices();
        preview();
      }catch(error){
        if(!controller.signal.aborted&&request===generation)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    field.onchange=action.onchange=create.onchange=input.oninput=details.ontoggle=preview;
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".robbery-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function renderBranchCoverage(list,data){
  const panel=document.createElement("section");
  panel.className="branch-coverage";
  panel.setAttribute("aria-label","Saved category coverage");
  for(const [label,value] of [
    ["Fully hit counter",(data.counter??"—")+" / "+data.target],
    ["Mapped branches",data.mapped],["Fully hit flags",data.flagged],["No flag record",data.missing]
  ]){
    const tile=document.createElement("div");
    const number=document.createElement("strong");
    number.textContent=value??"Unknown";
    tile.append(label,number);
    panel.append(tile);
  }
  const notes=[];
  if(data.story)notes.push("One story location has counters only.");
  if(data.unmapped)notes.push(data.unmapped+(data.unmapped===1?" location is":" locations are")+" still unmapped.");
  if(data.vaultTarget!=null)notes.push("Vault target "+data.vaultTarget+".");
  if(data.flagged==null)notes.push("Location flags unavailable.");
  if(notes.length){
    const note=document.createElement("small");
    note.textContent=notes.join(" ");
    panel.append(note);
  }
  list.append(panel);
}

function robberyLocationFilters(list,body,fields,columns){
  const flags=["Fully hit","Hit","Register","Safe","Vault"].filter(k=>columns.includes(k));
  if(!flags.length){
    if(fields.some(row=>row.robberyKey))renderRobberyBulk(list,()=>fields);
    return;
  }
  const panel=document.createElement("section");
  panel.className="robbery-flags";
  panel.setAttribute("aria-label","Saved location flags");
  const tabs=document.createElement("div"),filters=document.createElement("div");
  const note=document.createElement("small");
  const rows=Array.from(body.rows);
  const actions=document.createElement("aside");
  actions.className="robbery-selection";
  let activeFlag=flags[0];
  let refresh=()=>{};
  const values=key=>fields.map(r=>{
    const v=r.values.find(i=>i.label===key);
    return hasSavedLocationFlag(r) && typeof v?.value==="boolean"?v.value:null;
  });
  const button=(area,label,fn)=>{
    const b=document.createElement("button");
    b.type="button";b.className="secondary";b.textContent=label;
    b.onclick=()=>{for(const t of area.children)t.setAttribute("aria-pressed",String(t===b));fn();};
    area.append(b);return b;
  };
  for(const key of flags){
    const data=values(key);
    const saved=data.filter(x=>x===true).length;
    const unset=data.filter(x=>x===false).length;
    const unknown=data.length-saved-unset;
    button(tabs,key+" · "+(saved+unset?saved+"/"+(saved+unset):"—"),()=>{
      activeFlag=key;
      filters.replaceChildren();
      const column=columns.indexOf(key);
      for(const row of rows)for(const cell of row.cells)cell.classList.toggle("flag-column",cell.cellIndex===column);
      actions.replaceChildren();
      const cells=()=>rows.flatMap((row,i)=>{
        const tick=row.cells[column]?.querySelector("input[type=checkbox]:enabled");
        const item=fields[i].values.find(v=>v.label===key);
        return !row.hidden && tick && data[i]!==null?[{tick,saved:data[i],item}]:[];
      });
      const tools=[];
      for(const [caption,value] of [["Check",true],["Uncheck",false],["Restore",null]]){
        const b=document.createElement("button");
        b.className="secondary";b.type="button";
        const candidates=()=>cells().filter(({tick,saved,item})=>tick.checked!==(value??saved)&&
          (value===null||!state.pending.has(pendingKey(item))));
        b.onclick=()=>{
          const edits=candidates();
          if(!edits.length || !confirm(caption+" "+key+" for "+edits.length+" visible saved locations? Other flags and category counters stay unchanged. Review before applying."))return;
          for(const {tick} of edits)tick.click();
          refresh();
        };
        actions.append(b);
        tools.push(()=>{const n=candidates().length;b.disabled=n===0;b.textContent=caption+" "+key+" · "+n;});
      }
      refresh=()=>{actions.hidden=!cells().length;for(const update of tools)update();};
      function filter(title,predicate){
        return button(filters,title,()=>{
          rows.forEach((row,i)=>row.hidden=!predicate(data[i]));
          refresh();
        });
      }
      filter("All · "+data.length,()=>true).click();
      if(unset)filter("Unchecked · "+unset,x=>x===false);
      if(saved)filter("Checked · "+saved,x=>x===true);
      if(unknown)filter("No record · "+unknown,x=>x===null);
      note.textContent=(saved+unset?key+" · "+saved+" checked in "+(saved+unset)+" saved records.":"No saved "+key+" flags for this list.")+
        (unknown&&saved+unset?" "+unknown+" without a verified flag.":"")+" Filters update on Apply.";
      if(fields.some(r=>r.hasLocationFlag===false&&r.values.some(v=>v.label===key&&typeof v.value==="boolean")))
        note.textContent+=" Tick a box marked Can add to create the record.";
      if(!state.query&&!state.menu?.[0]?.locationCoverage){
        const counter=state.menu?.[0]?.values.find(v=>v.label.startsWith("Locations fully hit / "));
        const total=Number(counter?.label.split("/ ")[1]);
        if(total>fields.length)note.textContent+=" The game lists "+total+" locations. "+fields.length+" are in this list.";
      }
    });
  }
  const draft=document.createElement("output");
  const count=()=>{
    const changed=fields.filter(r=>r.values.some(v=>v.path&&state.pending.has(pendingKey(v)))).length;
    refresh();
    draft.textContent=changed?"Locations with pending edits · "+changed:"";
    draft.hidden=!changed;
  };
  body.addEventListener("input",count);
  body.addEventListener("change",count);
  count();
  panel.append(tabs,filters,actions,note,draft);
  const jump=document.createElement("select");
  jump.className="branch-jump";
  jump.setAttribute("aria-label","Jump to branch");
  jump.add(new Option("Jump to branch…",""));
  fields.forEach((field,i)=>{
    const option=new Option([field.label,field.description].filter(Boolean).join(" · "),String(i));
    jump.add(option);
  });
  jump.onchange=()=>{
    if(!jump.value)return;
    const row=rows[Number(jump.value)];
    jump.selectedIndex=0;
    if(row.hidden)filters.firstElementChild.click();
    const input=row.querySelector(".flag-column input:enabled")||row.querySelector("input:enabled");
    if(!input)row.tabIndex=-1;
    (input||row).focus({preventScroll:true});
    row.scrollIntoView({block:"center"});
  };
  panel.append(jump);
  if(fields.some(row=>row.robberyKey))renderRobberyBulk(panel,()=>fields.filter((_,index)=>!rows[index].hidden),()=>activeFlag);
  tabs.firstChild.click();
  list.append(panel);
}

function renderRobberyDetails(list,groups,history){
  let matched=0;
  const disclosure=(parent,title,cls)=>{
    const details=document.createElement("details");
    details.className=cls;
    const summary=document.createElement("summary");
    summary.textContent=title;
    details.append(summary);
    parent.append(details);
    return details;
  };
  const active=group=>group.rows.some(row=>row.values.some(field=>state.pending.has(pendingKey(field)) ||
    (state.reviewTarget?.mode==="robbery" && state.reviewTarget.path===field.path)));
  const query=state.query.trim().toLowerCase();
  const matchesGroup=group=>!!query && [group.label, ...group.rows.flatMap(row=>[row.label,...row.values.map(v=>v.label)])]
    .some(text=>text?.toLowerCase().includes(query));
  const category=groups.find(group=>group.id==="category");
  if(history.length){
    const details=disclosure(list,"All robberies · Hold-ups, cash and county counts","robbery-history");
    const term=state.query.trim().toLowerCase();
    const matches=term?history.filter(row=>[row.label,row.description,...row.values.map(v=>v.label)]
      .some(text=>text?.toLowerCase().includes(term))):[];
    matched=matches.length;
    const rows=matches.length&&!active({rows:history})?matches:history;
    details.open=active({rows:history})||!!matches.length;
    const note=document.createElement("p");
    note.className="muted";
    note.textContent="Shared across all robbery tabs. Where totals are linked, edit either the players or Total in one batch. A dash means no matching counter.";
    details.append(note);
    for(const group of new Set(rows.map(row=>row.description))){
      const heading=document.createElement("h3");
      heading.textContent=group;
      details.append(heading);
      renderGroupedTable(details,rows.filter(row=>row.description===group),"Record");
    }
  }
  if(category){
    const details=disclosure(list,"Robbery details","robbery-details");
    details.open=active(category)||matchesGroup(category);
    renderGroupedTable(details,category.rows,"Target");
  }
  const others=groups.filter(group=>group.id!=="category");
  const branches=state.menu?.[0]?.extraBranches||[];
  if(others.length||branches.length){
    const details=disclosure(list,"Other saved robbery categories","robbery-other-details");
    details.open=state.openOtherRobberies || others.some(active)||others.some(matchesGroup);
    const visible=branches.filter(row=>!query||[row.label,row.description,"Extra branches",...row.values.map(v=>v.label)].join(" ").toLowerCase().includes(query));
    if(visible.length){
      const panel=disclosure(details,"Extra branches · "+visible.length,"branch-extra");
      panel.open=!!query||active({rows:visible});
      if(panel.open)details.open=true;
      if(query)matched+=visible.length;
      const info=document.createElement("p");
      info.className="muted";
      info.textContent="Flags are shown independently. A dash means no verified flag. Editing a branch counter leaves flags and category totals unchanged.";
      const grid=document.createElement("div");
      grid.className="branch-grid";
      panel.append(info,grid);
      for(const [index,row] of visible.entries()){
        const card=document.createElement("section");
        const title=document.createElement("strong");
        title.textContent=row.label;
        const kind=document.createElement("small");
        kind.textContent=row.description;
        const flags=document.createElement("div");
        flags.className="branch-bits";
        card.append(title,kind,flags);
        for(const entry of row.values){
          if(entry.readOnly){
            const badge=document.createElement("span");
            badge.dataset.saved=String(entry.value);
            badge.textContent=entry.label+" "+(entry.value===true?"✓":entry.value===false?"×":"—");
            badge.setAttribute("aria-label",entry.label+" · "+(entry.value===true?"Yes":entry.value===false?"No":"Unknown"));
            flags.append(badge);
          }else{
            const {control,input,item}=renderRecordControl({...entry},row.label);
            if(input){
              input.id="extra-branch-"+index+"-"+entry.label;
              input.setAttribute("aria-label",row.label+" · "+entry.label);
              control.querySelector("label").htmlFor=input.id;
              bindPendingInput(input,item);
            }
            card.append(control);
          }
        }
        grid.append(card);
      }
    }
    if(state.openOtherRobberies){
      state.openOtherRobberies=false;
      details.firstElementChild.focus();
    }
    const note=document.createElement("p");
    note.className="muted";
    note.textContent="These counters leave location flags unchanged. All robberies → Vaults → Unique robbed is also the Vaults Hit counter in Stats → Completion.";
    details.append(note);
    for(const scope of new Set(others.map(group=>group.scope))){
      const heading=document.createElement("h3");
      heading.textContent=scope;
      details.append(heading);
      for(const group of others.filter(group=>group.scope===scope)){
        const table=disclosure(details,group.label,"robbery-secondary-category");
        table.open=active(group)||matchesGroup(group);
        renderGroupedTable(table,group.rows,"Target");
      }
    }
  }else if(state.selectedSubnav!=="convenience"){
    const other=document.createElement("button");
    other.type="button";
    other.className="secondary robbery-other-link";
    other.textContent="Other saved robbery categories";
    other.onclick=()=>{
      const home=state.domains.find(domain=>domain.id==="robberies")?.subnav.find(tab=>tab.id==="convenience");
      if(!home)return;
      state.openOtherRobberies=true;
      selectSubnav(home);
    };
    list.append(other);
  }
  return matched+groups.filter(matchesGroup).length;
}

function renderShootingCounters(list,rows){
  const details=document.createElement("details");
  details.className="range-counter-details";
  const summary=document.createElement("summary");
  summary.textContent="Saved shooting range counters";
  details.append(summary);
  details.open=Boolean(state.openRangeCounters || rows.some(row=>row.values.some(field=>
    state.pending.has(pendingKey(field)) ||
    (state.reviewTarget?.mode==="range_counter" && state.reviewTarget.path===field.path))));
  const note=document.createElement("p");
  note.className="muted";
  note.textContent="Editing a total leaves individual trophies and access flags unchanged. Trophy edits update linked totals. Overall Gold is also the linked counter in Stats → Completion.";
  details.append(note);
  for(const name of new Set(rows.map(row=>row.description))){
    const heading=document.createElement("h3");
    heading.textContent=name;
    details.append(heading);
    renderGroupedTable(details,rows.filter(row=>row.description===name),"Record");
  }
  if(state.selectedTertiary==="griffin"){
    const overall=document.createElement("button");
    overall.type="button";
    overall.className="secondary";
    overall.textContent="Overall counters at Rodgers";
    overall.onclick=()=>{
      const venues=state.domains.find(domain=>domain.id==="activities")?.subnav
        .find(tab=>tab.id==="shooting-ranges")?.children;
      const index=venues?.findIndex(venue=>venue.id==="rodgers");
      if(!(index>=0))return;
      state.openRangeCounters=true;
      $("#carCategories").children[index]?.click();
    };
    details.append(overall);
  }
  list.append(details);
  if(state.openRangeCounters){
    state.openRangeCounters=false;
    summary.focus();
  }
}

function renderFieldRow(field) {
  const row = document.createElement("div");
  row.className = "field-row";
  const name = document.createElement("div");
  name.className = "field-name";
  name.innerHTML = `<span class="field-section">${escapeHtml(field.sectionName)} · ${escapeHtml(field.kind || field.type)}</span><strong>${escapeHtml(field.label)}</strong><span>${escapeHtml(field.valueLabel || field.description || "")}</span><details><summary>Technical path</summary><span>${escapeHtml(field.path)}</span></details>`;
  const input = inputFor(field);
  const type = document.createElement("span");
  type.className = "type";
  type.textContent = field.type;
  const controls = document.createElement("div");
  controls.className = "field-actions";
  controls.append(type);
  row.append(name, input, controls);
  bindPendingInput(input, field);
  return row;
}

function renderStandardTable(list, fields) {
  const table = document.createElement("table");
  table.className = "editor-table standard-table";
  const head = document.createElement("thead");
  const headerRow = document.createElement("tr");
  for (const label of ["Record", "Value", "Type"]) {
    const th = document.createElement("th");
    th.textContent = label;
    headerRow.append(th);
  }
  head.append(headerRow);
  table.append(head);

  const body = document.createElement("tbody");
  for (const field of fields) {
    const row = document.createElement("tr");
    const label = document.createElement("td");
    label.className = "record-label";
    label.innerHTML = `<strong>${escapeHtml(field.label)}</strong><span>${escapeHtml(field.valueLabel || field.description || field.sectionName)}</span>`;
    const value = document.createElement("td");
    const input = inputFor(field);
    bindPendingInput(input, field);
    value.append(input);
    const type = document.createElement("td");
    type.className = "table-type";
    type.textContent = field.type;
    row.append(label, value, type);
    body.append(row);
  }
  table.append(body);
  list.append(table);
}

// A phone keyboard can shrink only the visual viewport, leaving the layout at full height.
function revealWalletAmount(){
  const input=document.activeElement, viewport=window.visualViewport;
  const box=input?.closest?.(".wallet-amount");
  const panel=$("#editorPanel");
  if(!box || !viewport || window.innerWidth>600 || viewport.height>=window.innerHeight-80){
    panel?.style?.removeProperty("--wallet-inset");
    return;
  }
  panel.style.setProperty("--wallet-inset",Math.ceil(window.innerHeight-viewport.height)+"px");
  const top=viewport.offsetTop+8, bottom=viewport.offsetTop+viewport.height-12;
  box.scrollIntoView({block:"nearest",inline:"nearest"});
  const bounds=box.getBoundingClientRect();
  if(bounds.bottom>bottom)window.scrollBy(0,Math.ceil(bounds.bottom-bottom));
  else if(bounds.top<top)window.scrollBy(0,Math.floor(bounds.top-top));
}
globalThis.visualViewport?.addEventListener("resize",()=>requestAnimationFrame(revealWalletAmount));

function bindTheftTimes(records,grouped){
  const inputs=new Map([...records.querySelectorAll("input[data-path]")].map(el=>[el.dataset.path,el]));
  const byClass=new Map();
  for(const field of grouped.flatMap(r=>r.values||[])){
    if(!field.theftTime || !inputs.has(field.path))continue;
    if(!byClass.has(field.theftClass))byClass.set(field.theftClass,{});
    byClass.get(field.theftClass)[field.theftTime]=inputs.get(field.path);
  }
  for(const [name,fields] of byClass){
    const {timeinstolen:a,timeincarjacked:b,timeinstolenorcarjacked:total}=fields;
    if(!a || !b || !total)continue;
    const cell=total.closest("tr").querySelector(".record-label .item-identity > div");
    const note=document.createElement("small");
    note.className="muted";
    note.setAttribute("aria-live","polite");
    const button=document.createElement("button");
    button.type="button";
    button.className="secondary";
    button.textContent="Use sum";
    button.setAttribute("aria-label",name+" · Use sum for combined time");
    const controls=document.createElement("div");
    controls.className="theft-sum";
    controls.append(note,button);
    cell.append(controls);
    function update(){
      button.disabled=true;
      try{
        const sum=BigInt(parseInput(a))+BigInt(parseInput(b));
        if(sum>9223372036854775807n){
          note.textContent="Sum exceeds the saved limit.";
          return;
        }
        note.textContent="Stolen + carjacked = "+sum;
        button.disabled=String(sum)===total.value;
        return String(sum);
      }catch{
        note.textContent="Check both time values.";
      }
    }
    for(const input of [a,b,total])input.addEventListener("input",update);
    button.onclick=()=>{
      const sum=update();
      if(sum===undefined || button.disabled)return;
      total.value=sum;
      total.dispatchEvent(new Event("input",{bubbles:true}));
      total.focus();
    };
    update();
  }
}

function bindPendingInput(input, field) {
  if(state.selectedDomain==="cheats" && state.selectedSubnav)
    field.cheatTab=state.selectedSubnav;
  function showIssue(message){
    if (!field.gameType && !field.raceUnsigned && !field.trialTime && field.mode!=="character" && field.mode!=="arcade_script" && field.mode!=="pocket_supply") return;
    let issue=input.parentElement?.querySelector(".race-input-error");
    if (message) {
      if(!issue){
        issue=document.createElement("small");
        issue.className="race-input-error";
        issue.setAttribute("role","alert");
        input.after(issue);
        if(document.activeElement===input && window.innerWidth<=600){
          requestAnimationFrame(()=>{
            if(!issue?.isConnected || document.activeElement!==input)return;
            const viewport=window.visualViewport;
            if(input.closest(".wallet-amount") && viewport && viewport.height<window.innerHeight-80){
              revealWalletAmount();
              return;
            }
            const bottom=viewport?viewport.height+viewport.offsetTop:window.innerHeight;
            if(issue.getBoundingClientRect().bottom>bottom-8)
              input.scrollIntoView({block:"center",inline:"nearest"});
            else issue.scrollIntoView({block:"nearest",inline:"nearest"});
          });
        }
      }
      issue.textContent=message;
      input.setAttribute("aria-invalid","true");
      if(input.closest?.(".wallet-box") && input.dataset.hint){
        issue.id=input.dataset.hint+"-issue";
        input.setAttribute("aria-describedby",issue.id+" "+input.dataset.hint);
      }
    } else {
      issue?.remove();
      input.removeAttribute("aria-invalid");
      if(input.dataset.hint)input.setAttribute("aria-describedby",input.dataset.hint);
    }
  }
  if(field.gameType || field.raceUnsigned || field.trialTime || field.mode==="character" || field.mode==="arcade_script" || field.mode==="pocket_supply"){
    const error=state.pending.get(pendingKey(field))?.error;
    if(input.parentElement)showIssue(error);
    else if(error)queueMicrotask(()=>{if(input.isConnected)showIssue(state.pending.get(pendingKey(field))?.error);});
  }
  const updatePending = () => {
    try {
      const value = parseInput(input);
      input.setCustomValidity("");
      showIssue("");
      const key = pendingKey(field);
      if (displayValue(field, value) === input.dataset.expectedDisplay) {
        state.pending.delete(key);
      } else {
        state.pending.set(key, { item: field, input, value });
      }
      refreshApplyButton();
    } catch (error) {
      input.setCustomValidity(error.message);
      showIssue(error.message);
      state.pending.set(pendingKey(field), { item: field, input, value: input.value, error: error.message });
      refreshApplyButton();
    }
  };
  input.addEventListener("input", updatePending);
  input.addEventListener("change", updatePending);
  if (field.type === "integer" && ["ms", "money", "dollars"].includes(field.unit)) {
    input.addEventListener("blur", () => {
      if (!state.pending.get(pendingKey(field))?.error) {
        input.value = formattedStat(field.unit, parseInput(input));
      }
    });
  }
}

function contactBulkRows(cards, totals){
  const raul=totals.flatMap(row=>row.contactHistoryPanel?row.values:row.values.filter(v=>v.label==="Raul")
    .map(v=>({...v,label:row.label})));
  return raul.length?[...cards,{label:"Raul · Fencing history",values:raul}]:cards;
}

function planContactBulk(rows, operation, threshold, pending){
  return rows.map(row=>{
    const result={name:row.label};
    const item=operation==="bret"?row.bretAuto:row.values.find(v=>v.contactBulkKind===operation);
    if(!item?.path||item.readOnly)return {...result,reason:"No verified saved field for this action"};
    const key=pendingKey(item);
    if(pending.has(key))return {...result,reason:"Already has a pending edit"};
    const make=(value, description)=>({...result,key,description,change:{item:{...item,contactBulk:true,recordName:row.label},
      value,expected:item.expected??item.value,description,origin:{area:"contacts",tab:null}}});
    if(operation==="bret"){
      if([...pending.values()].some(edit=>item.sourcePaths.includes(edit.item.path)))
        return {...result,reason:"Apply the pending deck counter or credit edit separately"};
      const desired=item.value.map(saved=>Math.max(saved,item.target));
      if(desired.every((value,i)=>value===item.value[i]))return {...result,reason:"Both deck counts already meet the target"};
      return make(true,"Contact count "+item.value[0]+" → "+desired[0]+" · Overall count "+item.value[1]+" → "+desired[1]);
    }
    if(threshold==null)return {...result,reason:"Enter a minimum count"};
    if(!/^\d+$/.test(String(item.value)))return {...result,reason:"Saved count unavailable"};
    if(BigInt(item.value)>=threshold)return {...result,reason:"Saved value kept · "+item.value};
    return make(String(threshold),item.label+" · "+item.value+" → "+threshold);
  });
}

function renderContactBulk(list,current){
  const add=(parent,tag,text="",className="")=>{
    const node=document.createElement(tag);
    node.textContent=text;
    if(className)node.className=className;
    parent.append(node);
    return node;
  };
  const title="Auto-set contact progress";
  const open=add(list,"button",title,"secondary contact-bulk-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const revision=state.revision;
    const controller=new AbortController();
    state.contactSelection??=new Set();
    const dialog=add(document.body,"dialog","","contact-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    const help=add(dialog,"p","","muted");
    const controls=add(dialog,"div","","contact-bulk-controls");
    function select(label, options){
      const field=add(add(controls,"label",label+" "),"select");
      for(const [key,text] of options)add(field,"option",text).value=key;
      return field;
    }
    const operation=select("Action",[["missions","Raise fence mission counts"],["vehicles","Raise vehicles fenced"],["bret","Bret’s target decks · 15"]]);
    const scope=select("Scope",[["current","Current filter"],["all","All contacts"],["selected","Pick contacts"]]);
    const minimum=add(controls,"label","Minimum count ");
    const entered=add(minimum,"input");
    entered.type="text";
    entered.inputMode="numeric";
    entered.autocomplete="off";
    const manual=add(dialog,"section","","contact-bulk-selection");
    const choices=add(manual,"div","","contact-bulk-choices");
    const count=add(dialog,"p","","contact-bulk-count");
    count.setAttribute("aria-live","polite");
    const detail=add(dialog,"details","","contact-bulk-details");
    add(detail,"summary","Review changes and skips");
    const lines=add(detail,"ul");
    const actions=add(dialog,"div","","contact-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{controller.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], all, generation=0, loading=true;
    const maximum=()=>operation.value==="missions"?2147483647n:4294967295n;
    const getMinimum=()=>{
      const raw=entered.value.trim();
      return /^\d{1,10}$/.test(raw)&&BigInt(raw)<=maximum()?BigInt(raw):null;
    };
    const plan=()=>planContactBulk(rows.filter(row=>scope.value!=="selected"||state.contactSelection.has(row.label)),
      operation.value,getMinimum(),state.pending);
    function preview(){
      const decks=operation.value==="bret";
      minimum.hidden=decks;
      help.textContent=decks?"Raise both deck counters to at least 15 and update checklist credit. Individual decks stay separate.":
        "Raise matching saved counts to the minimum you enter. Higher counts, sales and shared totals are kept.";
      if(loading)return;
      const valid=decks||getMinimum()!=null;
      const result=plan();
      const ready=result.filter(r=>r.change).length;
      count.textContent=valid?ready+" to change · "+(result.length-ready)+" skipped":
        "Enter a whole number from 0 to "+maximum().toLocaleString("en-US")+".";
      stage.disabled=!valid||!ready;
      lines.replaceChildren();
      if(detail.open)for(const r of result)add(lines,"li",r.name+" — "+(r.reason||r.description),r.reason?"muted":"");
    }
    function drawChoices(){
      choices.replaceChildren();
      for(const row of rows){
        const label=add(choices,"label","","contact-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=state.contactSelection.has(row.label);
        add(label,"span",row.label);
        tick.onchange=()=>{
          if(tick.checked)state.contactSelection.add(row.label);
          else state.contactSelection.delete(row.label);
          preview();
        };
      }
    }
    async function read(){
      const payload=await api("/api/fields?section=0635cbd9&domain=contacts&limit=500",{signal:controller.signal});
      if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total)throw Error("The saved contact records could not be loaded.");
      return contactBulkRows(payload.fields,payload.contactTotals||[]);
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      manual.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      count.textContent="Reading contact records…";
      preview();
      try{
        const data=scope.value==="current"?current:await (all??=read().catch(error=>{all=null;throw error;}));
        if(controller.signal.aborted||request!==generation)return;
        rows=data;
        loading=false;
        if(!manual.hidden)drawChoices();
        preview();
      }catch(error){
        if(!controller.signal.aborted&&request===generation)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    operation.onchange=entered.oninput=detail.ontoggle=preview;
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".contact-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function sharedSpeciesLink(parent,field,fromContact){
  if(!field?.path||field.mode!=="game_stat")return;
  const destination=state.domains.find(d=>d.id===(fromContact?"animals":"contacts"));
  if(!destination)return;
  const link=document.createElement("button");
  link.type="button";
  link.className="secondary species-link";
  link.textContent=fromContact?"View hunting totals":"View Bret Vogel";
  link.title="Open the same Species sold counter. Pending edits carry over.";
  link.onclick=()=>{
    selectDomain(destination,fromContact?"other":null);
    state.reviewTarget={session:state.session,request:fieldRequest,path:field.path,mode:field.mode};
  };
  parent.append(link);
}

function renderPhoneRecords(list, data, query=""){
  if(!data)return 0;
  const add=(parent,tag,text,cls)=>{
    const node=document.createElement(tag);if(text!=null)node.textContent=text;
    if(cls)node.className=cls;parent.append(node);return node;
  };
  const namePhones=phones=>phones.map(name=>name[0].toUpperCase()+name.slice(1)).join(", ");
  let matches=0;
  for(const [kind,title] of [["contacts","Phone directory"],["news","Published news"]]){
    const group=data[kind];
    if(!group)continue;
    const contacts=kind==="contacts";
    const searchText=row=>[title,row.name,row.status,namePhones(row.phones||[]),namePhones(row.targets||[]),contacts?"":row.read?"Read":"Unread"].join(" ").toLowerCase();
    const records=group.rows.filter(row=>searchText(row).includes(query));
    if(query&&!records.length)continue;
    matches+=records.length;
    const panel=add(list,"details",null,"phone-panel");panel.dataset.phonePanel=kind;
    const summary=add(panel,"summary",group.problem?title:title+" · "+(contacts?group.onPhones+" on phones · "+records.filter(r=>r.control).length+" available":""+group.rows.length+" published · "+group.unread+" unread"));
    if(group.problem){add(panel,"p",group.problem,"muted");continue;}
    panel.open=!!query||records.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
    add(panel,"p",contacts?"Contacts can be added or restored to the phones observed in saved story progress. This may change when the story advances.":"Only articles already published in this save are listed. Headlines may contain story spoilers.","muted");
    if(contacts&&group.unknown)add(panel,"p",`${group.unknown} other saved contacts have no verified name (${group.unknownOnPhones} currently on phones).`,"muted");
    const tools=add(panel,"div",null,"phone-filters");
    const search=add(tools,"input");search.type="search";search.placeholder=contacts?"Find a contact":"Find a headline";search.setAttribute("aria-label",search.placeholder);
    const filter=add(tools,"select");filter.setAttribute("aria-label",contacts?"Contact status":"News status");
    for(const [value,name] of contacts?[["all","All named contacts"],["available","Can add or restore"],["present","On phone"],["restore","Removed by story"],["add","Not in save"]]:[["all","All published"],["unread","Unread"],["read","Read"]])filter.add(new Option(name,value));
    const bulk=add(panel,"div",null,"phone-bulk");
    const primary=add(bulk,"button",contacts?"Add / restore matching":"Mark matching read","secondary");primary.type="button";
    const secondary=add(bulk,"button",contacts?"Clear matching drafts":"Mark matching unread","secondary");secondary.type="button";
    const status=add(bulk,"span",null,"muted");status.setAttribute("aria-live","polite");
    const scroll=add(panel,"div",null,"phone-table-wrap");
    const table=add(scroll,"table",null,"phone-table");
    const head=add(add(table,"thead"),"tr");
    for(const caption of contacts?["Contact","Saved phones","Action"]:["Headline","Saved","Read"])add(head,"th",caption).scope="col";
    const rows=add(table,"tbody");
    const footer=add(panel,"div",null,"phone-pages");
    const prev=add(footer,"button","Previous","secondary");prev.type="button";
    const count=add(footer,"span",null,"muted");count.setAttribute("aria-live","polite");
    const next=add(footer,"button","Next","secondary");next.type="button";
    let offset=0;
    const field=row=>({...row.control,recordName:row.name,sectionName:title});
    const value=row=>state.pending.get(pendingKey(row.control))?.value??row.control.value;
    const matching=()=>records.filter(row=>searchText(row).includes(search.value.trim().toLowerCase())&&
      (filter.value==="all"||(contacts?filter.value==="available"?!!row.control:filter.value==="present"?row.phones.length:row.control?.expected[0]===filter.value:
        row.read===(filter.value==="read"))));
    function updateStatus(){
      const current=matching().filter(row=>row.control);
      const n=current.filter(row=>value(row)!==true).length;
      const m=current.filter(row=>value(row)!==false).length;
      primary.disabled=!n;secondary.disabled=!m;
      status.textContent=current.length+" editable in matching records · "+current.filter(row=>state.pending.has(pendingKey(row.control))).length+" pending";
    }
    function draw(){
      const found=matching(),size=12;
      offset=Math.min(offset,Math.max(0,Math.floor((found.length-1)/size)*size));rows.replaceChildren();
      for(const row of found.slice(offset,offset+size)){
        const tr=add(rows,"tr");
        add(tr,"th",row.name).scope="row";
        add(tr,"td",contacts?namePhones(row.phones)||row.status:row.read?"Read":"Unread",row.phones?.length||row.read?"good":"muted");
        const action=add(tr,"td");
        if(row.control){
          const item=field(row),tick=inputFor(item);
          const label=add(action,"label");label.append(tick);
          tick.setAttribute("aria-label",item.label);
          if(contacts)add(label,"span",(item.expected[0]==="add"?"Add to ":"Restore to ")+namePhones(row.targets));
          bindPendingInput(tick,item);tick.addEventListener("change",updateStatus);
        }else add(action,"span",contacts&&row.phones.length?"Already present":"Unverified","muted");
      }
      count.textContent=found.length?(offset+1)+"–"+Math.min(offset+size,found.length)+" of "+found.length:"No matching records";
      prev.disabled=offset===0;next.disabled=offset+size>=found.length;
      updateStatus();
    }
    function setMatching(desired){
      for(const row of matching().filter(row=>row.control)){
        const item=field(row),key=pendingKey(item);
        if(desired===item.value)state.pending.delete(key);
        else if(value(row)!==desired)state.pending.set(key,{item,value:desired,expected:item.expected});
      }
      draw();refreshApplyButton();
    }
    search.oninput=filter.onchange=()=>{offset=0;draw();};
    primary.onclick=()=>setMatching(true);secondary.onclick=()=>setMatching(false);
    prev.onclick=()=>{offset-=12;draw();};next.onclick=()=>{offset+=12;draw();};
    const review=records.findIndex(row=>row.control?.path===state.reviewTarget?.path);
    if(review>=0)offset=Math.floor(review/12)*12;
    draw();
  }
  return matches;
}

function renderSocialFeed(list,data,query=""){
  if(!data)return 0;
  const add=(parent,tag,text,cls)=>{
    const el=document.createElement(tag);if(text!=null)el.textContent=text;if(cls)el.className=cls;parent.append(el);return el;
  };
  const owners=[["lucia","Lucia"],["jason","Jason"]];
  const text=row=>["Social feed",row.name,...owners.filter(([who])=>row.owners[who]).map(([,name])=>name)].join(" ").toLowerCase();
  const records=data.rows.filter(row=>text(row).includes(query));
  if(query&&!records.length)return 0;
  const panel=add(list,"details",null,"phone-panel social-feed");
  add(panel,"summary",data.problem?"Social feed":`Social feed · ${data.rows.length} delivered posts`);
  if(data.problem){add(panel,"p",data.problem,"muted");return 0;}
  panel.open=!!query||records.some(r=>Object.values(r.owners).some(c=>c&&(state.pending.has(pendingKey(c))||state.reviewTarget?.path===c.path)));
  add(panel,"p","Only posts already delivered to each character can be marked read or unread. Dedicated story-event posts are excluded; their controls are in Story Recap. Captions may contain spoilers.","muted");
  const metrics=add(panel,"div",null,"feed-metrics");
  for(const [who,title] of owners)add(metrics,"span",`${title} · ${data.totals[who].delivered} delivered · ${data.totals[who].unread} unread`);
  if(data.excluded)add(panel,"p",`${data.excluded} delivered story-event posts are kept separate.`,"muted");
  const tools=add(panel,"div",null,"phone-filters");
  const search=add(tools,"input");search.type="search";search.placeholder="Find a feed caption";search.setAttribute("aria-label",search.placeholder);
  const owner=add(tools,"select");owner.setAttribute("aria-label","Feed character scope");
  for(const [k,v] of [["both","Both characters"],...owners])owner.add(new Option(v,k));
  const filter=add(tools,"select");filter.setAttribute("aria-label","Feed read status");
  for(const [k,v] of [["all","All delivered"],["unread","Saved unread"],["read","Saved read"]])filter.add(new Option(v,k));
  const bulk=add(panel,"div",null,"phone-bulk");
  const mark=add(bulk,"button","Mark matching read","secondary"),unmark=add(bulk,"button","Mark matching unread","secondary");
  mark.type=unmark.type="button";
  const status=add(bulk,"span",null,"muted");status.setAttribute("aria-live","polite");
  const table=add(add(panel,"div",null,"phone-table-wrap"),"table",null,"phone-table");
  const head=add(add(table,"thead"),"tr");for(const caption of ["Post caption","Lucia · Read","Jason · Read"])add(head,"th",caption).scope="col";
  const body=add(table,"tbody"),footer=add(panel,"div",null,"phone-pages");
  const prev=add(footer,"button","Previous","secondary"),count=add(footer,"span",null,"muted"),next=add(footer,"button","Next","secondary");
  prev.type=next.type="button";
  const size=12;let offset=0;
  const matchesOwner=(who,item)=>item&&(owner.value==="both"||owner.value===who)&&
    (filter.value==="all"||item.value===(filter.value==="read"));
  const matching=()=>records.filter(r=>text(r).includes(search.value.trim().toLowerCase())&&owners.some(([who])=>matchesOwner(who,r.owners[who])));
  const current=item=>state.pending.get(pendingKey(item))?.value??item.value;
  const scoped=()=>matching().flatMap(r=>owners.filter(([who])=>matchesOwner(who,r.owners[who])).map(([who])=>r.owners[who]));
  function update(){
    const items=scoped(),scope=owner.options[owner.selectedIndex]?.textContent||"Both characters";
    status.textContent=`${scope} · ${items.length} matching delivered states · ${items.filter(i=>state.pending.has(pendingKey(i))).length} pending`;
    mark.disabled=!items.some(i=>!current(i));unmark.disabled=!items.some(i=>current(i));
  }
  function draw(){
    const filtered=matching();offset=Math.min(offset,Math.max(0,Math.floor((filtered.length-1)/size)*size));body.replaceChildren();
    for(const row of filtered.slice(offset,offset+size)){
      const tr=add(body,"tr");add(tr,"th",row.name).scope="row";
      for(const [who,title] of owners){
        const cell=add(tr,"td"),item=row.owners[who];
        if(!item){add(cell,"span","Not delivered","muted");continue;}
        const label=add(cell,"label"),input=inputFor(item);
        input.setAttribute("aria-label",title+" · Read · "+row.name);label.append(input);
        const saved=add(label,"span",item.value?"Read":"Unread","muted");
        const refresh=()=>{const pending=state.pending.get(pendingKey(item));saved.textContent=pending?(pending.value?"Pending read":"Pending unread"):(item.value?"Read":"Unread");update();};
        bindPendingInput(input,item);input.disabled=!matchesOwner(who,item);input.addEventListener("change",refresh);refresh();
      }
    }
    count.textContent=filtered.length?`${offset+1}–${Math.min(offset+size,filtered.length)} of ${filtered.length} posts`:"No matching posts";
    prev.disabled=offset===0;next.disabled=offset+size>=filtered.length;update();
  }
  function setMatching(desired){
    for(const item of scoped()){
      const key=pendingKey(item);
      if(desired===item.value)state.pending.delete(key);
      else if(current(item)!==desired)state.pending.set(key,{item,value:desired,expected:item.expected,origin:{area:"contacts"}});
    }
    draw();refreshApplyButton();
  }
  search.oninput=owner.onchange=filter.onchange=()=>{offset=0;draw();};
  mark.onclick=()=>setMatching(true);unmark.onclick=()=>setMatching(false);
  prev.onclick=()=>{offset-=size;draw();};next.onclick=()=>{offset+=size;draw();};
  const review=records.findIndex(r=>Object.values(r.owners).some(c=>c?.path===state.reviewTarget?.path&&c));
  if(review>=0)offset=Math.floor(review/size)*size;
  draw();return records.length;
}

function renderPhoneCases(list,data,query=""){
  if(!data)return 0;
  const add=(parent,tag,text,cls)=>{const el=document.createElement(tag);if(text!=null)el.textContent=text;if(cls)el.className=cls;parent.append(el);return el;};
  const ownerName=who=>who[0].toUpperCase()+who.slice(1);
  const searchText=row=>[row.label,row.kind,ownerName(row.owner),row.state,"phone cases"].join(" ").toLowerCase();
  const records=data.rows.filter(row=>searchText(row).includes(query));
  if(query&&!records.length)return 0;
  const panel=add(list,"details",null,"phone-panel phone-cases");
  add(panel,"summary",`Phone cases · ${data.rows.filter(r=>r.state==="Owned").length} / ${data.rows.length} owned`);
  panel.open=!!query||records.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
  add(panel,"p","Adds missing case inventory only. Extra designs are catalogue-based and their in-game visibility is unverified. The current case, wallpaper, tints, and balances remain separate. Listed prices are informational.","muted");
  const tools=add(panel,"div",null,"phone-filters");
  const search=add(tools,"input");search.type="search";search.placeholder="Find a phone case";search.setAttribute("aria-label",search.placeholder);
  const owner=add(tools,"select");owner.setAttribute("aria-label","Phone case owner");
  for(const [k,v] of [["both","Both characters"],["lucia","Lucia"],["jason","Jason"]])owner.add(new Option(v,k));
  const design=add(tools,"select");design.setAttribute("aria-label","Case design");
  for(const label of ["All designs","Plain Color","Camo","Patterned","Branded"])design.add(new Option(label,label));
  const status=add(tools,"select");status.setAttribute("aria-label","Case ownership");
  for(const label of ["All","Missing","Owned","Unknown"])status.add(new Option(label,label));
  const bulk=add(panel,"div",null,"phone-bulk");
  const stage=add(bulk,"button","Add matching missing cases","secondary"),clear=add(bulk,"button","Clear matching drafts","secondary");
  stage.type=clear.type="button";
  const tally=add(panel,"p",null,"muted");tally.setAttribute("aria-live","polite");
  const prices=add(panel,"div",null,"feed-metrics");
  const table=add(add(panel,"div",null,"phone-table-wrap"),"table",null,"phone-table");
  const head=add(add(table,"thead"),"tr");for(const label of ["Case design","Character","Listed price","Saved ownership","Add"])add(head,"th",label).scope="col";
  const body=add(table,"tbody"),footer=add(panel,"div",null,"phone-pages");
  const prev=add(footer,"button","Previous","secondary"),count=add(footer,"span",null,"muted"),next=add(footer,"button","Next","secondary");
  prev.type=next.type="button";let offset=0;const size=12;
  const matching=()=>records.filter(r=>searchText(r).includes(search.value.trim().toLowerCase())&&(owner.value==="both"||r.owner===owner.value)&&
    (design.value==="All designs"||r.kind===design.value)&&(status.value==="All"||r.state===status.value));
  const editable=()=>matching().filter(r=>r.control);
  const priceText=rows=>{
    const subtotal=rows.reduce((n,r)=>n+(r.price??0),0),unpriced=rows.filter(r=>r.price==null).length;
    return "$"+subtotal.toLocaleString()+(unpriced?` · ${unpriced} no listed price`:"");
  };
  function update(){
    const matches=editable(),missing=matches.filter(r=>!state.pending.has(pendingKey(r.control)));
    tally.textContent=`${matches.length} matching missing cases · ${missing.length} available to add · ${priceText(missing)} listed prices`;
    stage.disabled=!missing.length;clear.disabled=!matches.some(r=>state.pending.has(pendingKey(r.control)));
    prices.replaceChildren();
    for(const who of ["lucia","jason"]){
      const selected=data.rows.filter(r=>r.owner===who&&r.control&&state.pending.has(pendingKey(r.control)));
      add(prices,"span",`${ownerName(who)} · ${selected.length} pending · ${priceText(selected)}`);
    }
  }
  function draw(){
    const found=matching();offset=Math.min(offset,Math.max(0,Math.floor((found.length-1)/size)*size));body.replaceChildren();
    for(const row of found.slice(offset,offset+size)){
      const tr=add(body,"tr"),label=add(tr,"th",row.label);label.scope="row";
      add(label,"small",row.observed?"Observed default":"Catalogue-based design","muted coupon-note");
      add(tr,"td",ownerName(row.owner));add(tr,"td",row.price==null?"—":"$"+row.price.toLocaleString());
      add(tr,"td",row.state,row.state==="Owned"?"good":"muted");const cell=add(tr,"td");
      if(row.control){
        const item=row.control,wrap=add(cell,"label"),input=inputFor(item);
        input.setAttribute("aria-label",`Add ${row.label} · ${ownerName(row.owner)}`);wrap.append(input);
        const label=add(wrap,"span","Add");bindPendingInput(input,item);
        const refresh=()=>{label.textContent=state.pending.has(pendingKey(item))?"Pending add":"Add";update();};
        input.addEventListener("change",refresh);refresh();
      }else if(row.reason)add(cell,"small",row.reason,"muted");
    }
    count.textContent=found.length?`${offset+1}–${Math.min(offset+size,found.length)} of ${found.length} cases`:"No matching cases";
    prev.disabled=offset===0;next.disabled=offset+size>=found.length;update();
  }
  stage.onclick=()=>{
    for(const row of editable())if(!state.pending.has(pendingKey(row.control))){const item=row.control;state.pending.set(pendingKey(item),{item,expected:item.expected,value:true,origin:{area:"contacts"}});}
    draw();refreshApplyButton();
  };
  clear.onclick=()=>{for(const r of editable())state.pending.delete(pendingKey(r.control));draw();refreshApplyButton();};
  search.oninput=owner.onchange=design.onchange=status.onchange=()=>{offset=0;draw();};
  prev.onclick=()=>{offset-=size;draw();};next.onclick=()=>{offset+=size;draw();};
  const review=records.findIndex(r=>r.control?.path===state.reviewTarget?.path&&r.control);if(review>=0)offset=Math.floor(review/size)*size;
  draw();return records.length;
}

function renderContacts(list, contacts) {
  const grid=document.createElement("div");
  grid.className="contact-grid";
  const nav=document.createElement("div");
  nav.className="contact-navigation";
  const jump=document.createElement("select");
  jump.setAttribute("aria-label","Jump to contact");
  jump.add(new Option("Jump to contact…",""));
  contacts.forEach((c,i)=>jump.add(new Option(c.label,String(i))));
  jump.onchange=()=>{
    if(!jump.value)return;
    const target=grid.children[Number(jump.value)];
    target.open=true;
    target.querySelector("summary").focus({preventScroll:true});
    target.scrollIntoView({block:"start"});
    jump.value="";
  };
  nav.append(jump);
  for(const [text,open] of [["Expand all",true],["Collapse all",false]]){
    const button=document.createElement("button");
    button.type="button";button.className="secondary";button.textContent=text;
    button.onclick=()=>{for(const card of grid.children)card.open=open;};
    nav.append(button);
  }
  list.append(nav,grid);
  let index=0;
  for(const contact of contacts){
    const card=document.createElement("details");
    card.className="contact-card";
    card.open=true;
    const title=document.createElement("summary");
    if(contact.photo)photoTile(title,contact);
    title.append(contact.label);
    const badge=document.createElement("small");
    badge.className="contact-draft";
    title.append(badge);
    const reset=document.createElement("button");
    reset.type="button";reset.className="secondary contact-restore";
    const edits=()=>contact.values.filter(v=>v.path && !v.readOnly && state.pending.has(pendingKey(v)));
    function update(){
      const n=edits().length;
      badge.hidden=reset.hidden=!n;
      badge.textContent=n+" edited";
      reset.textContent="Restore "+contact.label+" · "+n+" field"+(n===1?"":"s");
    }
    reset.onclick=()=>{
      const pending=edits();
      if(!pending.length || !confirm("Discard the pending changes for "+contact.label+"?\n"+pending.map(v=>v.label).join("\n")))return;
      for(const v of pending)state.pending.delete(pendingKey(v));
      refreshApplyButton();
      const position=list.scrollTop;
      renderFields();
      list.scrollTop=position;
    };
    card.addEventListener("input",update);
    card.addEventListener("change",update);
    update();
    card.append(title);
    let history=false;
    for(const entry of contact.values){
      if(entry.contactHistory&&!history){
        const note=document.createElement("div");
        note.className="contact-history";
        const heading=document.createElement("strong");
        heading.textContent="Additional history";
        note.append(heading,"These saved totals don’t establish which goods a contact accepts.");
        card.append(note);
        history=true;
      }
      const row=document.createElement("div");
      row.className="contact-line";
      const caption=document.createElement(entry.readOnly?"span":"label");
      const task=entry.readOnly&&({"Export list completed":"Export list task","Kitty Litter operation shut down":"Kitty Litter task"})[entry.label];
      caption.textContent=task||entry.label;
      if(task){
        row.dataset.task=entry.value;
        const note=document.createElement("small");
        note.textContent=entry.value==="Complete"?"Objective and completion recorded":
          entry.value==="In progress"?"Active objective in save":"No matching task evidence";
        caption.append(note);
      }
      const {control,input,item}=renderRecordControl({...entry},contact.label);
      if(input){
        input.id="contact-stat-"+index++;
        input.setAttribute("aria-label",contact.label+" · "+entry.label);
        caption.htmlFor=input.id;
        const saved=document.createElement("small");
        saved.id=input.id+"-saved";
        saved.textContent="Saved · "+(entry.unit==="money"?"$":"")+formattedStat(entry.unit,entry.value);
        caption.append(saved);
        input.setAttribute("aria-describedby",saved.id);
        bindPendingInput(input,item);
      }
      row.append(caption,control);
      card.append(row);
    }
    const collections=state.domains.find(d=>d.id==="collections");
    if(contact.label==="Bret Vogel")sharedSpeciesLink(card,contact.values.find(v=>v.label==="Species sold"),true);
    if(contact.label==="Kenton Rees"&&collections?.subnav?.some(t=>t.id==="kenton-treasures")){
      const link=document.createElement("button");
      link.type="button";link.className="secondary wreck-link";
      link.textContent="View shipwrecks";
      link.onclick=()=>selectDomain(collections,"kenton-treasures");
      card.append(link);
    }
    card.append(reset);
    grid.append(card);
  }
}

function hideoutDisclosure(row) {
  const stateLabel = row.values.find(v => v.label === "Actual in save")?.value;
  const slots = row.values.find(v => Array.isArray(v.loot))?.loot;
  if (!slots || !["discovered", "partly looted, valuables left"].includes(stateLabel)) return null;
  // The map checks match populated untaken slots, including untaken safes.
  // Never count unresolved tasks, missing labels or the editable loot counter.
  const names = slots.filter(slot => slot.taken === false).map(slot => slot.name);
  return {
    label: "Disclosed (est.)", type: "string", readOnly: true, value: String(names.length),
    hint: "Saved loot labels with Taken unchecked. Unknown map entries are excluded." +
      (names.length ? " " + names.join(" · ") : "")
  };
}

function hideoutNavigation(list,rows){
  const shortcuts=list.querySelector(".gang-shortcuts");
  if(shortcuts)renderLootFinder(shortcuts);
  const cards=[...list.querySelectorAll("section.hideout")];
  if(!cards.length || cards.length!==rows.length)return;
  const nav=document.createElement("nav");
  nav.className="hideout-jump";
  nav.setAttribute("aria-label","Jump to hideout");
  const targets=[];
  rows.forEach((row,i)=>{
    const card=cards[i];
    const review=state.reviewTarget;
    if(review?.lootFinder && review.path===row.master?.path &&
        review.request===fieldRequest && review.session===state.session){
      const editable=[...card.querySelectorAll("input[data-path]:enabled")].some(input=>
        input.dataset.path===review.path && input.dataset.mode===review.mode && input.dataset.role===review.role);
      if(!editable){
        review.role="hideout-card";
        card.dataset.path=review.path;
        card.dataset.mode=review.mode;
        card.dataset.role=review.role;
        card.tabIndex=-1;
      }
    }
    const button=document.createElement("button");
    button.type="button";button.className="secondary";
    const name=document.createElement("strong");
    name.textContent=row.label;
    const caption=document.createElement("small");
    const slots=row.values.find(v=>Array.isArray(v.loot))?.loot;
    const saved=slots?.filter(s=>s.taken===true).length;
    const missing=slots?.filter(s=>s.taken===false)||[];
    const status=row.values.find(v=>v.label==="Actual in save")?.value;
    caption.textContent=slots?.length?saved+"/"+slots.length+" taken":status||"No loot record";
    if(missing.length)button.title="Not marked taken · "+missing.map(s=>s.name).join(", ");
    const photo=card.querySelector(".hideout-heading .item-photo img");
    if(photo){
      const thumb=photo.cloneNode(false);
      thumb.removeAttribute("id");
      thumb.alt="";
      thumb.className="hideout-preview";
      button.append(thumb);
    }else card.addEventListener("hideoutmapready",()=>{
      const map=document.createElement("span");
      map.className="hideout-preview site-map";
      map.setAttribute("aria-hidden","true");
      for(const tile of card.querySelectorAll(".site-map img")){
        const copy=tile.cloneNode(false);
        copy.onerror=()=>copy.remove();
        map.append(copy);
      }
      button.prepend(map);
    },{once:true});
    if(status==="cleared")button.classList.add("cleared");
    button.append(name,caption);
    button.onclick=()=>{
      nav.querySelector("[aria-current]")?.removeAttribute("aria-current");
      button.setAttribute("aria-current","location");
      card.tabIndex=-1;
      card.focus({preventScroll:true});
      card.scrollIntoView({block:"start"});
    };
    if(missing.length)targets.push(button);
    nav.append(button);
  });
  if(targets.length && targets.length<cards.length){
    const select=document.createElement("button");
    select.type="button";select.className="secondary";
    select.textContent="Next with loot left · "+targets.length;
    let next=0;
    select.onclick=()=>targets[next++%targets.length].click();
    nav.prepend(select);
  }
  cards[0].before(nav);
}

function renderLootFinder(shortcuts){
  const add=(parent,tag,text="",className="")=>{
    const node=document.createElement(tag);
    node.textContent=text;
    node.className=className;
    parent.append(node);
    return node;
  };
  const open=add(shortcuts,"button","Find loot","secondary loot-finder-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=async()=>{
    const tabs=state.domains.find(domain=>domain.id==="gangs")?.subnav?.filter(tab=>!tab.legacy)||[];
    const controller=new AbortController();
    const {revision,session}=state;
    const stale=()=>state.revision!==revision||state.session!==session||state.selectedDomain!=="gangs";
    const dialog=add(document.body,"dialog","","gang-bulk-dialog loot-finder");
    dialog.setAttribute("aria-label","Find loot");
    add(dialog,"h2","Find loot");
    const filters=add(dialog,"div","","loot-finder-controls");
    const search=add(add(filters,"label","Search loot "),"input");
    search.type="search";
    const kinds=add(add(filters,"label","Loot kind "),"select");
    add(kinds,"option","All kinds").value="";
    const status=add(add(filters,"label","Saved status "),"select");
    for(const [key,name] of [["not-taken","Not taken"],["taken","Taken"],["all","All"]])
      add(status,"option",name).value=key;
    const count=add(dialog,"p","Reading hideouts…","loot-finder-count");
    count.setAttribute("aria-live","polite");
    const results=add(dialog,"ul","","loot-finder-results");
    const actions=add(dialog,"div","","gang-bulk-actions");
    const close=add(actions,"button","Close","secondary");
    close.type="button";
    close.onclick=()=>dialog.close();
    dialog.onclose=()=>{
      controller.abort();
      dialog.remove();
      if(open.isConnected)open.focus();
    };
    let rows;
    const statusNames={"not-taken":"Not taken",taken:"Taken",unverified:"Unverified",unrecorded:"Unrecorded"};
    function jump(entry){
      if(stale()||state.applying||state.historyBusy){
        results.replaceChildren();
        count.textContent="The working save changed. Close this finder and reopen it.";
        return;
      }
      const {tab,target,role}=entry;
      controller.abort();
      dialog.close();
      selectSubnav(tab);
      state.reviewTarget={session,request:fieldRequest,path:target.path,mode:target.mode||"",role,lootFinder:true};
    }
    function draw(){
      if(!rows)return;
      results.replaceChildren();
      if(stale()){
        count.textContent="The working save changed. Close this finder and reopen it.";
        return;
      }
      const terms=search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
      const shown=rows.filter(entry=>{
        const words=[entry.name,entry.kind,entry.location,entry.tab.title,entry.bonus,statusNames[entry.saved]].join(" ").toLowerCase();
        return (!kinds.value||kinds.value===entry.kind) &&
          (status.value==="all"||status.value===entry.saved) && terms.every(term=>words.includes(term));
      });
      const unrecorded=rows.filter(entry=>entry.saved==="unrecorded").length;
      count.textContent=shown.length ? shown.length+" matching "+(shown.length===1?"record":"records") : "No matching loot";
      if(unrecorded&&status.value!=="all"&&!terms.length&&!kinds.value)
        count.textContent+=" · "+unrecorded+" locations without loot records. Choose All to inspect them.";
      for(const entry of shown){
        const result=add(results,"li","","loot-finder-result");
        result.dataset.status=entry.saved;
        const name=entry.saved==="unrecorded" ? entry.location : entry.name;
        const button=add(result,"button",name,"loot-finder-jump");
        button.type="button";
        button.onclick=()=>jump(entry);
        add(result,"span",[entry.saved==="unrecorded"?"":entry.location,entry.tab.title,entry.kind,entry.bonus]
          .filter(Boolean).join(" · "),"loot-finder-location");
        add(result,"span","Saved · "+statusNames[entry.saved],"loot-finder-status");
        if(entry.inferred)add(result,"span","Inferred label","loot-finder-inferred");
        const draft=state.pending.get(pendingKey(entry.target));
        if(Number.isInteger(entry.index) && draft){
          const taken=draft.value?.taken?.[entry.index];
          if(JSON.stringify(draft.item.expected)!==JSON.stringify(entry.target.expected))
            add(result,"span","Pending loot edit needs review","loot-finder-pending");
          else if(typeof taken==="boolean" && taken!==(entry.saved==="taken"))
            add(result,"span","Pending · "+(taken?"Taken":"Not taken"),"loot-finder-pending");
        }
        if(entry.itemKey && state.pending.has(pendingKey(entry.itemKey)))
          add(result,"span","Pending item key edit","loot-finder-pending");
      }
    }
    search.oninput=kinds.onchange=status.onchange=draw;
    dialog.showModal();
    search.focus();
    try{
      const groups=await Promise.all(tabs.map(async tab=>{
        const params=new URLSearchParams({section:tab.section,domain:"gangs",subnav:tab.id,limit:"100"});
        const payload=await api("/api/fields?"+params,{signal:controller.signal});
        if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total)
          throw Error("The saved hideouts could not be loaded.");
        const bonus=payload.menu?.[0]?.bonus;
        return (bonus?[...payload.fields,bonus]:payload.fields).flatMap(row=>{
          const field=row.values.find(value=>Array.isArray(value.loot));
          const target=row.master||field;
          if(!target?.path)return [];
          const context={tab,target,location:row.label,bonus:row.gangBulk?.bonus?"Ultimate Edition bonus":""};
          const flags=taken=>typeof taken==="boolean"?(taken?"taken":"not-taken"):"unverified";
          if(field?.loot.length)return field.loot.map((slot,index)=>({...context,index,name:slot.name,
            itemKey:row.slotRecords?.find(record=>record.slot===slot.slot)?.item,
            kind:slot.kind||"Other",inferred:slot.inferred,saved:flags(slot.taken),
            role:!field.readOnly&&!target.readOnly?"loot-"+index:"hideout-card"}));
          const slots=(row.slotRecords||[]).filter(slot=>slot.item?.path && String(slot.item.value)!=="0");
          if(slots.length)return slots.map(slot=>({...context,name:slot.name,kind:"Other",itemKey:slot.item,
            inferred:slot.inferred,saved:flags(slot.taken),role:"hideout-card"}));
          return [{...context,name:"No recorded loot",saved:"unrecorded",role:"hideout-card"}];
        });
      }));
      if(controller.signal.aborted||!dialog.open)return;
      rows=groups.flat();
      for(const kind of [...new Set(rows.map(entry=>entry.kind).filter(Boolean))].sort())
        add(kinds,"option",kind).value=kind;
      draw();
    }catch(error){
      if(dialog.open&&!controller.signal.aborted)count.textContent=error.message;
    }
  };
}

function planGangBulk(rows, operation, pending){
  const edits=[...pending.values()].map(({item})=>item);
  return rows.map(row=>{
    const context=row.gangBulk;
    const result={name:row.label,gang:row.sectionName};
    const skip=reason=>({...result,reason});
    const discovery=operation==="discovery";
    const clear=operation==="clear";
    const item=discovery?row.values.find(value=>value.mode==="gang_discovered"):row.master;
    if(!item?.path||!context)return skip("No verified saved field for this action");
    const prefix=item.path.slice(0,item.path.lastIndexOf("/"))+"/";
    if(edits.some(edit=>edit.path?.startsWith(prefix)||item.sourcePath&&edit.path===item.sourcePath))
      return skip("This hideout already has a pending edit");
    const stage=(value, description)=>({...result,key:pendingKey(item),description,
      change:{item:{...item,recordName:row.label,hideoutLoot:!discovery},value,expected:item.expected,description,
        origin:{area:"gangs",tab:context.tab}}});
    if(discovery){
      if(item.value)return skip("Saved discovery flag already set");
      const mismatch=[item.mapDiscovered,item.operationDiscovered].includes(false);
      return stage(true,"Saved discovery flag · Off → On"+(mismatch?" · Map or operation flag would differ":""));
    }
    if(clear&&item.value)return skip("Already cleared");
    const loot=row.values.find(value=>Array.isArray(value.loot));
    if(!loot||item.readOnly)return skip("Needs a discovered, synchronized hideout with verified loot slots");
    if(clear&&context.clearanceIssue)return skip(context.clearanceIssue);
    if(clear&&!context.clearanceReady)return skip("Linked clearance or checklist counters unavailable");
    if(edits.some(edit=>[
      "/gang/all/itemsFound",`/gang/${context.tab}/itemsFound`,`/gang/${context.tab}/cleared`,
    ].includes(edit.path)||edit.mode==="gang"&&edit.path?.endsWith("/clear")||
      !edit.mode&&String(edit.section).toLowerCase()==="0635cbd9"))
      return skip("Apply the pending gang counter, clearance recount or raw Stats edit first");
    const unknown=slot=>slot.inferred||slot.name.startsWith("Unidentified loot ");
    const untaken=loot.loot.filter(slot=>!slot.taken);
    if(clear&&untaken.some(unknown))return skip("Contains unidentified or inferred untaken loot");
    const newLoot=untaken.filter(slot=>!unknown(slot));
    if(!clear&&!newLoot.length)return skip(untaken.length?"Only unidentified or inferred loot remains":"All linked loot already taken");
    if(newLoot.length&&!context.lootReady)return skip("Linked loot counters unavailable");
    const after=BigInt(loot.value)+BigInt(newLoot.length);
    if(after>2147483647n)return skip("Key loot count would exceed the saved range");
    const taken=loot.loot.map(slot=>slot.taken||!unknown(slot));
    if(!clear&&item.value&&!taken.every(Boolean))return skip("Would change the saved cleared flag");
    const details=newLoot.map(slot=>slot.name+" · Taken");
    if(newLoot.length)details.unshift("Key loot found "+loot.value+" → "+after);
    if(clear)details.unshift("Mark cleared · Updates gang and checklist progress");
    if(newLoot.some(slot=>["Watch","Weapon","Vehicle"].includes(slot.kind)))details.push("Review any inventory offers on Apply");
    if(!clear&&untaken.length!==newLoot.length)details.push("Unidentified loot stays untaken");
    return stage({master:clear?true:null,taken},details.join(" · "));
  });
}

function renderGangBulk(list,current){
  const add=(parent,tag,text="",className="")=>{
    const element=document.createElement(tag);
    element.textContent=text;
    if(className)element.className=className;
    parent.append(element);
    return element;
  };
  const title="Edit hideouts in bulk";
  const open=add(list,"button",title,"secondary gang-bulk-open");
  const summary=list.querySelector(".gang-summary");
  if(summary){
    const shortcuts=add(list,"div","","gang-shortcuts");
    summary.before(shortcuts);
    shortcuts.append(open);
    if(current.length){
      const jump=add(shortcuts,"button","Jump to hideouts ↓","secondary");
      jump.type="button";
      jump.onclick=()=>{
        const nav=list.querySelector(".hideout-jump");
        nav?.querySelector("button")?.focus({preventScroll:true});
        nav?.scrollIntoView({block:"start"});
      };
    }
  }
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const controller=new AbortController();
    const revision=state.revision;
    const tab=state.selectedSubnav;
    const section=state.selectedSection;
    const gangTabs=state.domains.find(domain=>domain.id==="gangs").subnav;
    const selected=new Set();
    const fetched=new Map();
    const dialog=add(document.body,"dialog","","gang-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    const help=add(dialog,"p","","muted");
    const controls=add(dialog,"div","","gang-bulk-controls");
    function select(label, options){
      const field=add(add(controls,"label",label+" "),"select");
      for(const [key,name] of options)add(field,"option",name).value=key;
      return field;
    }
    const operation=select("Action",[["loot","Mark identified loot taken"],["clear","Mark eligible hideouts cleared"],
      ["discovery","Set saved discovery flags"]]);
    const scope=select("Scope",[["current","Current filter"],["gang","Current gang"],["all","All gangs"],["selected","Pick hideouts"]]);
    const choices=add(dialog,"div","","gang-bulk-choices");
    const count=add(dialog,"p","","gang-bulk-count");
    count.setAttribute("aria-live","polite");
    const detail=add(dialog,"details","","gang-bulk-details");
    add(detail,"summary","Review changes and skips");
    const lines=add(detail,"ul");
    const actions=add(dialog,"div","","gang-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{controller.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], generation=0, loading=true;
    const plan=()=>planGangBulk(rows.filter(row=>scope.value!=="selected"||selected.has(row.master.path)),operation.value,state.pending);
    function preview(){
      help.textContent={loot:"Mark identified loot as taken and update linked tasks and counters. Cleared flags stay as saved.",
        clear:"Clear eligible hideouts, mark their linked loot taken and update checklist progress. Hit history stays as saved.",
        discovery:"Set the saved Stats flags. Map, operation and aggregate discovery records stay as saved. A mismatch can block linked edits."}[operation.value];
      if(loading)return;
      const result=plan();
      const ready=result.filter(row=>row.change).length;
      count.textContent=ready+" to change · "+(result.length-ready)+" skipped";
      stage.disabled=!ready;
      lines.replaceChildren();
      if(detail.open)for(const row of result)add(lines,"li",row.name+" — "+(row.reason||row.description),row.reason?"muted":"");
    }
    function drawChoices(){
      for(const row of rows){
        const label=add(choices,"label","","gang-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=selected.has(row.master.path);
        add(label,"span",row.label+" · "+row.sectionName);
        tick.onchange=()=>{
          if(tick.checked)selected.add(row.master.path);
          else selected.delete(row.master.path);
          preview();
        };
      }
    }
    function read(id){
      if(!fetched.has(id))fetched.set(id,api(`/api/fields?section=${encodeURIComponent(section)}&domain=gangs&subnav=${encodeURIComponent(id)}&limit=100`,
        {signal:controller.signal}).then(payload=>{
        if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total)throw Error("The saved hideouts could not be loaded.");
        return payload.menu?.[0]?.bonus?[...payload.fields,payload.menu[0].bonus]:payload.fields;
      }).catch(error=>{fetched.delete(id);throw error;}));
      return fetched.get(id);
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      choices.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      count.textContent="Reading hideouts…";
      preview();
      try{
        const data=scope.value==="current"?current:scope.value==="gang"?await read(tab):
          (await Promise.all(gangTabs.map(gang=>read(gang.id)))).flat();
        if(controller.signal.aborted||request!==generation)return;
        rows=data;
        loading=false;
        if(!choices.hidden)drawChoices();
        preview();
      }catch(error){
        if(!controller.signal.aborted&&request===generation)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    operation.onchange=detail.ontoggle=preview;
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".gang-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function renderHideout(list, row) {
  const panel = document.createElement("section");
  panel.className = "hideout";
  panel.setAttribute("aria-label", row.label);
  const loot = document.createElement("div");
  loot.className = "hideout-loot";
  const header = document.createElement("div");
  header.className = "hideout-heading";
  if (row.photo) photoTile(header, row);
  const name = document.createElement("div");
  name.className = "hideout-name";
  const title = document.createElement("strong");
  title.textContent = row.label;
  name.append(title);
  const status = row.values.find(v => v.label === "Actual in save");
  if (status) {
    const badge = document.createElement("span");
    badge.textContent = "Saved · " + status.value;
    badge.className = status.value === "cleared" ? "cleared" : "muted";
    name.append(badge);
  }
  header.append(name);
  if(row.recoveryRecorded){
    const note=document.createElement("small");
    note.className="hideout-recovery";
    note.textContent="Recovery recorded after a hit. Current timer unknown.";
    name.append(note);
  }
  if(row.master)globalThis.linkHideoutSpot?.(header,name,row);
  const master = document.createElement("input");
  master.type = "checkbox";
  master.className = "boolean-control";
  master.setAttribute("aria-label", row.label + " · Cleared");
  master.checked = row.master?.value ?? (status?.value === "cleared");
  master.disabled = !row.master || row.master.readOnly || Boolean(state.menu?.[0]?.clearanceIssue);
  master.title = state.menu?.[0]?.clearanceIssue || (master.disabled ? "No supported discovered hideout record" :
    "Set or reset this hideout and its linked loot. Review linked loot on Apply. Hit history stays unchanged.");
  const toggle = document.createElement("label");
  toggle.className = "hideout-toggle";
  toggle.append(master, "Cleared");
  header.append(toggle);
  for (const item of [...row.values, hideoutDisclosure(row)]) {
    if (!item || item === status) continue;
    item.recordName=row.label;
    if(item.mode==="gang_discovered"){
      const details=document.createElement("details");
      details.className="hideout-stat";
      const summary=document.createElement("summary");
      summary.textContent="Saved discovery flag";
      const input=inputFor(item);
      input.setAttribute("aria-label",row.label+" · "+item.label);
      bindPendingInput(input,item);
      const label=document.createElement("label");
      label.className="hideout-toggle";
      label.append(input,item.label);
      const note=document.createElement("small");
      note.className="muted";
      note.textContent="Only the Stats checkbox changes. A mismatch can block linked hideout edits.";
      const readout=document.createElement("small");
      const saved=value=>value==null?"No record":value?"Yes":"No";
      readout.textContent="Map · "+saved(item.mapDiscovered)+"  /  Operation · "+saved(item.operationDiscovered);
      const warning=document.createElement("strong");
      warning.setAttribute("role","status");
      const compare=()=>{
        const differs=[item.mapDiscovered,item.operationDiscovered].some(v=>typeof v==="boolean" && v!==input.checked);
        warning.textContent=differs?(input.checked===item.value?" · Mismatch":" · Would differ"):"";
      };
      input.addEventListener("change",compare);
      compare();
      summary.append(warning);
      details.append(summary,label,readout,note);
      details.open=state.pending.has(pendingKey(item));
      header.append(details);
      continue;
    }
    if(item.loot && row.master)row.master.recordName=row.label;
    const field = document.createElement("div");
    const caption = document.createElement("span");
    caption.textContent = item.label;
    const bound = item.loot && !item.readOnly ? renderGangLoot(item, loot, row.master, master) : renderRecordControl(item);
    if (bound.input) {
      bound.input.setAttribute("aria-label", row.label + " · " + item.label);
      bindPendingInput(bound.input, item);
    }
    field.className = "hideout-stat";
    field.append(caption, bound.control);
    header.append(field);
  }
  panel.append(header);
  if (loot.children.length) panel.append(loot);
  if (row.slotRecords?.length) panel.append(lootSlotDetails(row));
  list.append(panel);
}

function lootSlotDetails(row) {
  const box=document.createElement("details");
  box.className="loot-slots";
  const summary=document.createElement("summary");
  summary.textContent="Advanced · Loot slot IDs";
  const note=document.createElement("p");
  note.className="muted";
  note.textContent="Taken tracks collection. A safe can be open with loot left inside. Enter decimal or 0x hex. Zero means empty. Uncheck Taken and apply before changing a taken key. A key edit alone does not grant inventory.";
  box.append(summary,note);
  for (const slot of row.slotRecords) {
    const line=document.createElement("div");
    const label=document.createElement("span");
    const status=slot.taken==null ? "Unverified" : slot.taken ? "Taken" :
      String(slot.item.value)==="0" ? "Unused" : "Not taken";
    label.textContent=slot.slot+" · "+slot.name+(slot.inferred?" (inferred)":"");
    const detail=document.createElement("small");
    detail.textContent=status;
    detail.className="muted";
    label.append(detail);
    const control=document.createElement("div");
    const item={...slot.item,lootKey:true,siteName:row.label};
    if(slot.taken==null || !item.path) {
      control.textContent="Unavailable";
    } else {
      const input=inputFor(item);
      input.inputMode="text";
      input.spellcheck=false;
      input.readOnly=Boolean(item.readOnly || slot.taken);
      input.setAttribute("aria-label",row.label+" · Slot "+slot.slot+" item key");
      const hex=document.createElement("small");
      hex.className="muted";
      control.append(input,hex);
      const show=()=>{
        try {
          const value=parseInput(input);
          hex.textContent=(value===String(item.value)?"":"Pending · ")+"0x"+BigInt(value).toString(16).padStart(8,"0");
        } catch { hex.textContent=""; }
      };
      if(!input.readOnly)bindPendingInput(input,item);
      input.addEventListener("input",show);
      show();
      if(state.pending.has(pendingKey(item)) || state.reviewTarget?.path===item.path)box.open=true;
    }
    line.append(label,control);
    box.append(line);
  }
  return box;
}

function weaponIllustration(parent,field){
  if(state.selectedDomain!=="weapons" || !["e107d85a","6267136c"].includes(field.weaponKey))return null;
  const wrench=field.weaponKey==="e107d85a";
  const tile=document.createElement("span");
  tile.className="item-photo weapon-illustration";
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
  svg.setAttribute("viewBox","0 0 128 64");
  svg.setAttribute("role","img");
  tile.title=field.label+" · Illustration";
  svg.setAttribute("aria-label",tile.title);
  const shape=(d,fill)=>{
    const path=document.createElementNS(svg.namespaceURI,"path");
    path.setAttribute("d",d);
    path.setAttribute("fill",fill);
    path.setAttribute("transform","rotate(-14 64 32)");
    svg.append(path);
  };
  if(wrench){
    shape("M75 26H102V13H83V7H107Q111 7 111 11V36H76Z","#a7bfce");
    shape("M14 29H74L83 21H95V40H80L74 36H14Q7 32 14 29Z","#f08058");
    shape("M21 31H71V34H21ZM82 26H91V37H82ZM97 28H109V37H97Z","#7d4037");
    shape("M78 19H95V24H78ZM99 29H107V31H99ZM99 33H107V35H99Z","#d3dfeb");
  }else{
    shape("M11 28H16V30Q38 30 55 27L105 23Q116 23 116 32Q116 41 105 41L55 37Q37 34 16 34V36H11Z","#e3af79");
    shape("M17 29H41V35H17ZM67 26L73 26L67 38H61ZM78 25L84 25L77 39H71ZM89 24L95 24L87 39H81Z","#ca5485");
    shape("M52 29L106 25Q111 25 112 28L55 31Z","#ffe2bd");
  }
  tile.append(svg);
  parent.append(tile);
  return tile;
}

function photoTile(parent, field) {
  const tile = document.createElement("span");
  tile.className = "item-photo";
  const image = document.createElement("img");
  image.dataset.caption=field.label||field.name||field.title||"Item";
  image.dataset.detail=field.description||"";
  image.tabIndex=0;
  image.title="Enlarge "+image.dataset.caption;
  image.setAttribute("role","button");
  image.setAttribute("aria-label",image.title);
  image.alt = "";
  image.loading = "lazy";
  image.decoding = "async";
  let retried=false;
  image.addEventListener("error", function onPhotoError() {
    const src=image.getAttribute("src");
    if(!retried && src?.startsWith("/photos/")){
      retried=true;
      window.setTimeout(()=>{
        if(image.isConnected && image.getAttribute("src")===src)image.src=src;
      },150);
      return;
    }
    image.removeEventListener("error",onPhotoError);
    const focused=image===document.activeElement;
    const fallback=document.createElement("span");
    fallback.className="photo-fallback";
    fallback.dataset.caption=image.dataset.caption;
    fallback.dataset.detail=image.dataset.detail;
    fallback.tabIndex=0;
    fallback.setAttribute("role","button");
    fallback.setAttribute("aria-label","Details for "+image.dataset.caption+" · photo unavailable");
    fallback.textContent="No photo · Details";
    image.replaceWith(fallback);
    if(focused)fallback.focus({preventScroll:true});
  });
  image.src = field.photo;
  tile.append(image);
  parent.append(tile);
  return tile;
}

function renderRewardFix(list, menu, controls) {
  const targets = {coal_roll: ["6 / 6", "14"], red_headlights: ["7 / 7", "15"]};
  const eligible = controls.filter(({item, field}) => {
    const rule = targets[item.mode];
    return rule && String(item.value) === "13" && item.options?.[rule[1]]
      && field.values.some(v => v.label === "Gold medals" && v.value === rule[0]);
  });
  const unknown = menu.filter(row => !controls.some(c => c.field === row));
  const panel = document.createElement("div");
  panel.className = "reward-fix";
  const message = document.createElement("span");
  message.setAttribute("role","status");
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = menu.length===1 ? "Stage "+menu[0].label : "Fix missing rewards";
  button.title = "Stage rewards for saved gold sets on this working copy. Review them before using Apply changes.";
  function hasDowngrade({item}) {
    return [...state.pending.values()].some(c=>c.item.mode==="race_medal" &&
      (!c.item.rewardGroup || c.item.rewardGroup===item.mode) && String(c.value)!=="4");
  }
  function refresh() {
    const missing = eligible.filter(c => !c.input.checked && !hasDowngrade(c));
    const paused = eligible.filter(hasDowngrade);
    const names = missing.map(c => c.field.label).join(" and ");
    button.disabled = missing.length === 0;
    button.hidden = !eligible.length;
    const savedOpen = controls.filter(c=>String(c.item.value)===switchCodes(c.item)?.[1]);
    const locking = savedOpen.filter(c=>!c.input.checked).map(c=>c.field.label);
    const unlocking = controls.filter(c=>String(c.item.value)==="13" && c.input.checked).map(c=>c.field.label);
    const complete = savedOpen.length===menu.length && !unknown.length;
    message.className = locking.length ? "caution" : complete ? "good" : "";
    message.textContent = names ? "Gold recorded, reward locked · " + names :
      paused.length || locking.length || unlocking.length || unknown.length ? "" :
      complete ? (menu.length===1 ? menu[0].label+" is unlocked." : "Both race rewards are unlocked.") :
      "Earn gold in each event in a set to qualify for its reward.";
    if(locking.length)message.textContent+=" Pending lock · "+locking.join(" and ")+".";
    if(unlocking.length)message.textContent+=" Pending unlock · "+unlocking.join(" and ")+".";
    for(const c of paused)message.textContent += " "+c.field.label+" · Pending medals fall below gold. "+
      (c.input.checked?"The manual unlock is still selected.":"Automatic repair paused.");
    if(menu.some(row=>row.values.some(v=>v.label==="Gold medals" && v.value==="Unknown")))
      message.textContent+=" Some medal results are unverified. Only verified sets qualify.";
    if (unknown.length) message.textContent += " Missing or unrecognized record for " +
      unknown.map(r => r.label).join(", ") + ". Left unchanged.";
  }
  button.addEventListener("click", () => {
    for (const entry of eligible) {
      const {input}=entry;
      if (input.checked || hasDowngrade(entry)) continue;
      input.checked = true;
      input.dispatchEvent(new Event("change"));
    }
    refresh();
  });
  for (const {input} of controls) input.addEventListener("change", refresh);
  panel.refreshEligibility=refresh;
  refresh();
  panel.append(message, button);
  list.append(panel);
}

function bindCardTicks(controls,team,worldRecord) {
  const {item, input} = controls[0];
  const key = pendingKey(item);
  const pending = state.pending.get(key);
  const ticks = Object.fromEntries(controls.map(c => [c.item.role, c.input]));
  const cardBefore=Object.fromEntries(controls.map(c=>[c.item.role,c.item.value]));
  for (const c of controls) {
    const role = c.item.role;
    c.input.checked = pending ? pending.value[role] : c.item.value;
    c.input.title = {found:"Found", sold:"Sold", jason:"Jason’s inventory", lucia:"Lucia’s inventory"}[role];
    c.input.addEventListener("change", () => {
      if (role === "found" && !ticks.found.checked) {
        ticks.sold.checked = ticks.jason.checked = ticks.lucia.checked = false;
      } else if (role !== "found" && ticks[role].checked) {
        ticks.found.checked = true;
        for (const other of ["sold", "jason", "lucia"]) ticks[other].checked = other === role;
      }
      const value = Object.fromEntries(controls.map(x => [x.item.role, x.input.checked]));
      if (controls.every(x => x.input.checked === x.item.value)) state.pending.delete(key);
      else state.pending.set(key, {item, input: pending?.input || input, value,cardBefore,team,worldRecord,focusRole:role});
      refreshApplyButton();
    });
  }
}

// Exact title matches only. Pike/Piker spelling still needs a location check.
const baseJumpMaps = new Map(Object.entries({
  "Kalaga Outcrop": "basejump-kalaga-outcrop-base-jump.jpg",
  "Mount Kalaga": "basejump-mount-kalaga-base-jump.jpg",
  "Providence Canyon Antenna Mast": "basejump-providence-canyon-antenna-mast-base-jump.jpg",
  "Crimson Palms": "basejump-crimson-palms-base-jump.jpg",
  "La Villette": "basejump-la-villette-base-jump.jpg",
  "Archipelago Apartments North": "basejump-archipelago-apartments-north-base-jump.jpg",
  "One Stracathro Tower": "basejump-one-stracathro-tower-base-jump.jpg",
  "The Sumerian": "basejump-the-sumerian-base-jump.jpg",
  "Maven Residences": "basejump-maven-residences-base-jump.jpg",
  "Arcadia Towers East": "basejump-arcadia-towers-east-base-jump.jpg",
  "Arcadia Towers South": "basejump-arcadia-towers-south-base-jump.jpg",
  "Vice Civic Center": "basejump-vice-civic-center-base-jump.jpg",
  "Valdemar on the River": "basejump-valdemar-on-the-river-base-jump.jpg",
  "High Life Hotel": "basejump-high-life-hotel-base-jump.jpg",
  "Heath Bank": "basejump-heath-bank-base-jump.jpg",
  "Rico Huxley Hotels": "basejump-rico-huxley-hotels-base-jump.jpg",
  "Tequesta Tides Hotel & Spa North": "basejump-tequesta-tides-hotel-and-spa-north-base-jump.jpg",
  "Tequesta Tides Hotel & Spa West": "basejump-tequesta-tides-hotel-and-spa-west-base-jump.jpg",
  "Tequesta Tides Hotel & Spa South": "basejump-tequesta-tides-hotel-and-spa-south-base-jump.jpg",
  "Fenestra Plaza": "basejump-fenestra-plaza-base-jump.jpg",
  "Sahara Tower": "basejump-sahara-tower-base-jump.jpg",
  "Eternity Apartments": "basejump-eternity-apartments-base-jump.jpg",
  "The Borough Condominiums": "basejump-the-borough-condominiums-base-jump.jpg",
  "Bluegrass Antenna Mast": "basejump-bluegrass-antenna-mast-base-jump.jpg"
}));

function progressRow(row) {
  if(state.selectedDomain==="animals" && row.values.some(v=>v.mode==="animal_discovery"))
    return {...row,values:row.values.filter(v=>v.label!=="Actual in save")};
  if (row.description==="Flamingos" && row.values.some(v=>v.mode==="card"))
    return {...row,description:"Flamingos · Collectible card"};
  if (state.selectedDomain==="collections" && row.editGroup==="Cocaine Flamingos") {
    const flag=row.values.find(v=>v.mode==="collection");
    const status=flag?.value===5?"Destroyed":flag?.value===0?"Intact":"Unknown";
    return {...row,values:[{...row.values[0],value:status},...(flag?[{...flag,label:"Destroyed"}]:[])]};
  }
  const values = row.values.map(item => {
    if (item.label === "Actual in save" && item.readOnly) {
      if (state.selectedDomain === "weapons" && ["Yes", "No"].includes(item.value)) {
        return {...item, label:"Discovered", type:"boolean", value:item.value === "Yes"};
      }
      if (state.selectedDomain === "animals" && ["Seen", "Examined", "Undiscovered"].includes(item.value)) {
        return {...item, label:"Discovered", type:"boolean", value:item.value !== "Undiscovered"};
      }
      if (state.selectedDomain === "animals" && ["Seen via variant","Examined via variant"].includes(item.value)) {
        return {...item,label:"Discovered",type:"boolean",value:true,hint:"Recorded through a verified variant"};
      }
    }
    if (switchCodes(item)) return {...item, label:item.mode === "collection" ? "Found" : "Unlocked"};
    return item;
  });
  return {...row, values};
}

function renderBankPayees(parent,data,query=""){
  if(!data)return 0;
  const match=label=>!query||("bank payee payment "+label).toLowerCase().includes(query);
  const payments=data.payments.filter(r=>match(r.label)||r.payees.some(key=>match(data.payees.find(p=>p.key===key)?.label||"")));
  const topFun=data.topFun||{venues:[],numbered:{}};
  const topVenues=topFun.venues.filter(r=>match("Top Fun "+r.label)||match("Top Fun"));
  const showNumbered=!!topFun.numbered.state&&match("Top Fun 001 numbered");
  const payees=data.payees.filter(r=>match(r.label)||payments.some(p=>p.payees.includes(r.key))||r.label==="Top Fun"&&(topVenues.length||showNumbered));
  if(!payments.length&&!payees.length&&!topVenues.length&&!showNumbered)return 0;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const panel=add(parent,"details","","phone-panel bank-payees");
  add(panel,"summary","Bank payees and payment flags · "+data.payees.filter(r=>r.state==="Present").length+" / 6 payees present");
  panel.open=!!query||[...data.payees.map(r=>r.control),...data.payments.flatMap(r=>[r.enabled.control,r.paid.control]),...topFun.venues.map(r=>r.enabled.control),topFun.numbered.control].some(c=>c&&(state.pending.has(pendingKey(c))||state.reviewTarget?.path===c.path));
  add(panel,"p","Add shared payee records or edit saved payment flags. Enabled and paid are independent. These edits do not charge your account, record a transaction or complete a mission.","muted");
  const tools=add(panel,"div","","listing-tools");const addAll=add(tools,"button","Add missing payees","secondary");addAll.type="button";
  const options=add(tools,"label");const include=add(options,"input");include.type="checkbox";include.checked=true;include.setAttribute("aria-label","Include linked missing payees when enabling");options.append(" Include linked missing payees when enabling");
  const count=add(tools,"span","","muted");count.setAttribute("aria-live","polite");
  const payeeInputs=[],flagInputs=[],topInputs=[];
  let numberedInput,numberedStatus,enableVenues,topStatus;
  const current=item=>state.pending.get(pendingKey(item))?.value??item.value;
  const conflict=item=>[...state.pending.values()].some(p=>p.item.mode!==item.mode&&
    [[item.section,item.path],...(item.sourcePaths||[])].some(([section,path])=>p.item.section===section&&p.item.path===path));
  function stage(item,value,automatic=false){
    if(conflict(item))return;
    const key=pendingKey(item);
    if(value===item.value)state.pending.delete(key);
    else if(!automatic||!state.pending.has(key))state.pending.set(key,{item,expected:item.expected,value,bankPayeeAuto:automatic,origin:{area:"contacts"}});
  }
  function pruneAutoPayees(){
    const needed=new Set([...data.payments,...topFun.venues].filter(r=>r.enabled.control&&state.pending.get(pendingKey(r.enabled.control))?.value===true).flatMap(r=>r.payees));
    if(topFun.numbered.control&&state.pending.get(pendingKey(topFun.numbered.control))?.value==="enabled")needed.add("d16bd277");
    for(const row of data.payees){
      if(!row.control||needed.has(row.key))continue;
      const key=pendingKey(row.control);
      if(state.pending.get(key)?.bankPayeeAuto)state.pending.delete(key);
    }
  }
  function table(labels){const t=add(add(panel,"div","","phone-table-wrap"),"table","","phone-table");const head=add(add(t,"thead"),"tr");for(const label of labels)add(head,"th",label).scope="col";return add(t,"tbody");}
  const payeeBody=table(["Shared bank payee","Saved inventory","Add"]);
  for(const row of payees){
    const tr=add(payeeBody,"tr");add(tr,"th",row.label).scope="row";add(tr,"td",row.state,row.state==="Present"?"good":"muted");const cell=add(tr,"td");
    if(row.control){const item=row.control,input=inputFor(item);input.setAttribute("aria-label","Add payee · "+row.label);cell.append(input);const status=add(cell,"span","","muted");payeeInputs.push({item,input,status});input.onchange=()=>{stage(item,input.checked);update();};}
    else add(cell,"span",row.state==="Present"?"Saved":"Unverified","muted");
  }
  const paymentTools=add(panel,"div","","listing-tools");
  const buttons=[];for(const [kind,value,label] of [["enabled",true,"Enable all shown"],["enabled",false,"Disable all shown"],["paid",true,"Mark all shown paid"],["paid",false,"Mark all shown unpaid"]]){
    const button=add(paymentTools,"button",label,"secondary");button.type="button";buttons.push({button,kind,value});button.onclick=()=>{for(const r of flagInputs.filter(r=>r.kind===kind&&!r.input.disabled))setFlag(r,value);update();};
  }
  const paymentBody=table(["Payment / linked payees","Saved enabled","Enabled","Saved paid","Paid"]);
  for(const row of payments){
    const tr=add(paymentBody,"tr"),label=add(tr,"th",row.label);label.scope="row";
    add(label,"small",row.payees.map(key=>data.payees.find(p=>p.key===key)?.label).filter(Boolean).join(" · "),"muted document-note");
    for(const kind of ["enabled","paid"]){
      const entry=row[kind];add(tr,"td",entry.state,entry.state==="Yes"?"good":"muted");const cell=add(tr,"td");
      if(entry.control){const item=entry.control,input=inputFor(item);input.setAttribute("aria-label",row.label+" · "+kind);cell.append(input);const status=add(cell,"span","","muted");const binding={row,kind,item,input,status};flagInputs.push(binding);input.onchange=()=>{setFlag(binding,input.checked);update();};}
      else add(cell,"span","Unverified","muted");
    }
  }
  if(topVenues.length||showNumbered){
    const top=add(panel,"section","","top-fun-payments");
    add(top,"h4","Top Fun payment availability");
    add(top,"p","The catalogue links 14 venue offers to the Top Fun bank payee. Activation after editing is unverified. Saved fee-paid flags, results and balances are independent.","muted");
    if(topVenues.length){
      const actions=add(top,"div","","listing-tools");enableVenues=add(actions,"button","Enable missing unpaid venues","secondary");enableVenues.type="button";
      const fees=add(actions,"button","Edit fee-paid flags in Top Fun Drones","secondary");fees.type="button";
      fees.onclick=()=>{const domain=state.domains.find(d=>d.id==="activities");if(domain)selectDomain(domain,"top-fun-drones");};
      topStatus=add(actions,"span","","muted");topStatus.setAttribute("aria-live","polite");
      const t=add(add(top,"div","","phone-table-wrap"),"table","","phone-table");const head=add(add(t,"thead"),"tr");
      for(const text of ["Venue","Saved enabled","Enable offer","Fee paid"])add(head,"th",text).scope="col";
      const body=add(t,"tbody");
      for(const row of topVenues){
        const tr=add(body,"tr");add(tr,"th",row.label).scope="row";add(tr,"td",row.enabled.state,row.enabled.state==="Yes"?"good":"muted");
        const cell=add(tr,"td");
        if(row.enabled.control){
          const item=row.enabled.control,input=inputFor(item);input.setAttribute("aria-label","Top Fun · "+row.label+" · enabled");cell.append(input);
          const status=add(cell,"span","","muted");const binding={row,kind:"enabled",item,input,status};topInputs.push(binding);
          input.onchange=()=>{setFlag(binding,input.checked);update();};
        }else add(cell,"span","Unknown","muted");
        const paid=row.paid.control;add(tr,"td",paid?(current(paid)?"Yes":"No")+(state.pending.has(pendingKey(paid))?" · Pending":""):row.paid.state,paid&&current(paid)?"good":"muted");
      }
      enableVenues.onclick=()=>{for(const r of unpaidMissing())setFlag(r,true);update();};
    }
    if(showNumbered){
      const box=add(top,"div","","top-fun-numbered");add(box,"h4","Top Fun 001 · Numbered payment");
      add(box,"p","This separate payment has no identified venue. Its rules make enabled and paid mutually exclusive. Choose a state explicitly to change both flags together.","muted");
      const item=topFun.numbered.control;
      if(item){
        const line=add(box,"label","Numbered payment state ");numberedInput=add(line,"select");numberedInput.setAttribute("aria-label","Top Fun 001 payment state");
        for(const [key,text] of Object.entries(item.options))numberedInput.add(new Option(text,key));
        numberedStatus=add(box,"small","","muted");
        numberedInput.onchange=()=>{
          stage(item,numberedInput.value);
          if(current(item)==="enabled"&&include.checked&&state.pending.has(pendingKey(item))){
            const payee=data.payees.find(p=>p.label==="Top Fun");if(payee?.control&&!conflict(payee.control))stage(payee.control,true,true);
          }
          pruneAutoPayees();update();
        };
      }else add(box,"small","Saved pair unavailable or inconsistent.","muted");
    }
  }
  function unpaidMissing(){return topInputs.filter(r=>r.row.paid.control&&current(r.row.paid.control)===false&&r.item.value===false&&!current(r.item)&&!conflict(r.item));}
  function setFlag(binding,value){
    const {row,kind,item}=binding;stage(item,value);
    if(kind==="enabled"){
      if(value&&include.checked&&state.pending.get(pendingKey(item))?.value===true)for(const key of row.payees){
        const payee=data.payees.find(p=>p.key===key);
        if(payee?.control&&!conflict(payee.control))stage(payee.control,true,true);
      }
      pruneAutoPayees();
    }
  }
  function update(){
    for(const e of [...payeeInputs,...flagInputs,...topInputs]){e.input.checked=current(e.item);e.input.disabled=conflict(e.item);e.status.textContent=e.input.disabled?" Other pending edit":state.pending.has(pendingKey(e.item))?" Pending":" Saved";}
    const missing=payeeInputs.filter(e=>!e.input.checked&&!e.input.disabled);addAll.disabled=!missing.length;addAll.textContent="Add missing payees · "+missing.length;
    for(const {button,kind,value} of buttons)button.disabled=!flagInputs.some(e=>e.kind===kind&&!e.input.disabled&&e.input.checked!==value);
    if(enableVenues){const missing=unpaidMissing().length;enableVenues.disabled=!missing;enableVenues.textContent="Enable missing unpaid venues · "+missing;topStatus.textContent=topInputs.filter(e=>state.pending.has(pendingKey(e.item))).length+" venue offers pending";}
    if(numberedInput){const item=topFun.numbered.control;numberedInput.value=current(item);numberedInput.disabled=conflict(item);numberedStatus.textContent=numberedInput.disabled?"Other pending edit":state.pending.has(pendingKey(item))?"Pending · "+item.options[current(item)]:"Saved · "+topFun.numbered.state;}
    count.textContent=([...payeeInputs,...flagInputs,...topInputs].filter(e=>state.pending.has(pendingKey(e.item))).length+Number(!!numberedInput&&state.pending.has(pendingKey(topFun.numbered.control))))+" pending shown";refreshApplyButton();
  }
  addAll.onclick=()=>{for(const e of payeeInputs)if(!e.input.disabled&&!e.input.checked)stage(e.item,true);update();};update();return payees.length+payments.length+topVenues.length+Number(showNumbered);
}

function renderRewardDocuments(parent){
  if(state.selectedDomain!=="collections"||state.selectedSubnav!=="exploration"||!state.rewardDocuments)return 0;
  const data=state.rewardDocuments,query=(state.query||"").trim().toLowerCase();
  const valuables=data.valuables||[],storyItems=data.storyItems||[],pocketItems=[...valuables,...storyItems];
  if(query&&!data.rows.some(r=>("Collection reward documents "+r.name+" "+r.location).toLowerCase().includes(query))&&!pocketItems.some(r=>("Collection valuables story items "+r.name+" "+r.location).toLowerCase().includes(query)))return 0;
  const add=(parent,tag,text,cls)=>{const el=document.createElement(tag);if(text!=null)el.textContent=text;if(cls)el.className=cls;parent.append(el);return el;};
  const panel=add(parent,"details",null,"phone-panel reward-documents");
  panel.open=!!query||[...data.rows,...pocketItems].some(r=>r.control&&state.pending.has(pendingKey(r.control)));
  add(panel,"summary",`Collection rewards · Documents ${data.rows.filter(r=>r.state==="Present").length} / 2 present`);
  add(panel,"p","Adds missing physical documents to the recorded inventory location. Award history and collection progress remain independent. Adding the service card does not provide verified towing access, vehicles or story completion.","muted");
  const bulk=add(panel,"button","Add missing documents","secondary");bulk.type="button";
  const table=add(add(panel,"div",null,"phone-table-wrap"),"table",null,"phone-table");
  const head=add(add(table,"thead"),"tr");for(const label of ["Document","Saved inventory","Award history","Add"])add(head,"th",label).scope="col";
  const body=add(table,"tbody"),controls=[];
  for(const row of data.rows){
    const tr=add(body,"tr"),label=add(tr,"th",row.name);label.scope="row";
    add(label,"small",row.location,"muted document-note");
    if(Object.hasOwn(row,"serviceFlag"))add(label,"small","Saved Wyman service flag · "+(row.serviceFlag??"Unknown"),"muted document-note");
    add(tr,"td",row.state,row.state==="Present"?"good":"muted");
    const history=add(tr,"td");
    add(history,"span","Lucia · "+(row.history.lucia??"Unknown"));
    add(history,"small","Jason · "+(row.history.jason??"Unknown"),"muted document-note");
    const action=add(tr,"td");
    if(row.control){
      const item=row.control,wrap=add(action,"label"),input=inputFor(item);
      input.setAttribute("aria-label",item.label);wrap.append(input);
      const status=add(wrap,"span","Add");bindPendingInput(input,item);
      controls.push({item,input,status});input.addEventListener("change",update);
    }else if(row.reason)add(action,"small",row.reason,"muted");
  }
  for(const [rows,title,hint,column] of [[valuables,"Collectible valuables","Adds the missing physical collectible to Jason’s pocket. Saved award history and world pickup progress stay independent.","Valuable"],
      [storyItems,"Story pocket items","Individual optional addition of the mission item to Lucia’s pocket. Story completion, consumables and award history stay independent.","Story item"]]){
    if(!rows.length)continue;
    const section=add(panel,"section",null,"collection-valuables");
    add(section,"h4",title);
    add(section,"p",hint,"muted");
    const t=add(add(section,"div",null,"phone-table-wrap"),"table",null,"phone-table");
    const head=add(add(t,"thead"),"tr");for(const label of [column,"Saved inventory","Award history","Add"])add(head,"th",label).scope="col";
    const body=add(t,"tbody");
    for(const row of rows){
      const tr=add(body,"tr"),label=add(tr,"th",row.name);label.scope="row";
      add(label,"small",row.location,"muted document-note");
      add(tr,"td",row.state,row.state==="Present"?"good":"muted");
      add(tr,"td",row.owner[0].toUpperCase()+row.owner.slice(1)+" · "+(row.history[row.owner]??"Unknown"));
      const cell=add(tr,"td");
      if(row.control){const item=row.control,wrap=add(cell,"label"),input=inputFor(item);input.setAttribute("aria-label",item.label);wrap.append(input);
        const status=add(wrap,"span","Add");bindPendingInput(input,item);
        const refresh=()=>{input.checked=state.pending.has(pendingKey(item));status.textContent=input.checked?"Pending add":"Add";};input.addEventListener("change",refresh);refresh();
      }else if(row.reason)add(cell,"small",row.reason,"muted");else add(cell,"small","Saved","muted");
    }
  }
  function update(){
    for(const {item,input,status} of controls){input.checked=state.pending.has(pendingKey(item));status.textContent=input.checked?"Pending add":"Add";}
    const available=controls.filter(c=>!c.input.checked).length;
    bulk.textContent="Add missing documents · "+available;bulk.disabled=!available;
  }
  bulk.onclick=()=>{
    for(const {item} of controls)if(!state.pending.has(pendingKey(item)))state.pending.set(pendingKey(item),{item,expected:item.expected,value:true,origin:{area:"collections",tab:"exploration"}});
    update();refreshApplyButton();
  };
  update();return data.rows.length+pocketItems.length;
}

function renderRadioFlags(parent){
  const data=state.radioFlags;if(!data)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const box=add(parent,"section","","radio-flags");
  add(box,"h3","Radio and music mix discoveries");
  const facts=add(box,"div","","radio-facts");
  for(const g of data.locations||[])add(facts,"span",`${g.name} locations · ${g.found}/${g.total}${g.unknown?` · ${g.unknown} unknown`:""}`);
  add(box,"p","These location discoveries can be edited in the table below. Saved radio unlock flags are independent of location completion. Only records listed by the save can be unlocked; changes are experimental. The game may lock VCRR talk episodes again after broadcast.","muted");
  if(data.problem){add(box,"p",data.problem,"muted");return;}
  const controls=[];
  function tickFor(parent,row,name){
    const tick=inputFor(row.control);tick.setAttribute("aria-label",name);bindPendingInput(tick,row.control);parent.append(tick);return tick;
  }
  const vault=add(box,"div","","radio-vault");
  add(vault,"strong","The Vault Radio");
  add(vault,"span",data.vault.problem?"Unknown state":data.vault.unlocked?"Station unlocked":"Station locked",data.vault.unlocked?"good":"muted");
  if(data.vault.control){const l=add(vault,"label");tickFor(l,data.vault,"Unlock The Vault Radio");l.append("Unlock station");}
  const header=add(box,"div","","radio-tools");
  function button(parent,label,fn){const b=add(parent,"button",label,"secondary");b.type="button";b.onclick=fn;return b;}
  const music=button(header,"Unlock listed music",()=>bulk(r=>!r.talk,true));
  const all=button(header,"Unlock all listed records",()=>bulk(()=>true,true));
  const clear=button(header,"Clear track drafts",()=>bulk(()=>true,false));
  const status=add(header,"span","","muted");status.setAttribute("aria-live","polite");
  const filters=add(box,"div","","radio-tools");
  const search=add(filters,"input");search.type="search";search.placeholder="Find a station";search.setAttribute("aria-label","Find a station");
  const scope=add(filters,"select");scope.setAttribute("aria-label","Radio flag filter");
  for(const [v,n] of [["all","All listed stations"],["locked","With locked records"],["hidden","Hidden stations"],["talk","VCRR talk episodes"]])scope.add(new Option(n,v));
  const list=add(box,"div","","radio-list");
  const groups=[];
  for(const group of data.groups){
    const details=add(list,"details","","radio-station");
    add(details,"summary",`${group.name} · ${group.rows.filter(r=>r.unlocked).length}/${group.rows.length} unlocked`);
    const local=add(details,"div","","radio-tools");
    const own=[];
    const grant=button(local,"Unlock station’s listed records",()=>{for(const r of own)mark(r,true);sync();});
    const rows=add(details,"div","","radio-records");
    for(const row of group.rows){
      const line=add(rows,"label","","radio-record");
      add(line,"span",row.name);
      if(row.control){const tick=tickFor(line,row,`Unlock ${group.name} · ${row.name}`);const r={row,tick,talk:group.talk};controls.push(r);own.push(r);tick.addEventListener("change",sync);}
      else add(line,"span","Unlocked","good");
    }
    groups.push({group,details,own,grant});
    if(group.rows.some(r=>!r.unlocked))details.open=true;
  }
  function mark(r,value){r.tick.checked=value;r.tick.dispatchEvent(new Event("input"));}
  function bulk(filter,value){for(const r of controls.filter(filter))mark(r,value);sync();}
  function sync(){
    const pending=r=>state.pending.has(pendingKey(r.row.control));
    music.disabled=!controls.some(r=>!r.talk&&!pending(r));all.disabled=!controls.some(r=>!pending(r));clear.disabled=!controls.some(pending);
    for(const {own,grant} of groups)grant.disabled=!own.some(r=>!pending(r));
    status.textContent=`${data.rows} saved · ${data.lockedMusic} music/hidden locked · ${data.lockedTalk} talk locked · ${controls.filter(pending).length} pending`;
  }
  function filter(){for(const {group,details} of groups)details.hidden=!group.name.toLowerCase().includes(search.value.trim().toLowerCase())||!(scope.value==="all"||scope.value==="locked"&&group.rows.some(r=>!r.unlocked)||scope.value==="hidden"&&group.hidden||scope.value==="talk"&&group.talk);}
  search.oninput=scope.onchange=filter;sync();
}

function renderRangeWaivers(parent){
  const data=state.rangeWaivers;if(!data)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const box=add(parent,"section","","range-waivers");
  add(box,"h4","Shooting range waiver documents");
  if(data.problem){add(box,"p",data.problem,"muted");return;}
  add(box,"p","Adds the missing waiver document to the saved inventory. Range access, medals and scores are separate.","muted");
  const grid=add(box,"div","","range-waiver-grid");
  const controls=[];
  for(const row of data.rows){
    const card=add(grid,"div","","range-waiver-card");
    add(card,"strong",row.name);
    add(card,"small",row.owned?"Saved · Owned":"Saved · Missing",row.owned?"good":"muted");
    if(row.control){
      const label=add(card,"label");const tick=inputFor(row.control);label.append(tick,"Add waiver document");
      tick.setAttribute("aria-label","Add "+row.name);bindPendingInput(tick,row.control);controls.push({row,tick});
      tick.addEventListener("change",sync);
    }else if(!row.owned)add(card,"small","Inventory space unavailable","muted");
  }
  const bar=add(box,"div","","range-waiver-actions");
  const all=add(bar,"button","Add all missing waivers","secondary");all.type="button";
  const clear=add(bar,"button","Clear waiver drafts","secondary");clear.type="button";
  const status=add(bar,"span","","muted");status.setAttribute("aria-live","polite");
  function sync(){
    const pending=controls.filter(({row})=>state.pending.has(pendingKey(row.control))).length;
    all.disabled=controls.length===pending||controls.length>data.capacity;clear.disabled=!pending;
    status.textContent=data.rows.filter(r=>r.owned).length+" / 2 saved · "+pending+" pending";
  }
  all.onclick=()=>{for(const {tick} of controls){tick.checked=true;tick.dispatchEvent(new Event("input"));}sync();};
  clear.onclick=()=>{for(const {tick} of controls){tick.checked=false;tick.dispatchEvent(new Event("input"));}sync();};
  sync();
}

function renderEncounterCooldowns(parent){
  const data=state.encounterCooldowns;if(!data)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const panel=add(parent,"details","","encounter-cooldowns");
  add(panel,"summary",data.problem?"Street encounter cooldowns":"Street encounter cooldowns · "+data.rows.length+" records · "+Object.keys(data.families).length+" families");
  if(data.problem){add(panel,"p",data.problem,"muted");return;}
  panel.open=data.rows.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
  add(panel,"p","Reset the saved expiry to zero. Permanent records and character switch scenes may be intentional story outcomes. Re-triggering an encounter is unverified; engagement and group cooldowns are preserved.","muted");
  const filters=add(panel,"div","","encounter-filters");
  const search=add(filters,"input");search.type="search";search.placeholder="Find encounter family";search.setAttribute("aria-label","Find encounter family");
  const family=add(filters,"select");family.setAttribute("aria-label","Encounter family");family.add(new Option("All families",""));
  for(const [key,f] of Object.entries(data.families).sort((a,b)=>a[1].name.localeCompare(b[1].name)))family.add(new Option(f.name,key));
  const condition=add(filters,"select");condition.setAttribute("aria-label","Cooldown state");
  for(const [key,label] of [["all","All cooldown states"],["timed","Timed"],["never","Permanent"],["free","Zero expiry"]])condition.add(new Option(label,key));
  const kind=add(filters,"select");kind.setAttribute("aria-label","Encounter family type");
  for(const label of ["All family types","Named encounter","Switch scene","Family name unresolved"])kind.add(new Option(label,label));
  const tools=add(panel,"div","","encounter-tools");
  const button=(text,action)=>{const b=add(tools,"button",text,"secondary");b.type="button";b.onclick=action;return b;};
  const selected=new Set();
  const matches=()=>data.rows.filter(r=>{
    const f=data.families[r.key];return (!family.value||r.key===family.value)&&(condition.value==="all"||condition.value===r.state)&&
      (kind.value==="All family types"||kind.value===f.kind)&&[f.name,f.kind].join(" ").toLowerCase().includes(search.value.trim().toLowerCase());
  });
  const eligible=r=>r.control&&!state.pending.has(pendingKey(r.control));
  const cap=20;let offset=0;
  const selectVisible=button("Select visible",()=>{for(const r of matches().slice(offset,offset+cap))if(r.control)selected.add(r.index);draw();});
  const clear=button("Clear selection",()=>{selected.clear();draw();});
  const resetSelected=button("Reset selected",()=>stage(data.rows.filter(r=>selected.has(r.index))));
  const resetFiltered=button("Reset matching",()=>stage(matches()));
  const resetFamily=button("Reset family",()=>stage(data.rows.filter(r=>r.key===family.value)));
  const discard=button("Clear matching drafts",()=>{for(const r of matches())if(r.control)state.pending.delete(pendingKey(r.control));refreshApplyButton();draw();});
  const status=add(tools,"span","","muted");status.setAttribute("aria-live","polite");
  const table=add(add(panel,"div","","encounter-scroll"),"table","","encounter-table");
  const head=add(add(table,"thead"),"tr");for(const label of ["Select","Family / type","Variation","Category","Saved expiry","Reset"])add(head,"th",label).scope="col";
  const rows=add(table,"tbody");
  const footer=add(panel,"div","","encounter-tools");const prev=add(footer,"button","Previous","secondary");prev.type="button";const count=add(footer,"span","","muted");const next=add(footer,"button","Next","secondary");next.type="button";
  function stage(records){
    for(const row of records.filter(eligible)){
      const item=row.control;
      state.pending.set(pendingKey(item),{item,value:true,expected:item.expected,description:"Reset expiry for variation "+row.variation+" · Category "+row.category+" · "+row.expiry+" → 0"});
    }
    refreshApplyButton();draw();
  }
  function update(){
    const found=matches();const picked=data.rows.filter(r=>selected.has(r.index));
    const pending=data.rows.filter(r=>r.control&&state.pending.has(pendingKey(r.control))).length;
    status.textContent=picked.length+" selected · "+found.filter(eligible).length+" matching to reset · "+pending+" pending";
    selectVisible.disabled=!found.slice(offset,offset+cap).some(r=>r.control&&!selected.has(r.index));clear.disabled=!picked.length;
    resetSelected.disabled=!picked.some(eligible);resetFiltered.disabled=!found.some(eligible);resetFamily.disabled=!family.value||!data.rows.some(r=>r.key===family.value&&eligible(r));
    discard.disabled=!found.some(r=>r.control&&state.pending.has(pendingKey(r.control)));
  }
  function draw(){
    const found=matches();offset=Math.min(offset,Math.max(0,Math.floor((found.length-1)/cap)*cap));rows.replaceChildren();
    for(const row of found.slice(offset,offset+cap)){
      const f=data.families[row.key];const tr=add(rows,"tr");const label=f.name+" · Record "+(row.index+1);
      const tick=add(add(tr,"td"),"input");tick.type="checkbox";tick.disabled=!row.control;tick.checked=selected.has(row.index);tick.setAttribute("aria-label","Select "+label);
      tick.onchange=()=>{if(tick.checked)selected.add(row.index);else selected.delete(row.index);update();};
      const title=add(tr,"th");title.scope="row";add(title,"strong",f.name);add(title,"small",f.kind+" · Record "+(row.index+1),"muted");
      if(f.engagement)add(title,"small","Attract "+f.engagement[0]+" · Engage "+f.engagement[1]+" · Exhaust "+f.engagement[2],"muted");
      add(tr,"td",String(row.variation));add(tr,"td",String(row.category));
      const expiry=add(tr,"td");add(expiry,"strong",row.state==="never"?"Permanent":row.state==="timed"?"Timed":"Zero expiry",row.state==="never"?"crew-warning":"");add(expiry,"small",String(row.expiry),"muted");
      const cell=add(tr,"td");
      if(row.control){
        const item=row.control,key=pendingKey(item),pending=state.pending.has(key);
        const reset=add(cell,"button",pending?"Undo reset":"Reset to 0","secondary");reset.type="button";reset.setAttribute("aria-label",(pending?"Undo reset ":"Reset ")+label);
        reset.onclick=()=>{if(pending){state.pending.delete(key);refreshApplyButton();draw();}else stage([row]);};
        tr.dataset.changed=String(pending);
      }else add(cell,"span","Already zero","muted");
    }
    count.textContent=found.length?(offset+1)+"–"+Math.min(offset+cap,found.length)+" of "+found.length:"No matching cooldown records";
    prev.disabled=offset===0;next.disabled=offset+cap>=found.length;update();
  }
  search.oninput=family.onchange=condition.onchange=kind.onchange=()=>{offset=0;draw();};
  prev.onclick=()=>{offset-=cap;draw();};next.onclick=()=>{offset+=cap;draw();};
  draw();
}

function renderHelpGates(parent){
  const rows=state.helpGates||[];
  if(!rows.length)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const panel=add(parent,"details","","help-gates");
  add(panel,"summary","Story-linked Help gates · "+rows.filter(r=>r.control).length+" / "+rows.length+" available");
  panel.open=rows.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
  add(panel,"p","Help and story share these records. Changing a gate may affect story progression and gameplay outside Help. A gate value does not establish mission completion. Choose exact values or copy an observed reference profile.","muted");
  const tools=add(panel,"div","","help-gate-tools");
  const profile=add(tools,"select");profile.setAttribute("aria-label","Observed Help gate profile");
  profile.add(new Option("Early story save","early"));profile.add(new Option("999% reference save","reference"));
  const all=add(tools,"button","Select all gates","secondary");all.type="button";
  const none=add(tools,"button","Clear selection","secondary");none.type="button";
  const stage=add(tools,"button","Copy selected profile","secondary");stage.type="button";
  const count=add(tools,"span","","muted");count.setAttribute("aria-live","polite");
  const wrap=add(panel,"div","","help-gate-scroll");
  const table=add(wrap,"table","","help-gate-table");
  const head=add(add(table,"thead"),"tr");for(const name of ["Select","Help gate / related topics","Saved","Early","999%","Edit byte","Profile target"])add(head,"th",name).scope="col";
  const body=add(table,"tbody"),controls=[];
  const blocked=item=>item&&[...state.pending.values()].some(p=>p.item.mode!==item.mode&&p.item.section===item.section&&p.item.path===item.path);
  function set(item,input,raw){
    if(blocked(item))return;
    const key=pendingKey(item);
    const valid=/^\d{1,3}$/.test(raw)&&Number(raw)<=255;
    input.setCustomValidity(valid?"":"Enter a byte from 0 to 255.");
    if(valid&&Number(raw)===item.value)state.pending.delete(key);
    else state.pending.set(key,{item,input,value:valid?Number(raw):raw,error:valid?"":"Enter a byte from 0 to 255.",expected:item.expected});
    refreshApplyButton();
  }
  for(const row of rows){
    const tr=add(body,"tr");
    const tick=add(add(tr,"td"),"input");tick.type="checkbox";tick.disabled=!row.control||blocked(row.control);tick.checked=!tick.disabled;tick.setAttribute("aria-label","Select "+row.title);
    const title=add(tr,"th");title.scope="row";add(title,"strong",row.title);add(title,"small",row.topics.join(" · "),"muted");
    if(row.storyTrigger){const trigger=add(title,"small","Shared story trigger · "+row.storyTrigger,"help-story-trigger");trigger.title=row.triggerLookup||"";}
    add(tr,"td",String(row.value??"Unavailable"));add(tr,"td",String(row.early));add(tr,"td",String(row.reference));
    const cell=add(tr,"td");let input;
    if(row.control){
      input=inputFor(row.control);cell.append(input);input.inputMode="numeric";input.setAttribute("aria-label",row.title+" gate byte");
      input.disabled=blocked(row.control);if(input.disabled)add(cell,"small","Other pending edit","muted");
      input.oninput=()=>{set(row.control,input,input.value.trim());update();};
    }else add(cell,"span","Unverified","muted");
    const target=add(tr,"td");controls.push({row,tick,input,target});tick.onchange=update;
  }
  function update(){
    let selected=0,changed=0;
    for(const {row,tick,input,target} of controls){
      target.textContent=tick.checked?String(row[profile.value]):"—";
      if(tick.checked){selected++;if(Number(input?.value)!==row[profile.value])changed++;}
    }
    count.textContent=selected+" selected · "+changed+" values to change";
    stage.disabled=!changed;none.disabled=!selected;
  }
  profile.onchange=update;all.onclick=()=>{for(const r of controls)r.tick.checked=!r.tick.disabled;update();};
  none.onclick=()=>{for(const r of controls)r.tick.checked=false;update();};
  stage.onclick=()=>{for(const {row,tick,input} of controls)if(tick.checked&&input){input.value=String(row[profile.value]);set(row.control,input,input.value);}update();};
  update();
}

function renderStoryUnlocks(parent){
  const rows=state.storyUnlocks||[];if(!rows.length)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const panel=add(parent,"details","","story-unlocks");
  add(panel,"summary",`${rows.length} individual story unlocks · ${rows.filter(r=>r.control).length} available`);
  panel.open=rows.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
  add(panel,"p","These exact unlock bytes have been observed at 0 (clear) and 6 (set). Other byte values are advanced and unverified. Edit each independently; changes may affect story progression and do not establish mission completion.","muted");
  const links=add(panel,"div","","listing-tools");
  for(const [trigger,title] of [["Mo tier 1","Vehicle management"],["Randy tier 3","Vehicle key cloner"]]){
    const gate=(state.helpGates||[]).find(r=>r.title===title);if(!gate)continue;
    const go=add(links,"button",`${trigger} · ${title} in Help`,"secondary");go.type="button";
    go.onclick=()=>{const help=parent.querySelector(".help-gates");if(!help)return;help.open=true;const input=[...help.querySelectorAll("input")].find(x=>x.getAttribute("aria-label")===title+" gate byte");(input||help).scrollIntoView({block:"center"});input?.focus({preventScroll:true});};
  }
  const table=add(add(panel,"div","","phone-table-wrap"),"table","","phone-table");
  const head=add(add(table,"thead"),"tr");for(const title of ["Story unlock","Saved byte","Edit byte","Status"])add(head,"th",title).scope="col";
  const body=add(table,"tbody");
  for(const row of rows){
    const tr=add(body,"tr"),label=add(tr,"th",row.title);label.scope="row";label.title=row.lookup||"";
    add(tr,"td",String(row.value??"Unknown"));const cell=add(tr,"td"),status=add(tr,"td","","muted");
    if(!row.control){status.textContent="Unverified";continue;}
    const item=row.control,key=pendingKey(item),input=inputFor(item);input.inputMode="numeric";input.setAttribute("aria-label",row.title+" story unlock byte");cell.append(input);
    input.disabled=[...state.pending.values()].some(p=>p.item.mode!==item.mode&&p.item.section===item.section&&p.item.path===item.path);
    const refresh=()=>{const draft=state.pending.get(key);status.textContent=input.disabled?"Other pending edit":draft?.error?draft.error:draft?"Pending · "+draft.value:"Saved";};
    input.oninput=()=>{
      if(input.disabled)return;
      const raw=input.value.trim(),valid=/^\d{1,3}$/.test(raw)&&Number(raw)<=255;
      input.setCustomValidity(valid?"":"Enter a byte from 0 to 255.");
      if(valid&&Number(raw)===item.value)state.pending.delete(key);
      else state.pending.set(key,{item,input,value:valid?Number(raw):raw,error:valid?"":"Enter a byte from 0 to 255.",expected:item.expected});
      refresh();refreshApplyButton();
    };refresh();
  }
}

function renderStoryEvidence(parent){
  const data=state.storyEvidence;
  if(!data)return;
  const add=(parent,tag,text="",className="")=>{
    const el=document.createElement(tag);
    el.textContent=text;
    if(className)el.className=className;
    parent.append(el);
    return el;
  };
  const panel=add(parent,"details","","story-evidence");
  add(panel,"summary","Story state & events");
  const activePrep=data.boards?.some(b=>Object.values(b.preparation||{}).some(r=>r.control));
  if(activePrep)panel.open=true;
  const metrics=add(panel,"dl","","story-evidence-metrics");
  for(const [label,value] of [
    ["Saved chapter tag",data.chapter],["Highest chapter completion tag",data.completed===0?"None recorded":data.completed],
    ["Story completion records",data.storyCount],["Active flow commands",data.active],
    ["Finished flow nodes",data.finished],["Last recorded title",data.lastTitle],
  ]){
    const pair=add(metrics,"div");
    add(pair,"dt",label);
    add(pair,"dd",String(value??"Unavailable"));
  }
  if(data.storyTypes)add(panel,"small","Completion records by type · Type 1 "+data.storyTypes[0]+" · Type 3 "+data.storyTypes[1],"muted");
  add(panel,"p","Flow commands can include timers and conditions. These counts do not identify the next playable mission.","muted");
  if(data.boards?.length){
    const heists=add(panel,"details","","heist-progress");
    if(activePrep)heists.open=true;
    add(heists,"summary","Heist preparation · "+data.boards.filter(b=>b.state==="done").length+" of "+data.boards.length+" completed");
    const grid=add(heists,"div","","heist-boards");
    const stages={not_started:"Not started",started:"Started",active:"Active",done:"Completed"};
    for(const board of data.boards){
      const card=add(grid,"section");
      add(card,"strong",board.name);
      add(card,"span",stages[board.state]||"Unknown",board.state==="done"?"good":"muted");
      const list=add(card,"dl");
      const item=(title,value)=>{
        const pair=add(list,"div");
        add(pair,"dt",title);
        add(pair,"dd",value);
      };
      const saved=value=>value?"Recorded":"Not recorded";
      for(const step of board.steps){
        item((step.label||"Prep "+step.number)+(step.required?"":" · Optional"),saved(step.recorded));
        if(step.number===1 && board.towers!=null)item("Hidden Charges · Towers",board.towers+" / "+board.total);
      }
      if(board.intel!=null)item("Monty’s intel",saved(board.intel));
      item("Finale requirements",board.finale?"Met":"Not all recorded");
      if(board.preparation){
        const form=add(card,"div","","heist-preparation");
        add(form,"h4","Active bank preparation");
        if(Object.values(board.preparation).some(r=>r.control))add(form,"p","Experimental. Tower additions write paired records; intel records the Missing Link outcome. Finale outcomes and timers require in-game verification.","muted");
        for(const [key,title] of [["towers","Raise recorded towers"],["intel","Record Monty’s intel"]]){
          const info=board.preparation[key];
          const line=add(form,"div","","heist-control");
          if(info.control){
            const label=add(line,"label",title);const input=inputFor(info.control);
            input.setAttribute("aria-label",title);label.append(input);
            bindPendingInput(input,info.control);
          }else{
            add(line,"strong",title);add(line,"small",info.reason,"muted");
          }
        }
      }
    }
  }
  if(data.heistProblem)add(panel,"p","Heist preparation is unavailable because the saved board layout could not be verified.","muted");
  const events=add(panel,"div","","story-event-list");
  const statuses={missed:"Missed",unopened:"Unopened",done:"Completed",open:"Open",not_reached:"Not reached",
    no_sign:"No stalled call detected",stuck:"Stalled call detected",armed:"Call ready",unknown:"Unverified"};
  const effects={
    collab1010:"Marks Lucia’s existing collab post as read so the game can offer the event again.",
    noPawsClause:"Resets the verified No Paws encounter flags and restores its waiting command.",
    raulCall:"Moves the verified finished call node back to the active command list.",
  };
  for(const event of data.events){
    const card=add(events,"section","","story-event");
    add(card,"h4",event.name);
    add(card,"p",event.restored?"Re-offer markers already reset":statuses[event.state]||"Unverified","story-event-state");
    if(event.key==="badDriver")add(card,"small","Saved status only","muted");
    else if(!event.offered&&!event.restored&&["missed","stuck","unopened"].includes(event.state))
      add(card,"small","Re-offer unavailable for this saved layout.","muted");
    if(!event.offered)continue;
    const preview=add(card,"details","","story-event-preview");
    add(preview,"summary","Review "+event.name+" re-offer");
    add(preview,"p",effects[event.key]);
    const item={mode:"studio",section:"studio",path:"story-event/"+event.key,
      expected:state.revision,recordName:event.name,label:"Re-offer event"};
    const key=pendingKey(item);
    let consent;
    if(event.experimental){
      add(preview,"p","Experimental recipe. Check the event in-game after loading the edited copy.");
      const label=add(preview,"label");
      consent=add(label,"input");
      consent.type="checkbox";
      label.append(" Include experimental re-offer");
    }
    const stage=add(preview,"button","Stage re-offer · "+event.name,"secondary story-event-stage");
    stage.type="button";
    const update=()=>{
      const pending=state.pending.has(key);
      stage.disabled=pending||Boolean(consent&&!consent.checked);
      stage.textContent=pending?"Staged · "+event.name:"Stage re-offer · "+event.name;
    };
    if(consent)consent.onchange=update;
    stage.onclick=()=>{
      if(stage.disabled||state.applying||state.historyBusy||state.revision!==item.expected)return;
      state.pending.set(key,{item,value:event.key,description:effects[event.key]});
      update();
      refreshApplyButton();
    };
    if(state.pending.has(key))panel.open=preview.open=true;
    update();
  }
}

function renderLastMission(parent){
  const field=state.lastMission;
  if(!field?.options?.length)return 0;
  const query=(state.query||"").trim().toLowerCase();
  if(query&&!["last mission",field.displayValue].join(" ").toLowerCase().includes(query))return 0;
  const box=document.createElement("details");
  box.className="story-reference";
  const caption=document.createElement("summary");
  const hint=document.createElement("p");
  hint.className="muted";
  hint.textContent="Changes only the saved mission reference. Story progress, rewards and replay results stay unchanged.";
  const select=document.createElement("select");
  select.setAttribute("aria-label","Last mission");
  select.dataset.path=field.path;
  select.dataset.mode=field.mode;
  select.dataset.type="string";
  select.dataset.expectedDisplay=String(field.value);
  select.dataset.expected=JSON.stringify(field.expected);
  const key=pendingKey(field);
  for(const entry of field.options){
    const option=document.createElement("option");
    option.value=String(entry.value);
    option.textContent=entry.label;
    select.append(option);
  }
  select.value=String(state.pending.get(key)?.value??field.value);
  const restore=document.createElement("button");
  restore.className="secondary";restore.type="button";restore.textContent="Restore mission";
  restore.onclick=()=>{
    select.value=String(field.value);
    select.dispatchEvent(new Event("change",{bubbles:true}));
  };
  const sync=()=>{
    restore.hidden=!state.pending.has(key);
    caption.textContent="Last mission · "+field.displayValue+(restore.hidden?"":" → "+select.selectedOptions[0]?.textContent);
  };
  box.open=!!query||state.pending.has(key)||state.reviewTarget?.path===field.path;
  bindPendingInput(select,field);
  select.addEventListener("change",sync);
  select.addEventListener("input",sync);
  sync();
  box.append(caption,hint,select,restore);
  parent.append(box);
  return 1;
}

function renderMissionTotals(parent){
  const query=(state.query||"").trim().toLowerCase();
  const rows=(state.missionTotals||[]).filter(r=>[r.missionGroup,r.label,r.description,...r.values.map(v=>v.label)]
    .join(" ").toLowerCase().includes(query));
  if(!rows.length)return 0;
  const add=(to,tag,text="",cls="")=>{
    const node=document.createElement(tag);
    node.textContent=text;
    node.className=cls;
    to.append(node);
    return node;
  };
  const panel=add(parent,"details","","mission-totals");
  add(panel,"summary","Mission totals · All chapters");
  panel.open=!!query || rows.some(r=>r.values.some(v=>v.path &&
    (state.pending.has(pendingKey(v)) || state.reviewTarget?.path===v.path)));
  add(panel,"p","These counters are shared across chapters. Editing them leaves mission completion, medals and story progress unchanged.","muted");
  const field=(to,row,v)=>{
    const label=add(to,"label");
    add(label,"span",row.missionGroup==="Fence missions"?row.label:v.label);
    if(!v.path||v.readOnly){add(label,"span","Unavailable","muted");return;}
    const input=inputFor(v);
    input.setAttribute("aria-label",row.label+" · "+v.label);
    label.append(input);
    bindPendingInput(input,v);
    return input;
  };
  for(const row of rows.filter(r=>r.missionGroup==="Mission totals")){
    const line=add(panel,"div","","mission-line");
    const caption=add(line,"div");
    add(caption,"strong",row.label);
    const note=add(caption,"small","","muted");
    note.setAttribute("role","status");
    const total=row.values.find(v=>v.label==="Total");
    const owners=["Jason","Lucia"].map(name=>row.values.find(v=>v.label===name));
    const totalInput=total && field(line,row,total);
    for(const v of owners)if(v)field(line,row,v);
    const reset=add(caption,"button","Reset total","secondary");
    reset.type="button";
    reset.setAttribute("aria-label","Reset total · "+row.label);
    reset.title="Remove the manual total and keep both character edits.";
    reset.onclick=()=>{
      if(!totalInput)return;
      totalInput.value=String(total.value);
      totalInput.dispatchEvent(new Event("input",{bubbles:true}));
      totalInput.focus();
    };
    const preview=()=>{
      reset.hidden=!totalInput || !state.pending.has(pendingKey(total));
      const auto=total?.path && !state.pending.has(pendingKey(total)) &&
        owners.every(v=>v?.linkedTotal) && owners.some(v=>state.pending.has(pendingKey(v)));
      note.textContent=projectedShared(total,owners,auto?"Pending total · ":"Total · ") || "Partial records";
      note.classList.toggle("caution",!!auto);
    };
    preview();
    line.addEventListener("input",preview);
    line.addEventListener("change",preview);
  }
  const fences=rows.filter(r=>r.missionGroup==="Fence missions");
  if(fences.length){
    add(panel,"h4","Fence missions completed");
    const grid=add(panel,"div","","mission-fences");
    for(const row of fences)for(const v of row.values)field(grid,row,v);
  }
  return rows.length;
}

function storyBulkEntries(rows,tab){
  return rows.flatMap(row=>{
    const records=row.storyRecords?.length?row.storyRecords:[{}];
    return records.map((rec,index)=>{
      const fields={};
      for(const type of ["time","medal","bits"])fields[type]=row.values.find(value=>value.path&&value.path===rec[type+"Path"]);
      const title=records.length>1?row.label+" · Record "+(index+1):row.label;
      return {title,tab,fields};
    });
  });
}

function planStoryBulk(entries, operation, limit, bit, enabled, pending){
  const paths=new Set([...pending.values()].filter(edit=>edit.item.section==="0635cbd9").map(edit=>edit.item.path));
  const seen=new Set();
  return entries.map(({title,tab,fields})=>{
    const record={title,tab};
    const item=fields[operation];
    const skip=reason=>({...record,reason});
    if(!item?.path||item.readOnly||!item.expected)return {...skip("No verified saved field for this action"),unavailable:true};
    if(seen.has(item.path))return skip("Same saved result shown elsewhere");
    seen.add(item.path);
    if(paths.has(item.path))return skip("Already has a pending edit");
    if(operation!=="bits"&&limit===null)return skip("Enter a result value");
    const old=BigInt(item.value);
    let updated,description;
    if(operation==="time"){
      if(old===0n)return skip("No positive best time recorded");
      if(old<=limit)return skip("Saved time already meets the limit");
      updated=limit;
      description="Best time · "+formattedStat("ms",old)+" → "+formattedStat("ms",updated);
    }else if(operation==="medal"){
      if(old===limit)return skip("Medal code already set");
      updated=limit;
      description="Medal code · "+old+" → "+updated;
    }else{
      const mask=1n<<BigInt(bit);
      updated=enabled?old|mask:old&~mask;
      if(updated===old)return skip("Bit "+bit+(enabled?" already set":" already clear"));
      description="Bit "+bit+(enabled?" set":" cleared")+" · "+old.toString(2).padStart(8,"0")+" → "+updated.toString(2).padStart(8,"0");
    }
    return {...record,key:pendingKey(item),description,change:{item:{...item,recordName:title,storyBulk:true},value:String(updated),
      expected:item.expected,description,origin:{area:"story-recap",tab},listFilter:"",listOffset:0}};
  });
}

function renderStoryBulk(container,current){
  const add=(parent,tag,text="",className="")=>{
    const node=document.createElement(tag);
    node.textContent=text;
    if(className)node.className=className;
    parent.append(node);
    return node;
  };
  const title="Edit saved results in bulk";
  const open=add(container,"button",title,"secondary story-bulk-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const revision=state.revision;
    const tab=state.selectedSubnav;
    const section=state.selectedSection;
    const chapters=state.domains.find(domain=>domain.id==="story-recap").subnav;
    const controller=new AbortController();
    const selected=new Set();
    const pages=new Map();
    const dialog=add(document.body,"dialog","","story-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    const help=add(dialog,"p","","muted");
    const controls=add(dialog,"div","","story-bulk-controls");
    function select(parent,label,options){
      const input=add(add(parent,"label",label+" "),"select");
      input.setAttribute("aria-label",label);
      for(const [key,name] of options)add(input,"option",name).value=key;
      return input;
    }
    const operation=select(controls,"Field",[["time","Limit recorded best times"],["medal","Set medal codes"],["bits","Set or clear a challenge bit"]]);
    const scope=select(controls,"Scope",[["current","Current filter"],["chapter","Current chapter"],
      ["all","All chapters and unassigned"],["selected","Pick results"]]);
    const inputLabel=add(controls,"label");
    const inputTitle=add(inputLabel,"span");
    const input=add(inputLabel,"input");
    input.type="text";
    const bits=add(controls,"div","","story-bulk-bits");
    const bit=select(bits,"Challenge bit",Array.from({length:8},(_,index)=>[String(index),"Bit "+index]));
    const setting=select(bits,"Value",[["on","Set bit"],["off","Clear bit"]]);
    const choices=add(dialog,"div","","story-bulk-choices");
    const count=add(dialog,"p","","story-bulk-count");
    count.setAttribute("aria-live","polite");
    const details=add(dialog,"details","","story-bulk-details");
    add(details,"summary","Review changes and skips");
    const lines=add(details,"ul");
    const actions=add(dialog,"div","","story-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{controller.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], generation=0, loading=true;
    function target(){
      if(operation.value==="bits")return null;
      input.dataset.type="integer";
      input.dataset.unit=operation.value==="time"?"ms":"";
      input.dataset.gameType=operation.value==="time"?"int64":"u8";
      input.dataset.trialTime=operation.value==="time"?"1":"";
      try{
        const value=BigInt(parseInput(input));
        return operation.value==="time"&&value===0n?null:value;
      }catch{return null;}
    }
    const plan=()=>planStoryBulk(rows.filter(row=>scope.value!=="selected"||selected.has(row)),
      operation.value,target(),bit.value,setting.value==="on",state.pending);
    function preview(){
      const field=operation.value;
      const time=field==="time";
      bits.hidden=field!=="bits";
      inputLabel.hidden=field==="bits";
      inputTitle.textContent=time?"Maximum best time ":"Medal code ";
      input.placeholder=time?"00:05:00.000":"0–255";
      input.inputMode=time?"text":"numeric";
      help.textContent={time:"Reduce longer saved times. Faster times, zeros, and missing records stay as saved.",
        medal:"Set an exact saved medal code. Grade names are unverified.",
        bits:"Change one saved bit and keep the other seven. Objective names are unverified."}[field]+" Story progress stays as saved.";
      if(loading)return;
      const valid=field==="bits"||target()!==null;
      const result=plan();
      const ready=result.filter(row=>row.change);
      const unavailable=result.filter(row=>row.unavailable);
      const skipped=result.filter(row=>!row.change&&!row.unavailable);
      count.textContent=valid?ready.length+" to change · "+skipped.length+" skipped · "+unavailable.length+" without results":time?
        "Enter a positive time as HH:MM:SS.mmm or whole milliseconds.":"Enter a whole medal code from 0 to 255.";
      stage.disabled=!valid||!ready.length;
      lines.replaceChildren();
      if(details.open)for(const row of [...ready,...skipped,...unavailable])add(lines,"li",row.title+" · "+(row.reason||row.description),row.reason?"muted":"");
    }
    function drawChoices(){
      for(const row of rows){
        const label=add(choices,"label","","story-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=selected.has(row);
        add(label,"span",row.title+" · "+(chapters.find(chapter=>chapter.id===row.tab)?.title||"Story Recap"));
        tick.onchange=()=>{
          if(tick.checked)selected.add(row);
          else selected.delete(row);
          preview();
        };
      }
    }
    function read(id){
      if(!pages.has(id))pages.set(id,api("/api/fields?section="+encodeURIComponent(section)+"&domain=story-recap&subnav="+encodeURIComponent(id)+"&limit=200",
        {signal:controller.signal}).then(payload=>{
        if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total)throw Error("The saved story results could not be loaded.");
        return storyBulkEntries(payload.fields,id);
      }).catch(error=>{pages.delete(id);throw error;}));
      return pages.get(id);
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      choices.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      count.textContent="Reading story results…";
      preview();
      try{
        const data=scope.value==="current"?storyBulkEntries(current(),tab):scope.value==="chapter"?await read(tab):
          (await Promise.all(chapters.map(chapter=>read(chapter.id)))).flat();
        if(controller.signal.aborted||request!==generation)return;
        rows=data;
        loading=false;
        if(!choices.hidden)drawChoices();
        preview();
      }catch(error){
        if(!controller.signal.aborted&&request===generation)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    operation.onchange=()=>{input.value="";preview();};
    input.oninput=bit.onchange=setting.onchange=details.ontoggle=preview;
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".story-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function renderStoryRecords(parent,rows){
  const add=(to,tag,cls,text)=>{
    const el=document.createElement(tag);
    el.className=cls;
    if(text!=null)el.textContent=text;
    to.append(el);
    return el;
  };
  const bar=add(parent,"div","story-find");
  const host=add(parent,"div","story-ledger");
  const nav=add(bar,"div","story-jump");
  const jump=add(nav,"select","");
  jump.setAttribute("aria-label","Jump to mission or task");
  const status=add(nav,"span","muted");
  status.setAttribute("aria-live","polite");
  const refreshJump=()=>{
    jump.replaceChildren(new Option("Jump to mission or task…",""));
    const counts=new Map();
    rows.forEach((row,i)=>{
      if(host.children[i].hidden)return;
      const saved=row.values.find(v=>v.label==="Actual in save")?.value;
      const label=saved==="Yes"?"Completed":saved==="No"?"Incomplete":saved||"Unknown";
      counts.set(label,(counts.get(label)||0)+1);
      jump.add(new Option(row.label+" · "+label,String(i)));
    });
    status.textContent=Array.from(counts,([name,n])=>name+" "+n).join(" · ");
    jump.disabled=jump.length===1;
  };
  jump.onchange=()=>{
    if(jump.value==="")return;
    const row=host.children[Number(jump.value)];
    if(row.hidden)return;
    if(row.matches("details"))row.open=true;
    const title=row.querySelector(".story-heading");
    if(!title.matches("summary"))title.tabIndex=-1;
    title.focus({preventScroll:true});
    row.scrollIntoView({block:"start"});
    jump.value="";
  };
  const choices=[
    ["All",()=>true],
    ["Editable results",r=>r.values.some(v=>v.path&&!v.readOnly)],
    ["Incomplete",r=>r.values.some(v=>v.label==="Actual in save" && v.value==="No")],
    ["From stats",r=>r.storyEvidence==="Stats-backed"],
    ["Multiple tasks",r=>r.storyRecords?.length>1],
    ["Replay text",r=>r.replayDescriptions?.length],
    ["Without results",r=>!r.values.some(v=>v.path&&!v.readOnly)]
  ];
  for(const [name,test] of choices){
    const count=rows.filter(test).length;
    if(!count)continue;
    const pick=add(bar,"button","secondary",name+" · "+count);
    pick.type="button";
    pick.setAttribute("aria-pressed",String(name==="All"));
    pick.onclick=()=>{
      for(const b of bar.querySelectorAll("[aria-pressed]"))b.setAttribute("aria-pressed",String(b===pick));
      rows.forEach((row,i)=>host.children[i].hidden=!test(row));
      refreshJump();
    };
  }
  const expand=add(bar,"button","secondary","Expand results");
  expand.type="button";
  expand.onclick=()=>{
    const open=expand.textContent==="Expand results";
    for(const panel of host.querySelectorAll("details.story-item:not([hidden])")){
      panel.open=open;
      for(const info of panel.querySelectorAll("details.story-code"))info.open=open;
    }
    expand.textContent=open?"Collapse results":"Expand results";
  };
  renderStoryBulk(bar,()=>rows.filter((_,index)=>!host.children[index].hidden));
  const active=item=>item&&(state.pending.has(pendingKey(item)) ||
    (state.reviewTarget?.mode===item.mode && state.reviewTarget.path===item.path));
  for(const field of rows){
    const records=field.storyRecords||[];
    const times=field.values.filter(v=>v.unit==="ms");
    const saved=field.values.find(v=>v.label==="Actual in save")?.value;
    const count=records.filter(r=>r.recorded).length;
    const expandable=records.length || field.storyParts?.length || field.replayDescriptions?.length;
    const panel=add(host,expandable?"details":"div","story-item");
    const heading=add(panel,expandable?"summary":"div","story-heading");
    const identity=add(heading,"span","story-identity");
    if(field.photo)photoTile(identity,field);
    const title=add(identity,"span","story-title");
    add(title,"strong","",field.label);
    add(title,"small","muted",field.description);
    const medals=field.values.filter(v=>v.storyResult==="medal");
    const flags=field.values.filter(v=>v.storyResult==="bits");
    const summary=[];
    if(medals.length)summary.push(medals.length===1?"Medal code "+medals[0].value:medals.length+" medal codes");
    if(flags.length)summary.push(flags.reduce((n,v)=>n+Number(v.value).toString(2).replaceAll("0","").length,0)+" flags set");
    if(summary.length)add(title,"small","story-brief",summary.join(" · "));
    if(field.replayDescriptions?.length)add(title,"small","story-brief","Replay text available");
    const inferred=field.storyEvidence==="Stats-backed";
    const source=({"Record-backed":"Completion recorded","Stats-backed":"From saved medal","Partial evidence":"Some parts recorded","Unverified evidence":"Conflicting records"})[field.storyEvidence] || field.storyEvidence;
    add(heading,"span",saved==="Yes"&&!inferred?"good":"muted",inferred?"Likely complete":saved==="Yes"?"Completed":saved==="No"?"Incomplete":saved);
    add(heading,"span","story-count",source || (count?count+(count===1?" record":" records"):records.length?(saved==="No completion record"?"Results only":"No completion record"):"No task details"));
    add(heading,"span","story-time",times.length===1?formattedStat("ms",times[0].value):
      times.length?times.length+" saved times":"No saved time");
    if(field.relatedEntries>1){
      const compare=add(panel,"button","secondary","Compare "+field.relatedEntries+" related entries");
      compare.type="button";
      compare.onclick=()=>openProgression(compare,field.label);
    }
    const edits=field.values.filter(v=>v.path&&!v.readOnly);
    if(edits.length){
      const changed=add(title,"small","story-draft");
      const restore=add(panel,"button","secondary story-restore","Restore mission results");
      restore.type="button";
      restore.setAttribute("aria-label","Restore results · "+field.label);
      const sync=()=>{
        const n=edits.filter(v=>state.pending.has(pendingKey(v))).length;
        restore.hidden=changed.hidden=!n;
        changed.textContent=n+" pending";
      };
      restore.onclick=()=>{
        if(!confirm("Restore pending times, medal codes and challenge bits for "+field.label+"?"))return;
        for(const v of edits)state.pending.delete(pendingKey(v));
        const i=rows.indexOf(field);
        const filter=bar.querySelector('[aria-pressed="true"]')?.textContent;
        renderFields();
        refreshApplyButton();
        const root=parent.ownerDocument;
        const selected=Array.from(root.querySelectorAll(".story-find [aria-pressed]")).find(b=>b.textContent===filter);
        if(selected)selected.click();
        const restored=root.querySelectorAll(".story-ledger .story-item")[i];
        if(restored)restored.open=true;
        restored?.querySelector("summary")?.focus({preventScroll:true});
        restored?.scrollIntoView({block:"center"});
      };
      panel.addEventListener("input",sync);
      panel.addEventListener("change",sync);
      sync();
    }
    if(field.storyParts?.length){
      const evidence=add(panel,"p","muted story-evidence");
      evidence.textContent=field.storyParts.map((part,index)=>{
        const label=part.records.length>1?part.records.length+" completion records":part.evidence;
        return field.storyParts.length>1?"Part "+(index+1)+" · "+label:label;
      }).join(" / ");
    }
    if(field.replayDescriptions?.length){
      const replay=add(panel,"details","story-replay-text");
      add(replay,"summary","",`Replay descriptions · ${field.replayDescriptions.length} · Spoilers`);
      add(replay,"p","muted","Catalogue descriptions include possible alternatives. Use the saved completion evidence above to see your progress.");
      for(const entry of field.replayDescriptions){
        const part=add(replay,"section","story-replay-entry");
        add(part,"small","muted",entry.status+(entry.recordCount?` · ${entry.recordCount} matching members`:""));
        add(part,"p","",entry.description);
      }
    }
    records.forEach((rec,index)=>{
      const line=add(panel,"div","story-result");
      const label=add(line,"div","story-title");
      const recordName=field.label+" · Record "+(index+1);
      add(label,"strong","",rec.recorded||rec.timeLabel?"Record "+(index+1):"Task");
      add(label,"small","muted",rec.kind?rec.kind[0].toUpperCase()+rec.kind.slice(1):"No completion record");
      const time=rec.timeLabel && times.find(v=>v.label===rec.timeLabel);
      if(time){
        const {control,input}=renderRecordControl({...time,label:"Best time"});
        if(input){
          input.setAttribute("aria-label",recordName+" · Best time");
          bindPendingInput(input,time);
          if(active(time))panel.open=true;
        }
        line.append(control);
      }else add(line,"span","muted","No saved time");
      const medal=field.values.find(v=>v.storyResult==="medal" && v.path===rec.medalPath);
      const bits=field.values.find(v=>v.storyResult==="bits" && v.path===rec.bitsPath);
      if(!medal && !bits){
        add(line,"span","muted",rec.medalCode!=null?"Saved medal code "+rec.medalCode:"No saved medal or challenge bits");
        return;
      }
      const result=add(line,"details","story-code");
      add(result,"summary","",medal && bits?"Medal and challenge bits":(medal || bits).label);
      if(active(medal) || active(bits))panel.open=result.open=true;
      if(medal){
        const {control,input}=renderRecordControl(medal,recordName);
        input.setAttribute("aria-label",recordName+" · Medal code");
        bindPendingInput(input,medal);
        result.append(control);
        add(result,"small","muted","Medal grades are unverified.");
      }
      if(bits){
        const group=add(result,"fieldset","story-bits");
        add(group,"legend","","Challenge bits");
        add(group,"small","muted","Objective names are unverified.");
        const controls=add(group,"div","");
        const key=pendingKey(bits);
        const initial=Number(state.pending.get(key)?.value ?? bits.value);
        const mask=add(group,"output","muted",initial.toString(2).padStart(8,"0"));
        mask.setAttribute("aria-label","Challenge flags, bit 7 to bit 0");
        const ticks=Array.from({length:8},(_,bit)=>{
          const label=add(controls,"label","");
          const tick=add(label,"input","boolean-control");
          tick.type="checkbox";
          tick.checked=Boolean(initial & (1<<bit));
          tick.dataset.path=bits.path;
          tick.dataset.mode=bits.mode;
          tick.dataset.expected=JSON.stringify(bits.expected);
          tick.dataset.role="bit-"+bit;
          tick.setAttribute("aria-label",recordName+" · Bit "+bit);
          label.append(" Bit "+bit);
          controls.append(" ");
          tick.addEventListener("change",()=>{
            const value=ticks.reduce((mask,input,index)=>input.checked?mask | (1<<index):mask,0);
            mask.textContent=value.toString(2).padStart(8,"0");
            if(value===Number(bits.value))state.pending.delete(key);
            else{
              const description=ticks.flatMap((input,index)=>(value ^ bits.value) & (1<<index) ?
                ["Bit "+index+(input.checked?" set":" cleared")]:[]).join(" · ");
              state.pending.set(key,{item:bits,input:tick,value:String(value),focusRole:tick.dataset.role,description});
            }
            refreshApplyButton();
          });
          return tick;
        });
      }
    });
  }
  refreshJump();
}

// Observed completed Stats values, never medal cutoffs or world map times.
const raceExamples = {
  "2210173774": [
    "trial_time",
    12000
  ],
  "1327454622": [
    "trial_score",
    1500
  ],
  "1964819856": [
    "trial_time",
    27000
  ],
  "4056825952": [
    "trial_time",
    40000
  ],
  "2894080735": [
    "trial_time",
    8500
  ],
  "3864452817": [
    "trial_time",
    70000
  ],
  "500111171": [
    "trial_score",
    120
  ],
  "2428481898": [
    "trial_time",
    8500
  ],
  "3684483997": [
    "trial_time",
    25000
  ],
  "2628445816": [
    "trial_time",
    62643
  ],
  "1595699853": [
    "trial_time",
    18000
  ],
  "1375458787": [
    "trial_time",
    28000
  ],
  "1561784979": [
    "trial_score",
    900
  ]
};
const droneExamples = {
  "hamlet": {
    "routea": 55031,
    "routeb": 82465,
    "routec": 112427
  },
  "watsonbay": {
    "routea": 84807,
    "routeb": 59170,
    "routec": 53395
  },
  "capri": {
    "routea": 99922,
    "routeb": 68025,
    "routec": 75945
  },
  "buckskinswamp": {
    "routea": 50794,
    "routeb": 62632,
    "routec": 88071
  },
  "balsero": {
    "routea": 86000,
    "routeb": 85289,
    "routec": 65375
  },
  "downtown": {
    "routea": 94209,
    "routeb": 86479,
    "routec": 73976
  },
  "daltonisland": {
    "routea": 107551,
    "routeb": 73509,
    "routec": 99189
  },
  "vicebeach": {
    "routea": 88171,
    "routeb": 46990,
    "routec": 79142
  },
  "waningsands": {
    "routea": 96898,
    "routeb": 115065,
    "routec": 107063
  },
  "ambrosia": {
    "routea": 113721,
    "routeb": 117647,
    "routec": 107427
  },
  "portgellhorn": {
    "routea": 59952,
    "routeb": 69432,
    "routec": 96708
  },
  "draperisland": {
    "routea": 106835,
    "routeb": 44267,
    "routec": 109578
  },
  "moreausawmill": {
    "routea": 59468,
    "routeb": 69196,
    "routec": 54890
  },
  "millport": {
    "routea": 88354,
    "routeb": 123579,
    "routec": 63567
  }
};
function resultExample(caption,field,controls,recordName){
  const route=field.droneRouteId;
  const [kind,amount]=route?["game_stat",droneExamples[field.droneOwner]?.[route]]:raceExamples[field.trialKey]||[];
  const result=controls.find(c=>route?c.item.label==="Route result":c.item.mode==="race_medal");
  const best=controls.find(c=>c.item.mode===kind && c.item.label===(kind==="trial_score"?"Best score":"Best time"));
  const attempts=route && controls.find(c=>c.item.label==="Attempts");
  if(!amount||!best||!result||(route&&!attempts)||field.unverified)return;
  const target=route?"3":"4";
  if(!result.item.options?.[target] || String(best.item.value)!=="0")return;
  const goal=route?"Par beaten":"Gold";
  const time=kind==="trial_score"?amount+" points":formattedStat("ms",amount);
  const panel=document.createElement("div");
  panel.className="result-example";
  const btn=document.createElement("button");
  btn.type="button";btn.className="secondary";
  btn.textContent="Auto-set values";
  btn.setAttribute("aria-label","Auto-set values · "+recordName);
  const note=document.createElement("small");
  const example=goal+" example · "+time;
  const sync=()=>{
    const draft=state.pending.get(pendingKey(result.item));
    const blocked=state.pending.has(pendingKey(best.item)) || (draft && String(draft.value)!==target) ||
      (attempts && state.pending.has(pendingKey(attempts.item)) && !(Number(attempts.input.value)>0));
    btn.disabled=!!blocked;
    note.textContent=blocked?"Keeping your pending values":example;
  };
  btn.onclick=()=>{
    sync();
    if(btn.disabled)return;
    const set=(c,value)=>{
      if(!c||state.pending.has(pendingKey(c.item))||String(c.item.value)===String(value))return;
      c.input.value=value;
      c.input.dispatchEvent(new Event(c.input.tagName==="SELECT"?"change":"input",{bubbles:true}));
    };
    set(best,kind==="trial_score"?String(amount):formattedStat("ms",amount));
    if(attempts&&String(attempts.item.value)==="0")set(attempts,"1");
    set(result,target);
    sync();
  };
  for(const c of [best,result,attempts].filter(Boolean)){
    c.input.addEventListener("input",sync);
    c.input.addEventListener("change",sync);
  }
  btn.title=example+(route?" · Adds one attempt if empty. Venue totals and fees stay unchanged.":" · Leaves race totals unchanged. Review linked rewards on Apply.");
  panel.append(btn,note);
  caption.append(panel);
  sync();
}

function trialHeading(label){
  return ({"Medal":"Highest medal","Best time":"Saved best time","Best score":"Saved best score"})[label]||label;
}

function weaponTotal(record,label){
  const total=record.values.find(v=>v.label===label) || record.weaponHistory.find(v=>v.label===label);
  const owners=["Lucia","Jason"].map(name=>record.weaponHistory.find(v=>v.label===name+" "+label.toLowerCase()));
  return projectedShared(total,owners,"Shared "+label.toLowerCase()+" · ");
}

function projectedShared(total,owners,title){
  const fields=[total,...owners];
  if(fields.some(v=>!v?.path || v.readOnly || !/^[+-]?\d+$/.test(String(v.value))))return "";
  const [direct,...personal]=fields.map(v=>state.pending.get(pendingKey(v)));
  if(direct?.error || personal.some(c=>c?.error))return title+"Check input";
  const format=n=>formattedStat(total.unit,String(n));
  if(direct)return title+format(direct.value)+" · Manual total";
  const sum=edits=>owners.reduce((n,v,i)=>n+BigInt(edits[i]?.value??v.value),0n);
  if(sum([])!==BigInt(total.value) || ((total.consumptionHistory || total.missionTotal) && !owners.every(v=>v.linkedTotal)))return title+format(total.value)+" · Saved separately";
  const next=sum(personal);
  if(next>(total.unit==="ms"?9223372036854775807n:total.gameType==="u32"?4294967295n:2147483647n))return title+"Combined value exceeds limit";
  return title+format(next)+" · Lucia + Jason";
}

function setupFields(setup){
  return [setup.active,...(setup.shop||[]),...setup.kits.flatMap(k=>k.parts)];
}

function gunSetup(row,caption,record,width,index){
  function add(parent,tag,cls,text=""){
    const node=document.createElement(tag);
    node.className=cls;
    node.textContent=text;
    parent.append(node);
    return node;
  }
  const action=add(caption,"button","drive-link gun-setup-link");
  action.type="button";
  action.setAttribute("aria-expanded","false");
  action.setAttribute("aria-label",record.label+" · Gun setup");
  const all=record.gunSetups.flatMap(setupFields);
  const target=state.reviewTarget?.mode==="gun_setup" && state.reviewTarget.path;
  function refresh(){
    const n=all.filter(v=>v.path&&state.pending.has(pendingKey(v))).length;
    action.textContent="Gun setup"+(n?" · "+n+" edited":"");
  }
  refresh();
  let detail;
  action.onclick=()=>{
    const open=action.getAttribute("aria-expanded")!=="true";
    action.setAttribute("aria-expanded",String(open));
    if(detail){detail.hidden=!open;return;}
    detail=document.createElement("tr");
    detail.className="gun-setup";
    const cell=detail.insertCell();
    cell.colSpan=width;
    row.after(detail);
    add(cell,"p","muted","Owned equipment · Experimental. Change attachments on the standard kit. Variants have fixed parts. Switching kits preserves each setup.");
    const grid=add(cell,"div","gun-owners");
    let serial=0;
    for(const setup of record.gunSetups){
      const owner=add(grid,"section","gun-owner");
      const card=add(owner,"div","gun-owner-card");
      const picture=add(card,"div","gun-kit-image");
      const identity=add(card,"div","gun-kit-identity");
      add(identity,"h4","",setup.owner);
      const kitTitle=add(identity,"strong","gun-kit-title");
      const kitState=add(identity,"small","gun-kit-state");
      if(setup.location)add(owner,"small","muted",setup.location);
      const tools=add(owner,"div","gun-jumps");
      const jump=(title,box,focus)=>{
        const button=add(tools,"button","secondary",title);
        button.type="button";
        button.setAttribute("aria-label",setup.owner+" · "+title+" · "+record.label);
        button.onclick=()=>{
          box.open=true;
          const anchor=focus||box.querySelector("summary");
          if(focus)anchor.tabIndex=-1;
          anchor.focus({preventScroll:true});
          anchor.scrollIntoView({block:"center",inline:"nearest"});
        };
      };
      const fitBindings=new Map();let refreshRewardFits;
      function field(parent,v,kit){
        const name=[record.label,setup.owner,kit,v.label].filter(Boolean).join(" · ");
        const wrap=add(parent,"div","gun-fitting");
        const label=add(wrap,"label","",v.label);
        if(v.readOnly){
          const output=add(wrap,"output","",v.value);
          output.title=v.hint;
          if(v.appearance)add(wrap,"small","muted","Read only · "+v.hint);
          else if(String(v.value).includes("Unidentified part"))
            add(wrap,"small","caution","Fitting locked · This slot contains an unidentified part.");
          if(v.path){
            output.tabIndex=-1;
            output.dataset.path=v.path;
            output.dataset.mode=v.mode;
            output.setAttribute("aria-label",name);
          }
          return;
        }
        const item={...v,recordName:[record.label,setup.owner,kit].filter(Boolean).join(" · ")};
        const input=inputFor(item);
        input.id="gun-fitting-"+index+"-"+serial++;
        label.htmlFor=input.id;
        input.setAttribute("aria-label",name);
        wrap.append(input);
        bindPendingInput(input,item);
        if((v.slotKey||v.recipe)&&input.tagName==="SELECT")fitBindings.set(v.path,{select:input});
        return input;
      }
      const active=field(owner,setup.active);
      let refreshShop;
      const offers=[],syncFittings=[];
      if(setup.shop?.length){
        const shop=add(owner,"details","gun-kit weapon-shop");
        jump("Shop",shop);
        const available=setup.shop.filter(v=>!v.readOnly&&!v.value);
        const removable=setup.shop.filter(v=>v.removable&&!v.readOnly);
        const header=add(shop,"summary","","Weapon Shop");
        const summary=add(header,"small","muted");
        shop.open=setup.shop.some(v=>v.path===target||state.pending.has(pendingKey(v)));
        add(shop,"p","muted","Tick to own an attachment. Change what’s fitted under Fitted parts. Cash stays unchanged.");
        if(removable.length)add(shop,"p","muted","Unticking a removable optic deletes it from the kit. To keep it, choose None fitted under Fitted parts.");
        const removals=[];
        const space=setup.shop[0].kitSpace;
        const capacity=Number.isInteger(space)&&space<available.length?add(shop,"p","muted"):null;
        if(available.some(v=>v.canOwnOnly))
          add(shop,"p","muted","Choose Own only to add several options for a slot. Only one can be fitted."+
            (record.label.includes("K17 MCD")?" Unfitted K17 MCD parts are experimental.":""));
        for(const v of [...removable,...setup.shop.filter(v=>!removable.includes(v))]){
          const item={...v,recordName:record.label+" · "+setup.owner+" · Weapon Shop"};
          const line=add(shop,v.readOnly?"div":"label","shop-part");
          const caption=add(line,"span","",v.label);
          if(v.readOnly){
            line.dataset.path=v.path;
            line.dataset.mode=v.mode;
            line.tabIndex=-1;
            add(line,"small",v.value?"good":"muted",v.fitted?"Fitted":v.value?"Owned":v.kitSpace===0?"Kit full":"Slot full");
          }else if(v.removable){
            const input=inputFor(item);
            input.setAttribute("aria-label",item.recordName+" · Keep "+v.label);
            const hint=add(caption,"small","shop-fit");
            removals.push({input,hint,v});
            line.append(input);
            bindPendingInput(input,item);
          }else{
            const hint=add(caption,"small","shop-fit");
            const fitted=setup.shop.find(part=>part.slotKey===v.slotKey&&part.fitted);
            const effect=v.firstFit?"Add and fit · Empty "+v.slotName.toLowerCase()+" slot":
              fitted?"Add only · Keep "+fitted.label.split(" · ").slice(1).join(" · ")+" fitted":"Add only · Keep current fitting";
            const input=inputFor(item);
            input.setAttribute("aria-label",item.recordName+(v.firstFit?" · Add and fit ":" · Add ")+v.label);
            const draft=state.pending.get(pendingKey(item))?.item;
            item.buyFit=!!draft?.buyFit;
            item.keepPurchase=!!draft?.keepPurchase;
            input.addEventListener("change",()=>{
              if(!input.checked){item.buyFit=false;item.keepPurchase=false;}
            });
            line.append(input);
            bindPendingInput(input,item);
            let fitChoice;
            if(v.canOwnOnly){
              const switcher=add(shop,"div","shop-choice");
              fitChoice=add(switcher,"select","");
              fitChoice.setAttribute("aria-label",item.recordName+" · Fitting for "+v.label);
              fitChoice.add(new Option("Add and fit","fit"));
              fitChoice.add(new Option("Own only","own"));
              fitChoice.value=draft?.ownOnly?"own":"fit";
              item.ownOnly=fitChoice.value==="own";
              fitChoice.addEventListener("change",()=>{
                item.buyFit=false;
                item.keepPurchase=false;
                item.ownOnly=fitChoice.value==="own";
                input.dispatchEvent(new Event("change",{bubbles:true}));
              });
            }
            offers.push({input,v,hint,effect,fitChoice,item});
          }
        }
        function limitSelections(){
          // A pending fitting of an already owned part takes precedence over
          // the shop's automatic first fitting. Explicit swaps use Fitted parts.
          for(const o of offers){
            if(!o.fitChoice||!o.nativePart)continue;
            o.ownedFit=state.pending.has(pendingKey(o.nativePart));
            if(!o.input.checked){
              o.item.ownOnly=o.ownedFit;
              o.fitChoice.value=o.ownedFit?"own":"fit";
            }
          }
          const used=new Map(), fittingBySlot=new Map();
          let selected=0;
          for(const {input,v,fitChoice,item} of offers)if(input.checked){
            const key=v.slotKey||v.slotName;
            used.set(key,(used.get(key)||0)+1);
            if(item.buyFit||v.firstFit&&fitChoice?.value!=="own")fittingBySlot.set(key,input);
            selected++;
          }
          const freed=removals.filter(r=>!r.input.checked).length;
          const room=space+freed;
          if(capacity)capacity.textContent="Kit space remaining · "+Math.max(0,room-selected)+" of "+room;
          for(const {input,hint,v} of removals){
            const fitting=owner.querySelector('.gun-fitting select[data-path$="/'+v.slotKey+'"]');
            const changing=fitting&&fitting.value!==v.path.split("/").pop();
            if(fitting){
              fitting.disabled=!input.checked;
              fitting.title=input.checked?"":"Keep the optic in Weapon Shop to change its fitting.";
            }
            input.disabled=input.checked?!!changing:selected>=room;
            hint.textContent=changing?"Keep owned · Fitting change pending":input.checked?"Fitted · Untick to remove from kit":input.disabled?
              "Remove on Apply · Untick an addition to keep the optic":"Remove on Apply · Leave optic slot empty";
          }
          for(const offer of offers){
            const {input,v,hint,effect,fitChoice,item}=offer;
            const count=used.get(v.slotKey||v.slotName)||0;
            offer.full=selected>=room?"Kit full":count>=v.slotSpace?"Slot full":"";
            const fitting=fittingBySlot.get(v.slotKey||v.slotName);
            const competing=fitting&&fitting!==input;
            const reason=selected>=room?"Kit full":v.firstFit&&competing&&fitChoice?.value!=="own"?"Choose one first fitting":count>=v.slotSpace?"Slot full":"";
            input.disabled=!input.checked&&!!reason;
            const help=v.conditionalSpace&&!freed?"Untick the optic to free a space.":competing&&fitChoice?
              "Choose Own only on the other part first.":"Untick a selection to make room.";
            if(fitChoice){
              fitChoice.options[0].disabled=!!competing||!!offer.ownedFit;
              fitChoice.parentElement.hidden=!input.checked;
              input.setAttribute("aria-label",setup.owner+(fitChoice.value==="own"?" · Own only ":" · Add and fit ")+v.label);
            }
            hint.textContent=input.disabled?reason+" · "+help:item.buyFit?"Buy and fit · Selected in Fitted parts":offer.ownedFit?"Own only · Keeps your selection in Fitted parts":fitChoice?.value==="own"?"Own only · Not fitted":effect;
            if(input.checked&&item.ownOnly&&v.ownNote)hint.textContent+=" · "+v.ownNote;
            if(!input.disabled&&!v.canBuyFit&&!v.firstFit)
              hint.textContent="Add only · The current fitting cannot be verified for replacement.";
            input.closest(".shop-part").title=input.disabled?hint.textContent:"";
          }
          summary.textContent=offers.filter(o=>!o.input.disabled&&!o.input.checked).length+" available"+
            (removable.length?" · "+removable.length+" removable":"");
          for(const sync of syncFittings)sync();
        }
        owner.addEventListener("change",limitSelections);
        refreshShop=limitSelections;
      }
      function fitField(parent,part,kit){
        const candidates=offers.filter(o=>o.v.canBuyFit&&o.v.slotKey===part.slotKey);
        if(!candidates.length)return field(parent,part,kit.name);
        const native=!part.readOnly;
        const current=native?part.value:"current";
        let select;
        if(native)select=field(parent,part,kit.name);
        else{
          const wrap=add(parent,"div","gun-fitting");
          const label=add(wrap,"label","",part.label);
          select=add(wrap,"select","");
          select.id=label.htmlFor="gun-fitting-"+index+"-"+serial++;
          select.setAttribute("aria-label",[record.label,setup.owner,kit.name,part.label].join(" · "));
          select.add(new Option(part.value,current));
        }
        const note=add(select.parentElement,"small","shop-fit");
        const options=new Map();
        for(const o of candidates){
          if(native)o.nativePart=part;
          const option=new Option(o.v.label.slice(o.v.slotName.length+3)+" · Buy and fit","buy-"+options.size);
          options.set(option.value,{o,option,label:option.text});
          fitBindings.set(o.item.path,{select,value:option.value});
          select.add(option);
        }
        function buying(o){return o.input.checked&&(o.item.buyFit||o.v.firstFit&&!o.item.ownOnly);}
        function stage(o,on){
          // A separate shop order survives reverting the fitting.
          if(on&&!o.item.buyFit)o.item.keepPurchase=o.input.checked&&(!o.v.firstFit||o.item.ownOnly);
          const keep=!on&&(o.item.keepPurchase||(!o.item.buyFit&&o.v.canOwnOnly));
          o.input.checked=on||keep;
          o.item.buyFit=on;
          o.item.ownOnly=keep&&o.v.firstFit;
          if(o.fitChoice)o.fitChoice.value=o.item.ownOnly?"own":"fit";
          if(!on)o.item.keepPurchase=false;
          o.input.dispatchEvent(new Event("change"));
        }
        select.addEventListener("input",e=>{
          if(options.has(select.value))e.stopImmediatePropagation();
        },true);
        select.addEventListener("change",e=>{
          const chosen=options.get(select.value)?.o;
          for(const o of candidates)if(buying(o)&&o!==chosen)stage(o,false);
          if(chosen){
            e.stopImmediatePropagation();
            if(native)state.pending.delete(pendingKey(part));
            stage(chosen,true);
            refreshShop();
            refreshRewardFits?.();
            refresh();
          }
        },true);
        syncFittings.push(()=>{
          const active=[...options.values()].find(x=>buying(x.o));
          for(const {o,option,label} of options.values()){
            option.disabled=o.input.disabled&&(!active||(active.o.item.keepPurchase&&o.full));
            const text=option.disabled&&o.full?label+" · "+o.full:label;
            if(option.text!==text)option.text=text;
          }
          select.value=active?.option.value??(native?state.pending.get(pendingKey(part))?.value??current:current);
          note.hidden=!active;
          note.textContent=active?"Unowned · Buy and fit on Apply":"";
        });
      }
      const panels=[];
      for(const kit of setup.kits){
        const box=add(owner,"details","gun-kit");
        const header=add(box,"summary","",kit.name);
        const status=add(header,"small","muted");
        panels.push({kit,box,status});
        box.open=kit.active||kit.parts.some(v=>v.path&&v.path===target);
        if(!kit.parts.length)add(box,"p","muted","No individual parts saved.");
        for(const appearance of [false,true]){
          const group=kit.parts.filter(v=>!!v.appearance===appearance);
          if(kit.standard&&!appearance){
            for(const {v} of offers)if(v.canBuyFit&&!group.some(x=>x.slotKey===v.slotKey))
              group.push({slotKey:v.slotKey,label:v.slotName,value:"None fitted",readOnly:true});
          }
          if(!group.length&&!appearance)continue;
          const title=appearance?"Appearance":"Fitted parts";
          const heading=add(box,"h5","gun-section",title);
          if(kit.standard && group.length)jump(title,box,heading);
          if(appearance){
            if(!kit.fixed&&group.length)add(box,"small","muted","Finishes change the current look. They aren’t permanent attachment purchases.");
            if(!group.length){
              add(box,"small","muted",kit.fixed?"Fixed variant · No separate appearance controls.":"No appearance records or verified additions for this kit.");
              continue;
            }
            if(kit.partCount>kit.partLimit)add(box,"p","muted",kit.partCount+" saved parts · usual limit "+kit.partLimit+". Only changes that keep or reduce the number of parts are available.");
            if(group.some(v=>v.recipe))add(box,"small","muted","Experimental · Finishes can change both coating and colour. Removing a wrap keeps the colours underneath.");
            else if(group.some(v=>!v.readOnly))add(box,"small","muted","Choose a verified option already in this kit.");
          }
          const choices=appearance?group.filter(v=>!v.readOnly&&Object.keys(v.options||{}).length>1):[];
          const finder=choices.length?add(box,"div","finish-filter"):null;
          const parts=add(box,"div","gun-parts");
          const finishes=new Map(), fittingLinks=[];
          for(const v of group){
            if(kit.standard&&!appearance)fitField(parts,v,kit);
            else field(parts,v,kit.name);
            const fitting=parts.lastElementChild;
            const select=fitting?.querySelector("select");
            if(!select || !kit.standard)continue;
            if(!appearance){
              const count=setup.buildReference?.models?.[v.label.split(" · ")[0]];
              fittingLinks.push({select,label:v.label,count});
            }else if(v.recipe && !/wrap|pattern/i.test(v.label)){
              // Each channel has its own recipe IDs. Only reuse the visible finish name.
              const names=new Map();
              for(const [key,name] of Object.entries(v.options)){
                if(key!=="keep"&&key!=="clear")names.set(name,names.has(name)?null:key);
              }
              for(const [name,key] of names)if(key){
                if(!finishes.has(name))finishes.set(name,[]);
                finishes.get(name).push({label:v.label,select,key});
              }
            }
          }
          if(fittingLinks.length && setup.buildReference){
            const nav=add(box,"div","gun-jumps gun-part-links");
            parts.before(nav);
            const note=add(nav,"small","muted",setup.buildReference.presets+
              " visual presets catalogued · Choose a part to edit. Counts refer to model designs across presets.");
            note.style.flexBasis="100%";
            for(const {select,label,count} of fittingLinks){
              const jumpPart=add(nav,"button","secondary",label+(count?" · "+count:""));
              jumpPart.type="button";
              jumpPart.onclick=()=>{
                select.focus({preventScroll:true});
                select.scrollIntoView({block:"center",inline:"nearest"});
              };
            }
          }
          const matches=[...finishes].filter(([,rows])=>rows.length>1);
          if(matches.length){
            const bar=add(box,"div","gun-match");
            finder.before(bar);
            const label=add(bar,"label","","Match a finish across parts");
            const select=add(label,"select","");
            select.setAttribute("aria-label",setup.owner+" · Match finish");
            matches.forEach(([name,rows],i)=>select.add(new Option(name+" · "+rows.length+" parts",String(i))));
            const stage=add(bar,"button","secondary","Set matching parts");
            stage.type="button";
            const note=add(bar,"small","muted");
            note.setAttribute("role","status");
            const refreshMatch=()=>{
              const rows=matches[select.selectedIndex][1];
              const changed=rows.filter(r=>r.select.value!==r.key);
              stage.disabled=!changed.length;
              stage.textContent=changed.length?"Set "+changed.length+(changed.length===1?" part":" parts"):"Matched";
              note.textContent=(changed.length?"Will change · ":"Matched · ")+(changed.length?changed:rows).map(r=>r.label).join(", ");
            };
            select.onchange=refreshMatch;
            parts.addEventListener("change",refreshMatch);
            stage.onclick=()=>{
              const filter=finder.querySelector("input");
              if(filter?.value){filter.value="";filter.dispatchEvent(new Event("input"));}
              for(const r of matches[select.selectedIndex][1]){
                if(r.select.value===r.key)continue;
                r.select.value=r.key;
                r.select.dispatchEvent(new Event("change",{bubbles:true}));
              }
              refreshMatch();
            };
            refreshMatch();
          }
          if(finder){
            const search=add(finder,"input");
            search.type="search";
            search.placeholder="Find a colour, finish or wrap";
            search.setAttribute("aria-label",setup.owner+" · "+kit.name+" · Filter finishes");
            const status=add(finder,"small","muted");
            status.setAttribute("role","status");
            const selects=Array.from(parts.querySelectorAll("select"));
            const filter=()=>{
              const terms=search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
              let n=0;
              for(const select of selects){
                const row=select.closest(".gun-fitting");
                const title=row.querySelector("label").textContent;
                let found=false;
                for(const option of select.options){
                  const text=(title+" "+option.text).toLowerCase();
                  const match=terms.every(t=>text.includes(t));
                  option.hidden=!match&&!option.selected;
                  if(match){found=true;n++;}
                }
                row.hidden=!found;
              }
              status.textContent=terms.length?n+" matching choices · Current selections kept":"";
            };
            search.oninput=filter;
            parts.addEventListener("change",filter);
          }
        }
      }
      const recipeRefresh=[],recipeAnchor=owner.querySelector(".gun-kit");
      function recipePanel(recipes,title,choiceLabel,isShop){
        if(!recipes?.length)return;
        const box=add(owner,"details","gun-kit "+(isShop?"gun-shop-builds":title==="Standard components"?"gun-stock-fits":"gun-reward-fits"));
        if(recipeAnchor)owner.insertBefore(box,recipeAnchor);
        add(box,"summary","",title+" · "+recipes.length);
        jump(title,box);
        add(box,"p","muted","Match the specified parts on this standard kit. Existing optional components and the active kit stay as saved. Unmatched parts are skipped; no weapon or award history is granted.");
        const choice=add(box,"select");choice.setAttribute("aria-label",setup.owner+" · "+choiceLabel);
        recipes.forEach((r,i)=>choice.add(new Option(r.label,String(i))));
        const status=add(box,"p","muted");status.setAttribute("aria-live","polite");
        const grid=add(box,"div","reward-fit-parts");
        const stage=add(box,"button","secondary","Stage matching parts");stage.type="button";
        let planned=[];
        const fields=setupFields(setup),slotFields=slot=>fields.filter(v=>(v.slotKey===slot||v.slotKeys?.includes(slot))&&v.path);
        const pendingFor=slot=>slotFields(slot).map(item=>state.pending.get(pendingKey(item))).filter(Boolean);
        const same=(edit,row)=>edit.item.path===row.path&&(row.state==="Add"?edit.value===true&&(edit.item.buyFit||edit.item.firstFit&&!edit.item.ownOnly):edit.value===row.value);
        function draw(){
          const recipe=recipes[Number(choice.value)||0];grid.replaceChildren();planned=[];
          let matched=0,unmatched=0,pending=0,eligible=0;const accounted=new Map();
          const shopOrders=(setup.shop||[]).filter(v=>!v.value&&state.pending.has(pendingKey(v))).length;
          const freed=(setup.shop||[]).filter(v=>v.removable&&state.pending.get(pendingKey(v))?.value===false).length;
          const standard=setup.kits.find(k=>k.standard);
          const reserved=fields.reduce((n,f)=>n+(f.recipe?f.growthByOption?.[state.pending.get(pendingKey(f))?.value]||0:0),0);
          let room=Math.max(0,(standard?standard.partLimit-standard.partCount:0)+freed-shopOrders-reserved);
          for(const row of recipe.parts){
            const edits=[...new Set((row.scopeSlots?.length?row.scopeSlots:[row.slot]).flatMap(pendingFor))];const binding=fitBindings.get(row.path);
            let description=row.reason,good=false;
            if(edits.length){
              if(edits.length===1&&same(edits[0],row)){description="Matching change pending";pending++;good=true;}
              else{description="Other pending edit in this slot";unmatched++;}
            }else if(row.state==="Matched"){matched++;good=true;}
            else if(row.state==="Unmatched"){unmatched++;}
            else{
              const option=binding&&[...binding.select.options].find(o=>o.value===(binding.value??row.value));
              if(!option||binding.select.disabled||option.disabled){description="No available verified fitting";unmatched++;}
              else if(accounted.has(row.path)){
                if(accounted.get(row.path))eligible++;else{description="Standard kit has no free space";unmatched++;}
              }else{
                const growth=row.state==="Add"?1:row.growth||0;
                if(growth>room){accounted.set(row.path,false);description="Standard kit has no free space";unmatched++;}
                else{room-=growth;accounted.set(row.path,true);planned.push({row,binding});eligible++;}
              }
            }
            const line=add(grid,"div","reward-fit-line");add(line,"span","",row.label+" · "+row.name);add(line,"small",good?"good":"muted",description);
          }
          status.textContent=matched+" already fitted · "+pending+" pending · "+eligible+" to change · "+unmatched+" unmatched"+(isShop&&eligible!==planned.length?" · "+planned.length+" edits":"");
          stage.disabled=!planned.length;stage.textContent=planned.length?"Stage "+eligible+" matching parts":"No matching changes to stage";
        }
        stage.onclick=()=>{
          draw();const selected=[...planned];
          for(const {row,binding} of selected){
            binding.select.value=binding.value??row.value;
            binding.select.dispatchEvent(new Event("change",{bubbles:true}));
          }
          draw();refresh();
        };
        choice.onchange=draw;owner.addEventListener("change",draw);recipeRefresh.push(draw);draw();
      }
      recipePanel(setup.stockFits,"Standard components","Standard components",false);
      recipePanel(setup.rewardFits,"Reward configurations","Reward configuration",false);
      recipePanel(setup.shopBuilds,"Shop builds","Shop build",true);
      refreshRewardFits=()=>recipeRefresh.forEach(draw=>draw());
      function mark(expand){
        for(const {kit,box,status} of panels){
          const on=active?active.value===kit.id:kit.active;
          status.textContent=on?(kit.active?"Fitted":"Selected"):kit.active?"Previously fitted":"";
          status.classList.toggle("good",on);
          box.classList.toggle("gun-equipped",on);
          if(on){
            kitTitle.textContent=kit.standard?record.label:kit.name;
            kitState.textContent=(kit.active?"Fitted":"Pending")+" · "+(kit.standard?"Standard kit":"Variant");
            const photo=record.kitPhotos?.[kit.id];
            picture.replaceChildren();
            picture.hidden=!photo;
            if(photo)photoTile(picture,{photo,label:kitTitle.textContent,description:setup.owner+" · "+kitState.textContent});
          }
          if(on&&expand)box.open=true;
        }
      }
      refreshShop?.();
      mark(false);
      if(active)active.addEventListener("change",()=>mark(true));
    }
    detail.addEventListener("input",refresh);
    detail.addEventListener("change",refresh);
  };
  if(target&&all.some(v=>v.path===target))action.click();
}

function renderSlotCosmetics(list){
  if(state.selectedDomain!=="weapons" || !state.weaponCosmetics?.length)return 0;
  const terms=(state.query||"").toLowerCase().split(/\s+/).filter(Boolean);
  const rows=state.weaponCosmetics.filter(r=>terms.every(t=>("weapon slot cosmetics saved byte "+r.label).toLowerCase().includes(t)));
  if(!rows.length)return 0;
  const box=document.createElement("details");
  box.className="respray-records slot-cosmetics";
  const caption=document.createElement("summary");
  caption.textContent="Weapon-slot cosmetics";
  const help=document.createElement("p");
  help.className="muted";
  help.textContent="Shared values from 0 to 255. Their visual effects are unverified. For colours and wraps, open Gun setup → Appearance on the weapon.";
  const grid=document.createElement("div");
  box.append(caption,help,grid);
  list.append(box);
  const fields=[];
  for(const row of rows){
    const v=row.values[0];
    const label=document.createElement("label");
    label.textContent=row.label;
    const item={...v,recordName:row.label};
    const input=inputFor(item);
    input.inputMode="numeric";
    input.setAttribute("aria-label",row.label+" · Saved byte");
    bindPendingInput(input,item);
    const saved=document.createElement("small");
    saved.textContent="Saved "+v.value;
    label.append(input,saved);
    grid.append(label);
    fields.push({item,label});
  }
  function refresh(){
    let n=0;
    for(const {item,label} of fields){
      const changed=state.pending.has(pendingKey(item));
      label.classList.toggle("changed",changed);
      if(changed)n++;
    }
    caption.textContent="Weapon-slot cosmetics · "+rows.length+(n?" · "+n+" pending":"");
    return n;
  }
  grid.oninput=grid.onchange=refresh;
  box.open=!!refresh()||!!terms.length||fields.some(({item})=>item.path===state.reviewTarget?.path);
  return rows.length;
}

function renderExtraWeaponHistory(list){
  const query=(state.query||"").trim().toLowerCase();
  if(state.selectedDomain==="weapons" && !query){
    const stats=state.domains.find(d=>d.id==="stats");
    if(stats?.subnav?.some(t=>t.id==="combat")){
      const link=document.createElement("button");
      link.type="button";
      link.className="secondary";
      link.textContent="Weapon totals · Lifetime history";
      link.title="Accuracy, weapon switches, purchases, modifications and kits collected";
      link.onclick=()=>{selectDomain(stats,"combat");state.editGroup="Weapon totals";};
      list.append(link);
    }
  }
  let matches=0;
  for(const record of state.weaponExtras||[]){
    const entries=[...record.values,...record.weaponHistory];
    if(!entries.length || ![record.label,"Weapon history",...entries.map(v=>v.label)]
      .some(text=>text.toLowerCase().includes(query)))continue;
    const panel=document.createElement("details");
    panel.className="extra-weapon";
    const summary=document.createElement("summary");
    summary.textContent=record.label+" · Weapon history";
    const count=document.createElement("span");
    summary.append(count);
    const note=document.createElement("p");
    note.className="muted";
    note.textContent="These are saved statistics. Editing them leaves inventory and discovery unchanged.";
    const totals=document.createElement("p");
    totals.className="weapon-totals";
    totals.setAttribute("aria-live","polite");
    panel.append(summary,note,totals);
    list.append(panel);
    const refresh=()=>{
      const n=entries.filter(v=>v.path&&state.pending.has(pendingKey(v))).length;
      count.textContent=n?n+" pending":entries.length+" fields";
      totals.textContent=["Kills","Held time"].map(label=>weaponTotal(record,label)).filter(Boolean).join("\n");
    };
    weaponHistoryInputs(panel,record,entries,"extra-"+matches,refresh);
    refresh();
    panel.open=Boolean(query || entries.some(v=>v.path && v.path===state.reviewTarget?.path));
    matches++;
  }
  return matches;
}

function weaponHistory(row,caption,record,width,index){
  const entries=record.weaponHistory;
  const action=document.createElement("button");
  action.type="button";
  action.className="drive-link weapon-history-link";
  const heading=record.gear?"Gear history":"Weapon history";
  const label=record.label+" · "+heading;
  action.setAttribute("aria-label",label);
  action.setAttribute("aria-expanded","false");
  caption.append(action);
  let totals;
  const refresh=()=>{
    const staged=entries.filter(v=>v.path&&state.pending.has(pendingKey(v))).length;
    action.textContent=heading+(staged?" · "+staged+" edited":"");
    if(totals)totals.textContent=["Kills","Held time"].map(label=>weaponTotal(record,label)).filter(Boolean).join("\n");
  };
  refresh();
  let detail;
  action.onclick=()=>{
    const open=action.getAttribute("aria-expanded")!=="true";
    action.setAttribute("aria-expanded",String(open));
    if(detail){detail.hidden=!open;return;}
    detail=document.createElement("tr");
    detail.className="weapon-history";
    const cell=detail.insertCell();
    cell.colSpan=width;
    row.after(detail);
    const note=document.createElement("p");
    note.className="muted";
    totals=document.createElement("p");
    totals.className="weapon-totals";
    totals.setAttribute("aria-live","polite");
    cell.append(totals);
    note.textContent=record.gear?"Stats only. The possession flag does not equip or add gear.":
      "Edit a shared total above to override the sum. The Owned now flag does not change inventory.";
    cell.append(note);
    weaponHistoryInputs(cell,record,entries,index,refresh);
    row.addEventListener("input",refresh);
    row.addEventListener("change",refresh);
    refresh();
  };
  if(state.reviewTarget?.mode==="weapon_stat" && entries.some(v=>v.path===state.reviewTarget.path))action.click();
}

function weaponHistoryInputs(cell,record,entries,index,refresh){
    const panel=document.createElement("div");
    panel.className="drive-panel";
    cell.append(panel);
    const sections=new Map();
    for(const [i,v] of entries.entries()){
      const group=v.historyGroup||"Totals";
      if(!sections.has(group)){
        const section=document.createElement("section");
        section.className="drive-section";
        const heading=document.createElement("h4");
        heading.textContent=group;
        section.append(heading);
        sections.set(group,section);
        panel.append(section);
      }
      const {control,input,item}=renderRecordControl({...v},record.label);
      sections.get(group).append(control);
      if(!input)continue;
      input.id="weapon-history-"+index+"-"+i;
      input.setAttribute("aria-label",record.label+" · "+v.label);
      control.querySelector("label").htmlFor=input.id;
      bindPendingInput(input,item);
    }
    panel.addEventListener("input",refresh);
    panel.addEventListener("change",refresh);
}

function renderHuntingSales(list){
  const data=state.huntingSales;if(!data)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const bar=add(list,"section","","hunting-sales-launch");add(bar,"strong","Hunting sale history");
  if(data.problem){add(bar,"small",data.problem,"muted");return;}
  const {rows,totals}=data;
  const money=n=>"$"+BigInt(n).toLocaleString("en-US");
  add(bar,"span",`${totals.sold} recorded sales · ${money(totals.cash)} proceeds · ${totals.unique} species`,"muted");
  const launch=add(bar,"button","Plan sale history","secondary");launch.type="button";
  launch.onclick=()=>{
    const revision=state.revision;
    const field=r=>({mode:"hunting_sale",section:"0635cbd9",path:"/hunting_sale/"+r.id,expected:data.expected,recordName:r.name,label:"Hunting sale history"});
    const selected=new Set(),choices=new Map();let offset=0;
    for(const r of rows){const pending=state.pending.get(pendingKey(field(r)));if(pending)selected.add(r.id);choices.set(r.id,{commodity:pending?.value?.commodity||r.default,quantity:String(pending?.value?.quantity||1)});}
    const existing=new Set(selected);
    const targets=new Set(data.sourcePaths);
    const conflict=()=>[...state.pending.values()].some(c=>{if(c.item.mode==="hunting_sale"||c.item.section!=="0635cbd9")return false;const path=c.item.sourcePath||c.item.path;return targets.has(path)||data.sourcePaths.some(p=>p.startsWith(path+"/"));});
    const dialog=add(document.body,"dialog","","hunting-sales-dialog");dialog.setAttribute("aria-label","Hunting sale history planner");
    add(dialog,"h2","Hunting sale history planner");
    add(dialog,"p","Record sale history at known commodity prices. Bulk uses the lowest-priced Good offer, preferring the species’ ordinary name. Review exact choices below. Inventory, balances, discoveries, kills and target decks are separate.","muted");
    const facts=add(dialog,"div","","hunting-sales-facts");
    add(facts,"span",`Animals · ${totals.sold} · ${money(totals.cash)}`);add(facts,"span",`Bret · ${totals.bretSold} · ${money(totals.bretCash)}`);
    add(facts,"span",`${totals.unique} unique · ${totals.legendary} legendary`);
    add(dialog,"p",`Saved leaders · Most sold: ${totals.mostSold} · Most profitable: ${totals.mostCash}`,"muted");
    if(totals.sold!==totals.speciesSold||totals.cash!==totals.speciesCash||totals.bretSold!==totals.sold||totals.bretCash!==totals.cash)add(dialog,"p","Saved totals differ from species records or Bret’s totals. New sales add the same deltas while retaining the existing differences.","caution");
    const filters=add(dialog,"div","","hunting-sales-tools");const search=add(filters,"input");search.type="search";search.placeholder="Find a species";search.setAttribute("aria-label","Find a hunting species");
    const status=add(filters,"select");status.setAttribute("aria-label","Sale history filter");for(const [v,n] of [["all","All species"],["missing","Never sold"],["sold","Previously sold"],["legendary","Legendary"],["selected","Selected plan"],["unpriced","Price unavailable"]])status.add(new Option(n,v));
    const tools=add(dialog,"div","","hunting-sales-tools");
    function button(parent,label,fn){const b=add(parent,"button",label,"secondary");b.type="button";b.onclick=fn;return b;}
    const matching=()=>rows.filter(r=>[r.name,...r.offers.map(o=>o.name)].join(" ").toLowerCase().includes(search.value.trim().toLowerCase())&&
      (status.value==="all"||status.value==="missing"&&r.sold===0||status.value==="sold"&&r.sold>0||status.value==="legendary"&&r.legendary||status.value==="selected"&&selected.has(r.id)||status.value==="unpriced"&&!r.offers.length));
    function oneEach(scope){for(const r of scope)if(r.sold===0&&r.default&&!selected.has(r.id)){selected.add(r.id);choices.set(r.id,{commodity:r.default,quantity:"1"});}draw();}
    const selectMatching=button(tools,"One sale each · matching missing",()=>oneEach(matching()));
    const selectAll=button(tools,"One sale each · all missing",()=>oneEach(rows));
    const clear=button(tools,"Clear plan",()=>{selected.clear();draw();});
    const summary=add(dialog,"p","","hunting-sales-summary");summary.setAttribute("aria-live","polite");
    const projected=add(dialog,"p","","muted");
    const table=add(add(dialog,"div","","hunting-sales-scroll"),"table","","hunting-sales-table");
    const head=add(add(table,"thead"),"tr");for(const h of ["Select","Species / saved sales","Commodity and quality","Quantity","Proceeds"])add(head,"th",h).scope="col";
    const body=add(table,"tbody"),nav=add(dialog,"div","","hunting-sales-tools");const prev=button(nav,"Previous",()=>{offset-=20;draw();});const count=add(nav,"span","","muted");const next=button(nav,"Next",()=>{offset+=20;draw();});
    const actions=add(dialog,"div","","hunting-sales-actions");button(actions,"Cancel",()=>dialog.close());
    const stage=button(actions,"Stage sale history",()=>{
      const p=plan();if(state.revision!==revision||state.applying||state.historyBusy||p.invalid||conflict())return;
      for(const r of rows){const item=field(r),key=pendingKey(item);if(!selected.has(r.id)){if(existing.has(r.id))state.pending.delete(key);continue;}
        const choice=choices.get(r.id),offer=r.offers.find(o=>o.id===choice.commodity),quantity=Number(choice.quantity);
        state.pending.set(key,{item,value:{commodity:offer.id,quantity},expected:item.expected,description:`${quantity} × ${offer.name} · ${money(BigInt(quantity)*BigInt(offer.price))} recorded proceeds`,origin:{area:"animals",tab:"hunting"}});
      }
      dialog.close();refreshApplyButton();
    });
    function option(r){const c=choices.get(r.id);return r.offers.find(o=>o.id===c.commodity);}
    function valid(r){const c=choices.get(r.id);return !!option(r)&&/^\d+$/.test(c.quantity)&&Number.isSafeInteger(Number(c.quantity))&&Number(c.quantity)>=1&&Number(c.quantity)<=4294967295;}
    function plan(){
      let sales=0n,cash=0n,unique=0,legendary=0,invalid=false;
      for(const r of rows.filter(r=>selected.has(r.id))){if(!valid(r)){invalid=true;continue;}const qty=BigInt(choices.get(r.id).quantity),proceeds=qty*BigInt(option(r).price);sales+=qty;cash+=proceeds;
        if(r.sold===0){unique++;if(r.legendary)legendary++;}if(BigInt(r.sold)+qty>4294967295n||BigInt(r.cash)+proceeds>9223372036854775807n)invalid=true;}
      if(BigInt(totals.sold)+sales>4294967295n||BigInt(totals.bretSold)+sales>4294967295n||BigInt(totals.cash)+cash>9223372036854775807n||BigInt(totals.bretCash)+cash>9223372036854775807n||BigInt(totals.unique+unique)>4294967295n||BigInt(totals.legendary+legendary)>4294967295n)invalid=true;
      return {sales,cash,unique,legendary,invalid};
    }
    function sync(){const p=plan();summary.textContent=`${selected.size} species selected · ${p.sales.toLocaleString("en-US")} sales · ${money(p.cash)} proceeds · ${p.unique} first sales · ${p.legendary} legendary first sales`;
      projected.textContent=conflict()?"Apply the pending manual hunting counters separately.":p.invalid?"Check quantities or saved counter limits.":`Projected animals: ${(BigInt(totals.sold)+p.sales).toLocaleString("en-US")} · ${money(BigInt(totals.cash)+p.cash)} | Bret: ${(BigInt(totals.bretSold)+p.sales).toLocaleString("en-US")} · ${money(BigInt(totals.bretCash)+p.cash)}`;
      selectMatching.disabled=!matching().some(r=>r.sold===0&&r.default&&!selected.has(r.id));selectAll.disabled=!rows.some(r=>r.sold===0&&r.default&&!selected.has(r.id));clear.disabled=!selected.size;stage.disabled=conflict()||p.invalid||(!selected.size&&!existing.size);}
    function draw(){const shown=matching();offset=Math.min(Math.max(0,offset),Math.max(0,Math.floor((shown.length-1)/20)*20));body.replaceChildren();
      for(const r of shown.slice(offset,offset+20)){
        const tr=add(body,"tr"),tick=add(add(tr,"td"),"input");tick.type="checkbox";tick.checked=selected.has(r.id);tick.disabled=!r.offers.length;tick.setAttribute("aria-label","Select "+r.name);tick.onchange=()=>{if(tick.checked)selected.add(r.id);else selected.delete(r.id);sync();};
        const details=add(tr,"td");add(details,"strong",r.name);add(details,"small",`${r.sold} sold · ${money(r.cash)}${r.legendary?" · Legendary":""}`,"muted");
        const select=add(add(tr,"td"),"select");select.setAttribute("aria-label",r.name+" · Commodity");
        select.add(new Option(r.offers.length?"Choose commodity":"Price unavailable",""));
        for(const o of r.offers)select.add(new Option(`${o.name} · ${money(o.price)}`,o.id));
        select.value=choices.get(r.id).commodity||"";select.disabled=!r.offers.length;
        const qty=add(add(tr,"td"),"input");qty.inputMode="numeric";qty.value=choices.get(r.id).quantity;qty.disabled=!r.offers.length;qty.setAttribute("aria-label",r.name+" · Quantity");
        const subtotal=add(tr,"td","","good");function update(){const c=choices.get(r.id);c.commodity=select.value;c.quantity=qty.value;subtotal.textContent=valid(r)?money(BigInt(c.quantity)*BigInt(option(r).price)):"—";sync();}
        select.onchange=qty.oninput=update;subtotal.textContent=valid(r)?money(BigInt(qty.value)*BigInt(option(r).price)):"—";
      }
      count.textContent=shown.length?`${offset+1}–${Math.min(offset+20,shown.length)} of ${shown.length}`:"No matches";prev.disabled=offset===0;next.disabled=offset+20>=shown.length;sync();}
    search.oninput=status.onchange=()=>{offset=0;draw();};dialog.onclose=()=>{dialog.remove();renderFields();refreshApplyButton();};dialog.showModal();draw();
  };
}

function renderAnimalHistory(list){
  if(state.selectedDomain!=="animals")return 0;
  if(state.selectedSubnav!=="other"){
    const other=state.domains.find(d=>d.id==="animals")?.subnav.find(s=>s.id==="other");
    if(other && !state.query){
      const link=document.createElement("button");
      link.type="button";
      link.className="secondary";
      link.textContent="Animal history · Shared counters & extra records";
      link.onclick=()=>selectSubnav(other,"Animal history");
      list.append(link);
    }
    return 0;
  }
  const terms=(state.query||"").toLowerCase().split(/\s+/).filter(Boolean);
  const rows=(state.animalHistory||[]).filter(r=>{
    const text=["animal history",r.label,r.animalHistoryGroup,r.description,...r.values.map(v=>v.label)].join(" ").toLowerCase();
    return terms.every(t=>text.includes(t));
  });
  if(!rows.length)return 0;
  const panel=document.createElement("details");
  panel.className="respray-records animal-history";
  const caption=document.createElement("summary");
  const help=document.createElement("p");
  help.className="muted";
  help.textContent="Shared totals and separate saved records. Changing a value here leaves the 255 discovery entries alone.";
  const grid=document.createElement("div");
  grid.className="animal-history-grid";
  const filters=document.createElement("div");
  filters.className="animal-history-filters";
  filters.setAttribute("role","group");
  filters.setAttribute("aria-label","Filter animal history");
  const groups=[...new Set(rows.map(r=>r.animalHistoryGroup))];
  if(groups.length>1)for(const name of ["All",...groups]){
    const btn=document.createElement("button");
    btn.type="button";
    btn.className="secondary";
    btn.textContent=name;
    btn.setAttribute("aria-pressed",String(name==="All"));
    btn.onclick=()=>{
      for(const b of filters.children)b.setAttribute("aria-pressed",String(b===btn));
      for(const box of grid.children)box.hidden=name!=="All"&&box.dataset.group!==name;
    };
    filters.append(btn);
  }
  panel.append(caption,help,filters,grid);
  list.append(panel);
  const fields=[];
  for(const [i,row] of rows.entries()){
    const box=document.createElement("section");
    box.dataset.group=row.animalHistoryGroup;
    const title=document.createElement("strong");
    title.textContent=row.label;
    const hint=document.createElement("small");
    hint.className="muted";
    hint.textContent=[row.animalHistoryGroup,row.description].filter(Boolean).join(" · ");
    const group=document.createElement("div");
    box.append(title,hint,group);
    grid.append(box);
    for(const [j,v] of row.values.entries()){
      const {control,input,item}=renderRecordControl({...v,recordName:row.label},row.label);
      group.append(control);
      if(!input)continue;
      input.id="animal-history-"+i+"-"+j;
      input.setAttribute("aria-label",row.animalHistoryGroup+" · "+row.label+" · "+v.label);
      control.querySelector("label").htmlFor=input.id;
      bindPendingInput(input,item);
      fields.push(item);
    }
  }
  const hunting=grid.querySelector('[data-group="Hunting totals"]');
  if(hunting)sharedSpeciesLink(hunting,fields.find(v=>v.label==="Species sold"),false);
  const refresh=()=>{
    const n=fields.filter(item=>state.pending.has(pendingKey(item))).length;
    caption.textContent="Animal history · "+fields.length+" fields"+(n?" · "+n+" pending":"");
    return n;
  };
  panel.oninput=panel.onchange=refresh;
  panel.open=!!refresh()||!!terms.length||fields.some(v=>v.path===state.reviewTarget?.path);
  return rows.length;
}

function renderAnimalStats(label, recordName, fields, index) {
  if (!fields.length) return;
  const details = document.createElement("details");
  details.className = "animal-extra-stats";
  const summary = document.createElement("summary");
  summary.setAttribute("aria-label", "More stats for " + recordName);
  const grid = document.createElement("div");
  grid.className = "animal-extra-grid";
  for (const [i, field] of fields.entries()) {
    field.recordName = recordName;
    const {control, input, item} = renderRecordControl(field, recordName);
    grid.append(control);
    if (!input) continue;
    input.id = `animal-extra-${index}-${i}`;
    input.setAttribute("aria-label", recordName + " · " + item.label);
    control.querySelector("label").htmlFor = input.id;
    bindPendingInput(input, item);
  }
  const pendingCount = () => fields.filter(field=>state.pending.has(pendingKey(field))).length;
  const refresh = () => {
    const count = pendingCount();
    summary.textContent = "More stats · " + fields.length + (count ? ` · ${count} pending` : "");
  };
  grid.addEventListener("input", refresh);
  grid.addEventListener("change", refresh);
  details.open = pendingCount() > 0;
  refresh();
  details.append(summary, grid);
  label.append(details);
}

function renderAnimalStudy(host,recordName,field){
  const references=field.animalStudy||[];
  const recorded=field.animalVariants||[];
  if(!references.length&&!recorded.length)return;
  const add=(parent,tag,text="",className="")=>{
    const node=document.createElement(tag);node.textContent=text;node.className=className;parent.append(node);return node;
  };
  const details=add(host,"details","","animal-study-details");
  const title=add(details,"summary",recorded.length?`Study & variants · ${recorded.length} recorded`:"Study details");
  if(recorded.length){
    add(details,"p","Variant switches edit only saved sightings.","muted");
  }
  const rows=new Map(references.map(ref=>[ref.id,ref]));
  for(const record of recorded)if(!rows.has(record.id))rows.set(record.id,{id:record.id,label:record.label});
  for(const ref of rows.values()){
    const record=recorded.find(item=>item.id===ref.id);
    const card=add(details,"section","","animal-study-record");
    add(card,"strong",ref.label);
    const facts=[ref.weapon?"Weapon · "+ref.weapon:"",ref.habitat?.length?"Habitat · "+ref.habitat.join(", "):"",
      ref.valueTier?"Value tier · "+ref.valueTier: ""].filter(Boolean);
    for(const fact of facts)add(card,"small",fact,"muted");
    if(record){
      if(record.main)add(card,"small","Recorded · Main Examined control","muted");
      else{
        const {control,input,item}=renderRecordControl(record.control,record.control.recordName||recordName+" · "+record.label);
        if(input){
          input.setAttribute("aria-label",`${recordName} · ${record.label} · Examined`);
          bindPendingInput(input,item);
          if(state.pending.has(pendingKey(item)))details.open=true;
        }
        card.append(control);
      }
    }else if(ref.id!==field.animalKey)add(card,"small","No saved variant record","muted");
  }
  if(state.query&&references.some(ref=>[ref.label,ref.weapon,...(ref.habitat||[]),ref.valueTier].join(" ").toLowerCase().includes(state.query.toLowerCase())))details.open=true;
}

function collectionClock(label,field){
  const item=field.collectionTime;
  const panel=document.createElement("details");
  panel.className="collection-clock";
  const summary=document.createElement("summary");
  const display=v=>v.replace("T"," ")+" UTC";
  panel.append(summary);
  label.append(panel);
  if(item.readOnly){
    summary.textContent=item.hint||"No recorded UTC time";
    panel.replaceWith(Object.assign(document.createElement("small"),{className:"muted",textContent:summary.textContent}));
    return;
  }
  item.recordName=field.label;
  const key=pendingKey(item);
  const input=document.createElement("input");
  input.type="datetime-local";
  input.min="1970-01-01T00:00:02";
  input.max="9999-12-31T23:59:59";
  input.step="1";
  input.dataset.expected=JSON.stringify(item.expected);
  input.dataset.mode=item.mode;
  input.dataset.path=item.path;
  input.setAttribute("aria-label",field.label+" · Recorded time (UTC)");
  const hint=document.createElement("small");
  const reset=document.createElement("button");
  reset.type="button";reset.className="secondary";reset.textContent="Reset time";
  reset.setAttribute("aria-label",field.label+" · Reset time");
  const saved=state.pending.get(key);
  panel.open=!!saved;
  input.value=saved?.value??item.value;
  const refresh=()=>{
    const draft=state.pending.get(key);
    summary.textContent=(draft?"Pending · ":"")+display(draft?.value||item.value);
    hint.textContent=draft?.error||"Saved · "+display(item.value);
    hint.className=draft?.error?"error":"muted";
    input.setCustomValidity(draft?.error||"");
    reset.disabled=!draft;
  };
  input.oninput=()=>{
    let value=input.value;
    if(value.length===16)value+=":00";
    input.setCustomValidity("");
    const error=value.length!==19||!input.validity.valid?"Enter a UTC date and whole seconds.":"";
    if(!error && value===item.value)state.pending.delete(key);
    else state.pending.set(key,{item,input,value,error});
    refresh();
    refreshApplyButton();
  };
  reset.onclick=()=>{input.value=item.value;input.oninput();input.focus();};
  panel.append(input,reset,hint);
  refresh();
}

function cardFilters(list,body,fields){
  const toolbar=document.createElement("nav");
  toolbar.className="checklist-tools card-filters";
  toolbar.setAttribute("aria-label","Saved card status");
  const saved=f=>{
    const flags=Object.fromEntries(f.values.filter(v=>v.role).map(v=>[v.role,v.value]));
    return {...flags,pickup:f.pickupRecorded};
  };
  const cards=fields.map((f,i)=>({...saved(f),row:body.children[i]}));
  const choices=[
    ["All",()=>true],["Missing",v=>v.found===false],["Sold",v=>v.sold===true],
    ["Jason",v=>v.jason===true],["Lucia",v=>v.lucia===true],
    ["Found without holder",v=>v.found===true && v.sold===false && v.jason===false && v.lucia===false],
    ["Pickup recorded",v=>v.pickup===true],
    ["No pickup record",v=>v.pickup===false],
    ["Unknown",v=>["found","sold","jason","lucia"].some(k=>typeof v[k]!=="boolean")]
  ];
  const [active, matches]=choices.find(([label,test])=>label===state.cardStatusFilter&&cards.some(test))||choices[0];
  toolbar.collectionMatches=row=>matches(saved(row));
  for(const card of cards)card.row.hidden=!matches(card);
  for(const [label,test] of choices){
    const count=cards.filter(test).length;
    if(!count)continue;
    const b=document.createElement("button");
    b.type="button";b.className="secondary";b.textContent=label+" · "+count;
    b.setAttribute("aria-pressed",String(label===active));
    b.onclick=()=>{
      state.cardStatusFilter=label;
      for(const other of toolbar.querySelectorAll("button"))other.setAttribute("aria-pressed",String(b===other));
      toolbar.collectionMatches=row=>test(saved(row));
      for(const card of cards)card.row.hidden=!test(card);
      $("#fieldTotal").textContent=count+" of "+cards.length+" cards";
    };
    toolbar.append(b);
  }
  const count=document.createElement("span");
  count.className="card-saved-tally";
  count.textContent="Found · "+cards.filter(card=>card.found===true).length+" / "+cards.length+" in this list";
  toolbar.prepend(count);
  $("#fieldTotal").textContent=active==="All"?cards.length+" cards":cards.filter(matches).length+" of "+cards.length+" cards";
  list.append(toolbar);
}

function renderBottlePanel(list,fields,menu){
  function edit(v,name){
    const c=renderRecordControl(v,name);
    if(c.input){
      c.input.setAttribute("aria-label",name+" · "+v.label);
      bindPendingInput(c.input,v);
    }
    return c.control;
  }
  const block=document.createElement("section");
  block.className="bottle-panel";
  list.append(block);

  const tally=document.createElement("output");
  const items=document.createElement("div");
  items.className="bottle-flags";
  const controls=[];
  for(const f of fields){
    const row=document.createElement("div");
    const name=document.createElement("strong");
    name.textContent=f.label;
    row.append(name);
    for(const v of f.values){
      const widget=edit(v,f.label);
      row.append(widget);
      const tick=widget.querySelector("input[type=checkbox]");
      if(tick && !tick.disabled && typeof v.value==="boolean")controls.push({tick,saved:v.value});
    }
    items.append(row);
  }
  const actions=document.createElement("div");
  actions.className="checklist-tools";
  for(const r of menu)for(const v of r.values)actions.append(edit(v,r.label));
  const count=actions.querySelector("input");
  const match=document.createElement("button");
  match.type="button";match.className="secondary";match.textContent="Match count to ticks";
  match.hidden=controls.length!==6 || !count || count.disabled;
  const total=()=>controls.filter(e=>e.tick.checked).length;
  match.onclick=()=>{
    count.value=String(total());
    for(const t of ["input","change"])count.dispatchEvent(new Event(t,{bubbles:true}));
  };
  actions.append(match);
  const refresh=()=>{
    tally.textContent=controls.length===6?"Selected "+total()+"/6 · Stored count "+(count?.value||"—"):fields.length+" matching messages";
    match.disabled=!count || count.value===String(total());
    if(!match.hidden && !match.disabled)tally.textContent+=" · Count differs";
  };
  block.addEventListener("change",refresh);block.addEventListener("input",refresh);
  refresh();
  block.append(tally,items,actions);
  if(!fields.length){
    const clear=document.createElement("button");
    clear.type="button";clear.textContent="Clear filter";clear.onclick=clearRecordFilter;block.append(clear);
  }
  globalThis.bottleLocations?.(block);
}

function planCollectionBulk(entries, operation, pending) {
  return entries.map(({row,group})=>{
    const result={name:row.label,group};
    function stage(item,value,description,extras={}){
      const key=pendingKey(item);
      if(pending.has(key))return {...result,reason:"Already has a pending edit"};
      if(row.collectionTime&&pending.has(pendingKey(row.collectionTime)))return {...result,reason:"Already has a pending date edit"};
      return {...result,key,change:{item:{...item,recordName:row.label,bulkCollection:["card","collection","scan"].includes(item.mode)},
        value,expected:item.expected??item.value,description,...extras,origin:{area:"collections",tab:state.selectedSubnav}}};
    }
    if(row.cardKey){
      const fields=row.values.filter(v=>v.role);
      const cardBefore=Object.fromEntries(fields.map(v=>[v.role,v.value]));
      const item=fields.find(v=>v.role==="found");
      if(item?.path&&pending.has(pendingKey(item)))return {...result,reason:"Already has a pending edit"};
      const pickup={mode:"studio",section:"e4fcc5fa",path:"/card-pickup/"+row.cardKey,expected:state.revision};
      if(pending.has(pendingKey(pickup)))return {...result,reason:"Pickup already has a pending edit"};
      const repair=cardBefore.found===true && (
        operation==="pickup"||operation==="found"||cardBefore.sold||cardBefore.jason||cardBefore.lucia||
        fields.some(v=>v.stack)
      );
      if(repair&&row.pickupRecorded===false)return stage(pickup,true,"Record pickup · Inventory kept");
      if(operation==="pickup")return {...result,reason:cardBefore.found!==true?"Card not found":
        row.pickupRecorded?"Pickup already recorded":"Pickup status unavailable"};
      if(cardBefore.sold===true)return {...result,reason:"Sold card · History kept"};
      if(fields.some(v=>v.stack))return {...result,reason:"Stack or split ownership · Inventory kept"};
      if(cardBefore.jason===true||cardBefore.lucia===true)return {...result,reason:"Already held · Inventory kept"};
      if(fields.length!==4||fields.some(v=>v.readOnly||typeof v.value!=="boolean"))
        return {...result,reason:"Unsupported card history or inventory layout"};
      if(operation==="found"&&cardBefore.found)return {...result,reason:"Already found"};
      const value={found:true,sold:false,jason:operation==="jason",lucia:operation==="lucia"};
      const description=operation==="found"?"Mark card found":"Give to "+(value.jason?"Jason":"Lucia");
      return stage(item,value,description,{cardBefore,team:group,worldRecord:row.worldRecord,focusRole:operation});
    }
    const item=row.values.find(v=>operation==="map"?v.mode==="place_discovery":operation==="meditation"?v.label==="Completed":
      ["collection","scan"].includes(v.mode)||v.bottleRecord&&v.label==="Found");
    if(item?.path&&pending.has(pendingKey(item)))return {...result,reason:"Already has a pending edit"};
    if(item?.mode==="scan"){
      if(item.value)return {...result,reason:"Already scanned"};
      if(row.bulkScanReason||!item.saveTime||row.unverified)return {...result,reason:row.bulkScanReason||"Pairing or save time unverified"};
      return stage(item,item.saveTime,"Record scan at save time",{focusRole:"scanTick"});
    }
    if(item?.mode==="collection"){
      if(item.value===7)return {...result,reason:"Sold entry · History kept"};
      if(item.value===5)return {...result,reason:"Already found"};
      if(item.value===0&&!item.readOnly&&item.options?.[5])return stage(item,5,"Mark collection record found");
    }
    if(item?.type==="boolean"){
      if(item.value)return {...result,reason:"Already complete"};
      if(item.path&&!item.readOnly)
        return stage(item,true,item.mode==="place_discovery"?"Discover "+item.remaining+" remaining locations":
          operation==="meditation"?"Mark meditation complete":"Mark message found");
    }
    return {...result,reason:row.bulkScanReason||(row.description?.startsWith("Use Gangs")?"Recover it at its gang hideout first":"No verified edit for this record")};
  });
}

function renderCardWorldTransfer(list,add){
  const box=add(list,"details","","card-world-transfer");
  add(box,"summary","Transfer a matched world pickup");
  add(box,"p","Open the before-pickup save in the editor, then choose its matching decrypted after-pickup capture. Transfers one verified world site. Card ownership, collection flags and the game clock stay as saved.");
  const label=add(box,"label","After-pickup capture ","card-world-capture");
  const input=add(label,"input");
  input.type="file";
  const review=add(box,"div","","card-world-review");
  const note=add(box,"p","","muted");
  note.setAttribute("role","status");
  const path="card-world-transfer";
  const key=pendingKey({mode:"studio",section:"studio",path});
  if(state.pending.has(key)){
    input.disabled=true;
    note.textContent="A pickup transfer is pending. Apply or discard it before choosing another capture.";
  }
  input.onchange=async()=>{
    const file=input.files[0];
    review.replaceChildren();
    note.textContent="";
    if(!file)return;
    if(file.size>7*1024*1024){note.textContent="Choose a decrypted save up to 7 MiB.";return;}
    const {snapshot,revision,session}=state;
    const current=()=>box.isConnected&&state.session===session&&state.revision===revision;
    input.disabled=true;
    note.textContent="Comparing the saved Persistence records…";
    try{
      const report=await api("/api/studio/card-world-capture",{method:"POST",
        headers:{"Content-Type":"application/json"},body:JSON.stringify({snapshot,data:await fileToBase64(file)})});
      if(!current())return;
      note.textContent="";
      add(review,"strong",report.card);
      add(review,"p",report.preservedGuids+" existing world records preserved.");
      add(review,"p",report.capturedExpiration?"Adds one world pickup and copies its captured expiration.":
        "Adds one world pickup. The captured pickup has no expiration.");
      const technical=add(review,"details","","card-world-technical");
      add(technical,"summary","Technical details");
      add(technical,"p","Site · "+report.position.map((axis,i)=>["X ","Y ","Z "][i]+axis).join(" / "));
      const counts=report.referenceChanges;
      add(technical,"p",counts.guid+" existing GUID rows reindexed · "+counts.clear+" clear + "+counts.expiration+
        " expiration references adjusted.");
      const stage=add(review,"button","Stage world pickup","secondary card-world-stage");
      stage.type="button";
      stage.onclick=()=>{
        if(!current()||state.pending.has(key))return;
        const item={mode:"studio",section:"studio",path,label:"World pickup · "+report.card,
          expected:revision,value:null};
        state.pending.set(key,{item,value:report.token,origin:{area:"collections",tab:"collectible-cards"},
          description:"Transfer the selected world site with its captured references"});
        stage.disabled=input.disabled=true;
        note.textContent="World pickup staged. Review it under Apply changes.";
        refreshApplyButton();
      };
    }catch(error){
      if(current())note.textContent=error.message;
    }finally{
      if(current())input.disabled=false;
    }
  };
}

function renderTreasureUnlocks(list){
  const rows=state.treasureUnlocks||[];if(!rows.length)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const panel=add(list,"details","","treasure-unlocks");
  const heading=add(panel,"summary","Treasure site availability · "+rows.filter(r=>!r.detector&&r.state==="Unlocked").length+" / 7 unlocked");
  panel.open=rows.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
  add(panel,"p","Edit saved availability flags for the seven treasure sites and metal detector range upgrade. Treasure pickups, charter progress, cash and award history remain separate. Mission progression and actual site access after editing are unverified.","muted");
  const tools=add(panel,"div","","listing-tools");const unlock=add(tools,"button","Unlock all sites","secondary"),lock=add(tools,"button","Lock all sites","secondary");unlock.type=lock.type="button";
  const count=add(tools,"span","","muted");count.setAttribute("aria-live","polite");
  const entries=[];
  function update(){
    const sites=entries.filter(e=>!e.row.detector&&!e.input.disabled);
    unlock.disabled=!sites.some(e=>!e.input.checked);lock.disabled=!sites.some(e=>e.input.checked);
    count.textContent=entries.filter(e=>state.pending.has(pendingKey(e.row.control))).length+" pending changes";
  }
  const table=add(add(panel,"div","","phone-table-wrap"),"table","","phone-table");
  const head=add(add(table,"thead"),"tr");for(const text of ["Treasure site / upgrade","Saved availability","Unlocked"])add(head,"th",text).scope="col";
  const body=add(table,"tbody");
  for(const row of rows){
    const tr=add(body,"tr"),label=add(tr,"th",row.label);label.scope="row";
    if(row.detector)add(label,"small","Separate detector upgrade","muted treasure-detector-note");
    add(tr,"td",row.state,row.state==="Unlocked"?"good":"muted");const cell=add(tr,"td");
    if(!row.control){add(cell,"span","Unverified","muted");continue;}
    const item=row.control,input=inputFor(item);input.setAttribute("aria-label","Unlocked · "+row.label);cell.append(input);bindPendingInput(input,item);
    input.disabled=[...state.pending.values()].some(p=>p.item.mode!==item.mode&&p.item.section===item.section&&p.item.path===item.path);
    const status=add(cell,"span","","muted");
    const refresh=()=>{status.textContent=state.pending.has(pendingKey(item))?(input.checked?" Unlock pending":" Lock pending"):input.disabled?" Other pending edit":" Saved";update();};
    input.addEventListener("change",refresh);entries.push({row,input});refresh();
  }
  const setSites=value=>{for(const {row,input} of entries)if(!row.detector&&!input.disabled&&input.checked!==value){input.checked=value;input.dispatchEvent(new Event("change",{bubbles:true}));}update();};
  unlock.onclick=()=>setSites(true);lock.onclick=()=>setSites(false);update();
}

function renderOcioPickups(list){
  const rows=state.ocioPickups||[];
  if(!rows.length)return;
  const panel=document.createElement("details");
  panel.className="ocio-pickups";
  const caption=document.createElement("summary");
  const hint=document.createElement("p");
  hint.textContent="Separate from the seven dive sites. Only observed amounts are offered. Zero clears the pickup and its time. New pickups use the save time. Existing times are shown in UTC.";
  const grid=document.createElement("div");
  panel.append(caption,hint,grid);
  const inputs=[];
  for(const row of rows){
    const box=document.createElement("section");
    const name=document.createElement("strong");
    name.textContent=row.label;
    const status=document.createElement("small");
    status.textContent=row.timestamp?row.timestamp.replace("T"," ").replace(/Z$/," UTC"):row.status;
    box.append(name,status);
    const item=row.values[0];
    if(item){
      item.recordName="N.S. del Ocio · "+row.label;
      const input=inputFor(item);
      input.setAttribute("aria-label",item.recordName+" · Doubloons");
      bindPendingInput(input,item);
      inputs.push([item,input]);
      box.append(input);
    }else{
      const value=document.createElement("span");
      value.textContent=row.quantity==null?"Unknown quantity":row.quantity+" doubloons";
      box.append(value);
    }
    grid.append(box);
  }
  function refresh(){
    const count=inputs.filter(([item])=>state.pending.has(pendingKey(item))).length;
    const sum=rows.reduce((n,r)=>n+r.quantity,0);
    const total=rows.some(r=>r.quantity==null)||sum>10?"Unknown":sum;
    const change=inputs.reduce((n,[item,input])=>n+Number(input.value)-item.value,0);
    const projected=count&&typeof total==="number"?" → "+(total+change):"";
    caption.textContent="N.S. del Ocio · "+total+projected+" / 10 doubloons"+(count?" · "+count+" pending":" · Pickup details");
    return count;
  }
  panel.oninput=panel.onchange=refresh;
  panel.open=!!refresh()||inputs.some(([item])=>item.path===state.reviewTarget?.path);
  list.append(panel);
}

function renderCollectionBulk(list,currentRows){
  const tab=state.selectedSubnav;
  const cards=tab==="collectible-cards", scans=tab==="waink-locations", exploration=tab==="exploration";
  const add=(parent,tag,label="",className="")=>{
    const node=document.createElement(tag);
    node.textContent=label;
    if(className)node.className=className;
    parent.append(node);
    return node;
  };
  if(cards)renderCardWorldTransfer(list,add);
  const title=cards?"Bulk card progress":scans?"Add scans in bulk":"Bulk collection progress";
  const open=add(list,"button",title,"secondary collection-bulk-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const revision=state.revision;
    const selectedGroup=list.querySelector('nav[aria-label="Edit table"] [aria-pressed="true"]')?.childNodes[0]?.textContent;
    const visibleGroups=new Set(currentRows.map(row=>row.editGroup||row.scanGroup).filter(Boolean));
    const fallback=visibleGroups.size===1?[...visibleGroups][0]:"";
    const group=selectedGroup==="All teams"?"":selectedGroup||fallback;
    const cardFilter=list.querySelector(".card-filters")?.collectionMatches||(()=>true);
    const flatten=rows=>rows.flatMap(row=>row.detailRows||[row]).map(row=>({row,group:row.editGroup||row.scanGroup||""}));
    const visible=flatten(currentRows).filter(({row})=>cardFilter(row));
    const controller=new AbortController();
    state.collectionSelection??=new Set();
    const dialog=add(document.body,"dialog","","collection-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    add(dialog,"p",cards?"Marking or giving cards also records their pickups. Existing holders and card stacks are kept.":
      scans?"Add paired scans after story completion using the save time.":tab==="messages-in-bottles"?
        "Set the message flags. The stored count can be edited separately.":"Add missing progress and review any linked rewards before applying.","muted");
    const controls=add(dialog,"div","","collection-bulk-controls");
    function select(label, options){
      const el=add(add(controls,"label",label+" "),"select");
      for(const [key,text] of options)add(el,"option",text).value=key;
      return el;
    }
    const actions=cards?[["found","Mark cards found"],["jason","Give unheld cards to Jason"],["lucia","Give unheld cards to Lucia"],
      ["pickup","Record pickups for found cards"]]:
      scans?[["found","Record verified scans"]]:exploration?[["found","Mark collection records found"],["meditation","Mark meditation spots complete"],
        ["map","Discover map locations"]]:[["found","Mark records found"]];
    const operation=select("Action",actions);
    if(exploration && visible.length){
      if(visible.every(({row})=>row.editGroup==="Meditation"))operation.value="meditation";
      else if(group==="Map discoveries"||visible.every(({row})=>!row.editGroup))operation.value="map";
    }
    const scope=select("Scope",[["current","Current group and filters"],...(group?[["group","Whole group · "+group]]:[]),
      ["all","Entire tab"],["selected","Pick records"]]);
    const manual=add(dialog,"section","","collection-bulk-selection");
    const search=add(add(manual,"label","Find records to select "),"input");
    search.type="search";
    const choices=add(manual,"div","","collection-bulk-choices");
    const pager=add(manual,"div","","collection-bulk-pages");
    const back=add(pager,"button","Previous","secondary");
    const pageCount=add(pager,"span","","muted");
    const next=add(pager,"button","Next","secondary");
    back.type=next.type="button";
    const count=add(dialog,"p","","collection-bulk-count");
    count.setAttribute("aria-live","polite");
    const detail=add(dialog,"details","","collection-bulk-details");
    add(detail,"summary","Review changes and skips");
    const lines=add(detail,"ul");
    const buttons=add(dialog,"div","","collection-bulk-actions");
    const cancel=add(buttons,"button","Cancel","secondary");
    const stage=add(buttons,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{controller.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], all, generation=0, loading=true, page=0;
    const identity=({row,group})=>JSON.stringify([tab,row.cardKey||row.scanPath||row.values.find(v=>v.path)?.path||[group,row.label,row.description]]);
    const candidate=({row})=>!exploration|| (operation.value==="map"?row.description==="Map discoveries"||row.values.some(v=>v.mode==="place_discovery"):
      operation.value==="meditation"?row.editGroup==="Meditation":row.editGroup!=="Meditation"&&row.description!=="Map discoveries"&&
        !row.values.some(v=>v.mode==="place_discovery"));
    const eligible=()=>rows.filter(candidate);
    const plan=()=>planCollectionBulk(scope.value==="selected"?eligible().filter(entry=>state.collectionSelection.has(identity(entry))):eligible(),
      operation.value,state.pending);
    function preview(){
      if(loading)return;
      const result=plan();
      const ready=result.filter(r=>r.change).length;
      count.textContent=ready+" to change · "+(result.length-ready)+" skipped"+(scope.value==="selected"?" · "+result.length+" selected":"");
      stage.disabled=!ready;
      lines.replaceChildren();
      if(detail.open)for(const {name,group,reason,change} of result)add(lines,"li",[name,group].filter(Boolean).join(" · ")+" — "+
        (reason||change.description),reason?"muted":"");
    }
    function drawChoices(){
      choices.replaceChildren();
      const term=search.value.trim().toLowerCase();
      const options=eligible().filter(({row,group})=>(row.label+" "+group).toLowerCase().includes(term));
      const limit=48;
      page=Math.max(0,Math.min(page,Math.ceil(options.length/limit)-1));
      const start=page*limit;
      back.disabled=start===0;
      next.disabled=start+limit>=options.length;
      pageCount.textContent=options.length?(start+1)+"–"+Math.min(start+limit,options.length)+" of "+options.length:"No matching records";
      for(const entry of options.slice(start,start+limit)){
        const label=add(choices,"label","","collection-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        const id=identity(entry);
        tick.checked=state.collectionSelection.has(id);
        add(label,"span",[entry.row.label,entry.group].filter(Boolean).join(" · "));
        tick.onchange=()=>{
          if(tick.checked)state.collectionSelection.add(id);
          else state.collectionSelection.delete(id);
          preview();
        };
      }
    }
    async function read(){
      const params=new URLSearchParams({section:state.selectedSection,domain:"collections",subnav:tab,limit:500});
      const payload=await api("/api/fields?"+params,{signal:controller.signal});
      if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total)throw Error("The collection could not be loaded.");
      return flatten(payload.fields);
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      manual.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      count.textContent="Reading collection records…";
      try{
        if(scope.value!=="current")all??=read().catch(error=>{all=null;throw error;});
        const data=scope.value==="current"?visible:await all;
        if(controller.signal.aborted||request!==generation)return;
        rows=scope.value==="group"?data.filter(row=>row.group===group):data;
        loading=false;
        page=0;
        if(!manual.hidden)drawChoices();
        preview();
      }catch(error){
        if(!controller.signal.aborted&&request===generation)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    operation.onchange=()=>{page=0;if(!manual.hidden)drawChoices();preview();};
    detail.ontoggle=preview;
    search.oninput=()=>{page=0;drawChoices();};
    back.onclick=()=>{page--;drawChoices();};
    next.onclick=()=>{page++;drawChoices();};
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".collection-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

const equipmentUsageLabels={
  binoculars:"Time used · raw",flashlight:"Time equipped · raw",headphones:"Time equipped · raw",
  dufflebag:"Times used",prybar:"Crates opened",masks:"Masks equipped",metaldetector:"Items found",
  slimjim:"Vehicle doors opened",snapgun:"Locks opened",cutofftool:"Locks cut",
  keycloner:"Keys cloned",dyepackjammer:"Dye packs disabled"
};
function equipmentFilterMatch(filter, acquired) {
  return filter==="missing" ? acquired===false : filter==="acquired" ? acquired===true : true;
}

function planEquipmentBulk(rows, pending) {
  return rows.map(row=>{
    const item=row.values.find(v=>v.label==="Acquired");
    const info={name:row.label};
    if(item?.path && pending.has(pendingKey(item))) return {...info,reason:"Already has a pending edit"};
    if(item?.value===true) return {...info,reason:"Already acquired in Progress"};
    if(item?.value!==false||!item.equipmentAcquired||item.readOnly||!item.path)
      return {...info,reason:"No verified acquisition flag in this save"};
    return {...info,key:pendingKey(item),change:{item,value:true,expected:item.expected,
      description:"Mark acquired in Progress",origin:{area:"equipment",tab:null}}};
  });
}

function renderEquipmentBulk(list, filter, visibleFields, countInput, stageCount) {
  const add=(parent,tag,label="",className="")=>{
    const el=document.createElement(tag);
    el.textContent=label;
    if(className) el.className=className;
    parent.append(el);
    return el;
  };
  const trigger=add(list,"button","Bulk acquisition","secondary equipment-bulk-open");
  trigger.type="button";
  trigger.setAttribute("aria-haspopup","dialog");
  trigger.onclick=async()=>{
    const current=visibleFields.filter(row=>equipmentFilterMatch(filter(),row.values.find(v=>v.label==="Acquired")?.value));
    const revision=state.revision;
    const abort=new AbortController();
    state.equipmentSelection ??= new Set();
    const dialog=add(document.body,"dialog","","equipment-bulk-dialog");
    dialog.setAttribute("aria-label","Bulk equipment acquisition");
    add(dialog,"h2","Bulk equipment acquisition");
    add(dialog,"p","Mark equipment acquired in Progress.","muted");
    const scope=add(add(dialog,"label","Scope "),"select");
    add(scope,"option","Current filter").value="current";
    add(scope,"option","All 12 equipment items").value="all";
    add(scope,"option","Pick equipment").value="selected";
    const manual=add(dialog,"div","","equipment-bulk-selection");
    const count=add(dialog,"p","","equipment-bulk-count");
    count.setAttribute("aria-live","polite");
    const review=add(dialog,"div","","equipment-bulk-details");
    const matchLabel=add(dialog,"label","","equipment-bulk-match");
    const match=add(matchLabel,"input");
    match.type="checkbox";
    add(matchLabel,"span","Match stored count");
    const projected=add(dialog,"p","","muted");
    projected.setAttribute("aria-live","polite");
    const actions=add(dialog,"div","","equipment-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{abort.abort();dialog.remove();if(trigger.isConnected)trigger.focus();};
    let rows=null;
    function plan(){
      const selected=scope.value==="selected";
      const wanted=scope.value==="current" ? current : (rows||[]).filter(row=>!selected||state.equipmentSelection.has(row.equipmentKey));
      return planEquipmentBulk(wanted,state.pending);
    }
    function projectedCount(changes){
      if(!rows)return null;
      const selected=new Set(changes.filter(row=>row.change).map(row=>row.key));
      const flags=new Map();
      for(const row of rows){
        const item=row.values.find(v=>v.label==="Acquired");
        if(!item?.equipmentAcquired || item.readOnly || !item.path || typeof item.value!=="boolean")return null;
        const key=pendingKey(item);
        const draft=state.pending.get(key);
        if(flags.has(key) || (draft && (draft.error || typeof draft.value!=="boolean")))return null;
        flags.set(key,selected.has(key) || (draft?.value??item.value));
      }
      return [...flags.values()].filter(Boolean).length;
    }
    function draw(){
      manual.hidden=scope.value!=="selected";
      review.replaceChildren();
      const data=plan();
      const total=projectedCount(data);
      const input=countInput();
      match.disabled=total===null || !input || input.disabled;
      if(match.disabled)match.checked=false;
      projected.textContent=total===null ? "Projected total requires 12 verified acquisition flags." :
        "Projected acquired · "+total+"/12";
      if(scope.value!=="current"&&!rows){
        stage.disabled=true;
        count.textContent="Loading equipment records…";
        return;
      }
      const ready=data.filter(row=>row.change).length;
      const picked=scope.value==="selected"?state.equipmentSelection.size+" selected · ":"";
      count.textContent=picked+ready+" to change · "+(data.length-ready)+" skipped";
      stage.disabled=!ready;
      const items=add(review,"ul");
      for(const row of data)
        add(items,"li",row.name+" — "+(row.reason||"Mark acquired"),row.reason?"muted":"");
    }
    scope.onchange=draw;
    stage.onclick=()=>{
      if(state.revision!==revision||state.applying||state.historyBusy){
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      const changes=plan();
      const total=match.checked&&!match.disabled ? projectedCount(changes) : null;
      for(const {key,change} of changes.filter(row=>row.change)) state.pending.set(key,change);
      if(total!==null)stageCount(total);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".equipment-bulk-open")?.focus();
    };
    dialog.showModal();
    draw();
    try {
      const payload=await api("/api/fields?section=0635cbd9&domain=equipment&limit=100",{signal:abort.signal});
      if(abort.signal.aborted) return;
      if(!Array.isArray(payload.fields)||payload.fields.length!==12||payload.fields.some(row=>!row.equipmentKey)||
          new Set(payload.fields.map(row=>row.equipmentKey)).size!==12)
        throw Error("The full Equipment list could not be verified.");
      rows=payload.fields;
      for(const row of rows){
        const label=add(manual,"label","","equipment-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=state.equipmentSelection.has(row.equipmentKey);
        add(label,"span",row.label);
        tick.onchange=()=>{
          if(tick.checked) state.equipmentSelection.add(row.equipmentKey);
          else state.equipmentSelection.delete(row.equipmentKey);
          draw();
        };
      }
      draw();
    } catch (error) {
      if(!abort.signal.aborted){
        for(const option of [...scope.options].slice(1)) option.disabled=true;
        scope.value="current";
        draw();
        add(review,"p",error.message,"muted");
      }
    }
  };
}

function inventoryPresence(count){
  return count==null?"Unknown":count===0?"No entry":count===1?"Present":count+" entries";
}

function planPocketRefill(supplies,owners,pending){
  const result=[];
  for(const who of owners){
    const pendingAdds=[...pending.values()].filter(c=>c.item.mode==="pocket_supply"&&
      c.item.path.startsWith(`/pocket_supply/${who}/`)&&String(c.item.expected[0])==="0"&&!c.error).length;
    let remaining=(supplies.owners[who].free??0)-pendingAdds;
    for(const row of supplies.items.filter(r=>!r.experimental)){
      const item=row.owners[who];
      const owner=who[0].toUpperCase()+who.slice(1);
      const entry={name:`${owner} · ${row.label}`};
      const key=item&&pendingKey(item);
      if(!item)result.push({...entry,reason:"Pocket inventory unavailable"});
      else if(pending.has(key))result.push({...entry,reason:"Already has a pending edit"});
      else if(item.value>=row.refill)result.push({...entry,reason:`Keep ${item.value} · At or above refill target`});
      else if(item.value===0&&remaining<=0)result.push({...entry,reason:"Inventory capacity reached"});
      else{
        if(item.value===0)remaining--;
        const description=`${item.value} → ${row.refill}`+(item.value===0?" · Add pocket row":"");
        result.push({...entry,key,change:{item,expected:item.expected,value:String(row.refill),description,
          origin:{area:"equipment"}}});
      }
    }
  }
  return result;
}

function renderCollectiblePockets(parent,rows){
  const add=(host,tag,label="",className="")=>{
    const node=document.createElement(tag);node.textContent=label;node.className=className;host.append(node);return node;
  };
  const panel=add(parent,"section","","pocket-supplies collectible-pockets");
  add(panel,"h3","Pocket collectibles");
  add(panel,"p","Edit the quantities carried by each character. Found locations, sold totals and awards remain independent. Enter a positive whole amount; 0 means no saved pocket row.","muted");
  add(panel,"p","Larger quantities are experimental. The maximum in game is unknown; the right column shows captures from actual play.","muted");
  const table=add(panel,"table","","pocket-table");
  const head=add(add(table,"thead"),"tr");
  for(const name of ["Collectible","Lucia","Jason","Observed"]){add(head,"th",name).scope="col";}
  const body=add(table,"tbody");
  for(const row of rows){
    const tr=add(body,"tr");
    add(tr,"th",row.label).scope="row";
    for(const [who,title] of [["lucia","Lucia"],["jason","Jason"]]){
      const cell=add(tr,"td");const item=row.owners[who];
      if(!item){add(cell,"span","Unknown","muted");continue;}
      const input=inputFor(item);input.setAttribute("aria-label",`Quantity · ${title} · ${row.label}`);
      cell.append(input);bindPendingInput(input,item);
      const sync=()=>{cell.dataset.changed=String(state.pending.has(pendingKey(item)));};
      input.addEventListener("input",sync);input.addEventListener("change",sync);sync();
    }
    add(tr,"td",String(row.observed),"muted");
  }
}

function renderPocketSupplies(parent,supplies,fields,searching){
  const add=(host,tag,label="",className="")=>{
    const node=document.createElement(tag);node.textContent=label;node.className=className;host.append(node);return node;
  };
  const panel=add(parent,"section","","pocket-supplies");
  const heading=add(panel,"div","","pocket-heading");
  add(heading,"h3","Pocket supplies");
  const refill=add(heading,"button","Refill pocket supplies","secondary pocket-refill-open");
  refill.type="button";
  refill.setAttribute("aria-haspopup","dialog");
  add(panel,"p","Enter 1 to the catalogue cap to add or change a supply. A saved 0 means no pocket row. Refill uses quantities observed in game and keeps higher amounts.","muted");
  const people=[["lucia","Lucia"],["jason","Jason"]];
  function table(container,rows,experimental){
    if(!rows.length)return;
    const table=add(container,"table","","pocket-table");
    const header=add(add(table,"thead"),"tr");
    for(const label of ["Supply","Lucia","Jason","Refill","Cap"]){
      const cell=add(header,"th",label);cell.scope="col";
    }
    const body=add(table,"tbody");
    for(const row of rows){
      const line=add(body,"tr");
      add(line,"th",row.label).scope="row";
      for(const [who,title] of people){
        const cell=add(line,"td");
        const item=row.owners[who];
        if(!item){add(cell,"span","Unknown","muted");continue;}
        const input=inputFor(item);
        input.setAttribute("aria-label",`Quantity · ${title} · ${row.label}`);
        cell.append(input);
        bindPendingInput(input,item);
        const sync=()=>{cell.dataset.changed=String(state.pending.has(pendingKey(item)));};
        input.addEventListener("input",sync);
        input.addEventListener("change",sync);
        sync();
      }
      add(line,"td",experimental?"Manual":String(row.refill),"muted");
      add(line,"td",String(row.cap),"muted");
    }
  }
  table(panel,fields.filter(row=>!row.experimental),false);
  if(fields.some(row=>row.experimental)){
    const extras=add(panel,"details","","pocket-experimental");
    extras.open=searching||fields.some(row=>row.experimental&&Object.values(row.owners).some(item=>item&&state.pending.has(pendingKey(item))));
    add(extras,"summary","Experimental pocket items · 5");
    add(extras,"p","These five item definitions have a verified catalogue cap. Their pocket use has limited in-game evidence. Edit each quantity individually.","muted");
    table(extras,fields.filter(row=>row.experimental),true);
  }
  refill.onclick=()=>{
    const revision=state.revision;
    const dialog=add(document.body,"dialog","","equipment-bulk-dialog pocket-refill-dialog");
    dialog.setAttribute("aria-label","Refill pocket supplies");
    add(dialog,"h2","Refill pocket supplies");
    add(dialog,"p","Refill the nine observed supply types to their observed quantities. Higher saved quantities and pending edits are kept.","muted");
    const owner=add(add(dialog,"label","Character "),"select");
    for(const [who,title] of [...people,["both","Both characters"]])add(owner,"option",title).value=who;
    owner.value="both";
    const count=add(dialog,"p","","equipment-bulk-count");
    count.setAttribute("aria-live","polite");
    const list=add(dialog,"ul","","pocket-refill-preview garage-maintenance-preview");
    const actions=add(dialog,"div","","equipment-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    const plan=()=>planPocketRefill(supplies,owner.value==="both"?people.map(([who])=>who):[owner.value],state.pending);
    function preview(){
      const rows=plan();
      const ready=rows.filter(row=>row.change).length;
      count.textContent=`${ready} to refill · ${rows.length-ready} kept or skipped`;
      stage.disabled=!ready;
      renderBatchPreview(list,rows,row=>row.reason||row.change.description);
    }
    owner.onchange=preview;
    stage.onclick=()=>{
      if(state.revision!==revision||state.applying||state.historyBusy){count.textContent="The working save changed. Reopen this preview.";return;}
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();renderFields();refreshApplyButton();
      $(".pocket-refill-open")?.focus();
    };
    dialog.onclose=()=>{dialog.remove();if(refill.isConnected)refill.focus();};
    preview();dialog.showModal();
  };
}

function renderExtraEquipmentInventory(parent,inventory,open,grants={},physical={},keyClonerAccess,toolAccess){
  const add=(host,tag,label="")=>{
    const node=document.createElement(tag);
    node.textContent=label;
    host.append(node);
    return node;
  };
  const panel=add(parent,"details");
  panel.className="equipment-extra-inventory";
  panel.open=open||Boolean(keyClonerAccess&&state.pending.has(pendingKey(keyClonerAccess)))||(toolAccess||[]).some(row=>row.control&&state.pending.has(pendingKey(row.control)))||Object.values(grants).some(rows=>Object.values(rows).some(item=>state.pending.has(pendingKey(item))));
  add(panel,"summary","Extra tools and carried bags");
  add(panel,"p","Missing verified tools can be added to each character’s saved inventory. New tools are unequipped. Fishing counters, equipment objectives and story unlocks are independent.");
  const access=add(panel,"section");access.className="key-cloner-access";
  add(access,"h4","Key Cloner access");
  add(access,"p","Shared availability and the two physical tools are independent. Changing access leaves story, Help topics and equipment records as saved.");
  if(keyClonerAccess){
    const item=keyClonerAccess,key=pendingKey(item);
    const line=add(access,"label");line.className="key-cloner-option";
    const tick=inputFor(item);tick.setAttribute("aria-label","Shared Key Cloner access");line.append(tick);add(line,"span","Unlock shared access");bindPendingInput(tick,item);
    const status=add(access,"small");status.className="muted";
    const controls=add(access,"div");controls.className="extra-tool-actions";
    const buttons=[];
    function missing(owners){return owners.map(who=>grants[who]?.["Key Cloner"]).filter(item=>item&&!state.pending.has(pendingKey(item)));}
    function refresh(){
      const unlocked=state.pending.get(key)?.value??item.value;
      status.textContent=(unlocked?"Access unlocked":"Access locked")+(state.pending.has(key)?" · Pending":"");
      for(const {owners,button,title} of buttons){
        const n=missing(owners).length;
        button.textContent=`${title} · ${n} missing${unlocked?"":" + access"}`;
        const unknown=owners.some(who=>physical[who]?.["Key Cloner"]==null&&!grants[who]?.["Key Cloner"]);
        if(unknown)button.textContent=title+" · Inventory unverified";
        button.disabled=unknown||unlocked&&!n||state.applying||state.historyBusy;
      }
    }
    for(const [owners,title] of [[["lucia"],"Give Lucia"],[["jason"],"Give Jason"],[["lucia","jason"],"Give both"]]){
      const button=add(controls,"button");button.type="button";button.className="secondary";
      button.onclick=()=>{
        if(state.applying||state.historyBusy)return;
        for(const grant of missing(owners))state.pending.set(pendingKey(grant),{item:grant,expected:grant.expected,value:true,origin:{area:"equipment"}});
        if(item.value)state.pending.delete(key);
        else state.pending.set(key,{item,expected:item.expected,value:true,origin:{area:"equipment"}});
        renderFields();refreshApplyButton();
        const fresh=document.querySelector(".equipment-extra-inventory");if(fresh)fresh.open=true;
      };
      buttons.push({owners,button,title});
    }
    panel.addEventListener("change",refresh);refresh();
  }else add(access,"p","Shared access record unavailable. Physical tools remain independently editable.");
  if(toolAccess?.length){
    const box=add(panel,"section");box.className="shared-tool-sets";
    add(box,"h4","Tools and shared access");
    add(box,"p","Give missing physical tools to selected characters and optionally unlock shared access. Existing equipment usage, acquisition objectives and award history are independent. The Dye Pack Jammer uses its shop availability offer.");
    const settings=add(box,"div");settings.className="extra-tool-actions";
    const target=add(add(settings,"label","Character "),"select");target.setAttribute("aria-label","Tool grant character");
    for(const [key,title] of [["lucia","Lucia"],["jason","Jason"],["both","Both characters"]])target.append(new Option(title,key));
    const preferences=state.toolSetPreferences??={owner:"both",includeAccess:true,selected:new Set()};target.value=preferences.owner;
    const option=add(settings,"label"),include=add(option,"input");include.type="checkbox";include.checked=preferences.includeAccess;include.setAttribute("aria-label","Include missing shared access");option.append(" Include missing shared access");
    const select=add(settings,"button","Select missing tools");select.type="button";select.className="secondary";
    const clear=add(settings,"button","Clear tool selection");clear.type="button";clear.className="secondary";
    const stage=add(settings,"button","Add selected tools");stage.type="button";stage.className="secondary";
    const status=add(box,"small");status.className="muted";status.setAttribute("aria-live","polite");
    const table=add(add(box,"div"),"table");table.className="phone-table";table.parentElement.className="phone-table-wrap";
    const header=add(add(table,"thead"),"tr");for(const title of ["Tool","Lucia","Jason","Shared access","Select"])add(header,"th",title).scope="col";
    const body=add(table,"tbody"),bindings=[];
    const owners=()=>target.value==="both"?["lucia","jason"]:[target.value];
    const pending=item=>state.pending.get(pendingKey(item));
    const current=item=>pending(item)?.value??item.value;
    const conflict=item=>[...state.pending.values()].some(p=>p.item.mode!==item.mode&&p.item.section===item.section&&p.item.path===item.path);
    function stageAccess(row,on){
      const item=row.control;if(!item||conflict(item))return;
      const value=row.shopOffer?(on?item.target:item.value):on,key=pendingKey(item);
      if(value===item.value)state.pending.delete(key);
      else state.pending.set(key,{item,expected:item.expected??item.value,value,origin:{area:"equipment"}});
    }
    function missing(row){
      const tools=owners().map(who=>grants[who]?.[row.name]).filter(item=>item&&!pending(item)&&!conflict(item));
      const item=row.control,access=include.checked&&item&&!conflict(item)&&!pending(item)&&(row.shopOffer?item.value!==item.target:item.value===false);
      return {tools,access};
    }
    for(const row of toolAccess){
      const tr=add(body,"tr"),label=add(tr,"th",row.name);label.scope="row";
      if(row.shopOffer){const hint=add(label,"small","Shop availability");hint.className="muted";}
      const cells=Object.fromEntries(["lucia","jason"].map(who=>[who,add(tr,"td")]));
      const shared=add(tr,"td"),item=row.control;
      let accessTick,sharedLabel;
      if(item){accessTick=add(shared,"input");accessTick.type="checkbox";accessTick.setAttribute("aria-label","Shared access · "+row.name);accessTick.onchange=()=>{stageAccess(row,accessTick.checked);refresh();refreshApplyButton();};}
      sharedLabel=add(shared,"small");sharedLabel.className="muted";
      const pick=add(add(tr,"td"),"input");pick.type="checkbox";pick.setAttribute("aria-label","Select tool · "+row.name);
      pick.onchange=()=>{if(pick.checked)preferences.selected.add(row.name);else preferences.selected.delete(row.name);refresh();};
      bindings.push({row,cells,pick,accessTick,sharedLabel});
    }
    function refresh(){
      let count=0,accessCount=0,selected=0;
      for(const binding of bindings){
        const {row,cells,pick,accessTick,sharedLabel}=binding,item=row.control;
        for(const who of ["lucia","jason"]){const grant=grants[who]?.[row.name];cells[who].textContent=grant&&pending(grant)?"Pending add":inventoryPresence(physical[who]?.[row.name]);}
        if(accessTick){accessTick.checked=row.shopOffer?current(item)===item.target:current(item);accessTick.disabled=conflict(item);}
        sharedLabel.textContent=item&&pending(item)?"Pending":row.state;
        const available=missing(row);pick.checked=preferences.selected.has(row.name);
        if(pick.checked){selected++;count+=available.tools.length;accessCount+=Number(!!available.access);}
      }
      status.textContent=`${selected} selected · ${count} physical tools missing · ${accessCount} access changes`;
      stage.disabled=!count&&!accessCount;select.disabled=!bindings.some(({row})=>{const m=missing(row);return (m.tools.length||m.access)&&!preferences.selected.has(row.name);});clear.disabled=!selected;
    }
    target.onchange=()=>{preferences.owner=target.value;refresh();};include.onchange=()=>{preferences.includeAccess=include.checked;refresh();};
    select.onclick=()=>{for(const {row} of bindings){const m=missing(row);if(m.tools.length||m.access)preferences.selected.add(row.name);}refresh();};
    clear.onclick=()=>{preferences.selected.clear();refresh();};
    stage.onclick=()=>{
      if(state.applying||state.historyBusy)return;
      for(const {row} of bindings)if(preferences.selected.has(row.name)){
        const available=missing(row);for(const item of available.tools)state.pending.set(pendingKey(item),{item,expected:item.expected,value:true,origin:{area:"equipment"}});
        if(available.access)stageAccess(row,true);
      }
      renderFields();refreshApplyButton();const fresh=document.querySelector(".equipment-extra-inventory");if(fresh)fresh.open=true;
    };
    panel.addEventListener("change",refresh);panel.addEventListener("toolsetchange",refresh);refresh();
  }
  const grid=add(panel,"div");
  for(const [who,title] of [["lucia","Lucia"],["jason","Jason"]]){
    const card=add(grid,"section");
    add(card,"h4",title);
    const controls=grants[who]||{};
    const actions=add(card,"div");actions.className="extra-tool-actions";
    const refill=add(actions,"button","Add missing lures");refill.type="button";refill.className="secondary";
    const other=add(actions,"button","Add other missing tools");other.type="button";other.className="secondary";
    const entries=add(card,"dl");
    const {tools,carried}=inventory[who];
    const sync=[];
    const groupOf=item=>item.objectiveTool?"objective":item.recordName.endsWith(" lure")?"lures":"other";
    const missing=group=>Object.values(controls).filter(item=>!item.catalogueOnly&&groupOf(item)===group&&!state.pending.has(pendingKey(item)));
    let objectiveButton,objectiveSummary;
    function update(){
      const a=missing("lures").length,b=missing("other").length,c=missing("objective").length;
      refill.textContent="Add missing lures · "+a;other.textContent="Add other missing tools · "+b;
      refill.disabled=!a;other.disabled=!b;
      if(objectiveButton){objectiveButton.textContent="Add missing objective tools · "+c;objectiveButton.disabled=!c;objectiveSummary.textContent="Objective tools · "+c+" missing to add";}
    }
    function stage(group){
      for(const item of missing(group))state.pending.set(pendingKey(item),{item,expected:item.expected,value:true,origin:{area:"equipment"}});
      sync.forEach(fn=>fn());update();panel.dispatchEvent(new Event("toolsetchange"));refreshApplyButton();
    }
    refill.onclick=()=>stage("lures");other.onclick=()=>stage("other");
    function renderTool(entries,name,count){
      const label=add(entries,"dt");
      const animals=state.domains.find(domain=>domain.id==="animals");
      if(name.endsWith(" lure")&&animals?.subnav?.some(tab=>tab.id==="fishing")){
        const action=add(label,"button",name);
        action.type="button";
        action.className="equipment-lure-link";
        action.title="Edit fish caught by this lure";
        action.setAttribute("aria-label",`Edit catches with ${name} · ${title} inventory`);
        action.onclick=()=>selectDomain(animals,"fishing",name);
      }else label.textContent=name;
      const status=add(entries,"dd",inventoryPresence(count));status.className="extra-tool-status";
      if(name==="Special freshwater lure"){
        add(status,"small","Candy Cane Lure · catalogue-based; unverified in-game");
      }
      const item=controls[name];
      if(item){
        const line=add(status,"label");line.className="extra-tool-control";
        const input=inputFor(item);input.setAttribute("aria-label",`Add ${name} · ${title}`);
        line.append(input);const text=add(line,"span","Add");bindPendingInput(input,item);
        const refresh=()=>{const pending=state.pending.has(pendingKey(item));input.checked=pending;text.textContent=pending?"Pending add":"Add";update();};
        sync.push(refresh);input.addEventListener("change",refresh);refresh();
      }
      if(grants[who]&&count==null)add(status,"small","Inventory layout unverified");
    }
    for(const [name,count] of Object.entries(tools))renderTool(entries,name,count);
    if(physical[who]){
      const objectives=add(card,"details");objectives.className="extra-objective-tools";
      objectiveSummary=add(objectives,"summary","Objective tools");
      objectives.open=open||Object.values(controls).some(item=>item.objectiveTool&&state.pending.has(pendingKey(item)));
      objectiveButton=add(objectives,"button","Add missing objective tools");objectiveButton.type="button";objectiveButton.className="secondary";objectiveButton.onclick=()=>stage("objective");
      const objectiveRows=add(objectives,"dl");
      for(const [name,count] of Object.entries(physical[who]))renderTool(objectiveRows,name,count);
    }
    update();
    add(entries,"dt","Carried bag");
    const bag=add(entries,"dd",carried.status);
    if(carried.contents===null)add(bag,"p","Contents could not be verified");
    else if(carried.contents?.length){
      add(bag,"ul").append(...carried.contents.map(item=>{
        const row=document.createElement("li");
        row.textContent=item.quantity+" × "+item.name;
        return row;
      }));
    }else if(carried.contents)add(bag,"p","No saved contents");
  }
}

function equipmentActions(list,body,fields){
  const bar=document.createElement("div");
  bar.className="checklist-tools equipment-tools";
  const entries=fields.map((f,i)=>({
    row:body.children[i],name:f.label,
    acquired:f.values.find(v=>v.label==="Acquired")?.value,
    tick:body.children[i].querySelector('input[type="checkbox"]')
  }));
  function button(label,fn){
    const btn=document.createElement("button");
    btn.type="button";btn.className="secondary";btn.textContent=label;
    btn.onclick=fn;bar.append(btn);return btn;
  }
  const tally=document.createElement("output");
  tally.className="equipment-tally";
  bar.append(tally);
  const filters=[];
  let filter=state.equipmentFilter||"all";
  if(filter!=="all" && !entries.some(entry=>equipmentFilterMatch(filter,entry.acquired)))
    filter=state.equipmentFilter="all";
  for(const [key,label] of [["all","All"],["missing","Missing"],["acquired","Acquired"]]){
    const test=e=>equipmentFilterMatch(key,e.acquired);
    const n=entries.filter(test).length;
    const btn=button(label+" · "+n,()=>{
      filter=state.equipmentFilter=key;
      for(const b of filters)b.setAttribute("aria-pressed",String(btn===b));
      for(const e of entries)e.row.hidden=!test(e);
      refresh();
    });
    btn.disabled=!n;
    btn.setAttribute("aria-pressed",String(filter===key));
    filters.push(btn);
  }
  const stored=(state.menu||[]).flatMap(f=>f.values||[]).find(v=>v.equipmentStoredCount);
  const complete=entries.length===12 && entries.every(e=>typeof e.acquired==="boolean" && e.tick);
  const countInput=()=>stored && [...list.querySelectorAll("input[data-path]")].find(el=>el.dataset.path===stored.path);
  function stageCount(total){
    const input=countInput();
    if(!input || input.disabled)return;
    input.value=String(total);
    input.dispatchEvent(new Event("input",{bubbles:true}));
    input.dispatchEvent(new Event("change",{bubbles:true}));
  }
  const sync=button("Match stored count",()=>{
    if(!complete)return;
    stageCount(entries.filter(e=>e.tick.checked).length);
    refresh();
  });
  sync.title="Use all 12 checkboxes, including rows hidden by the Missing or Acquired filter";
  renderEquipmentBulk(bar,()=>filter,fields,countInput,stageCount);
  function refresh(){
    const input=countInput();
    const selected=entries.filter(e=>e.tick?.checked).length;
    const saved=entries.filter(e=>e.acquired===true).length;
    sync.hidden=!complete || !input;
    sync.disabled=!input || input.disabled || input.value===String(selected);
    tally.textContent=complete ? "Saved "+saved+"/12  ·  Selected "+selected+"/12"+(input?"  ·  Stored count "+(input.value||"—"):"") : "Showing "+entries.length+" items · All 12 flags required to match the count";
    tally.classList.toggle("differs",complete && !!input && !sync.disabled);
    bar.style.setProperty("--acquired",saved);
    bar.style.setProperty("--selected",selected);
    bar.classList.toggle("complete-list",complete);
  }
  body.addEventListener("change",refresh);
  if(stored)queueMicrotask(()=>{
    countInput()?.addEventListener("input",refresh);
    countInput()?.addEventListener("change",refresh);
    refresh();
  });
  for(const entry of entries) entry.row.hidden=!equipmentFilterMatch(filter,entry.acquired);
  refresh();
  list.append(bar);
}

function weaponReason(reason){
  if(reason==="No verified inventory recipe")return "Adding this weapon is unverified";
  if(reason==="Missing base item recipe")return "The base weapon needs a verified inventory entry";
  if(reason?.endsWith(" has no supported owned inventory slot for this variant."))
    return reason.split(" has no supported")[0]+" needs an owned slot for this variant";
  return reason;
}

function drawBulkSkips(add,reasons,planRows){
  reasons.replaceChildren();
  const grouped=new Map();
  for(const row of planRows){
    if(!row.reason)continue;
    if(!grouped.has(row.reason))grouped.set(row.reason,[]);
    grouped.get(row.reason).push(row);
  }
  for(const [reason,items] of grouped){
    const group=add(reasons,"details");
    const heading=add(group,"summary");
    add(heading,"strong",String(items.length));
    add(heading,"span",reason);
    const list=add(group,"ul");
    for(const row of items)add(list,"li",[row.name,row.owner,row.tab].filter(Boolean).join(" · "));
  }
}

const vehicleBulkTabs=new Set(["cars","bikes","watercraft","aircraft","service","standouts"]);
const vehicleDiscoveryModes=new Set(["vehicle_discovery","standout_discovery"]);

function planVehicleBulk(rows, operation, pending) {
  const planned=new Set();
  const allowances=new Map();
  for(const {row} of rows){
    if(!row.discoveryLimit) continue;
    const {group,room}=row.discoveryLimit;
    allowances.set(group,Math.min(allowances.get(group)??room,room));
  }
  // Use the writer's discovery routes to account for drafts even outside this view.
  for(const change of pending.values()){
    const group=change.item.discoveryGroup;
    if(change.item.mode==="vehicle_discovery" && allowances.has(group))
      allowances.set(group,allowances.get(group)-1);
  }
  return rows.map(({row,tab})=>{
    const result={name:row.label,tab};
    if(operation==="kit_collected" || operation==="vinyl"){
      const item=row.values.find(v=>v.mode===operation && !v.readOnly);
      if(!item?.path || typeof item.value!=="boolean") return {...result,reason:"No verified flag in this save"};
      const key=pendingKey(item);
      if(pending.has(key)) return {...result,reason:"Already pending"};
      if(item.value) return {...result,reason:"Already unlocked"};
      if(planned.has(key)) return {...result,reason:"Same saved flag already included"};
      planned.add(key);
      return {...result,key,change:{item:{...item,recordName:row.label},expected:item.expected??item.value,
        value:true,description:operation==="vinyl"?"Unlock vinyl":"Mark kit collected"}};
    }
    const discovery=row.values.find(v=>v.label==="Discovered");
    const driven=row.values.find(v=>v.label==="Driven" && v.mode==="memory_flag" && !v.readOnly);
    const markDriven=operation==="driven";
    const skip=reason=>({...result,reason});
    if([discovery,driven].filter(v=>v?.path).some(item=>pending.has(pendingKey(item))))
      return skip("Another discovery or driven change is already pending");
    if(markDriven ? driven?.value===true : discovery?.value===true)
      return skip(markDriven ? "Already marked driven" : "Already discovered");
    const item=markDriven ? (driven || (row.discoverDriven && discovery)) : discovery;
    if(!item?.path || item.readOnly || (!vehicleDiscoveryModes.has(item.mode) && !(markDriven&&item.mode==="memory_flag")))
      return skip(row.discoveryBlock||(markDriven ? "No supported driven edit in this save" : "No supported discovery edit in this save"));
    const key=pendingKey(item);
    if(planned.has(key)) return skip("Same saved record is already included");
    if(item.mode==="vehicle_discovery"){
      if(row.discoveryBlock) return skip(row.discoveryBlock);
      if(row.discoveryLimit){
        const group=row.discoveryLimit.group;
        if(allowances.get(group)<=0) return skip(row.discoveryLimit.reason||"Linked category counter has reached its verified limit");
        allowances.set(group,allowances.get(group)-1);
      }
    }
    planned.add(key);
    const drivePath=markDriven && !driven ? row.discoverDriven.path : undefined;
    const description=row.discoveryRefill
      ? (drivePath?"Restore entry and mark driven":"Restore missing entry")+" · totals stay unchanged"
      : drivePath ? "Discover and mark driven" : markDriven ? "Mark driven" : "Discover";
    return {...result,key,change:{item:{...item,recordName:row.label},value:true,
      expected:item.expected,drivePath,description}};
  });
}

function renderVehicleBulk(list) {
  const vinyl=state.selectedSubnav==="vinyls";
  const extras=state.selectedSubnav==="standouts" && OTHER_VEHICLE_KITS.some(g=>g.id===state.selectedTertiary);
  const title=vinyl?"Unlock vinyls":extras?"Collect kits":"Bulk vehicle progress";
  const button=document.createElement("button");
  button.type="button";
  button.className="secondary vehicle-bulk-open";
  button.textContent=title;
  button.setAttribute("aria-haspopup","dialog");
  list.append(button);
  button.onclick=()=>{
    const current={id:state.selectedSubnav,section:state.selectedSection};
    const matches=[...list.querySelectorAll(".checklist-tools")].find(b=>b.vehicleMatches)?.vehicleMatches;
    const choice=state.selectedTertiary||"";
    const query=state.query||"";
    const family=state.vehicleFamily||"";
    const revision=state.revision;
    const tabs=(state.domains.find(d=>d.id==="vehicles")?.subnav||[]).filter(tab=>vinyl||extras?tab.id===current.id:vehicleBulkTabs.has(tab.id));
    const allReads=new Map();
    const controller=new AbortController();
    state.vehicleSelection ??= new Set();
    function add(parent,tag,text="",className=""){
      const el=document.createElement(tag);
      el.textContent=text;
      if(className) el.className=className;
      parent.append(el);
      return el;
    }
    const dialog=add(document.body,"dialog","","vehicle-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    const help=add(dialog,"p","","muted");
    const controls=add(dialog,"div","","vehicle-bulk-controls");
    const operation=add(add(controls,"label","Action "),"select");
    if(vinyl) add(operation,"option","Unlock vinyls").value="vinyl";
    else {
      if(!extras){
        add(operation,"option","Discover vehicles").value="discover";
        add(operation,"option","Mark vehicles driven").value="driven";
      }
      if(current.id==="standouts") add(operation,"option","Mark kits collected").value="kit_collected";
    }
    const scope=add(add(controls,"label","Scope "),"select");
    add(scope,"option","Current category and filters").value="current";
    const allOption=add(scope,"option","");
    allOption.value="all";
    add(scope,"option",vinyl?"Pick vinyls":extras?"Pick kits":"Pick vehicles").value="selected";
    const manual=add(dialog,"section","","vehicle-bulk-selection");
    const search=add(add(manual,"label","Search by name or category "),"input");
    search.type="search";
    const choices=add(manual,"div","","vehicle-bulk-choices");
    const count=add(dialog,"p","","vehicle-bulk-count");
    count.setAttribute("aria-live","polite");
    const reasons=add(dialog,"div","","vehicle-skip-summary bulk-skip-summary");
    const review=add(dialog,"details","","vehicle-bulk-details");
    add(review,"summary","Review changes and skips");
    const lines=add(review,"ul");
    const actions=add(dialog,"div","","vehicle-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{controller.abort();dialog.remove();if(button.isConnected)button.focus();};
    let rows=[], generation=0, planning=false;
    const identity=({row,tabId})=>tabId+"/"+row.vehicleKey;
    async function read(tab, filter="", category="", family=""){
      const fields=[];
      let total;
      do {
        const args=new URLSearchParams({section:tab.section, domain:"vehicles", subnav:tab.id,
          q:filter, choice:category, vehicleFamily:family, offset:fields.length, limit:500});
        const payload=await api("/api/fields?"+args,{signal:controller.signal});
        if(!Array.isArray(payload.fields) || payload.fields.some(row=>!Array.isArray(row.values)) ||
            (!payload.fields.length && fields.length<payload.total))
          throw Error("The vehicle catalog could not be loaded.");
        fields.push(...payload.fields);
        total=payload.total;
      } while(fields.length<total);
      return fields.map(row=>({row:vinyl||extras?{...row,vehicleKey:row.values.find(v=>v.path)?.path||row.label}:row,
        tab:tab.title||tab.id,tabId:tab.id})).filter(entry=>entry.row.vehicleKey);
    }
    function readAll(){
      return Promise.all(tabs.filter(tab=>operation.value!=="kit_collected"||tab.id==="standouts").map(tab=>{
        if(!allReads.has(tab.id)) {
          allReads.set(tab.id,read(tab,"",extras?choice:"").catch(error=>{allReads.delete(tab.id);throw error;}));
        }
        return allReads.get(tab.id);
      })).then(groups=>groups.flat());
    }
    function plan(){
      const candidates=scope.value==="selected"?rows.filter(row=>state.vehicleSelection.has(identity(row))):rows;
      return planVehicleBulk(candidates,operation.value,state.pending).map((out,i)=>{
        if(out.change) out.change.origin={area:"vehicles",tab:candidates[i].tabId,
          choice:extras||scope.value==="current"?choice:"",query:scope.value==="current"?query:""};
        return out;
      });
    }
    function preview(){
      if(planning) return;
      const planRows=plan();
      const ready=planRows.filter(row=>row.change).length;
      const selected=scope.value==="selected" ? planRows.length+" selected · " : "";
      count.textContent=selected+ready+" to change · "+(planRows.length-ready)+" skipped";
      stage.disabled=!ready;
      drawBulkSkips(add,reasons,planRows);
      lines.replaceChildren();
      for(const row of planRows)
        add(lines,"li",row.name+" · "+row.tab+" — "+(row.reason||row.change.description),row.reason?"muted":"");
    }
    function showChoices(){
      const q=search.value.trim().toLowerCase();
      choices.replaceChildren();
      const found=rows.filter(({row,tab})=>[row.label,row.description,row.baseFamily?.name,tab].join(" ").toLowerCase().includes(q));
      for(const row of found){
        const label=add(choices,"label","","vehicle-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        const id=identity(row);
        tick.checked=state.vehicleSelection.has(id);
        add(label,"span",row.row.label+" · "+row.tab+(row.row.baseFamily?" · "+row.row.baseFamily.name:""));
        tick.onchange=()=>{
          if(tick.checked) state.vehicleSelection.add(id);
          else state.vehicleSelection.delete(id);
          preview();
        };
      }
      if(!found.length) add(choices,"p","No vehicles match this search.","muted");
    }
    let currentRead;
    async function load(){
      const request=++generation;
      const kits=operation.value==="kit_collected";
      allOption.textContent=vinyl?"All vinyls":extras?"All kits in this group":kits?"All standouts":"All 6 vehicle lists";
      help.textContent=vinyl?"Experimental. Unlock flags leave fitted liveries unchanged. Check the vehicle shop in game.":
        kits?"Only the kit collection flag changes. Discovery, garage ownership and totals stay unchanged.":
        "Base discovery updates linked counters. Standout discovery adds compendium flags only. Garage ownership, kits and driving history remain separate.";
      planning=true;
      stage.disabled=true;
      manual.hidden=scope.value!=="selected";
      count.textContent="Loading vehicle records…";
      reasons.replaceChildren();
      lines.replaceChildren();
      choices.replaceChildren();
      try{
        const data=scope.value==="current"
          ? await (currentRead ??= read(tabs.find(tab=>tab.id===current.id)||current,query,choice,family)
              .catch(error=>{currentRead=null;throw error;}))
          : await readAll();
        if(controller.signal.aborted || request!==generation) return;
        rows=scope.value==="current" && matches ? data.filter(({row})=>matches(row)) : data;
        planning=false;
        if(scope.value==="selected") showChoices();
        preview();
      }catch(error){
        if(!controller.signal.aborted && request===generation) count.textContent=error.message;
      }
    }
    scope.onchange=load;
    operation.onchange=load;
    search.oninput=showChoices;
    stage.onclick=()=>{
      if(planning||state.revision!==revision||state.applying||state.historyBusy) {
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change)) state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".vehicle-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

const weaponBulkTabs=new Set(["guns","melee","explosives","variants"]);

function renderVariantAwardHistory(cell,row,owner){
  const history=row.variantAwards[owner.toLowerCase()];
  if(!history)return;
  const panel=document.createElement("div");
  panel.className="variant-award-history";
  const status=document.createElement("small");
  status.textContent=history.count==null?"Award history · Unknown":history.count?`Award history · Count ${history.count}`:"Award history · No entry";
  if(history.count)status.className="good";
  panel.append(status);
  if(history.control){
    const item={...history.control,recordName:`${row.label} · ${owner}`};
    const label=document.createElement("label");
    const input=inputFor(item);
    input.setAttribute("aria-label",`${row.label} · ${owner} · Record award history`);
    label.append(input,"Record history");
    panel.append(label);
    cell.append(panel);
    bindPendingInput(input,item);
    const owned=row.values.find(v=>v.label===owner&&v.mode==="variant_owner");
    const sync=()=>{
      const conflict=owned&&state.pending.has(pendingKey(owned));
      input.disabled=Boolean(conflict&&!state.pending.has(pendingKey(item)));
      label.title=conflict?"Apply or clear the pending ownership edit separately.":"Record the missing independent award history for this owned variant.";
      if(conflict)status.textContent="Ownership edit pending";
      else status.textContent=state.pending.has(pendingKey(item))?"Award history · Pending addition":"Award history · No entry";
    };
    input.addEventListener("change",sync);
    cell.querySelector('input[data-mode="variant_owner"]')?.addEventListener("change",()=>queueMicrotask(sync));
    sync();
  }else{
    if(!history.count&&history.reason){
      const reason=document.createElement("small");
      reason.className="muted";
      reason.textContent=history.reason;
      panel.append(reason);
    }
    cell.append(panel);
  }
}

function renderWeaponShopOffers(parent){
  if(state.selectedDomain!=="weapons"||state.selectedSubnav!=="guns"||!state.weaponShopOffers?.length)return 0;
  const query=(state.query||"").trim().toLowerCase();
  const data=state.weaponShopOffers.filter(r=>!query||("weapon shop offers "+r.label+" "+r.targets.map(t=>t.kind).join(" ")).toLowerCase().includes(query));
  if(!data.length)return 0;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const panel=add(parent,"details","","phone-panel weapon-shop-offers");
  add(panel,"summary","Weapon shop availability · "+data.length+" weapon offers");
  panel.open=!!query||data.some(r=>r.targets.some(t=>t.control&&(state.pending.has(pendingKey({...t.control,mode:"catalog_unlock"}))||state.reviewTarget?.path===t.control.path)));
  add(panel,"p","Unlock saved base weapons, standard kits and ammunition offers. Absent records are skipped. Ownership, ammunition quantities, fitted parts, award history and story progression are separate.","muted");
  const bulk=add(panel,"button","Unlock all shown offers","secondary");bulk.type="button";
  const count=add(panel,"span","","muted offer-count");count.setAttribute("aria-live","polite");
  const body=add(panel,"div","","weapon-offer-grid"),entries=[];
  function stage(item,on){
    const key=pendingKey(item);
    if(on)state.pending.set(key,{item,expected:item.value,value:item.target,description:"Unlock weapon shop offer · "+item.label,origin:{area:"weapons",tab:"guns"}});
    else state.pending.delete(key);
  }
  const blocked=item=>[...state.pending.values()].some(p=>p.item.mode!==item.mode&&p.item.section===item.section&&p.item.path===item.path);
  function update(){
    let pending=0,remaining=0;
    for(const entry of entries){
      let missing=0;
      for(const {item,input,status} of entry.controls){
        input.checked=state.pending.has(pendingKey(item));input.disabled=blocked(item);
        status.textContent=input.checked?" Unlock pending":input.disabled?" Other pending edit":" Locked";
        if(input.checked)pending++;else if(!input.disabled){remaining++;missing++;}
      }
      entry.button.disabled=!missing;entry.button.textContent="Unlock saved offers · "+missing;
    }
    count.textContent=" "+remaining+" missing saved offers · "+pending+" pending";bulk.disabled=!remaining;refreshApplyButton();
  }
  function stageMissing(entries){for(const entry of entries)for(const {item,input} of entry.controls)if(!input.checked&&!input.disabled)stage(item,true);update();}
  for(const row of data){
    const section=add(body,"section","","weapon-offer-card");add(section,"h4",row.label);
    const controls=[];
    for(const target of row.targets){
      const line=add(section,"div","","weapon-offer-line");add(line,"span",target.kind);
      if(target.control){
        const item={...target.control,mode:"catalog_unlock",type:"integer",label:row.label+" · "+target.kind,recordName:row.label};
        const label=add(line,"label"),input=add(label,"input");input.type="checkbox";input.setAttribute("aria-label","Unlock offer · "+item.label);
        const status=add(label,"span","","muted");controls.push({item,input,status});input.onchange=()=>{stage(item,input.checked);update();};
      }else add(line,"span",target.state==="Absent"?"Absent in this save":target.state,target.state==="Available"?"good":"muted");
    }
    const button=add(section,"button","Unlock saved offers","secondary");button.type="button";const entry={controls,button};entries.push(entry);button.setAttribute("aria-label","Unlock saved offers · "+row.label);button.onclick=()=>stageMissing([entry]);
  }
  bulk.onclick=()=>stageMissing(entries);update();return data.length;
}

function renderWeaponCoupons(parent){
  if(state.selectedDomain!=="weapons"||state.selectedSubnav!=="guns"||!state.weaponCoupons)return 0;
  const data=state.weaponCoupons;
  const query=(state.query||"").trim().toLowerCase();
  if(query&&!data.rows.some(r=>("Jason gun shop tutorial coupons "+r.name).toLowerCase().includes(query)))return 0;
  const add=(parent,tag,text,cls)=>{const el=document.createElement(tag);if(text!=null)el.textContent=text;if(cls)el.className=cls;parent.append(el);return el;};
  const panel=add(parent,"details",null,"phone-panel weapon-coupons");
  panel.open=!!query||data.rows.some(r=>r.control&&state.pending.has(pendingKey(r.control)));
  add(panel,"summary",`Jason · Gun shop tutorial coupons · ${data.rows.filter(r=>r.state==="Present").length} / 2 present`);
  add(panel,"p","Adds missing physical coupon rows only. Award history, weapon ownership, statistics and tutorial progress remain separate. Discount redemption and tutorial replay are unverified.","muted");
  const bulk=add(panel,"button","Restore missing pair","secondary");bulk.type="button";
  const table=add(add(panel,"div",null,"phone-table-wrap"),"table",null,"phone-table");
  const head=add(add(table,"thead"),"tr");for(const name of ["Coupon","Saved inventory","Action"])add(head,"th",name).scope="col";
  const body=add(table,"tbody"),controls=[];
  for(const row of data.rows){
    const tr=add(body,"tr"),label=add(tr,"th",row.name);label.scope="row";
    if(row.inferred)add(label,"small","Catalogue-based layout · unverified in-game","muted coupon-note");
    add(tr,"td",row.state,row.state==="Present"?"good":"muted");
    const action=add(tr,"td");
    if(row.control){
      const item=row.control,wrap=add(action,"label"),input=inputFor(item);
      input.setAttribute("aria-label",item.label+" · Jason");wrap.append(input);
      const status=add(wrap,"span","Add");bindPendingInput(input,item);
      controls.push({item,input,status});input.addEventListener("change",update);
    }else if(row.reason)add(action,"small",row.reason,"muted");
  }
  function update(){
    for(const {item,input,status} of controls){input.checked=state.pending.has(pendingKey(item));status.textContent=input.checked?"Pending add":"Add";}
    const available=controls.filter(c=>!c.input.checked).length;
    bulk.textContent="Restore missing pair · "+available;
    bulk.disabled=!available||data.rows.some(r=>r.state==="Unknown");
  }
  bulk.onclick=()=>{
    for(const {item} of controls)if(!state.pending.has(pendingKey(item)))state.pending.set(pendingKey(item),{item,expected:item.expected,value:true,origin:{area:"weapons",tab:"guns"}});
    update();refreshApplyButton();
  };
  update();return data.rows.length;
}

function renderWeaponShops(list){
  if(!state.weaponShops?.length)return;
  const label=document.createElement("label");
  label.className="variant-shop-filter";
  label.textContent="Variant shop";
  const select=document.createElement("select");
  select.id="weaponShopSelect";
  select.setAttribute("aria-label","Variant shop");
  select.append(new Option("All variants",""),new Option(`All shop variants · ${state.weaponShops.reduce((n,r)=>n+r.count,0)}`,"__shops__"));
  for(const shop of state.weaponShops)select.append(new Option(`${shop.name} · ${shop.count}`,shop.name));
  select.value=state.weaponShop||"";
  select.onchange=()=>{state.weaponShop=select.value;state.editGroup=select.value?"All":null;state.offset=0;loadFields();};
  label.append(select);list.append(label);
}

function weaponBulkApplies(operation,tabId) {
  return operation==="base" ? tabId!=="variants" : !["variants","kit_collected","variant_award_history"].includes(operation) || tabId==="variants";
}

function planWeaponBulk(rows, operation, owners, pending) {
  const targets=new Set();
  return rows.flatMap(({row,tab,tabId})=>{
    const variants=tabId==="variants";
    if(!weaponBulkApplies(operation,tabId)) return [];
    return (["discover","kit_collected"].includes(operation)?[""]:owners).map(owner=>{
      const result={name:row.label,tab,owner};
      const skip=reason=>({...result,reason:weaponReason(reason)});
      if(operation==="variant_award_history"){
        const history=row.variantAwards?.[owner.toLowerCase()];
        const item=history?.control;
        const owned=row.values.find(v=>v.label===owner&&v.mode==="variant_owner");
        if(owned&&pending.has(pendingKey(owned)))return skip("Ownership edit pending");
        if(!item)return skip(history?.count?`Already recorded · Count ${history.count}`:history?.reason||"Award history unavailable");
        const key=pendingKey(item);
        if(pending.has(key))return skip("Already has a pending change");
        if(targets.has(key))return skip("Same saved record is already included");
        targets.add(key);
        const description="Record missing independent award history";
        return {...result,key,description,change:{item:{...item,recordName:`${row.label} · ${owner}`},value:true,
          expected:item.expected,description,origin:{area:"weapons",tab:tabId}}};
      }
      if(operation==="kit_collected"){
        const item=row.values.find(v=>v.mode==="kit_collected"&&!v.readOnly);
        if(!item?.path||typeof item.value!=="boolean")return skip("No verified kit flag in this save");
        const key=pendingKey(item);
        if(pending.has(key))return skip("Already has a pending change");
        if(item.value)return skip("Already collected");
        if(targets.has(key))return skip("Same saved record is already included");
        targets.add(key);
        const description="Mark kit collected";
        return {...result,key,description,change:{item:{...item,recordName:row.label},value:true,
          expected:item.expected??item.value,description,origin:{area:"weapons",tab:tabId}}};
      }
      const field=row.values.find(v=>v.label===(owner||"Discovered"));
      if(!field) return skip("No verified record in this save");
      const item=!owner||variants?field:field.grant;
      if(item?.path && pending.has(pendingKey(item))) return skip("Already has a pending change");
      if(owner ? field.value===true||field.inventoryCount>0 : field.value===true||field.value==="Yes")
        return skip(owner?"Already owned":"Already discovered");
      if(!item?.path||item.readOnly||
          item.mode!==(owner?(variants?"variant_owner":"base_weapon_grant"):"weapon_discovery"))
        return skip(item?.reason||field.hint||"No verified edit for this record");
      const key=pendingKey(item);
      if(targets.has(key)) return skip("Same saved record is already included");
      targets.add(key);
      const description=owner
        ? [variants?"Give variant":"Give base weapon",item.hint,item.hasAwardRecipe?"Includes verified award handling":""].filter(Boolean).join(" · ")
        : "Add to weapon compendium";
      return {...result,key,description,change:{item:{...item,recordName:row.label},value:true,
        expected:item.expected,description,origin:{area:"weapons",tab:tabId}}};
    });
  });
}

function renderMissionLoadouts(list){
  const loadouts=state.missionLoadouts||[];
  if(!loadouts.length)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const open=add(list,"button","Mission loadouts","secondary mission-loadout-open");open.type="button";open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const revision=state.revision;
    const dialog=add(document.body,"dialog","","mission-loadout-dialog");dialog.setAttribute("aria-label","Mission loadouts");
    add(dialog,"h2","Mission loadouts");
    add(dialog,"p","Choose mission equipment references, then the missing base weapons to give to the named character. Mission ammo, special configurations and temporary flags are reference information.","muted");
    const layout=add(dialog,"div","","mission-loadout-layout");
    const picker=add(layout,"section","","mission-loadout-pane");
    const filter=add(picker,"div","","mission-loadout-filters");
    const search=add(filter,"input");search.type="search";search.setAttribute("aria-label","Find mission loadout");search.placeholder="Find mission, equipment, or preset";
    const owner=add(filter,"select");owner.setAttribute("aria-label","Loadout character");
    for(const text of ["Both characters","Lucia","Jason"])owner.add(new Option(text,text));
    const showLabel=add(filter,"label","","mission-loadout-selected");
    const showSelected=add(showLabel,"input");showSelected.type="checkbox";showLabel.append("Show selected loadouts");
    const selection=add(picker,"div","","mission-loadout-choices");
    const chosen=new Set(),picked=new Set();
    const right=add(layout,"section","","mission-loadout-pane mission-loadout-gear");
    const tools=add(right,"div","","mission-loadout-tools");
    const all=add(tools,"button","Select eligible missing","secondary");all.type="button";
    const clear=add(tools,"button","Clear weapon selection","secondary");clear.type="button";
    const status=add(tools,"span","","muted");status.setAttribute("aria-live","polite");
    const gear=add(right,"div","","mission-loadout-records");
    const foot=add(dialog,"footer","","mission-loadout-tools");
    const close=add(foot,"button","Cancel","secondary");close.type="button";close.onclick=()=>dialog.close();
    const stage=add(foot,"button","Add to changes");stage.type="button";
    dialog.addEventListener("close",()=>{dialog.remove();open.focus();});
    function selectedGear(){
      const unique=new Map();
      for(const row of loadouts.filter(row=>chosen.has(row.id))){
        for(const item of row.gear){
          const key=row.owner+"/"+item.id;
          const merged=unique.get(key)||{...item,key,owner:row.owner,sources:[]};
          merged.sources.push({mission:row.mission,name:row.name,ammo:item.ammo,flags:item.flags});
          unique.set(key,merged);
        }
      }
      return [...unique.values()];
    }
    const eligible=row=>row.control?.path&&!state.pending.has(pendingKey(row.control));
    function drawSelection(){
      selection.replaceChildren();
      const words=search.value.trim().toLowerCase().split(/\s+/);
      for(const row of loadouts.filter(r=>showSelected.checked?chosen.has(r.id):(owner.value==="Both characters"||r.owner===owner.value)&&words.every(w=>[r.mission,r.name,r.owner,...r.gear.map(g=>g.name)].join(" ").toLowerCase().includes(w)))){
        const label=add(selection,"label","","mission-loadout-choice");
        const tick=add(label,"input");tick.type="checkbox";tick.checked=chosen.has(row.id);
        tick.setAttribute("aria-label",[row.mission,row.owner,row.name].join(" · "));
        const details=add(label,"span");add(details,"strong",row.mission);add(details,"small",row.owner+" · "+row.name+" · "+row.gear.length+" items","muted");
        tick.onchange=()=>{if(tick.checked)chosen.add(row.id);else chosen.delete(row.id);drawGear();if(showSelected.checked)drawSelection();};
      }
      if(!selection.childElementCount)add(selection,"p","No matching loadouts.","muted");
    }
    function updateStatus(){
      const rows=selectedGear(),ready=rows.filter(eligible);
      const count=ready.filter(r=>picked.has(r.key)).length;
      status.textContent=chosen.size+" loadouts · "+count+" weapons selected · "+(rows.length-ready.length)+" unavailable or already owned/pending";
      stage.disabled=!count;all.disabled=!ready.some(r=>!picked.has(r.key));clear.disabled=!count;
      stage.textContent="Add "+count+" to changes";
    }
    function drawGear(){
      const rows=selectedGear(),available=new Set(rows.filter(eligible).map(r=>r.key));
      for(const id of picked)if(!available.has(id))picked.delete(id);
      gear.replaceChildren();
      if(!rows.length)add(gear,"p","Choose one or more mission loadouts to review their equipment.","muted");
      for(const row of rows){
        const line=add(gear,"div","","mission-gear-row");
        const title=add(line,"label");
        const tick=add(title,"input");tick.type="checkbox";tick.disabled=!eligible(row);tick.checked=picked.has(row.key);
        tick.setAttribute("aria-label","Give "+row.name+" to "+row.owner);
        tick.onchange=()=>{if(tick.checked)picked.add(row.key);else picked.delete(row.key);updateStatus();};
        add(title,"strong",row.owner+" · "+row.name);
        const reason=row.control?.path&&state.pending.has(pendingKey(row.control))?"Already pending":row.reason||"Missing · Base weapon available";
        add(line,"small",reason+(!row.recipe?" · No verified grant recipe":""),eligible(row)?"good":"muted");
        const source=add(line,"details");source.open=row.sources.length===1;
        add(source,"summary",row.sources.length+" mission reference"+(row.sources.length===1?"":"s"));
        for(const ref of row.sources)add(source,"small",[ref.mission+" · "+ref.name,ref.ammo===null?"Ammo unspecified":"Mission ammo "+ref.ammo,...ref.flags].join(" · "),"muted");
      }
      updateStatus();
    }
    search.oninput=owner.onchange=drawSelection;
    showSelected.onchange=()=>{search.disabled=owner.disabled=showSelected.checked;drawSelection();};
    all.onclick=()=>{for(const r of selectedGear().filter(eligible))picked.add(r.key);drawGear();};
    clear.onclick=()=>{picked.clear();drawGear();};
    stage.onclick=()=>{
      if(state.revision!==revision||state.applying||state.historyBusy){status.textContent="The working save changed. Close this review and open it again.";return;}
      for(const r of selectedGear().filter(r=>eligible(r)&&picked.has(r.key))){
        const item={...r.control,recordName:r.name};
        state.pending.set(pendingKey(item),{item,value:true,expected:item.expected,description:"Give base weapon · Mission equipment reference",origin:{area:"weapons",tab:r.tab}});
      }
      dialog.close();renderFields();refreshApplyButton();
    };
    dialog.showModal();drawSelection();drawGear();
  };
}

function renderWeaponBulk(list) {
  const add=(parent,tag,label="",className="")=>{
    const el=document.createElement(tag);
    el.textContent=label;
    if(className) el.className=className;
    parent.append(el);
    return el;
  };
  const open=add(list,"button","Bulk weapon progress","secondary weapon-bulk-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const revision=state.revision;
    const tabs=(state.domains.find(d=>d.id==="weapons")?.subnav||[]).filter(t=>weaponBulkTabs.has(t.id));
    const current=tabs.find(t=>t.id===state.selectedSubnav);
    if(!current) return;
    const group=state.editGroup;
    const query=state.query||"";
    const shop=state.weaponShop||"";
    const matches=[...list.querySelectorAll(".checklist-tools")].find(el=>el.weaponMatches)?.weaponMatches||(()=>true);
    const abort=new AbortController();
    const reads=new Map();
    state.weaponSelection ??= new Set();
    const dialog=add(document.body,"dialog","","weapon-bulk-dialog");
    dialog.setAttribute("aria-label","Bulk weapon progress");
    add(dialog,"h2","Bulk weapon progress");
    const help=add(dialog,"p","Giving weapons and adding discoveries are separate. Existing weapon setups are kept.","muted");
    const controls=add(dialog,"div","","weapon-bulk-controls");
    function select(label, options, value){
      const wrap=add(controls,"label",label+" ");
      const el=add(wrap,"select");
      for(const [key,text] of options) add(el,"option",text).value=key;
      el.value=value;
      return el;
    }
    const operation=select("Action",[["base","Give base weapons"],["variants","Give variants"],
      ["give","Give weapons and variants"],["discover","Discover weapons"],["kit_collected","Mark kits collected"],
      ["variant_award_history","Record missing award history"]],current.id==="variants"?"variants":"base");
    const owner=select("Character",[["Lucia","Lucia"],["Jason","Jason"],["both","Both characters"]],"both");
    const scope=select("Scope",[["current","Current category and filter"],["all","All Weapons tabs"],
      ["selected","Pick weapons"]],"current");
    const manual=add(dialog,"section","","weapon-bulk-selection");
    const search=add(add(manual,"label","Find weapons to select "),"input");
    search.type="search";
    const pickerTools=add(manual,"div","","weapon-picker-tools");
    const selectMatching=add(pickerTools,"button","Select matching","secondary");
    const clearMatching=add(pickerTools,"button","Clear matching","secondary");
    selectMatching.type=clearMatching.type="button";
    const missingLabel=add(pickerTools,"label","","weapon-picker-missing");
    const missing=add(missingLabel,"input");
    missing.type="checkbox";
    missing.checked=true;
    const missingText=add(missingLabel,"span","Missing kits only");
    const selectedLabel=add(pickerTools,"label","","weapon-picker-missing");
    const showSelected=add(selectedLabel,"input");
    showSelected.type="checkbox";
    add(selectedLabel,"span","Show selected");
    const choices=add(manual,"div","","weapon-bulk-choices");
    const count=add(dialog,"p","","weapon-bulk-count");
    count.setAttribute("aria-live","polite");
    const reasons=add(dialog,"div","","weapon-skip-summary bulk-skip-summary");
    const detail=add(dialog,"details","","weapon-bulk-details");
    add(detail,"summary","Review changes and skips");
    const preview=add(detail,"ul");
    const actions=add(dialog,"div","","weapon-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{abort.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], generation=0, loading=true;
    const identity=({row,tabId})=>tabId+"/"+row.weaponKey;
    function plan(){
      return planWeaponBulk(scope.value==="selected"?rows.filter(row=>state.weaponSelection.has(identity(row))):rows,
        operation.value,owner.value==="both"?["Lucia","Jason"]:[owner.value],state.pending);
    }
    function draw(){
      const kits=operation.value==="kit_collected";
      const history=operation.value==="variant_award_history";
      owner.parentElement.hidden=operation.value==="discover"||kits;
      missingLabel.hidden=!kits&&!history;
      missingText.textContent=history?"Missing eligible history only":"Missing kits only";
      scope.options[1].textContent=kits||history?"All variants":"All Weapons tabs";
      help.textContent=kits?"Marking kits collected changes only the saved kit flags. Weapon discovery, ownership and setups are unchanged.":
        history?"Record independent award history only for an already-owned, verified base and variant pair. Existing award counts are kept.":
        "Giving weapons and adding discoveries are separate. Existing weapon setups are kept.";
      if(loading) return;
      const rows=plan();
      const ready=rows.filter(row=>row.change).length;
      const selected=scope.value==="selected"?(" · "+candidates().filter(row=>state.weaponSelection.has(identity(row))).length+" selected"):"";
      count.textContent=ready+" to change · "+(rows.length-ready)+" skipped"+selected;
      stage.disabled=!ready;
      drawBulkSkips(add,reasons,rows);
      preview.replaceChildren();
      for(const row of rows)
        add(preview,"li",[row.name,row.owner,row.tab].filter(Boolean).join(" · ")+" — "+(row.description||row.reason),
          row.reason?"muted":"");
    }
    const candidates=()=>rows.filter(row=>weaponBulkApplies(operation.value,row.tabId));
    const kitFlag=row=>row.values.find(v=>v.mode==="kit_collected"&&!v.readOnly);
    const eligibleHistory=row=>(owner.value==="both"?["lucia","jason"]:[owner.value.toLowerCase()])
      .some(who=>row.variantAwards?.[who]?.control);
    function matching(){
      if(showSelected.checked)return candidates().filter(row=>state.weaponSelection.has(identity(row)));
      const term=search.value.trim().toLowerCase();
      return candidates().filter(({row,tab})=>[row.label,row.description,row.variantShop,row.variantPrice,tab].join(" ").toLowerCase().includes(term)&&
        (operation.value!=="kit_collected"||!missing.checked||kitFlag(row)?.value===false)&&
        (operation.value!=="variant_award_history"||!missing.checked||eligibleHistory(row)));
    }
    function pickerStatus(){
      const found=matching();
      selectMatching.disabled=!found.some(row=>!state.weaponSelection.has(identity(row)));
      clearMatching.disabled=!found.some(row=>state.weaponSelection.has(identity(row)));
    }
    function drawChoices(){
      choices.replaceChildren();
      if(loading) return;
      const found=matching();
      for(const row of found){
        const choice=add(choices,"label","","weapon-bulk-pick");
        const tick=add(choice,"input");
        tick.type="checkbox";
        const id=identity(row);
        tick.checked=state.weaponSelection.has(id);
        const flag=kitFlag(row.row);
        const status=operation.value==="kit_collected" ? (flag?.value===true?" · Collected":flag?.value===false?" · Missing kit":" · Unknown kit") :
          operation.value==="variant_award_history"?(eligibleHistory(row.row)?" · Missing eligible history":" · No eligible history"):"";
        add(choice,"span",row.row.label+" · "+row.tab+status);
        tick.onchange=()=>{
          if(tick.checked) state.weaponSelection.add(id);
          else state.weaponSelection.delete(id);
          if(showSelected.checked)drawChoices();
          else{pickerStatus();draw();}
        };
      }
      if(!found.length) add(choices,"p","No weapons match this search.","muted");
      pickerStatus();
      draw();
    }
    function read(tab, filtered=false){
      const id=tab.id+(filtered?"/filtered":"");
      if(!reads.has(id)){
        reads.set(id,(async()=>{
          const rows=[];
          let total=0;
          do {
            const args=new URLSearchParams({section:tab.section,domain:"weapons",subnav:tab.id,
              q:filtered?query:"",weaponShop:filtered?shop:"",offset:rows.length,limit:500});
            const payload=await api("/api/fields?"+args,{signal:abort.signal});
            if(!Array.isArray(payload.fields) || payload.fields.some(row=>!Array.isArray(row.values)) ||
                (!payload.fields.length && rows.length<payload.total)) throw Error("The weapon catalog could not be loaded.");
            rows.push(...payload.fields);
            total=payload.total;
          } while(rows.length<total);
          return rows.filter(row=>row.weaponKey&&(!filtered||((!group||group==="All"||group===row.editGroup)&&matches(row))))
            .map(row=>({row,tab:tab.title,tabId:tab.id}));
        })().catch(error=>{reads.delete(id);throw error;}));
      }
      return reads.get(id);
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      manual.hidden=scope.value!=="selected";
      count.textContent="Loading weapon records…";
      selectMatching.disabled=clearMatching.disabled=true;
      reasons.replaceChildren();
      preview.replaceChildren();
      choices.replaceChildren();
      try{
        const result=scope.value==="current" ? await read(current,true) : (await Promise.all(tabs.map(tab=>read(tab)))).flat();
        if(abort.signal.aborted||request!==generation) return;
        rows=result;
        loading=false;
        if(!manual.hidden) drawChoices();
        draw();
      }catch(error){
        if(!abort.signal.aborted&&request===generation) count.textContent=error.message;
      }
    }
    scope.onchange=load;
    operation.onchange=()=>{
      if(!manual.hidden) drawChoices();
      draw();
    };
    owner.onchange=()=>{if(!manual.hidden)drawChoices();draw();};
    search.oninput=drawChoices;
    missing.onchange=drawChoices;
    showSelected.onchange=()=>{search.disabled=missing.disabled=showSelected.checked;drawChoices();};
    selectMatching.onclick=()=>{
      for(const row of matching())state.weaponSelection.add(identity(row));
      drawChoices();
    };
    clearMatching.onclick=()=>{
      for(const row of matching())state.weaponSelection.delete(identity(row));
      drawChoices();
    };
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change)) state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".weapon-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function planAnimalBulk(entries, operation, pending) {
  return entries.flatMap(({row,tab,tabId})=>{
    const result={name:row.label,tab};
    const sighting=row.values.find(v=>v.mode==="animal_discovery");
    const examined=row.values.find(v=>v.label==="Examined"&&v.mode==="memory_flag");
    const records=[...new Map([examined,...(row.animalVariants||[]).map(r=>r.control)].filter(Boolean).map(v=>[v.path,v])).values()];
    if(operation!=="discover"&&records.length){
      return records.map(source=>{
        const name=source.recordName||row.label;
        const result={name,tab};
        const key=pendingKey(source);
        if(pending.has(key))return {...result,reason:"Already has a pending edit"};
        if(source.value===true)return {...result,reason:"Already examined"};
        if(source.readOnly)return {...result,reason:"No verified edit for this saved record"};
        return {...result,key,change:{item:{...source,recordName:name,bulkAnimalExamined:true},value:true,
          expected:source.expected,description:"Mark as examined",origin:{area:"animals",tab:tabId}}};
      });
    }
    const source=operation==="examine"?null:sighting;
    if(sighting&&pending.has(pendingKey(sighting)))
      return {...result,reason:"Already has a pending edit"};
    if(operation==="examine"&&row.animalStatus==="Undiscovered")return {...result,reason:"Discover this animal first"};
    if(operation==="discover"&&row.animalAliasUnconfirmed)return {...result,reason:"Variant discovery count unconfirmed · Parent unavailable"};
    if(operation==="discover"&&["Seen","Examined","Seen via variant","Examined via variant"].includes(row.animalStatus))return {...result,reason:"Already discovered"};
    if(!source&&row.animalStatus==="Seen via variant")return {...result,reason:"Seen through a variant · Parent flag unavailable"};
    if(!source || source.readOnly)return {...result,reason:"No verified edit for this saved record"};
    const together=source===sighting&&operation==="complete";
    if(together&&!row.discoverExamined?.path)return {...result,reason:"Combined discovery and examination unavailable"};
    const description=source===examined?"Mark as examined":together?"Discover and examine":"Discover as seen";
    const item={...source,recordName:row.label,bulkAnimalExamined:source===examined};
    return {...result,key:pendingKey(source),change:{item,value:true,expected:source.expected,description,
      drivePath:together?row.discoverExamined.path:undefined,origin:{area:"animals",tab:tabId}}};
  });
}

function renderAnimalBulk(list){
  const add=(parent,tag,label="",className="")=>{
    const el=document.createElement(tag);
    el.textContent=label;
    if(className)el.className=className;
    parent.append(el);
    return el;
  };
  const title="Bulk animal progress";
  const open=add(list,"button",title,"secondary animal-bulk-open");
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const tabs=state.domains.find(domain=>domain.id==="animals")?.subnav||[];
    const current=tabs.find(tab=>tab.id===state.selectedSubnav);
    if(!current)return;
    const revision=state.revision;
    const filters=[...list.querySelectorAll(".checklist-tools")].find(bar=>bar.animalMatches)?.animalMatches||(()=>true);
    const active=state.fields.filter(filters).map(row=>({row,tab:current.title,tabId:current.id}));
    const controller=new AbortController();
    state.animalSelection??=new Set();
    const dialog=add(document.body,"dialog","","animal-bulk-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    const help=add(dialog,"p","","muted");
    const controls=add(dialog,"div","","animal-bulk-controls");
    function select(label, options){
      const el=add(add(controls,"label",label+" "),"select");
      for(const [key,text] of options)add(el,"option",text).value=key;
      return el;
    }
    const operation=select("Action",[["discover","Discover as seen"],["complete","Discover and examine"],["examine","Examine seen animals"]]);
    const scope=select("Scope",[["current","Current category and filters"],["all","All Animals categories"],["selected","Pick animals"]]);
    const manual=add(dialog,"section","","animal-bulk-selection");
    const search=add(add(manual,"label","Find animals to select "),"input");
    search.type="search";
    const choices=add(manual,"div","","animal-bulk-choices");
    const count=add(dialog,"p","","animal-bulk-count");
    count.setAttribute("aria-live","polite");
    const detail=add(dialog,"details","","animal-bulk-details");
    add(detail,"summary","Review changes and skips");
    const lines=add(detail,"ul");
    const actions=add(dialog,"div","","animal-bulk-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{controller.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], all, generation=0, loading=true;
    const plan=()=>planAnimalBulk(scope.value==="selected"?rows.filter(({row})=>state.animalSelection.has(row.animalKey)):rows,
      operation.value,state.pending);
    function preview(){
      help.textContent=operation.value==="examine"?"Marks existing species and recorded variants as examined. Discovery counters are kept.":
        operation.value==="complete"?"Adds missing species and examines their existing records, including recorded variants. New species update the discovery counters.":
          "Adds missing sightings and updates discovery counters. Examination stays as saved.";
      if(loading)return;
      const result=plan();
      const ready=result.filter(r=>r.change).length;
      const selected=rows.filter(({row})=>state.animalSelection.has(row.animalKey)).length;
      count.textContent=ready+" to change · "+(result.length-ready)+" skipped"+(scope.value==="selected"?" · "+selected+" selected":"");
      stage.disabled=!ready;
      lines.replaceChildren();
      if(detail.open)for(const {name,tab,reason,change} of result)add(lines,"li",name+" · "+tab+" — "+(reason||change.description),reason?"muted":"");
    }
    function drawChoices(){
      choices.replaceChildren();
      const term=search.value.trim().toLowerCase();
      const found=rows.filter(({row,tab})=>(row.label+" "+tab).toLowerCase().includes(term));
      for(const {row,tab} of found){
        const label=add(choices,"label","","animal-bulk-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=state.animalSelection.has(row.animalKey);
        add(label,"span",row.label+" · "+tab);
        tick.onchange=()=>{
          if(tick.checked)state.animalSelection.add(row.animalKey);
          else state.animalSelection.delete(row.animalKey);
          preview();
        };
      }
      if(!found.length)add(choices,"p","No animals match this search.","muted");
    }
    async function read(tab){
      const params=new URLSearchParams({section:tab.section,domain:"animals",subnav:tab.id,limit:500});
      const payload=await api("/api/fields?"+params,{signal:controller.signal});
      if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total||payload.fields.some(row=>!row.animalKey))
        throw Error("The Animals catalog could not be loaded. Restart the editor if it is out of date.");
      return payload.fields.map(row=>({row,tab:tab.title,tabId:tab.id}));
    }
    async function load(){
      const request=++generation;
      loading=true;
      stage.disabled=true;
      manual.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      count.textContent="Reading animal records…";
      preview();
      try{
        if(scope.value!=="current")all??=Promise.all(tabs.map(read)).then(groups=>groups.flat()).catch(error=>{all=null;throw error;});
        const loaded=scope.value==="current"?active:await all;
        if(controller.signal.aborted||request!==generation)return;
        rows=loaded;
        loading=false;
        if(!manual.hidden)drawChoices();
        preview();
      }catch(error){
        if(!controller.signal.aborted&&request===generation)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    operation.onchange=detail.ontoggle=preview;
    search.oninput=drawChoices;
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".animal-bulk-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function discoveryChoice(row,cell,field,controls,animal){
  const found=controls.find(c=>animal?c.item.mode==="animal_discovery":vehicleDiscoveryModes.has(c.item.mode));
  const target=animal?field.discoverExamined:field.discoverDriven;
  if(!found){cell.textContent="—";return;}
  const key=pendingKey(found.item);
  const label=document.createElement("label");
  label.className="drive-choice";
  const tick=document.createElement("input");
  tick.type="checkbox";
  tick.className="boolean-control";
  tick.setAttribute("aria-label",field.label+(animal?" · Discover and examine":" · Discover and mark driven"));
  tick.checked=!!state.pending.get(key)?.drivePath;
  const note=document.createElement("small");
  label.append(tick,note);
  cell.append(label);
  function sync(){
    if(!found.input.checked)tick.checked=false;
    note.textContent=tick.checked?"Both pending":found.input.checked?(animal?"Also examine":"Also driven"):"Also discovers";
    const change=state.pending.get(key);
    if(!change)return;
    if(tick.checked){
      change.drivePath=target.path;
      change.description=animal?"Discover and examine · One new animal":"Discover and mark driven · One new vehicle";
    }else{
      delete change.drivePath;
      delete change.description;
    }
    refreshApplyButton();
  }
  tick.onchange=()=>{
    if(tick.checked&&!found.input.checked){
      found.input.checked=true;
      found.input.dispatchEvent(new Event("change",{bubbles:true}));
    }else sync();
  };
  // The pending handler runs on the input before the row receives the event.
  for(const name of ["input","change"])row.addEventListener(name,e=>{if(e.target===found.input)sync();});
  sync();
}

function cheatSequence(caption,field,extra=false){
  const details=document.createElement("details");
  details.className=extra?"jump-sequence":"cheat-details";
  const head=document.createElement("summary");
  head.textContent="Effect & button sequence";
  const info=document.createElement("p");
  info.textContent=field.effect;
  const keys=document.createElement("div");
  keys.className="cheat-combo";
  const arrows={UP:"↑",DOWN:"↓",LEFT:"←",RIGHT:"→"};
  for(const token of field.combo){
    const k=document.createElement("kbd");
    k.title=token;k.textContent=arrows[token]||token;
    k.setAttribute("aria-label",token);
    keys.append(k);
  }
  const copy=document.createElement("button");
  copy.type="button";copy.className="secondary cheat-copy";
  copy.textContent="Copy sequence";
  copy.setAttribute("aria-label","Copy sequence · "+field.label);
  const text=field.combo.map(t=>arrows[t]||t).join(" ");
  const fallback=document.createElement(extra?"textarea":"input");
  if(!extra)fallback.type="text";
  fallback.readOnly=true;fallback.hidden=true;
  fallback.setAttribute("aria-label","Button sequence · "+field.label);
  fallback.value=text;
  copy.onclick=async()=>{
    try{
      await navigator.clipboard.writeText(text);
      copy.textContent="Copied";
      setTimeout(()=>copy.textContent="Copy sequence",1800);
    }catch{
      fallback.hidden=false;fallback.focus();fallback.select();
      copy.textContent="Select sequence";
    }
  };
  details.append(head,info,keys,copy,fallback);
  caption.append(details);
}

function renderGroupedTable(list, fields, firstColumn, rewardControls) {
  const originals = fields;
  const unlocks=[];
  const visual = ["vehicles","animals","weapons"].includes(state.selectedDomain) && fields.some(f=>f.photo);
  fields = fields.map(progressRow);
  const animals = state.selectedDomain === "animals";
  if (animals) fields = fields.map(field=>({...field,values:field.values.filter(value=>!value.animalExtra)}));
  const stunts = state.selectedDomain==="activities" && state.selectedSubnav==="stunts";
  if (stunts && state.selectedTertiary==="base") {
    fields = fields.map(f => !f.photo && baseJumpMaps.has(f.label)
      ? {...f,photo:"/photos/"+baseJumpMaps.get(f.label)} : f);
  }
  const table = document.createElement("table");
  table.className = state.selectedDomain === "robberies" ? "editor-table robbery-table" : "editor-table";
  if(fields[0]?.rangeCounter)table.classList.add("range-counter-table");
  if (animals) table.classList.add("animal-stat-table");
  if (state.selectedSubnav === "shops-venues") table.classList.add("shop-records-table");
  const moneyHistory = state.selectedSubnav === "money-history";
  if (moneyHistory) table.classList.add("money-history-table");
  const travel = state.selectedSubnav === "travel";
  if (travel) table.classList.add("travel-history-table");
  const combat = state.selectedDomain === "stats" && state.selectedSubnav === "combat";
  if (combat) {
    table.classList.add("combat-history-table");
    if(fields[0]?.editGroup==="Deaths")table.classList.add("death-history-table");
  }
  const wanted = state.selectedSubnav === "wanted";
  if (wanted) table.classList.add("wanted-history-table");
  const head = document.createElement("thead");
  const headerRow = document.createElement("tr");
  const equipmentTable=state.selectedDomain==="equipment";
  const equipmentItems=equipmentTable && firstColumn==="Equipment";
  const columns = equipmentTable ? (equipmentItems?["Equipment","Actual in save","Acquired","Saved inventory","Usage"]:["Other equipment usage","Saved counter"]) : tableColumns(fields);
  if(equipmentTable)table.classList.add(equipmentItems?"equipment-items":"equipment-totals");
  const heading=state.selectedSubnav==="racing-challenges"?trialHeading:label=>label;
  const trials=state.selectedSubnav==="racing-challenges" && columns.includes("Medal");
  if(trials){
    table.className+=" trial-results";
    const i=columns.indexOf("Highest jump");
    if(i>0)columns.splice(i,1);
  }
  if (stunts || (state.selectedSubnav==="shooting-ranges" && fields.some(r=>r.difficulty)) ||
      (state.selectedDomain==="weapons" && columns.length>=8)) table.className += " stacked-stats";
  else if (["sports","top-fun-drones"].includes(state.selectedSubnav) ||
           (columns.length >= 4 && (moneyHistory || travel || combat || wanted || ["activities","animals","weapons","collections","robberies","vehicles"].includes(state.selectedDomain))))
    table.className += " adaptive-stats";
  const primary = ["Discovered", "Found"].find(key =>
    fields.some(row => row.photo && row.values.some(v => v.label === key)) &&
    fields.every(row => row.values.every(v => v.label !== key || v.type === "boolean" || switchCodes(v))));
  if (primary && columns.includes(primary)) columns.splice(columns.indexOf(primary), 1);
  if (firstColumn) columns[0] = firstColumn;
  if (primary) columns[0] += " · " + primary + " on photo";
  for (const column of columns) {
    const th = document.createElement("th");
    th.textContent = heading(column);
    headerRow.append(th);
  }
  head.append(headerRow);
  table.append(head);
  const body = document.createElement("tbody");
  for (const [index, field] of fields.entries()) {
    const row = document.createElement("tr");
    if(combat&&field.deathTotal)row.classList.add("death-history-total");
    if(wanted && field.wantedLevel!==fields[index-1]?.wantedLevel)row.classList.add("wanted-level-start");
    if(field.cardKey)row.dataset.cardKey=field.cardKey;
    const drone = state.selectedSubnav==="top-fun-drones" && field.description?.startsWith("Route ");
    const detailed = drone || field.shopCategory || moneyHistory || (state.selectedSubnav==="shooting-ranges" && field.difficulty);
    const recordName = field.robberyDetail ? field.description+" · "+field.label :
      field.rangeCounter ? field.label+" · "+field.description :
      detailed ? field.label+" · "+field.description : field.label;
    if (stunts && field.atlasId) {
      row.dataset.stuntId = field.atlasId;
      for (const item of field.values)
        item.stuntLocation = {id:field.atlasId, name:field.label, choice:field.activity};
    }
    const label = document.createElement("td");
    label.className = "record-label";
    let description = field.description === "Ms" ? "HH:MM:SS.mmm" : field.description;
    if(state.selectedDomain==="equipment")
      description=equipmentItems?"":"Separate counter";
    if(field.robberyHistory)description=field.values.some(v=>v.linkedTotal)?"Player edits update Total":"";
    if(field.label==="Taxi passenger · Uses")description="Ride count · Purchases and fares stay unchanged.";
    if(field.values.some(v=>v.purchaseCount)){
      const shared=field.values.some(v=>isTravelPurchase(v,field.label));
      description=shared?"Count · Shared with "+(moneyHistory?"Travel":"Money history")+". Fares stay unchanged.":"Purchase count";
      if(field.values.some(v=>v.linkedTotal))description+=" Player edits update Total unless you enter it separately.";
    }else if(moneyHistory && field.editGroup==="Spent" && ["Taxi rides","Public transport"].includes(field.label)){
      description="Fares paid ($) · Purchase counts stay unchanged.";
    }
    if(trials){
      const medal=field.values.find(v=>v.mode==="race_medal");
      const reward={coal_roll:"Coal Roll",red_headlights:"Red Headlights"}[medal?.rewardGroup];
      const best=field.values.find(v=>["Best time","Best score"].includes(v.label));
      const kind=best?.unit==="ms"?"Timed":best?"Scored":"Race challenge";
      if(reward)description=kind+" · "+reward;
    }
    const controls = [];
    const caption = document.createElement("div");
    caption.innerHTML = `<strong>${escapeHtml(field.label)}</strong><span>${escapeHtml(description || "")}</span>`;
    if(field.variantShop){
      const shop=document.createElement("small");
      shop.className="variant-shop-price";
      shop.textContent=field.variantShop+" · $"+Number(field.variantPrice).toLocaleString("en-US");
      caption.append(shop);
    }
    if(state.selectedDomain==="vehicles" && field.baseFamily){
      const family=document.createElement("small");
      family.className="vehicle-family-label";
      family.textContent="Base family · "+field.baseFamily.name;
      caption.append(family);
    }
    if(state.selectedDomain==="vehicles" && field.standoutCount){
      const tab=state.domains.find(d=>d.id==="vehicles")?.subnav.find(t=>t.id==="standouts");
      if(tab){
        const action=document.createElement("button");
        action.type="button";
        action.className="drive-link standout-family-link";
        action.textContent=`${field.standoutCount} standout${field.standoutCount===1?"":"s"}`;
        action.setAttribute("aria-label",field.label+" · "+action.textContent);
        action.onclick=()=>selectSubnav(tab,"",field.vehicleKey);
        caption.append(action);
      }
    }
    if(state.selectedDomain==="vehicles" && field.garageModel){
      const history=state.domains.find(d=>d.id==="vehicles")?.subnav.find(t=>t.id==="driving-history");
      if(history){
        const action=document.createElement("button");
        action.type="button";
        action.className="drive-link";
        action.textContent="Driving history";
        action.setAttribute("aria-label",field.label+" · Driving history");
        action.onclick=()=>selectSubnav(history,field.label);
        caption.append(action);
      }
    }
    if(state.selectedDomain==="robberies" && firstColumn==="Location"){
      const fullFlag=field.values.find(v=>v.label==="Fully hit");
      const saved=hasSavedLocationFlag(field)?fullFlag?.value:null;
      const stamp=document.createElement("small");
      stamp.className="saved-location";
      stamp.dataset.flag=String(saved);
      stamp.textContent=saved===true?"Saved · Fully hit":saved===false?"Saved · Not fully hit":!fullFlag?"Counters only":typeof fullFlag.value==="boolean"?"No saved flag · Can add":"No verified flag";
      caption.append(stamp);
    }
    if(stunts && field.mappedStunt===false){
      const badge=document.createElement("small");
      badge.textContent="Not on map";
      caption.append(badge);
    }
    const identity = document.createElement("div");
    identity.className = "item-identity";
    const tile = field.photo ? photoTile(identity, field) : weaponIllustration(identity,field);
    if(field.discoveryRefill){
      const notice=document.createElement("small");
      notice.className="variant-note";
      notice.textContent="Restore missing entry · totals stay unchanged";
      caption.append(notice);
    }
    const main = primary && field.values.find(v => v.label === primary);
    if (main) {
      const bound = renderRecordControl(main, field.label);
      if (main.readOnly && main.type === "boolean" && !main.value) {
        const reason = main.hint || "No verified edit is available for this save.";
        const status = document.createElement("small");
        status.className = "caution";
        status.textContent = state.selectedDomain==="vehicles"&&field.discoveryBlock ? reason : primary + " · Read only";
        caption.append(status);
        status.title = reason;
        const locked = bound.lockedTick;
        if (locked) {
          locked.title = reason;
          locked.setAttribute("aria-description", reason);
        }
      }
      if (bound.input) {
        bound.input.setAttribute("aria-label", field.label + " · " + primary);
        bound.input.title = main.mode==="weapon_discovery" ? "Show in weapon compendium · "+field.label : primary + " · " + field.label;
        controls.push(bound);
      }
      if(tile){
        const vehicle=state.selectedDomain==="vehicles"&&primary==="Discovered";
        const status=vehicle?(main.value===true?"Found":main.value===false?"Not found":"Unknown"):primary;
        tile.setAttribute("data-flag",status);
        if(vehicle){
          tile.dataset.saved=main.value===true?"yes":main.value===false?"no":"unknown";
          if(bound.input)bound.input.setAttribute("aria-label",field.label+" · "+status+" in save · Stage discovery");
        }
      }
      if (!tile) {
        const flag = document.createElement("span");
        flag.className = "inline-flag";
        flag.textContent = primary;
        flag.append(bound.control);
        identity.append(flag);
      } else tile.append(bound.control);
    }
    if(animals&&tile){
      const seen=main?.value===true||["Seen","Examined","Seen via variant","Examined via variant"].includes(field.animalStatus);
      const missing=main?.value===false||field.animalStatus==="Undiscovered";
      tile.dataset.saved=seen?"yes":missing?"no":"unknown";
      tile.dataset.flag=seen?"Seen":missing?"Not seen":"Unknown";
    }
    if(field.combo?.length && state.selectedDomain==="cheats"){
      const conflict=["$250,000","Unlimited Focus","Attack Force","Cycle Weather"].includes(field.label);
      const condition=caption.querySelector("span");
      if(condition)condition.textContent=(conflict?"Tracker requirement · ":"How to unlock · ")+(description||"Unverified");
      if(conflict){
        const note=document.createElement("small");
        note.className="caution cheat-dispute";
        note.textContent="PowerPyx lists story completion alone. The extra tracker requirement is unconfirmed.";
        caption.append(note);
      }
      cheatSequence(caption,field);
      if(field.venueWins||field.qualifyingMedals){
        const panel=document.createElement("div");
        panel.className="tracker-comparison";
        const medals=field.qualifyingMedals;
        const values=field.venueWins||[{name:"Verified "+medals.medal.toLowerCase()+(medals.medal==="Gold"?"":" or better"),value:medals.count}];
        for(const row of values){
          const stat=document.createElement("span");
          const amount=document.createElement("b");
          amount.textContent=row.value??"Unknown";
          stat.append(row.name,amount);
          panel.append(stat);
        }
        const note=document.createElement("small");
        note.textContent=medals?"Both ranges combined · 25 needed.":"Saved race wins. How the game combines these venues is unverified.";
        panel.append(note);
        globalThis.openCheatActivity?.(panel,!!medals);
        caption.append(panel);
      }
      if(field.savedTracker){
        const {score,counter}=field.savedTracker;
        const panel=document.createElement("div");
        panel.className="tracker-comparison";
        for(const [title,value] of [[field.venueWins?"Boone tracker":"Saved tracker",score],[field.venueWins?"Boone counter":"Saved counter",counter]]){
          const stat=document.createElement("span");
          const amount=document.createElement("b");
          amount.textContent=value+(field.savedTracker.unit==="ms"?" ms":"");
          stat.append(title,amount);
          panel.append(stat);
        }
        if(score!==counter){
          const note=document.createElement("small");
          note.textContent="The stored counts differ. Neither value determines the menu flag here.";
          panel.append(note);
        }
        caption.append(panel);
      }
      if(field.spaceScans?.length){
        const panel=document.createElement("details");
        const title=document.createElement("summary");
        const known=field.spaceScans.every(s=>typeof s.scanned==="boolean");
        title.textContent="Saved C0-B8 scans · "+(known?field.spaceScans.filter(s=>s.scanned).length+" / 3":"incomplete data");
        panel.append(title);
        for(const scan of field.spaceScans){
          const item=document.createElement("div");
          item.textContent=scan.name+" · "+(scan.scanned===null?"Unknown":scan.scanned?"Scanned":"Not scanned");
          panel.append(item);
        }
        const hint=document.createElement("p");
        hint.textContent="Edit scans under Collections → WAiNK → Curiosities. The filter and tracker are separate. In-game trigger unverified.";
        const link=document.createElement("button");
        link.type="button";
        link.className="secondary";
        link.textContent="Open C0-B8 scans";
        link.onclick=()=>globalThis.openSpaceScans();
        panel.append(link);
        panel.append(hint);
        caption.append(panel);
      }
      if(field.partnerCounter){
        const edit=document.createElement("label");
        edit.className="partner-stat";
        edit.textContent=field.partnerCounter.label;
        const bound=renderRecordControl(field.partnerCounter);
        field.partnerCounter.recordName=recordName;
        edit.append(bound.control);
        if(bound.input)controls.push(bound);
        caption.append(edit);
        const hint=document.createElement("small");
        hint.textContent="Editing this counter leaves the tracker and menu flag unchanged.";
        caption.append(hint);
      }
    }
    identity.append(caption);
    if(state.selectedDomain==="vehicles" && !field.vehicleKit)globalThis.linkVehicleSpot?.(caption,field);
    if(field.cardKey)globalThis.linkCardSpot?.(caption,field);
    if(field.mappedScan)globalThis.linkScanSpot?.(caption,field);
    label.append(identity);
    if (animals) {
      for (const item of field.values) if (item.mode === "animal_stat" || item.mode === "animal_stat_create") item.recordName = recordName;
      renderAnimalStats(label, recordName, originals[index].values.filter(value=>value.animalExtra), index);
      renderAnimalStudy(label,recordName,field);
    }
    if (field.lootTasks?.length) {
      const tasks = document.createElement("details");
      const heading = document.createElement("summary");
      heading.textContent = "Key loot at this hideout (" + field.lootTasks.length + ")";
      tasks.append(heading);
      for (const name of field.lootTasks) {
        const line = document.createElement("span");
        line.textContent = name;
        tasks.append(line);
      }
      tasks.open = true;
      tasks.title = "Task names are independent of checkbox order";
      label.append(tasks);
    }
    if(field.editGroup==="Luxury Watches" && field.diff_status==="verified"){
      const reward=document.createElement("small");
      reward.className="watch-preview";
      label.append(reward);
      const sync=()=>{
        const flag=field.values.find(v=>v.mode==="collection");
        const on=flag&&String(state.pending.get(pendingKey(flag))?.value)==="5";
        reward.hidden=!on;
        reward.textContent=on?(field.description.includes("Already in wardrobe")?"Already owned · no duplicate":"Wardrobe reward · review on Apply"):"";
      };
      row.addEventListener("change",sync);
      sync();
    }
    if(trials){
      const height=field.values.find(v=>v.label==="Highest jump");
      if(height){
        const c=renderRecordControl(height,recordName);
        c.control.classList.add("trial-height");
        const title=document.createElement("small");
        title.textContent="Highest jump"+(height.unit==="m"?" (m)":" · saved value");
        c.control.prepend(title);
        if(c.input)c.input.setAttribute("aria-label",recordName+" · "+title.textContent);
        label.append(c.control);
        if(c.input)controls.push(c);
      }
    }
    if(field.collectionTime)collectionClock(label,field);
    if (field.cardKey) {
      const evidence=document.createElement("small");
      evidence.className="muted";
      evidence.textContent=field.countPickup ?
        (field.pickupRecorded===true?"Pickup count set":field.pickupRecorded===false?"Pickup count not set":"Pickup count unverified") :
        (field.pickupRecorded===true?"World pickup recorded":field.pickupRecorded===false?"No world pickup record":"World pickup unverified");
      evidence.title=field.countPickup?"Count-based pickup tracking. Some locations still await in-game confirmation.":
        "The save tracks physical pickups separately from the collection and inventory.";
      label.append(evidence);
    }
    if (field.lockedRace) {
      const badge = document.createElement("span");
      badge.className = "unverified race-locked";
      badge.textContent = field.lockedRace + " · Read only";
      label.append(badge);
    } else if (field.unverified || field.inferred) {
      const badge = document.createElement("span");
      badge.className = "unverified";
      badge.textContent = field.inferred ? "Inferred" : "Unverified pairing";
      badge.title = field.inferred ? "Matched by model and event. No direct display label was found for this preset."
        : "Random assignment for display. The saved record may belong to another name.";
      if (state.selectedSubnav === "racing") {
        badge.textContent = "Venue unknown";
        badge.title = "No venue has been assigned to this race.";
      }
      if (field.scanGroup) {
        badge.textContent = field.scanGroup === "Peewees Billboards" ? "County inferred" : "Category only";
        badge.title = field.pairingSource;
      }
      label.append(badge);
    }
    row.append(label);
    for (const column of columns.slice(1)) {
      const cell = document.createElement("td");
      const usage=equipmentTable && ["Usage","Saved counter"].includes(column);
      const item = field.values.find(value=>usage?value.equipmentUsage:value.label===column);
      if(trials && ["Best time","Best score"].includes(column))
        cell.className=item?"trial-best":"trial-empty";
      if (equipmentItems && column==="Saved inventory") {
        const evidence=document.createElement("div");
        evidence.className="equipment-inventory";
        const addEvidence=(label,value)=>{
          const entry=document.createElement("small");
          entry.textContent=label+" · "+value;
          evidence.append(entry);
        };
        if(field.equipmentInventory){
          for(const [owner,title] of [["lucia","Lucia"],["jason","Jason"]]){
            const count=field.equipmentInventory[owner];
            const entry=document.createElement("small");
            entry.className="equipment-owner";
            const status=document.createElement("span");
            status.textContent=count==null?"Unknown":count===0?"No entry":count===1?"Present":count+" entries";
            status.classList.toggle("present",count>0);
            entry.append(title,status);
            evidence.append(entry);
          }
        }else addEvidence("Inventory","No verified pairing");
        if(Object.hasOwn(field,"equipmentWorldFound")){
          const value=field.equipmentWorldFound;
          addEvidence("Compendium",value===true?"Discovered":value===false?"No discovery flag":"Unknown");
        }
        cell.append(evidence);
      } else if (column === "Garage parts") {
        const page=state.vehicleGarage;
        const cars=page?.cars?.filter(c=>c.model===field.garageModel) || [];
        if (!page || page.problem || !field.garageModel) cell.textContent="Unavailable";
        else if (!cars.length) cell.textContent="No saved vehicle";
        else {
          const button=document.createElement("button");
          button.type="button";
          button.textContent=(cars.some(c=>c.linked || !c.modWhy)?"Edit parts":"View parts")+(cars.length>1?" · "+cars.length:"");
          button.setAttribute("aria-haspopup","dialog");
          cell.append(button);
          button.onclick=()=>renderGarage(null,page,cars);
          for(const car of cars){
            const place=page.locations?.find(loc=>loc.spaces.some(space=>space.id===car.spot));
            const space=place?.spaces.find(space=>space.id===car.spot);
            const location=place?.label || ({storage:"Storage",impound:"Impound",exclusive:"Edition vehicle"})[car.where] || "Location unknown";
            const detail=document.createElement("small");
            detail.className="vehicle-location";
            detail.textContent=[car.variant,location,space&&"Slot "+space.number,car.plate?.trim()].filter(Boolean).join(" · ");
            cell.append(detail);
          }
        }
      } else if(column==="Driven" && field.discoverDriven && !item) {
        discoveryChoice(row,cell,field,controls,false);
      } else if(column==="Examined" && field.discoverExamined && !item) {
        discoveryChoice(row,cell,field,controls,true);
      } else if (item) {
        if (field.shopCategory) Object.assign(item,{recordName,shopName:field.label});
        if (moneyHistory) Object.assign(item,{recordName,moneyName:field.label,moneyGroup:field.editGroup});
        if (drone && item.label==="Route result") item.droneRoute=true;
        if(field.weaponHistory && item.type==="integer"){
          if(item.label==="Held time")item.trialTime=true;
          if(["Kills","Shots","Hits"].includes(item.label))item.gameType="int32";
        }
        if(state.selectedSubnav==="top-fun-drones" && item.path)item.droneGroup=drone?"Routes":field.differences?"Overall":"Venues";
        if(state.selectedSubnav==="racing-challenges" && item.type==="integer"){
          if(item.label==="Best time" && item.unit==="ms")item.trialTime=true;
          if(item.label==="Best score")item.raceUnsigned=true;
        }
        if(item.mode==="race_medal" && item.label==="Medal"){
          const best=field.values.find(v=>["Best time","Best score"].includes(v.label) && v.value!=null);
          if(best)item.trialBest=best.label+" in save · "+formattedStat(best.unit,best.value);
        }
        if(state.selectedDomain==="activities" && state.selectedSubnav==="racing")
          item.raceGroup=field.editGroup||"Other";
        const control = renderRecordControl(item,recordName);
        if (item.mode==="animal_stat_create" && control.input) {
          control.input.title="No record in this save. Enter a positive count to create one (experimental).";
          control.input.setAttribute("aria-description",control.input.title);
        }
        if(tile && item.mode==="scan"){
          const tick=control.control.querySelector('[data-role="scanTick"]');
          tick.setAttribute("aria-label",recordName+" · Scanned");
          tick.title="Scanned · "+recordName;
          tile.dataset.flag="Scanned";
          tile.append(tick);
          control.control.querySelector('[data-role="scanTime"]').setAttribute("aria-label",recordName+" · Scan time (UTC)");
        }
        if (control.input) control.input.setAttribute("aria-label", recordName + " · " + (usage?item.label:heading(column)));
        if(usage){
          cell.classList.add("equipment-count");
          const unit=document.createElement("small");
          unit.textContent=equipmentUsageLabels[field.equipmentKey]||item.label;
          if(control.input)control.input.setAttribute("aria-label",recordName+" · "+unit.textContent);
          cell.append(unit);
        }
        if(equipmentTable && column==="Actual in save" && item.value!=="Yes")cell.classList.add("equipment-absent");
        if (control.input && item.mode==="kit_collected")control.input.title=item.hint;
        if (control.input && rewardControls) rewardControls.push({...control, field:originals[index]});
        if (control.input) controls.push(control);
        cell.append(control.control);
        if (control.input && ["trial_time","trial_score"].includes(item.mode))
          showTrialMap(cell,control.input,item,recordName);
        if (moneyHistory && item.moneySource) {
          const route = item.moneySource;
          const action = document.createElement("button");
          action.type = "button";
          action.className = "money-history-link";
          action.textContent = route.label;
          action.setAttribute("aria-label", `${route.label} for ${recordName} · ${item.label}`);
          action.onclick = () => {
            const domain = state.domains.find(domain=>domain.id===route.area);
            if (!domain) return;
            selectDomain(domain,route.tab);
            $("#fieldSearch").value = route.query;
            $("#searchButton").click();
          };
          cell.append(action);
        }
      } else {
        if(travel || combat)cell.classList.add("missing-owner");
        if(usage)cell.classList.add("no-usage");
        if(!equipmentItems||!usage||!field.values.some(v=>v.equipmentRelated)) cell.textContent = "—";
      }
      if(equipmentItems && usage){
        for(const extra of field.values.filter(v=>v.equipmentRelated)){
          const related=renderRecordControl(extra,recordName);
            const label=document.createElement("small");
            label.textContent=extra.label;
            cell.append(label);
          if(related.input){
            related.input.setAttribute("aria-label",extra.label);
            controls.push(related);
          }
          related.control.classList.add("equipment-related");
          cell.append(related.control);
        }
      }
      if(field.variantAwards&&["Lucia","Jason"].includes(column))renderVariantAwardHistory(cell,field,column);
      row.append(cell);
    }
    const jump = controls.find(c => c.item.mode === "stunt_jump");
    const card = controls.filter(c => c.item.mode === "card");
    if (card.length === 4) bindCardTicks(card,field.editGroup||field.description,field.worldRecord);
    const challenge = controls.find(c => c.item.mode === "stunt_challenge");
    if (jump && challenge) bindStuntState(jump, challenge);
    for (const control of controls) {
      if (control.item.mode === "card") continue;
      if (jump && challenge && (control === jump || control === challenge)) continue;
      bindPendingInput(control.input, control.item);
    }
    if (stunts && jump) bindStuntReview(row, caption, controls, jump, challenge);
    if(trials||drone)resultExample(caption,field,controls,recordName);
    if (!field.unverified && !field.inferred) {
      for (const {input,item} of controls) {
        const medal=item.mode==="race_medal" && state.selectedSubnav==="racing-challenges"
          && item.label==="Medal" && item.options?.[4]==="Gold" && String(item.value)!=="4";
        const discovery=(vehicleDiscoveryModes.has(item.mode)||item.mode==="animal_discovery") && item.expected===false && item.value===false;
        const cheat=item.mode==="cheat" && item.label==="Unlocked" && input.type==="checkbox" && !input.checked;
        if ((medal || discovery || cheat) && !input.disabled)
          unlocks.push({input,item,medal,caption,name:field.label,row});
      }
    }
    for(let i=1;i<row.children.length;i++)row.children[i].setAttribute("data-caption",heading(columns[i]||""));
    body.append(row);
    if(field.gunSetups?.length)gunSetup(row,caption,field,columns.length,index);
    if(field.setupUnavailable)caption.append(" · Gun setup unavailable");
    if(field.weaponHistory?.length)weaponHistory(row,caption,field,columns.length,index);
  }
  if(visual)table.className+=" visual-records";
  if(equipmentItems)equipmentActions(list,body,fields);
  if(fields.length && fields.every(f=>f.cardKey))cardFilters(list,body,fields);
  if(state.selectedDomain==="challenges" && fields.length && fields.every(f=>f.challengeNumber))challengeGuide(list,table,body,fields);
  if(state.selectedDomain==="robberies" && firstColumn==="Location")robberyLocationFilters(list,body,fields,columns);
  if(state.selectedDomain==="cheats" && fields.length && fields.every(f=>f.combo?.length)){
    table.classList.add("cheat-list","adaptive-stats");
    const symbols={
      "Inflatable Flamingo":"M14 13Q11 10 14 7Q16 3 12 3Q9 3 9 6L6 8L10 8M14 13Q20 13 21 9Q23 19 13 19H6Q1 19 2 15Q3 12 8 13ZM6 16H16",
      "Vapid Stanier G2 Taxi":"M3 11 6 6H18L21 11V18H3ZM3 11H21M9 6V3H15V6M5 18V21M19 18V21M6 14H8M16 14H18M11 16H13"
    };
    fields.forEach((field,i)=>{
      const path=symbols[field.label];
      const cell=body.rows[i]?.querySelector(".record-label");
      if(!path||!cell||cell.querySelector("img"))return;
      const icon=document.createElementNS("http://www.w3.org/2000/svg","svg");
      icon.setAttribute("viewBox","0 0 24 24");
      icon.setAttribute("aria-label",field.label+" icon");
      icon.setAttribute("class","spawn-symbol");
      const stroke=document.createElementNS(icon.namespaceURI,"path");
      stroke.setAttribute("d",path);
      icon.append(stroke);
      cell.prepend(icon);
    });
    const filters=document.createElement("div");
    filters.className="checklist-tools cheat-picks";
    const flags=fields.map(f=>f.values.find(v=>v.mode==="cheat")?.value);
    const diff=fields.map((f,i)=>{
      const tracker=f.values.find(v=>v.label==="Tracker complete")?.value;
      return typeof flags[i]==="boolean" && (tracker==="Yes"||tracker==="No") && flags[i] !== (tracker==="Yes");
    });
    const rows=[...body.rows];
    for(const [name,test] of [["All",()=>true],["Locked",i=>flags[i]===false],["Unlocked",i=>flags[i]===true],["Tracker differs",i=>diff[i]]]){
      const matches=rows.filter((r,i)=>test(i)).length;
      if(!matches)continue;
      const btn=document.createElement("button");
      btn.type="button";
      btn.className="secondary";
      btn.textContent=name+" · "+matches;
      btn.setAttribute("aria-pressed",String(name==="All"));
      btn.onclick=()=>{
        for(const b of filters.querySelectorAll("[aria-pressed]"))b.setAttribute("aria-pressed",String(b===btn));
        rows.forEach((row,i)=>row.hidden=!test(i));
        show.textContent=rows.every(row=>row.hidden||row.querySelector(".cheat-details")?.open)?"Hide sequences":"Show sequences";
      };
      filters.append(btn);
    }
    const show=document.createElement("button");
    show.className="secondary";
    show.type="button";
    show.textContent="Show sequences";
    show.onclick=()=>{
      const open=show.textContent==="Show sequences";
      for(const row of rows)if(!row.hidden)for(const detail of row.querySelectorAll(".cheat-details"))detail.open=open;
      show.textContent=open?"Hide sequences":"Show sequences";
    };
    const lock=document.createElement("button");
    const restore=document.createElement("button");
    for(const b of [lock,restore]){b.type="button";b.className="secondary";}
    const selected=()=>rows.flatMap((row,i)=>{
      const input=row.querySelector('input[data-mode="cheat"]:enabled');
      if(!input||row.hidden||typeof flags[i]!=="boolean")return [];
      return [{input,saved:flags[i],title:fields[i].label}];
    });
    const editable=()=>selected().filter(t=>t.saved&&t.input.checked);
    const changed=()=>selected().filter(t=>t.saved!==t.input.checked);
    const refresh=()=>{
      const n=editable().length,total=changed().length;
      lock.textContent="Lock visible · "+n;
      restore.textContent="Restore visible · "+total;
      lock.hidden=!n;restore.hidden=!total;
    };
    lock.onclick=()=>{
      const group=editable();
      if(group.length&&confirm("Stage locking "+group.length+" visible cheat flags? Tracker progress stays unchanged.\n\n"+group.map(t=>t.title).join("\n"))){
        for(const t of group)t.input.click();
      }
    };
    restore.onclick=()=>{
      for(const t of changed())t.input.click();
    };
    body.addEventListener("change",refresh);
    filters.addEventListener("click",refresh);
    filters.append(show,lock,restore);
    renderCheatBulk(filters,()=>fields.filter((_,index)=>!rows[index].hidden));
    refresh();
    list.append(filters);
  }
  if(!fields.every(f=>f.cardKey))globalThis.recordChecklist?.(list,table,body,fields,primary);
  globalThis.unlockActions?.(list,unlocks);
  table.append(body);
  list.append(table);
}

function filterStreetArt(list,rows,info){
  const panel=document.createElement("section");
  panel.className="art-status";
  const title=document.createElement("strong");
  title.className="good";
  title.textContent="Found "+info.found+" / "+info.total+(info.unknown?" · "+info.unknown+" unknown":"");
  const map=document.createElement("strong");
  map.className=info.mapped===info.found&&!info.unknown?"good":"caution";
  map.textContent="Map discovery "+(info.mapped==null?"unknown":info.mapped+" / "+info.total);
  const hint=document.createElement("small");
  hint.textContent="Edits change pickup records only. Map markers stay unchanged. Object types are candidates and may overlap.";
  const choices=document.createElement("select");
  choices.setAttribute("aria-label","Possible object type");
  const types=new Set(rows.flatMap(r=>r.artCandidates||[]));
  if(state.artCandidate)types.add(state.artCandidate);
  choices.append(new Option("All possible types",""));
  for(const name of [...types].sort())choices.append(new Option(name,name));
  choices.value=state.artCandidate||"";
  choices.onchange=()=>{
    state.artCandidate=choices.value;
    renderFields();
    refreshApplyLabel();
    $(".art-status select").focus();
  };
  const subset=rows.filter(r=>!state.artCandidate||r.artCandidates?.includes(state.artCandidate));
  const nav=document.createElement("nav");
  nav.className="edit-groups";
  nav.setAttribute("aria-label","Saved artwork status");
  let visible=subset;
  for(const [key,label,value] of [["all","All"],["open","Not found",false],["done","Found",true],["unknown","Unknown",null]]){
    const filtered=key==="all"?subset:subset.filter(r=>r.artFound===value);
    if(key==="unknown" && !filtered.length && key!==state.artFilter)continue;
    if(key===state.artFilter)visible=filtered;
    const b=document.createElement("button");
    b.className="subnav-button";
    b.textContent=label;
    b.setAttribute("aria-pressed",String(key===(state.artFilter||"all")));
    addMenuCount(b,filtered.length,"Matching saved artwork records");
    b.onclick=()=>{
      state.artFilter=key;
      renderFields();
      refreshApplyLabel();
      $('.art-status [aria-pressed="true"]').focus();
    };
    nav.append(b);
  }
  panel.append(title,map,hint,choices,nav);
  list.append(panel);
  $("#fieldTotal").textContent=visible.length+" shown";
  if(!visible.length && rows.length)list.insertAdjacentHTML("beforeend",'<p class="muted">No artwork matches these filters.</p>');
  return visible;
}

function renderStuntLiveries(list){
  const rows=state.stuntLiveries||[];if(!rows.length)return;
  const add=(parent,tag,text="",cls="")=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;};
  const panel=add(list,"details","","phone-panel stunt-liveries");
  add(panel,"summary","Sanchez livery rewards · "+rows.filter(r=>r.state===15).length+" / 2 available");
  panel.open=rows.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
  add(panel,"p","Both Berserker Rush liveries are rewards for completing 130 stunt jumps. Unlock individually here or review optional rewards when completing the jumps. Bike ownership, installed liveries, cash and award history are independent.","muted");
  const bulk=add(panel,"button","Unlock both missing liveries","secondary");bulk.type="button";
  const table=add(add(panel,"div","","phone-table-wrap"),"table","","phone-table");const head=add(add(table,"thead"),"tr");for(const text of ["Livery","Saved availability","Unlock"])add(head,"th",text).scope="col";
  const body=add(table,"tbody"),controls=[];
  for(const row of rows){
    const tr=add(body,"tr");add(tr,"th",row.label).scope="row";add(tr,"td",row.state===15?"Available":row.state===13?"Locked":"Unverified",row.state===15?"good":"muted");const cell=add(tr,"td");
    if(row.control){const item=row.control,input=inputFor(item);input.setAttribute("aria-label","Unlock · "+row.label);cell.append(input);bindPendingInput(input,item);const status=add(cell,"span","","muted");controls.push({item,input,status});input.addEventListener("change",update);}
    else add(cell,"span",row.state===15?"Saved":"Unverified","muted");
  }
  function update(){for(const {item,input,status} of controls){input.checked=state.pending.has(pendingKey(item));input.disabled=[...state.pending.values()].some(p=>p.item.mode!==item.mode&&p.item.section===item.section&&p.item.path===item.path);status.textContent=input.checked?" Unlock pending":input.disabled?" Other pending edit":" Locked";}bulk.disabled=!controls.some(e=>!e.input.checked&&!e.input.disabled);}
  bulk.onclick=()=>{for(const {input} of controls)if(!input.checked&&!input.disabled){input.checked=true;input.dispatchEvent(new Event("change",{bubbles:true}));}update();};update();
}

function renderStuntTotals(list, totals) {
  if(state.stuntFilters){
    const nav=document.createElement("nav");
    nav.className="edit-groups";
    nav.setAttribute("aria-label","Saved stunt status");
    const labels={all:"All",open:"Incomplete only",undiscovered:"Undiscovered",
      retry:state.selectedTertiary==="base"?"Landed · Par open":"Jumped · Challenge open",unknown:"Unknown result"};
    for(const [key,count] of Object.entries(state.stuntFilters)){
      if(key==="unknown" && !count && state.stuntFilter!==key)continue;
      const b=document.createElement("button");
      b.className="subnav-button";
      b.textContent=labels[key];
      b.setAttribute("aria-pressed",String(key===state.stuntFilter));
      addMenuCount(b,count,"Matching saved stunts across all pages");
      b.onclick=()=>{
        state.stuntFilter=key;
        state.offset=0;
        loadFields().catch(error=>toast(error.message,true));
      };
      nav.append(b);
    }
    list.append(nav);
  }
  const records=totals.filter(t=>t.counter?.activityPerformance && t.historyOnly);
  if(records.length){
    const panel=document.createElement("section");
    panel.className="race-history stunt-records";
    const title=document.createElement("strong");
    title.textContent=state.selectedTertiary==="base"?"Skydive & freefall records":"Jump records";
    panel.append(title);
    for(const t of records){
      const field=t.counter;
      const label=document.createElement("label");
      label.textContent=t.label+(field.unit==="m"?" (m)":"");
      const input=inputFor(field);
      input.setAttribute("aria-label",t.label);
      label.append(input);
      bindPendingInput(input,field);
      panel.append(label);
    }
    const note=document.createElement("small");
    note.textContent="Personal records are separate from individual jumps. Values without units use the original save scale.";
    panel.append(note);
    list.append(panel);
    totals=totals.filter(t=>!records.includes(t));
  }
  const county=totals.filter(t=>t.scope==="County");
  const overall=totals.filter(t=>t.scope==="All stunts");
  totals=totals.filter(t=>!t.scope || t.scope==="Group");
  const panel = document.createElement("details");
  panel.className = "stunt-totals";
  const title = document.createElement("summary");
  const mismatches = totals.filter(t => t.counter && t.actual != null && String(t.counter.value) !== t.actual);
  title.textContent = "Group counters" + (mismatches.length ? " · " + mismatches.length + (mismatches.length===1?" differs":" differ")+" from saved records" : " · edit separately");
  const completed = totals.find(t=>t.label==="Completed");
  if (completed?.actual != null) {
    const preview = document.createElement("span");
    preview.className = "caution";
    preview.dataset.completed = completed.actual;
    preview.dataset.choice = state.selectedTertiary;
    title.append(preview);
    updateStuntPreview(preview);
  }
  panel.open = mismatches.length > 0 || totals.some(t => t.counter && state.pending.has(pendingKey(t.counter)));
  const hint = document.createElement("p");
  hint.textContent = "All saved records in this group count, including filtered rows. Individual edits leave group, county and overall counters unchanged.";
  const grid = document.createElement("div");
  const fillable = [];
  for (const t of totals) {
    const box = document.createElement("label");
    const actual = document.createElement("span");
    actual.textContent = t.historyOnly && t.actual == null ? t.label : t.label + " · " + (t.actual == null ? "Unknown" : t.actual + " in save");
    if (t.actual != null) actual.className = "readonly-value good";
    box.append(actual);
    if (t.counter) {
      t.counter.sectionName = $("#carCategories [aria-pressed=true]")?.textContent || "Stunts";
      const input = inputFor(t.counter);
      input.setAttribute("aria-label",t.counter.label);
      bindPendingInput(input,t.counter);
      box.append(input);
      if (mismatches.includes(t)) {
        box.className = "differs";
        fillable.push({input, t});
      }
    } else box.append("No counter in save");
    grid.append(box);
  }
  panel.append(title, hint);
  const pending=document.createElement("p");
  pending.className="stunt-pending-note";
  pending.setAttribute("role","status");
  updateStuntPendingNote(pending);
  panel.append(pending);
  if (fillable.length) {
    const fill=document.createElement("button");
    fill.type="button";
    fill.className="par-action";
    fill.textContent="Auto-set from saved records";
    const info=document.createElement("p");
    info.setAttribute("role","status");
    info.textContent="Uses applied results across this group. Keeps pending edits, attempts and failures.";
    fill.onclick=()=>{
      let count=0;
      for (const {input,t} of fillable) {
        if(input.disabled || state.pending.has(pendingKey(t.counter))) continue;
        input.value=t.actual;
        input.dispatchEvent(new Event("input",{bubbles:true}));
        count++;
      }
      info.textContent=count ? "Staged "+count+" from saved results. Review before applying." : "Pending edits kept.";
    };
    panel.append(fill,info);
  }
  panel.append(grid);
  list.append(panel);
  if(county.length) renderStuntBreakdown(list,county,true);
  if(overall.length) renderStuntBreakdown(list,overall,false);
}

function renderStuntBreakdown(list,items,byCounty) {
  const panel=document.createElement("details");
  panel.className="stunt-breakdown";
  const add=(parent,tag,text)=>{
    const el=document.createElement(tag);
    el.textContent=text;
    parent.append(el);
    return el;
  };
  const title=byCounty?"County counters":"All stunts";
  add(panel,"summary",title);
  panel.open=items.some(t=>t.counter && state.pending.has(pendingKey(t.counter)));
  add(panel,"p",byCounty
    ?"County edits leave group and overall totals unchanged. Values above the location count can still be saved."
    :"Shared across all four groups. Unique completions also appears in Stats → Completion.");
  const bind=(parent,t)=>{
    if(!t?.counter) { add(parent,"span","—"); return; }
    const field=t.counter;
    if(byCounty)field.countyCapacity=t.capacity;
    field.sectionName=byCounty?$("#carCategories [aria-pressed=true]")?.textContent+" · Counties":title;
    const input=inputFor(field);
    input.setAttribute("aria-label",(byCounty?t.countyName:title)+" · "+field.label);
    parent.append(input);
    bindPendingInput(input,field);
    return input;
  };
  if(!byCounty){
    const grid=add(panel,"div","");
    grid.className="stunt-shared";
    for(const t of items) {
      const label=add(grid,"label","");
      add(label,"span",t.label);
      bind(label,t);
    }
  }else{
    const table=add(panel,"table","");
    table.setAttribute("aria-label","Saved county counters");
    const header=add(add(table,"thead",""),"tr","");
    const metrics=[...new Set(items.map(t=>t.metric))];
    for(const name of ["County",...metrics]) add(header,"th",name).scope="col";
    const body=add(table,"tbody","");
    for(const name of new Set(items.map(t=>t.countyName))){
      const cells=items.filter(t=>t.countyName===name);
      const row=add(body,"tr","");
      const heading=add(row,"th",name);
      heading.scope="row";
      add(heading,"small",cells[0].capacity+" locations");
      for(const metric of metrics){
        const cell=add(row,"td","");
        const input=bind(cell,cells.find(t=>t.metric===metric));
        if(!input)continue;
        const hint=add(cell,"small","");
        const check=()=>{
          hint.textContent=/^\d+$/.test(input.value)&&BigInt(input.value)<=32767n&&BigInt(input.value)>BigInt(cells[0].capacity)
            ?"Above "+cells[0].capacity+" · Saves as entered":"";
        };
        input.addEventListener("input",check);
        check();
      }
    }
  }
  list.append(panel);
}

// The individual editor keeps separate save fields independent, even when they disagree.
function bindStuntReview(row, caption, controls, jump, challenge) {
  const field = name => controls.find(c => c.item.label === name)?.input;
  const found = field("Discovered"), count = field("Times completed");
  const par = field("Par time beaten");
  const best = controls.find(c => c.item.maxBestMs != null);
  const examples = controls.filter(c => c.item.suggested != null && !c.input.disabled);
  if (examples.length) {
    const fill = document.createElement("button");
    fill.type = "button";
    fill.className = "par-action";
    fill.textContent = "Auto-set values";
    fill.setAttribute("aria-label", "Auto-set values · " + jump.item.stuntLocation.name);
    fill.title = "Fill empty run stats from a completed example for this location. Stage discovery and completion. Keep your edits and existing results.";
    caption.append(fill);
    fill.onclick = () => {
      const touched = c => state.pending.has(pendingKey(c.item));
      const flags = controls.filter(c => c.item.type === "boolean");
      if (flags.some(c => touched(c) && !c.input.checked)) {
        toast("You have an unchecked result pending. Review it before auto-setting this stunt.", true);
        return;
      }
      let changed = 0;
      for (const c of examples) {
        if (touched(c) || !/^0(?:\.0+)?$/.test(c.input.value.trim())) continue;
        c.input.value = c.item.suggested;
        c.input.dispatchEvent(new Event("input", {bubbles:true}));
        changed++;
      }
      function mark(input) {
        if (!input || input.checked || input.disabled) return;
        input.checked = true;
        input.dispatchEvent(new Event("change", {bubbles:true}));
        changed++;
      }
      mark(found);
      mark(jump.input);
      if (par && best && /^\d+(?:\.\d{1,3})?$/.test(best.input.value)) {
        const [seconds, fraction=""] = best.input.value.split(".");
        const ms = BigInt(seconds + fraction.padEnd(3,"0"));
        if (ms > 0n && ms <= BigInt(best.item.maxBestMs)) {
          mark(par);
          mark(challenge?.input);
        }
      }
      toast(changed ? "Example staged for this stunt. Review the values before Apply changes." : "No empty values to fill.");
    };
  }
  const note = document.createElement("small");
  note.className = "stunt-review";
  note.setAttribute("role", "status");
  caption.append(note);
  function review() {
    const done = jump.input.checked;
    const issues = [];
    if (done && found && !found.checked) issues.push("Completed without discovery");
    if (count && /^\d+$/.test(count.value.trim()) && (BigInt(count.value) > 0n) !== done)
      issues.push(done ? "Completed with zero runs" : "Runs recorded without completion");
    if (par && challenge && par.checked !== challenge.input.checked)
      issues.push("Under-par result and par tick differ");
    if (par && best && /^\d+(?:\.\d{1,3})?$/.test(best.input.value.trim())) {
      const [s, f = ""] = best.input.value.trim().split(".");
      const ms = BigInt(s + f.padEnd(3, "0"));
      if (par.checked !== (ms > 0n && ms <= BigInt(best.item.maxBestMs)))
        issues.push("Best time and par tick differ");
    }
    note.hidden = !issues.length;
    note.textContent = issues.join(" · ");
  }
  row.addEventListener("input", review);
  row.addEventListener("change", review);
  review();
}

// Both checkboxes edit one save value. Submit only one stale-checked transition.
function bindStuntState(jump, challenge) {
  const key = pendingKey(jump.item);
  const original = jump.item.expected;
  const restore = state.pending.get(key)?.stuntState ?? original;
  jump.input.checked = restore === 1 || restore === 3;
  challenge.input.checked = restore === 3;
  function stage(event) {
    if (event.target === jump.input && !jump.input.checked) challenge.input.checked = false;
    if (challenge.input.checked) jump.input.checked = true;
    const target = challenge.input.checked ? 3 : jump.input.checked ? 1 : 0;
    if (target === original) {
      state.pending.delete(key);
    } else {
      const source = target === 3 || (target === 1 && original === 3) ? challenge : jump;
      state.pending.set(key, { ...source, value: source.input.checked, stuntState: target });
    }
    refreshApplyButton();
  }
  jump.input.addEventListener("change", stage);
  challenge.input.addEventListener("change", stage);
}

function tableColumns(fields) {
  if (state.selectedDomain === "vehicles" && state.selectedSubnav === "vinyls")
    return ["Vinyl", "Actual in save", "Unlock flag"];
  const labels = [];
  if (state.selectedDomain === "vehicles" && state.selectedSubnav !== "driving-history" &&
      !fields.some(field=>field.vehicleKit)) labels.push("Discovered", "Driven");
  if (state.selectedDomain==="animals" && fields.some(f=>f.discoverExamined || f.values.some(v=>v.label==="Examined")))
    labels.push("Discovered","Examined");
  const preferred = fields[0]?.robberyHistory ? ["Total","Jason","Lucia","With partner"]
    : state.selectedDomain === "vehicles"
    ? state.selectedSubnav === "driving-history" ? ["Total", "Jason", "Lucia"] : []
    : state.selectedDomain === "activities"
    ? ["Discovered", "Jumped", "Jumped with challenge", "Times completed"]
    : state.selectedDomain === "stats"
    ? state.selectedSubnav === "shops-venues" ? ["Visits", "Robberies"]
      : state.selectedDomain === "stats" && ["money-history", "travel", "combat", "wanted"].includes(state.selectedSubnav) ? ["Total", "Jason", "Lucia"] : ["Total", "Lucia", "Jason"]
    : state.selectedDomain === "weapons"
    ? ["Lucia", "Jason"]
    : ["Actual in save", "Counter", "Percentage", "Linked counter", "Cards", "Found", "Sold", "Lucia", "Jason"];
  for (const label of preferred) {
    if (fields.some((field) => field.values.some((item) => item.label === label))) labels.push(label);
  }
  const extra = fields.flatMap((field) => field.values)
    .filter((item) => item.group !== "Run")
    .map((item) => item.label)
    .filter((label, index, all) => labels.indexOf(label) < 0 && all.indexOf(label) === index);
  labels.push(...extra);
  const runLabels = fields.flatMap((field) => field.values)
    .filter((item) => item.group === "Run")
    .map((item) => item.label)
    .filter((label, index, all) => labels.indexOf(label) < 0 && all.indexOf(label) === index);
  labels.push(...runLabels);
  if (fields.some(f=>f.garageModel)) labels.push("Garage parts");
  return [state.selectedDomain === "vehicles" ? "Vehicle name" : "Record", ...labels];
}

function filterScans(list,rows){
  const nav=document.createElement("nav");
  nav.className="edit-groups scan-filters";
  nav.setAttribute("aria-label","Saved scan status");
  let visible=rows;
  for(const [key,label] of [["all","All"],["open","Not scanned"],["done","Scanned"],["unknown","Unknown"]]){
    const subset=key==="all"?rows:rows.filter(r=>{
      const field=r.values.find(v=>v.mode==="scan");
      return key===(field?(field.value?"done":"open"):"unknown");
    });
    if(key==="unknown" && !subset.length && state.scanFilter!==key)continue;
    if(state.scanFilter===key)visible=subset;
    const b=document.createElement("button");
    b.className="subnav-button";
    b.textContent=label;
    b.setAttribute("aria-pressed",String(key===(state.scanFilter||"all")));
    addMenuCount(b,subset.length,"Matching saved scans");
    b.onclick=()=>{
      state.scanFilter=key;
      renderFields();
      refreshApplyLabel();
      $('.scan-filters [aria-pressed="true"]').focus();
    };
    nav.append(b);
  }
  list.append(nav);
  $("#fieldTotal").textContent=visible.length+" shown";
  if(!visible.length)list.insertAdjacentHTML("beforeend",'<p class="muted">No matching scans in this group.</p>');
  return visible;
}

function renderScanControl(item) {
  const control = document.createElement("div");
  control.className = "scan-control";
  const tick = document.createElement("input");
  tick.type = "checkbox";
  tick.className = "boolean-control";
  tick.setAttribute("aria-label", "Scanned");
  const date = document.createElement("input");
  date.type = "datetime-local";
  date.step = "1";
  date.min = "1970-01-01T00:00:01";
  date.max = "9999-12-31T23:59:59";
  for(const [el,role] of [[tick,"scanTick"],[date,"scanTime"]]){
    el.dataset.path=item.path;
    el.dataset.mode=item.mode;
    el.dataset.role=role;
  }
  date.setAttribute("aria-label", "Scan date and time in UTC");
  date.dataset.expected = JSON.stringify(item.expected);
  const key = pendingKey(item);
  const pending = state.pending.get(key);
  const initial = pending?.value ?? item.value;
  tick.checked = Boolean(initial || pending?.error);
  date.disabled = !tick.checked;
  date.value = initial || "";
  date.setCustomValidity(pending?.error || "");
  function stage(event) {
    date.disabled = !tick.checked;
    let value = tick.checked ? date.value : "";
    if (value.length === 16) value += ":00";
    const error = tick.checked && !value ? "Enter the scan time in UTC" :
      tick.checked && (date.validity.rangeUnderflow || date.validity.rangeOverflow ||
        date.validity.stepMismatch || value.length!==19) ? "Use a whole UTC second after 1970-01-01 00:00:00." : "";
    date.setCustomValidity(error);
    if (!error && value === item.value) state.pending.delete(key);
    else state.pending.set(key, {item,input:date,value,error,focusRole:event.target===tick&&!error?"scanTick":"scanTime"});
    refreshApplyButton();
  }
  tick.addEventListener("change", event => {
    if (tick.checked && !date.value) date.value = item.value || item.saveTime;
    stage(event);
  });
  date.addEventListener("input", stage);
  control.append(tick, date);
  return { control, input: null, item };
}

function awardNames(people) {
  return people.map(who=>who[0].toUpperCase()+who.slice(1)).join(" & ");
}

function rangeProgressText(row) {
  const count=n=>Number.isInteger(n)?n+"/"+row.tiers:"unknown";
  return "Saved tiers · "+count(row.finished)+" finished · "+count(row.gold)+" gold";
}

// Best, bullseyes, accuracy, recent, shots and hits from the recorded
// all-gold SARC0001 runs. The game's medal thresholds are unverified.
const rangeAutoBenchmarks = {
  "griffin3pointrange/beginner": [27017, 34, 90, 27017, 70, 63],
  "griffin3pointrange/intermediate": [28318, 29, 78.974358, 28318, 195, 154],
  "griffin3pointrange/advanced": [44274, 12, 90.740738, 45686, 54, 49],
  "griffinhookrange/beginner": [34376, 10, 83.116882, 34376, 77, 64],
  "griffinhookrange/intermediate": [46849, 6, 89.795921, 46849, 49, 44],
  "griffinhookrange/advanced": [44767, 10, 89.189186, 44767, 111, 99],
  "griffinlooprange/beginner": [59680, 9, 88.235291, 59680, 17, 15],
  "griffinlooprange/intermediate": [64518, 10, 86.407768, 64518, 103, 89],
  "griffinlooprange/advanced": [56764, 10, 83.67347, 56764, 49, 41],
  "griffincompoundrange/intermediate": [70501, 6, 83.720932, 70501, 86, 72],
  "griffincompoundrange/advanced": [77497, 9, 83.898308, 77497, 118, 99],
  "griffincompoundrange/master": [58700, 5, 87.5, 58700, 32, 28],
  "griffinmazerange/intermediate": [58606, 10, 87.050362, 58606, 139, 121],
  "griffinmazerange/advanced": [48602, 7, 88.0597, 48602, 67, 59],
  "griffinmazerange/master": [78794, 7, 83.018867, 78794, 53, 44],
  "griffinvillarange/intermediate": [37792, 9, 55.555557, 37792, 27, 15],
  "griffinvillarange/advanced": [68927, 8, 90.163933, 68927, 61, 55],
  "griffinvillarange/master": [79964, 6, 85, 79964, 40, 34],
  "rodgersalienrange/beginner": [2124, 5, 85.897438, 2124, 78, 67],
  "rodgersalienrange/intermediate": [1788, 8, 87.619049, 1788, 105, 92],
  "rodgersalienrange/advanced": [2104, 10, 91.25, 2104, 80, 73],
  "rodgersalienrange/master": [2569, 10, 86.440681, 2569, 59, 51],
  "rodgerscopsandrobbersrange/beginner": [1275, 10, 80, 1275, 25, 20],
  "rodgerscopsandrobbersrange/intermediate": [1801, 8, 91.666664, 1801, 24, 22],
  "rodgerscopsandrobbersrange/advanced": [2140, 5, 91.071426, 2140, 112, 102],
  "rodgerscopsandrobbersrange/master": [2104, 6, 88.888885, 2104, 27, 24],
  "rodgershuntingrange/beginner": [1200, 5, 88.235291, 1200, 17, 15],
  "rodgershuntingrange/intermediate": [2882, 9, 85.365852, 2882, 41, 35],
  "rodgershuntingrange/advanced": [3361, 5, 89.024391, 3361, 82, 73],
  "rodgershuntingrange/master": [3104, 5, 92.079208, 3104, 101, 93],
  "rodgersmarketrange/beginner": [1874, 8, 85.567009, 1874, 97, 83],
  "rodgersmarketrange/intermediate": [2961, 6, 89.583336, 2961, 48, 43],
  "rodgersmarketrange/advanced": [2516, 6, 80.952377, 2516, 63, 51],
  "rodgersmarketrange/master": [3364, 7, 87.837837, 3364, 74, 65],
  "rodgerssaloonrange/beginner": [2099, 5, 83.333336, 2099, 72, 60],
  "rodgerssaloonrange/intermediate": [2858, 7, 86, 2858, 50, 43],
  "rodgerssaloonrange/advanced": [1428, 8, 90.56604, 1428, 106, 96],
  "rodgerssaloonrange/master": [3071, 10, 87.179489, 3071, 39, 34],
  "rodgersundeadrange/beginner": [3300, 10, 64.566933, 3300, 127, 82],
  "rodgersundeadrange/intermediate": [2189, 7, 84.615387, 2189, 26, 22],
  "rodgersundeadrange/advanced": [2468, 6, 90.410957, 2468, 73, 66],
  "rodgersundeadrange/master": [3291, 6, 86.904762, 3291, 84, 73],
};

function activityAutoEntries(rows, menu, tab) {
  return rows.filter(row=>tab==="shooting-ranges"?row.course:tab==="stunts"?row.atlasId:
    tab==="racing-challenges"?row.trialKey:row.droneRouteId).map(row=>{
    const level=row.difficulty;
    const course=level&&menu.find(item=>item.label===row.label&&item.values.some(v=>v.level?.toLowerCase()===level));
    const medal=course?.values.find(v=>v.level?.toLowerCase()===level)||row.values.find(v=>v.mode==="range_medal");
    return {row,medal,key:row.atlasId||row.course||String(row.trialKey||row.droneOwner+"/"+row.droneRouteId),
      label:[row.label,level|| (row.droneRouteId?row.description:"")].filter(Boolean).join(" · ")};
  });
}

function planActivityAuto(entry, tab, pending) {
  const {row,medal,label}=entry;
  const values=[];
  const skips=[];
  const field=name=>row.values.find(v=>v.label===name);
  const staged=new Map();
  const draft=item=>item&&pending.get(pendingKey(item));
  const effective=item=>item?(draft(item)?.error?undefined:staged.get(pendingKey(item))??draft(item)?.value??item.value):undefined;
  const result=reason=>({label,values,skips,reason});
  function offer(item,value,meta={}){
    if(!item?.path||item.readOnly){if(item)skips.push(item.label+" · No verified edit");return;}
    const key=pendingKey(item);
    if(pending.has(key)){skips.push(item.label+" · Pending edit kept");return;}
    if(String(value)===String(item.value)||staged.has(key))return;
    staged.set(key,value);
    const target={...item,section:item.section||"0635cbd9",recordName:label,activityAuto:true,...meta};
    values.push({key,item:target,value,expected:item.expected??item.value,origin:{area:"activities",tab,choice:row.activity||row.venue||""},
      ...(item.mode==="stunt_jump"||item.mode==="stunt_challenge"?{stuntState:item.mode==="stunt_challenge"?3:1}:{})});
  }
  if(row.unverified)return result("Record pairing unverified");
  if(tab==="shooting-ranges"){
    const saved=rangeAutoBenchmarks[row.course];
    if(!saved)return result("No recorded difficulty example");
    const rangeTarget={key:row.venue+"/"+row.label,difficulty:row.difficulty};
    const timed=row.course.startsWith("griffin")||row.course.startsWith("rodgersmarketrange/");
    const moreTimeLeft=row.course.startsWith("griffinvillarange/");
    const best=field(timed?"Best time":"Best score");
    const completed=field("Times completed");
    const empty=current=>current===0;
    const higher=(current,target)=>current<target;
    const faster=(current,target)=>current===0||current>target;
    function number(item,value,compare){
      if(item?.path&&!Number.isFinite(item.value)){skips.push(item.label+" · Saved value unverified");return;}
      if(!Number.isFinite(value)||value<=0||!item||item.value<0)return;
      if(compare(item.value,value))offer(item,value,{rangeTarget});
      else if(value!==item.value&&item.value!==0&&!draft(item))skips.push(item.label+" · Saved value kept");
    }
    if(medal?.mode==="range_medal"&&Number.isInteger(medal.value)&&medal.value>=0&&medal.value<4){
      if(medal.blockedMedals?.[4])skips.push("Gold · Linked medal totals differ");
      else offer(medal,4,{rangeTarget});
    }else if(!medal?.path)skips.push("Gold · No verified medal edit");
    number(best,saved[0],timed&&!moreTimeLeft?faster:higher);
    number(field("Bullseyes"),saved[1],higher);
    number(field("Accuracy"),saved[2],higher);
    if(completed?.mode==="range_completed")number(completed,1,empty);
    const first=completed?.value===0&&Number(effective(completed))===1;
    number(field(timed?"Recent time":"Recent score"),first?Number(effective(best)):saved[3],empty);
    const shots=field("Shots"), hits=field("Hits");
    if(effective(hits)!=null&&Number(effective(hits))<=saved[4])number(shots,saved[4],empty);
    if(Number(effective(shots))>=saved[5])number(hits,saved[5],empty);
  }else if(tab==="stunts"){
    const examples=row.values.filter(v=>v.suggested!=null);
    if(!examples.length)return result("No recorded stunt example");
    const jump=row.values.find(v=>v.mode==="stunt_jump"), challenge=row.values.find(v=>v.mode==="stunt_challenge");
    const found=field("Discovered"), par=field("Par time beaten"), best=field("Best time");
    if(!jump?.path||jump.readOnly)return result("Saved result unavailable");
    if(row.values.some(v=>v.type==="boolean"&&draft(v)?.value===false))return result("Pending result kept");
    const stuntLocation={id:row.atlasId,name:row.label,choice:row.activity};
    for(const v of examples)if(/^0(?:\.0+)?$/.test(String(v.value)))
      offer(v,v.type==="number"&&v.mode!=="run_seconds"?Number(v.suggested):v.suggested,{stuntLocation});
    if(found?.value===false)offer(found,true,{stuntLocation});
    const time=String(effective(best)??"");
    let underPar=false;
    if(par?.path&&challenge?.path&&best?.maxBestMs&&/^\d+(?:\.\d{1,3})?$/.test(time)){
      const [whole,fraction=""]=time.split(".");
      const ms=BigInt(whole+fraction.padEnd(3,"0"));
      underPar=ms>0n&&ms<=BigInt(best.maxBestMs);
    }
    if(underPar&&par.value===false)offer(par,true,{stuntLocation});
    if(underPar&&challenge.value===false)offer(challenge,true,{stuntLocation});
    else if(jump.value===false)offer(jump,true,{stuntLocation});
  }else{
    const route=row.droneRouteId;
    const [kind,amount]=route?["game_stat",droneExamples[row.droneOwner]?.[route]]:raceExamples[row.trialKey]||[];
    const best=field(kind==="trial_score"?"Best score":"Best time");
    const finish=field(route?"Route result":"Medal");
    const attempts=route?field("Attempts"):null;
    const target=route?3:4;
    if(!amount||!best?.path||!finish?.path||!finish.options?.[target]||(route&&!attempts?.path))
      return result("No supported reference result");
    if(String(best.value)!=="0")return result("Existing best result kept");
    if(draft(best)|| (draft(finish)&& (draft(finish).error||Number(draft(finish).value)!==target))||
       (draft(attempts)&&(draft(attempts).error||!(Number(draft(attempts).value)>0))))
      return result("Pending result kept");
    offer(best,String(amount));
    if(attempts?.value===0)offer(attempts,"1");
    offer(finish,target);
  }
  return result(values.length?"":"No eligible improvements · Saved or pending values kept");
}

const rangeMedalLabels = ["None","Passed","Bronze","Silver","Gold"];

function activityAutoDisplay(item,value){
  return (item.mode==="range_medal"?rangeMedalLabels[value]:item.options?.[value])??(typeof value==="boolean"?(value?"Yes":"No"):
    item.unit==="ms"?formattedStat("ms",value):String(value)+(item.unit&&item.unit!=="Value"?" "+item.unit:""));
}

function renderActivityAutoSet(list,tab,current){
  const ranges=tab==="shooting-ranges", stunts=tab==="stunts";
  const add=(parent,tag,text="",className="")=>{
    const node=document.createElement(tag);
    if(className)node.className=className;
    node.textContent=text;
    parent.append(node);
    return node;
  };
  const title="Auto-set values";
  const open=add(list,"button",title,"secondary activity-auto-open"+(ranges?" range-auto-values":""));
  open.type="button";
  open.setAttribute("aria-haspopup","dialog");
  open.onclick=()=>{
    const section=state.selectedSection, revision=state.revision;
    const choice=state.selectedTertiary||"", query=state.query||"", filter=state.stuntFilter||"all";
    const nav=state.domains.find(domain=>domain.id==="activities")?.subnav?.find(item=>item.id===tab);
    const abort=new AbortController();
    state.activityAutoSelection??=new Set();
    const dialog=add(document.body,"dialog","","activity-auto-dialog");
    dialog.setAttribute("aria-label",title);
    add(dialog,"h2",title);
    add(dialog,"p",ranges?"Use saved Gold examples. A first finish adds one run. Higher scores, better times and existing access are kept.":
      stunts?"Fill empty fields using a recorded run for the same stunt. Where par is verified, an under-par result can stage its separate flags.":
        "Use a recorded example for the same result. Existing best results and pending edits are kept.","muted");
    const controls=add(dialog,"div","","activity-auto-controls");
    const select=(label, options)=>{
      const field=add(add(controls,"label",label+" "),"select");
      for(const [key,text] of options)add(field,"option",text).value=key;
      return field;
    };
    const scope=select("Scope",[["current","Current activity filters"],["all","Entire activity"],["selected","Pick results"]]);
    const difficulty=ranges?select("Difficulty",[["","All difficulties"],...["beginner","intermediate","advanced","master"].map(k=>[k,k[0].toUpperCase()+k.slice(1)])]):null;
    const manual=add(dialog,"section","","activity-auto-selection");
    const search=add(add(manual,"label","Find results to select "),"input");
    search.type="search";
    const choices=add(manual,"div","","activity-auto-choices");
    const pager=add(manual,"div","","activity-auto-pages");
    const back=add(pager,"button","Previous","secondary");
    const position=add(pager,"span","","muted");
    const next=add(pager,"button","Next","secondary");
    back.type=next.type="button";
    const count=add(dialog,"p","","activity-auto-count");
    count.setAttribute("aria-live","polite");
    const detail=add(dialog,"details","","activity-auto-details");
    add(detail,"summary","Review changes and skips");
    const lines=add(detail,"ul");
    const actions=add(dialog,"div","","activity-auto-actions");
    const cancel=add(actions,"button","Cancel","secondary");
    const stage=add(actions,"button","Add to changes");
    cancel.type=stage.type="button";
    cancel.onclick=()=>dialog.close();
    dialog.onclose=()=>{abort.abort();dialog.remove();if(open.isConnected)open.focus();};
    let rows=[], all, currentRead, serial=0, loading=true, page=0;
    const scoped=()=>rows.filter(entry=>!difficulty?.value||entry.row.difficulty===difficulty.value);
    const id=entry=>tab+"/"+entry.key;
    const plan=()=>scoped().filter(entry=>scope.value!=="selected"||state.activityAutoSelection.has(id(entry)))
      .map(entry=>planActivityAuto(entry,tab,state.pending));
    function preview(){
      if(loading)return;
      const result=plan();
      const ready=result.filter(entry=>entry.values.length);
      const changes=ready.reduce((n,entry)=>n+entry.values.length,0);
      count.textContent=changes+(changes===1?" value across ":" values across ")+ready.length+
        (ready.length===1?" result":" results")+" · "+(result.length-ready.length)+" skipped";
      stage.disabled=!changes;
      lines.replaceChildren();
      if(detail.open)for(const {label,values,reason,skips} of result){
        const row=add(lines,"li",label+(reason?" — "+reason:""),reason?"muted":"");
        if(values.length||skips.length){
          const nested=add(row,"ul");
          for(const {item,value} of values)add(nested,"li",(item.mode==="range_medal"?"Medal":item.label)+" · "+activityAutoDisplay(item,item.value)+" → "+activityAutoDisplay(item,value));
          for(const skip of skips)add(nested,"li",skip,"muted");
        }
      }
    }
    function drawChoices(){
      choices.replaceChildren();
      const term=search.value.trim().toLowerCase();
      const entries=scoped().filter(entry=>entry.label.toLowerCase().includes(term));
      const size=48;
      page=Math.max(0,Math.min(page,Math.ceil(entries.length/size)-1));
      const start=page*size;
      back.disabled=start===0;
      next.disabled=start+size>=entries.length;
      position.textContent=entries.length?(start+1)+"–"+Math.min(start+size,entries.length)+" of "+entries.length:"No matching results";
      for(const entry of entries.slice(start,start+size)){
        const label=add(choices,"label","","activity-auto-pick");
        const tick=add(label,"input");
        tick.type="checkbox";
        tick.checked=state.activityAutoSelection.has(id(entry));
        add(label,"span",entry.label);
        tick.onchange=()=>{
          if(tick.checked)state.activityAutoSelection.add(id(entry));
          else state.activityAutoSelection.delete(id(entry));
          preview();
        };
      }
    }
    async function read(category, search="", savedFilter="all"){
      const params=new URLSearchParams({section,domain:"activities",subnav:tab,choice:category,q:search,stuntFilter:savedFilter,limit:500});
      const payload=await api("/api/fields?"+params,{signal:abort.signal});
      if(!Array.isArray(payload.fields)||payload.fields.length!==payload.total)throw Error("The activity results could not be read.");
      return activityAutoEntries(payload.fields,payload.menu||[],tab);
    }
    async function load(){
      const request=++serial;
      loading=true;
      stage.disabled=true;
      manual.hidden=scope.value!=="selected";
      choices.replaceChildren();
      lines.replaceChildren();
      count.textContent="Reading activity results…";
      try{
        let data=current;
        if(scope.value==="current"&&stunts)data=await (currentRead??=read(choice,query,filter));
        if(scope.value!=="current")data=await (all??=ranges?
          Promise.all((nav?.children||[]).map(child=>read(child.id))).then(groups=>groups.flat()):read(""));
        if(abort.signal.aborted||request!==serial)return;
        rows=data;
        loading=false;
        page=0;
        if(!manual.hidden)drawChoices();
        preview();
      }catch(error){
        all=currentRead=null;
        if(!abort.signal.aborted&&request===serial)count.textContent=error.message;
      }
    }
    scope.onchange=load;
    if(difficulty)difficulty.onchange=()=>{page=0;if(!manual.hidden)drawChoices();preview();};
    detail.ontoggle=preview;
    search.oninput=()=>{page=0;drawChoices();};
    back.onclick=()=>{page--;drawChoices();};
    next.onclick=()=>{page++;drawChoices();};
    stage.onclick=()=>{
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        stage.disabled=true;
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const entry of plan())for(const {key,...change} of entry.values)state.pending.set(key,change);
      dialog.close();
      renderFields();
      refreshApplyButton();
      $(".activity-auto-open")?.focus();
    };
    dialog.showModal();
    load();
  };
}

function renderRangeCourses(list, courses) {
  const note=document.createElement("p");
  note.className="muted";
  note.textContent="Medals and completed runs update their linked totals. Range access, scores, times and accuracy are saved separately.";
  if(courses.some(c=>c.values.some(v=>v.readOnly&&v.level)))
    note.textContent+=" Medal editing paused. A missing or unknown medal prevents checking the shared totals.";
  list.append(note);
  const autoRows=[];
  const table = document.createElement("table");
  table.className = "editor-table range-courses stacked-stats";
  const head = document.createElement("thead");
  const titles = document.createElement("tr");
  for (const name of ["Course", "Medals", "Stats for", "Results", "Shots and hits", "Accuracy and runs"]) {
    const th = document.createElement("th");
    th.textContent = name;
    titles.append(th);
  }
  head.append(titles);
  const body = document.createElement("tbody");
  for (const course of courses) {
    const rows = state.fields.filter(r => r.label === course.label);
    if (!rows.length) continue;
    const tr = document.createElement("tr");
    const [name, medals, level, ...stats] = Array.from({length: 6}, () => document.createElement("td"));
    name.textContent = course.label;
    if (course.photo) photoTile(name, course);
    if(course.wrap){
      if(course.wrap.progress){
        const progress=document.createElement("small");
        progress.className="range-saved-tiers";
        progress.textContent=rangeProgressText(course.wrap.progress);
        name.append(progress);
      }
      const wrap=document.createElement("small");
      wrap.className="range-wrap-note";
      wrap.textContent=course.wrap.name+" · "+course.wrap.status;
      if(course.wrap.recordedFor)wrap.textContent+=" · Award history · "+(awardNames(course.wrap.recordedFor)||"No entry");
      wrap.title="Guide association. Store availability is unknown. Award history and inventory are separate.";
      name.append(wrap);
    }
    const choices = document.createElement("select");
    choices.setAttribute("aria-label", course.label + " stats difficulty");
    const key = rows[0].venue + "/" + course.label;
    const buttons = [];
    for (const row of rows) {
      const option = document.createElement("option");
      option.value = row.difficulty;
      option.textContent = row.difficulty[0].toUpperCase() + row.difficulty.slice(1);
      choices.append(option);
      const medal = course.values.find(v => v.level === option.textContent)
        || row.values.find(v => v.label === "Master trophy");
      if (!medal) continue;
      medal.rangeTarget={key,difficulty:row.difficulty};
      const {control} = medal.readOnly ? renderRecordControl(medal) : renderTrophy(medal, () => {
        choices.value = option.value;
        showStats();
      });
      autoRows.push({row,medal,key:row.course,label:row.label+" · "+row.difficulty});
      if(medal.readOnly){
        control.classList.add(medal.hint?"paused-medal":"unknown-medal");
        control.textContent=option.textContent+" · "+medal.value;
      }
      buttons.push([control, option.value]);
      medals.append(control);
    }
    function showStats() {
      const row = rows.find(r => r.difficulty === choices.value) || rows[0];
      choices.value = row.difficulty;
      state.rangeLevels.set(key, row.difficulty);
      for (const [button, difficulty] of buttons) button.dataset.active = String(row.difficulty === difficulty);
      const fields = [
        row.values.filter(v => /^(Best|Recent) (time|score)$/.test(v.label)),
        ["Shots", "Hits", "Bullseyes"].map(label => row.values.find(v => v.label === label)),
        ["Accuracy", "Times completed"].map(label => row.values.find(v => v.label === label)),
      ];
      fields.forEach((items, index) => {
        const cell = stats[index];
        cell.className = "range-course-values";
        cell.replaceChildren();
        for (const item of items.filter(Boolean)) {
          item.rangeTarget={key,difficulty:row.difficulty};
          const {control, input} = renderRecordControl(item,course.label+" · "+row.difficulty);
          if (input) {
            input.setAttribute("aria-label", [course.label, row.difficulty, item.label].join(" "));
            bindPendingInput(input, item);
          }
          cell.append(control);
        }
      });
    }
    choices.value = state.rangeLevels.get(key) || rows[0].difficulty;
    choices.addEventListener("change", ()=>{showStats();refreshApplyLabel();});
    showStats();
    level.append(choices);
    name.className="record-label";
    [medals,level,...stats].forEach((cell,i)=>cell.setAttribute("data-caption",titles.children[i+1].textContent));
    tr.append(name, medals, level, ...stats);
    body.append(tr);
  }
  table.append(head, body);
  renderActivityAutoSet(list,"shooting-ranges",autoRows);
  list.append(table);
}

function renderTrophy(item, onChange) {
  const control = document.createElement("button");
  control.type = "button";
  control.dataset.path=item.path;
  control.dataset.mode=item.mode;
  const key = pendingKey(item);
  const pending = state.pending.get(key);
  control.dataset.expected = pending?.input?.dataset.expected ?? JSON.stringify(item.value);
  const original = JSON.parse(control.dataset.expected);
  let value = pending?.value ?? item.value;
  const names = rangeMedalLabels;
  function draw() {
    control.className = "trophy trophy-" + value;
    control.innerHTML = '<svg aria-hidden="true" viewBox="0 0 16 16" fill="currentColor"><path d="M4 1h8v1h4v2q0 5-5 5l-2 2v2h3v2H4v-2h3v-2L5 9Q0 9 0 4V2h4zm0 3H2q0 2 2 3zm8 0v3q2-1 2-3z" fill-rule="evenodd"/></svg>' + item.level[0];
    control.dataset.medal = names[value];
    const target=next();
    control.disabled=target===value;
    control.title = item.courseName + " · " + item.level + " · " + names[value] +
      (control.disabled?" · Linked medal totals disagree":" → " + names[target]);
    if(item.blockedMedals)control.title+=" · Unavailable "+Object.keys(item.blockedMedals).map(n=>names[n]).join(", ");
    control.setAttribute("aria-label", control.title);
    control.dataset.changed = String(value !== original);
  }
  function next() {
    const cycle=[...(original<2?[original]:[]),2,3,4].filter(n=>!item.blockedMedals?.[n]);
    return cycle[(cycle.indexOf(value)+1)%cycle.length];
  }
  function stage(target) {
    if(target===value || item.blockedMedals?.[target] || ![original,2,3,4].includes(target))return false;
    value = target;
    if (value === original) state.pending.delete(key);
    else state.pending.set(key, {item, input: control, value});
    draw();
    return true;
  }
  control.addEventListener("click", () => {
    if(stage(next())){
      onChange?.();
      refreshApplyButton();
    }
  });
  draw();
  return {control,stage};
}

// Each of these hideouts can have two safe tasks but only one saved Taken flag.
// Match by owner and label, preserving the original slot order for writes.
const safeLootKeys = new Map([
  ["/gang/4058221e/loot", String(0xc0e4c7ban)],
  ["/gang/2c2805fa/loot", String(0xa0cc8099n)],
]);

function renderGangLoot(item, panel, action, master) {
  const control = document.createElement("div");
  control.className = "gang-loot";
  const target = action || item;
  target.linkedLoot=item.loot.some(x=>["Watch","Weapon","Vehicle"].includes(x.kind));
  target.hideoutLoot=true;
  const markControl=(el,role)=>{
    el.dataset.path=target.path;
    el.dataset.mode=target.mode||"";
    el.dataset.role=role;
  };
  if(master)markControl(master,"master");
  const count = inputFor(item);
  count.readOnly = true;
  count.dataset.expected = JSON.stringify(target.expected);
  count.setAttribute("aria-label", "Key loot found");
  const key = pendingKey(target);
  const pending = state.pending.get(key);
  if (pending && JSON.stringify(pending.item.expected) !== JSON.stringify(target.expected)) {
    const warning = document.createElement("span");
    if (master) master.disabled = true;
    warning.textContent = "Loot changed. Discard this pending edit and reload.";
    const discard = document.createElement("button");
    discard.textContent = "Discard loot edit";
    discard.addEventListener("click", () => {
      state.pending.delete(key);
      refreshApplyButton();
      renderFields();
    });
    control.append(warning, discard);
    return {control};
  }
  count.value = String(pending?.value.count ?? item.value);
  control.append(count);
  const title = document.createElement("small");
  title.textContent = item.loot.length ? "Taken" : "No linked loot in this save";
  const safeKey = safeLootKeys.get(item.path);
  const separateSafe = safeKey && item.loot.some(slot => slot.key === safeKey);
  let body;
  if (panel && item.loot.length) {
    const table = document.createElement("table");
    table.className = "editor-table loot-table";
    const head = document.createElement("thead");
    head.innerHTML = "<tr><th>Hideout loot</th><th>Type</th><th>Taken</th></tr>";
    body = document.createElement("tbody");
    table.append(head, body);
    panel.append(table);
    if (separateSafe) {
      const help = document.createElement("p");
      help.className = "muted";
      help.textContent = "Both safes share one Taken checkbox. Changing it adjusts the counter by one.";
      panel.append(help);
    }
  } else control.append(title);
  const ticks = item.loot.map((slot, i) => {
    const label = document.createElement("label");
    const tick = document.createElement("input");
    tick.type = "checkbox";
    tick.checked = pending?.value.taken[i] ?? slot.taken;
    markControl(tick,"loot-"+i);
    tick.setAttribute("aria-label", slot.name + " taken");
    const name = slot.inferred ? slot.name + " (inferred)" : slot.name;
    if (body) {
      const row = document.createElement("tr");
      const text = document.createElement("td");
      const identity = document.createElement("div");
      identity.className = "item-identity";
      if (slot.photo) photoTile(identity, slot);
      const caption = document.createElement("strong");
      caption.textContent = name;
      if (["Weapon", "Vehicle", "Watch"].includes(slot.kind)) caption.className = "exotic-loot";
      identity.append(caption);
      text.append(identity);
      const kind = document.createElement("td");
      const tag = document.createElement("span");
      tag.className = "loot-kind";
      tag.textContent = slot.kind || "Other";
      tag.dataset.kind = slot.kind || "";
      kind.append(tag);
      const cell = document.createElement("td");
      tick.className = "boolean-control";
      cell.append(tick);
      row.append(text, kind, cell);
      body.append(row);
    } else {
      label.append(tick, name);
      control.append(label);
    }
    return tick;
  });
  const note = document.createElement("small");
  control.append(note);
  let bulk = pending?.value.master ?? null;
  const original = item.loot.filter(slot => slot.taken).length;
  function stage(focusRole=pending?.focusRole) {
    const taken = ticks.map(t => t.checked);
    const changed = taken.some((v, i) => v !== item.loot[i].taken);
    const total = taken.filter(Boolean).length;
    count.value = String(BigInt(item.value) + BigInt(total - original));
    const error = BigInt(count.value) < 0n || BigInt(count.value) > 2147483647n
      ? "Loot count outside the saved range" : "";
    if (action) {
      master.checked = bulk ?? (action.value && (!changed || taken.every(Boolean)));
      if (bulk === action.value && !changed) bulk = null;
    }
    const blocked=action && state.menu?.[0]?.clearanceIssue && master.checked!==action.value;
    const problem=blocked?"This pickup would change disputed Cleared totals. Restore the tick to continue.":error;
    note.textContent = problem || (String(total) !== count.value ? total + " linked pickup"+(total===1?"":"s")+" taken · difference preserved" : "");
    note.className=problem?"error":"muted";
    if (!changed && bulk === null) state.pending.delete(key);
    else {
      const value = action ? {master:bulk, taken} : {count:count.value, taken};
      const details=[];
      if(bulk!==null)details.push(bulk?"Mark cleared":"Reset cleared status");
      details.push("Key loot found "+item.value+" → "+count.value);
      for(const [i,slot] of item.loot.entries()){
        if(taken[i]===slot.taken)continue;
        details.push(slot.name+(slot.inferred?" (inferred)":"")+" · "+(taken[i]?"Taken":"Untaken"));
      }
      state.pending.set(key, {item:target, input:count, value, error:problem,focusRole,description:details.join(" · ")});
    }
    refreshApplyButton();
  }
  for (const tick of ticks) {
    tick.disabled = Boolean(action?.readOnly);
    tick.addEventListener("change", () => { bulk = null; stage(tick.dataset.role); });
  }
  if (action && !action.readOnly) master.addEventListener("change", () => {
    bulk = master.checked;
    for (const tick of ticks) tick.checked = bulk;
    stage("master");
  });
  if(pending?.origin?.area==="gangs"){
    master.checked=bulk??master.checked;
    count.value=String(BigInt(item.value)+BigInt(ticks.filter(tick=>tick.checked).length-original));
    state.pending.set(key,{...pending,item:target,input:count});
  }else stage();
  return {control};
}

function isTravelPurchase(item,label){
  return item.purchaseCount && ["Taxi rides","Public transport"].includes(item.moneyName||label);
}

function renderRecordControl(item, recordName) {
  if (recordName) item.recordName = recordName;
  if (item.loot && !item.readOnly) return renderGangLoot(item);
  if (item.mode === "range_medal") return renderTrophy(item);
  item.section ??= state.selectedSection;
  if (item.mode === "scan") return renderScanControl(item);
  const control = document.createElement("div");
  control.className = "record-control";
  const label = document.createElement("label");
  label.textContent = item.label;
  if (item.readOnly && item.type === "boolean") {
    const tick = document.createElement("input");
    tick.type = "checkbox";
    tick.className = "boolean-control";
    tick.checked = item.value;
    tick.setAttribute("aria-label", recordName ? recordName + " · " + item.label : item.label);
    tick.disabled = true;
    tick.title = item.label + " · " + (item.hint || "Read-only save value");
    control.append(label, tick);
    if ((item.mode === "variant_owner" || item.stack) && item.hint) {
      const note = document.createElement("small");
      note.className = "variant-note";
      note.textContent = item.mode==="variant_owner" ? weaponReason(item.hint) : item.hint;
      control.append(note);
    }
    return { control, input: null, item, lockedTick: tick };
  }
  if (item.readOnly) {
    const value = document.createElement("output");
    value.className = `readonly-value${item.tone ? ` ${item.tone}` : ""}`;
    if(item.weaponRecord){
      value.dataset.weaponRecord=item.weaponRecord;
      value.tabIndex=-1;
      value.setAttribute("aria-label",item.label+" · Inventory · "+(item.inventoryCount?item.inventoryCount+" entries":item.value));
    }
    if (item.hint) value.title = item.hint;
    const text = formattedStat(item.unit, item.value);
    value.textContent = ["money", "dollars"].includes(item.unit) && /^[-+]?\d+$/.test(String(item.value))
      ? `$${text}` : item.unit && item.unit !== "ms" ? `${text} ${item.unit}` : text;
    control.append(label, value);
    if(item.inventoryCount>1){
      const note=document.createElement("small");
      note.className="variant-note";
      note.textContent=item.inventoryCount+" entries";
      control.append(note);
    }
    if(item.grant?.mode==="base_weapon_grant"){
      const grant={...item.grant,recordName};
      const toggle=document.createElement("label");
      toggle.className="weapon-grant-control";
      const tick=inputFor(grant);
      tick.setAttribute("aria-label","Give "+recordName+" to "+item.label);
      toggle.append(tick,"Give");
      control.append(toggle);
      bindPendingInput(tick,grant);
    }
    if(item.inventoryCount===0 && item.grant?.reason){
      const why=document.createElement("small");
      why.className="variant-note grant-reason";
      why.textContent=weaponReason(item.grant.reason);
      control.append(why);
    }
    if(item.value==="Unknown" && item.hint && state.selectedDomain==="weapons"){
      const note=document.createElement("small");
      note.className="variant-note";
      note.textContent=item.hint;
      control.append(note);
    }
    return { control, input: null, item };
  }
  const input = inputFor(item);
  if (item.mode === "variant_owner" && (item.hint || Object.hasOwn(item,"rangeAwardRecorded"))) {
    const note = document.createElement("small");
    note.className = "variant-note";
    const messages=[];
    if(Object.hasOwn(item,"rangeAwardRecorded")){
      messages.push(item.rangeAwardRecorded===true?"Range award recorded":item.rangeAwardRecorded===false?"No range award entry":"Range history unavailable");
      if(item.rangeAwardRecorded===true && !item.value)messages.push("Not owned in applied save");
    }
    if(item.hint)messages.push(item.hint);
    const updateNote=()=>{
      const staged=input.checked!==item.value;
      const parts=staged?messages.filter(message=>message!=="Not owned in applied save"):[...messages];
      if(staged)parts.push(input.checked?"Pending addition":"Pending removal");
      note.textContent=input.title=parts.join(" · ");
    };
    input.addEventListener("change",updateNote);
    updateNote();
    control.append(label, input, note);
    return {control, input, item};
  }
  if (item.unit && item.unit !== "ms") {
    const unit = document.createElement("span");
    unit.className = "input-unit";
    unit.textContent = ["money","dollars"].includes(item.unit) ? "$" : item.unit==="percent"?"%":item.unit;
    if(unit.textContent==="$")unit.className+=" currency";
    control.append(label, input, unit);
    if(item.mode==="run_seconds" && item.maxBestMs!=null){
      const limit=BigInt(item.maxBestMs);
      const target=String(limit/1000n)+"."+String(limit%1000n).padStart(3,"0");
      const button=document.createElement("button");
      button.type="button";
      button.className="par-action";
      button.textContent="Beat par · "+target+" s";
      button.title="Set only this time to 1 ms below par. Completion flags stay separate.";
      const refresh=()=>{
        const [seconds,fraction=""]=String(input.value).split(".");
        const valid=/^[0-9]+(?:[.][0-9]{1,3})?$/.test(input.value);
        const ms=valid?BigInt(seconds+fraction.padEnd(3,"0")):0n;
        const saved=BigInt(item.expected);
        button.disabled=!valid || (ms>0n && ms<=limit) || (saved>0n && saved<=limit);
        button.hidden=button.disabled;
      };
      button.onclick=()=>{
        refresh();
        if(button.disabled)return;
        input.value=target;
        input.dispatchEvent(new Event("input",{bubbles:true}));
        input.focus();
      };
      input.addEventListener("input",refresh);
      input.addEventListener("change",refresh);
      control.append(button);
      refresh();
    }
    return { control, input, item };
  }
  control.append(label, input);
  return { control, input, item };
}

function hoopWarning(change){
  const item=change.item, pair=item.hoopPair;
  if(!pair)return "";
  const current=(path,saved)=>state.pending.get(pendingKey({section:item.section,mode:item.mode,path}))?.value??saved;
  if(!current(pair.foundPath,pair.found) && current(pair.scoredPath,pair.scored))
    return "Hoop "+pair.number+" will be scored with Found off. Both flags are saved independently.";
  return "";
}

function pendingKey(item) {
  if(item.deathTotal)return "0635cbd9|"+item.path+"|";
  if(item.mode==="range_counter")return "0635cbd9|"+item.path+"|";
  if(item.mode==="shop_stat")return "0635cbd9|"+item.path+"|";
  if(item.mode==="robbery" && item.sourcePath)
    return "0635cbd9|"+item.sourcePath+"|";
  const mode = item.mode === "stunt_challenge" ? "stunt_jump" : item.mode;
  return `${item.section || state.selectedSection}|${item.path}|${mode || ""}`;
}

globalThis.addEventListener?.("beforeunload",event=>{
  if(!state.pending.size && !state.applying && !state.historyBusy)return;
  event.preventDefault();
  event.returnValue=true;
});

function outsideStuntEdits() {
  const entries = [...state.pending.values()].filter(c => c.item.stuntLocation);
  if (!entries.length) return [];
  const visible = visibleStuntIds();
  return entries.filter(c=>!visible.has(c.item.stuntLocation.id));
}

function visibleStuntIds(){
  return new Set(Array.from(document.querySelectorAll("#fieldList tr[data-stunt-id]:not([hidden])"),r=>r.dataset.stuntId));
}

function stagedStunts(choice) {
  let delta = 0, edits = 0;
  for (const {item,stuntState,value,error} of state.pending.values()) {
    if (error || !item.stuntLocation || (choice && choice!==item.stuntLocation.choice)) continue;
    if (item.mode!=="stunt_jump" && item.mode!=="stunt_challenge") continue;
    if (![0,1,3].includes(item.expected)) continue;
    const after = stuntState == null ? value : stuntState!==0;
    if (typeof after!=="boolean") continue;
    delta += Number(after) - Number(item.expected!==0);
    edits++;
  }
  return {edits,delta};
}

function updateStuntPreview(el) {
  const {edits,delta} = stagedStunts(el.dataset.choice);
  const saved = el.dataset.completed;
  el.textContent = edits ? " · Completed in working copy "+saved+" → Pending "+(BigInt(saved)+BigInt(delta)) : "";
}

function updateStuntPendingNote(note){
  const locations=new Set();
  for(const {item} of state.pending.values()){
    const loc=item.stuntLocation;
    if(loc && loc.choice===state.selectedTertiary)locations.add(loc.id);
  }
  note.hidden=!locations.size;
  const text=locations.size
    ? locations.size+" "+(locations.size===1?"location has":"locations have")+" pending changes in this group. Apply first to include pending results, par times and challenges in Auto-set."
    : "";
  if(note.textContent!==text)note.textContent=text;
}

function refreshStuntNotice() {
  const note=$(".stunt-pending-note");
  if(note)updateStuntPendingNote(note);
  const preview=$(".stunt-totals [data-completed]");
  if(preview?.dataset?.completed!=null)updateStuntPreview(preview);
  const notice=$("#stuntOutside");
  if (!notice) return;
  const hidden=outsideStuntEdits().length;
  notice.hidden=!hidden;
  notice.disabled=!!(state.applying||state.historyBusy);
  notice.textContent=hidden?hidden+" stunt edit"+(hidden===1?"":"s")+" off page · Review":"";
}

function markPendingTabs(){
  const counts=new Map();
  for(const {origin,error} of state.pending.values()){
    if(!origin)continue;
    const keys=[origin.area,origin.area+"/"+origin.tab];
    if(origin.choice)keys.push(keys[1]+"/"+origin.choice);
    if(origin.page)keys.push(origin.area+"/panel/"+origin.page);
    for(const key of keys){
      const current=counts.get(key)||{total:0,invalid:0};
      current.total++;
      if(error)current.invalid++;
      counts.set(key,current);
    }
  }
  const subnav=$("#subnavList");
  const panels=state.selectedDomain==="character"?document.querySelectorAll?.(".crew-tabs button")||[]:[];
  for(const b of [...$("#domainList").children,...subnav.children,...$("#carCategories").children,...panels]){
    const stats=counts.get(b.dataset.draftKey||b.dataset.area||subnav.dataset.domain+"/"+b.dataset.tabId);
    if(!stats){
      if(b.dataset.pendingStatus){
        delete b.dataset.pendingStatus;
        delete b.dataset.draftCount;
        b.removeAttribute("aria-description");
        if(b.dataset.previousTitle)b.title=b.dataset.previousTitle;
        else b.removeAttribute("title");
        delete b.dataset.previousTitle;
      }
      continue;
    }
    if(!b.dataset.pendingStatus && b.title)b.dataset.previousTitle=b.title;
    b.dataset.pendingStatus=stats.invalid?"error":"pending";
    b.dataset.draftCount=stats.invalid?"!"+stats.invalid:"✎"+stats.total;
    b.title=stats.total+" pending edit"+(stats.total===1?"":"s")+(stats.invalid?" · "+stats.invalid+" invalid":"");
    b.setAttribute("aria-description",b.title);
  }
}

function draftArea(c){
  if(!c.origin)return "";
  const area=state.domains?.find(d=>d.id===c.origin.area);
  const tab=area?.subnav?.find(t=>t.id===c.origin.tab);
  const choice=tab?.children?.find(t=>t.id===c.origin.choice);
  const garage=["Owned vehicles","Unlocked locations","Locked locations","Wyman’s cars"][c.origin.garage];
  return [area?.title,tab?.title,c.origin.page||choice?.title||c.origin.wardrobe||garage].filter(Boolean).join(" / ");
}

function replacesUnsupportedProfile(item){
  return item.mode==="character" && item.path?.endsWith("/profile") &&
    (item.value<item.minimum || item.value>item.maximum);
}
function capacitySummary(item,value){
  const labels=["Bar","Mirror","Points","Rank"];
  const info=item.capacityCopies.map((n,i)=>labels[i]+" "+n+(String(n)===String(value)?" unchanged":" → "+value));
  if(item.path.endsWith("/healthmax") && item.activeHealth!=null){
    info.push("Saved health of active character "+item.activeHealth+" (separate)");
  }
  return info.join(" · ");
}
function draftReviewTitle(pending){
  if(pending.some(c=>replacesUnsupportedProfile(c.item)))
    return "Review all edits before replacing a saved profile outside the editable range";
  if(pending.some(c=>c.item.capacityCopies?.some(n=>n!==c.item.value)))
    return "Review all edits before aligning different capacity values";
  if(pending.length>1 && new Set(pending.map(c=>JSON.stringify(c.origin||c.item.mode))).size>1)
    return "Review "+pending.length+" edits across tabs";
  const away=pending.some(({origin:o,item})=>o && !item.stuntLocation &&
    (o.area!==state.selectedDomain || o.tab!==state.selectedSubnav ||
     (o.choice||"")!==(state.selectedTertiary||"") || (o.page && o.page!==state.characterPage) ||
     (o.wardrobe && o.wardrobe!==state.wardrobeView?.group) ||
     (o.garage!==undefined && o.garage!==(state.garageTab||0))));
  const prompt="Review "+pending.length+" edit"+(pending.length===1?"":"s");
  if(away)return prompt+" from another tab";
  let visible;
  for(const entry of pending){
    if(!entry.origin || entry.item.stuntLocation)continue;
    if(entry.origin.section && entry.origin.section!==state.selectedSection)return prompt+" from another section";
    const control=entry.input;
    if(control?.dataset?.path){
      if(control.isConnected!==false && !control.closest?.("[hidden]"))continue;
      if(entry.item.mode==="character" && Array.from(document.querySelectorAll("#fieldList [data-review-path]"))
        .some(el=>el.dataset.reviewPath===control.dataset.path && !el.closest("[hidden]")))continue;
      // Re-rendering replaces input nodes. Match the current control by its exact field key.
      visible??=new Set([...document.querySelectorAll("#fieldList [data-path]")]
        .filter(el=>!el.closest("[hidden]")).map(el=>el.dataset.mode+"|"+el.dataset.path));
      if(!visible.has(control.dataset.mode+"|"+control.dataset.path))return prompt+" including changes outside this list";
    }else if(entry.listOffset!==state.offset || entry.listFilter!==($("#fieldSearch")?.value?.trim()||"")){
      return prompt+" after changing the list";
    }
  }
  return "";
}

function refreshApplyLabel(){
  const title=draftReviewTitle([...state.pending.values()]);
  const button=$("#applyChanges");
  if($("#applyLabel"))$("#applyLabel").textContent=title?"Review & apply":"Apply changes";
  if(title)button.setAttribute("aria-label",title+" before applying");
  else button.removeAttribute?.("aria-label");
}

function refreshApplyButton() {
  markPendingTabs();
  const discardGarage=$(".garage-discard");
  if(discardGarage) discardGarage.hidden=![...state.pending.values()].some(change=>change.item.mode==="garage");
  const button = $("#applyChanges");
  const count = state.pending.size;
  globalThis.updateStudio?.();
  const mixedPreset=count>1 && [...state.pending.values()].some(c=>c.item.path==="preset"&&c.item.mode==="studio");
  const conflict=$("#presetConflict");
  if(conflict)conflict.hidden=!mixedPreset;
  const invalid = mixedPreset || [...state.pending.values()].some(entry => entry.error);
  button.disabled = state.applying || count === 0 || invalid;
  button.title = mixedPreset ? "Review changes and discard other edits before applying 999% Me" : invalid ? "Correct invalid values before applying" : "";
  $("#pendingCount").textContent = count ? `(${count})` : "";
  refreshApplyLabel();
  refreshStuntNotice();
  $(".reward-fix")?.refreshEligibility?.();
  refreshActivityChanges();
  const download=$("#downloadLink");
  const busy=!!(state.applying || state.historyBusy);
  const blocked=busy||count>0||!state.snapshot;
  if(blocked) download.removeAttribute?.("href");
  else download.setAttribute("href","/api/download?snapshot="+encodeURIComponent(state.snapshot));
  download.setAttribute("aria-disabled",String(blocked));
  const reviewBlocked=$("#reviewBlocked");
  if(reviewBlocked){
    reviewBlocked.hidden=!count || busy;
    reviewBlocked.textContent="Review "+count+" pending edit"+(count===1?"":"s");
  }
  download.title=blocked?"Apply or discard pending edits before downloading.":"Download the current working save";
  $("#undoButton").disabled=busy||(!count&&!state.canUndo);
  $("#undoButton").textContent=count?"Discard pending":"Undo";
  $("#undoButton").title=count?"Discard unapplied edits":"Undo the last applied change in this session";
  $("#revertButton").title="Restore the file opened for this session. Earlier exports stay unchanged.";
  $("#revertButton").disabled=busy||!state.hasHistory;
  if(busy) button.disabled=true;
}

$("#downloadLink").addEventListener("click",async event=>{
  event.preventDefault();
  if(state.pending.size || state.applying || state.historyBusy){
    toast("Finish applying or discard pending edits before downloading.",true);
    if(state.pending.size)$("#reviewBlocked")?.focus();
    return;
  }
  const link=$("#downloadLink"),href=link.getAttribute("href");
  if(!href||state.downloading)return;
  state.downloading=true;
  try{
    const {editor}=await api("/api/status");
    if(editor?.snapshot!==state.snapshot||href!==link.getAttribute("href"))
      throw new Error("The save changed. Check the active revision before downloading.");
    const anchor=document.createElement("a");
    anchor.href=href;
    anchor.download=editor.downloadName || editor.sourceName;
    anchor.click();
    toast("Download requested for a separate copy. Your original stays unchanged.");
  }catch(error){if(error.name!=="AbortError")toast(error.message,true);}
  finally{state.downloading=false;}
});

function hasTrialMap(item){
  return Number.isSafeInteger(item.mapBest) ||
    (typeof item.mapBest==="string" && /^\d+$/.test(item.mapBest));
}
function showTrialMap(cell,input,item,recordName){
  const box=document.createElement("div");
  box.className="trial-map-result";
  cell.append(box);
  if(!hasTrialMap(item)){
    box.textContent="No verified map result · Progress only";
    return;
  }
  const key=pendingKey(item);
  const label=document.createElement("span");
  label.setAttribute("aria-live","polite");
  const button=document.createElement("button");
  button.type="button";
  box.append(label,button);
  const differs=String(item.value)!==String(item.mapBest);
  function refresh(){
    const draft=state.pending.get(key);
    label.textContent="Map · "+formattedStat(item.unit,item.mapBest);
    if(draft && !draft.error)label.textContent+=" → "+formattedStat(item.unit,draft.value);
    box.classList.toggle("differs",differs&&!draft);
    button.hidden=!differs||!!(draft&&!draft.mapRepair);
    button.textContent=draft?.mapRepair?"Cancel sync":"Sync map to Progress";
    button.setAttribute("aria-label",button.textContent+" · "+recordName);
  }
  button.onclick=()=>{
    const draft=state.pending.get(key);
    if(draft?.mapRepair)state.pending.delete(key);
    else if(!draft)state.pending.set(key,{item:{...item,recordName},input,value:String(item.value),mapRepair:true});
    refreshApplyButton();
    refresh();
  };
  // The table binds its draft handler after constructing the cells.
  input.addEventListener("input",()=>queueMicrotask(refresh));
  input.addEventListener("change",()=>queueMicrotask(refresh));
  refresh();
}

function pendingDetails(c) {
  const {item, value} = c;
  if(c.mapRepair)return {title:item.recordName+" · Map result",change:formattedStat(item.unit,item.mapBest)+" → "+formattedStat(item.unit,value)};
  if(item.mode==="bank_payee")return {title:item.recordName,change:"Missing → Add shared bank payee"};
  if(item.mode==="top_fun_numbered")return {title:item.recordName,change:item.options[item.value]+" → "+item.options[value]+" · Paired payment flags"};
  if(item.mode==="bank_payment_flag")return {title:item.recordName+" · "+item.label,change:value?"No → Yes":"Yes → No"};
  if(item.mode==="stunt_livery")return {title:item.recordName,change:"Locked → Available livery"};
  if(item.mode==="treasure_unlock")return {title:item.recordName,change:value?"Locked → Unlocked availability":"Unlocked → Locked availability"};
  if(item.mode==="property_reward")return {title:item.recordName,change:item.options[String(item.value)]+" → "+item.options[String(value)]+" · Reward availability"};
  if(item.mode==="garage_listing")return {title:item.recordName,change:value?"Unlisted → Listed · Parking ownership preserved":"Listed → Unlisted · Parking ownership preserved"};
  if(item.mode==="story_unlock")return {title:item.recordName+" · Story unlock",change:String(item.value)+" → "+String(value)};
  if(item.mode==="garage_sales")return {title:item.recordName,change:value?"Unavailable → Available":"Available → Unavailable"};
  if(item.mode==="garage_service")return {title:item.recordName,change:item.path.endsWith("/history")?"Record missing award history for both characters":"Unlock missing shop service flags"};
  if(item.mode==="reward_document")return {title:item.recordName,change:"Missing → Add physical "+(item.recordKind||"document")};
  if(item.mode==="phone_case_grant")return {title:item.owner[0].toUpperCase()+item.owner.slice(1)+" · "+item.recordName,change:"Missing → Add unequipped case"+(item.price==null?" · No listed price":" · Listed $"+item.price+" · No charge")+(item.observed?"":" · Catalogue-based, in-game unverified")};
  if(item.mode==="weapon_coupon")return {title:"Jason · "+item.recordName,change:"Missing → Add coupon"+(item.inferred?" · Catalogue-based layout, in-game unverified":"")};
  if(item.mode==="race_access")return {title:item.recordName+" · Race access",change:value?"Locked → Unlocked":"Unlocked → Locked"};
  if(item.mode==="equipment_tool_access")return {title:item.recordName+" · Shared access",change:value?"Locked → Unlocked":"Unlocked → Locked"};
  if(item.mode==="key_cloner_access")return {title:item.recordName,change:value?"Locked → Shared access unlocked":"Unlocked → Shared access locked"};
  if(item.mode==="equipment_tool_grant")return {title:item.owner[0].toUpperCase()+item.owner.slice(1)+" · "+item.recordName,change:"Missing → Add unequipped tool"+(item.catalogueOnly?" · Catalogue-based, in-game unverified":"")};
  if(item.mode==="social_feed")return {title:item.recordName+" · "+item.label,change:value?"Unread → Read":"Read → Unread"};
  if(item.mode==="ambient_interaction")return {title:item.recordName+" · "+item.label,change:value?"Not recorded → Recorded":"Recorded → Not recorded"};
  if(item.mode==="heist_prep")return {title:item.label,change:item.path.endsWith("/towers")?item.value+" → "+value+" towers · paired records":"Missing → Recorded · Monty’s intel"};
  if(item.mode==="studio"&&item.path==="fog")return {title:"Map discovery",change:item.label};
  if(item.mode==="studio"&&item.path==="card-world-transfer")return {title:item.label,change:c.description};
  if(item.mode==="studio"&&item.path.startsWith("/card-pickup/"))return {title:item.recordName,change:c.description};
  if(item.countyCapacity && !c.error && BigInt(value)>BigInt(item.countyCapacity))
    return {title:item.recordName+" · "+item.label,change:item.value+" → "+value+" · Above "+item.countyCapacity+" locations. Saves as entered."};
  if(item.mode==="last_mission")return {title:"Last mission",change:item.displayValue+" → "+(item.options.find(o=>String(o.value)===String(value))?.label||"Unknown mission")};
  if(item.mode==="shop_intro")return {title:item.recordName+" · Mod shop tutorial",change:value?"Record tutorial as seen":"Clear seen record · Allow tutorial replay"};
  if(item.missionTotal && !c.error){
    const manual=[...state.pending.values()].some(p=>p.item.missionTotal &&
      p.item.recordName===item.recordName && p.item.label==="Total");
    const delta=BigInt(value)-BigInt(item.value);
    const effect=item.linkedTotal&&!manual?" · Total "+(delta>0n?"+":"")+delta:
      item.label==="Total"?" · Manual total":"";
    return {title:item.recordName+" · "+item.label,change:item.value+" → "+value+effect};
  }
  if(item.mode==="animal_stat_create" && !c.error)
    return {title:item.recordName+" · "+item.label,change:"Create counter with "+value+" (experimental)"};
  if(item.favoriteRow && !c.error){
    const row=item.favoriteRow;
    const option=row.favoriteChoices.find(opt=>row.values.every(v=>{
      if(!Object.hasOwn(opt.fields,v.favoriteField))return true;
      const draft=state.pending.get(pendingKey(v));
      return !draft?.error && String(draft?.value??v.value)===opt.fields[v.favoriteField];
    }));
    const change=option?row.favoriteName+" → "+option.name:String(item.value)+" → "+String(value)+" · Custom identifiers";
    return {title:item.recordName+" · "+item.label,change};
  }
  if(item.hideoutLoot && c.description)
    return {title:(item.recordName||"Hideout")+" · Key loot",change:c.description};
  const name = item.stuntLocation?.name || item.raceVenue || item.recordName ||
    c.input?.closest?.("tr")?.querySelector("strong")?.textContent || item.sectionName || item.mode || "Record";
  if(item.shop && item.mode==="gun_setup" && item.removable && value===false)
    return {title:name,change:"Remove "+item.label+" · Leave optic slot empty"};
  if(item.shop && item.buyFit && value===true)
    return {title:name,change:"Buy and fit "+item.label+" · Keep existing parts owned"};
  if(item.shop && item.mode==="gun_setup" && item.ownOnly && value===true)
    return {title:name,change:"Own only · "+item.label+" · Not fitted"};
  if(item.shop && item.mode==="gun_setup")
    return {title:name,change:item.firstFit?"Add and fit "+item.label+" · Empty slot":"Add "+item.label+" · Keep current fitting"};
  if(item.mode==="collection_time"){
    const stamp=v=>v.replace("T"," ")+" UTC";
    return {title:item.recordName+" · Recorded time",change:stamp(item.value)+" → "+(c.error?"Invalid time":stamp(value))};
  }
  if(item.mode==="scan"){
    const stamp=v=>v?v.replace("T"," ")+" UTC":"Not scanned";
    return {title:name+" · Scan",change:stamp(item.value)+" → "+(c.error?"Invalid time":stamp(value))};
  }
  if(item.mode==="gym_membership")
    return {title:name+" · Membership",change:(item.gymGrade==="likely"?"Likely match · ":"")+"Add document and increase purchase counter by 1. Visits and challenges unchanged."};
  if(item.mode==="card"&&c.cardBefore){
    const describe=card=>{
      const progress=card.sold?"Sold":card.found?"Found":"Not found";
      const owner=card.jason?"Jason’s inventory":card.lucia?"Lucia’s inventory":null;
      return owner?progress+" · "+owner:progress;
    };
    const title=c.team&&!name.includes(c.team)?name+" · "+c.team:name;
    return {title,change:describe(c.cardBefore)+" → "+describe(value)};
  }
  if (item.mode==="range_medal" && item.courseName && item.level) {
    const medals=rangeMedalLabels;
    return {title:item.courseName+" · "+item.level+" medal",change:medals[item.value]+" → "+medals[value]+
      " · Medal and linked totals only. This edit leaves personal bests, wraps and both inventories unchanged."};
  }
  const title = name + " · " + (c.origin?.tab==="racing-challenges"?trialHeading(item.label):item.label || item.path);
  if(item.capacityCopies && !c.error)return {title,change:capacitySummary(item,value)};
  if(replacesUnsupportedProfile(item) && !c.error)
    return {title,change:item.value+" → "+value+" · You can’t re-enter this saved score here. Use Undo or a backup to restore it."};
  if(item.droneGroup && item.unit==="ms" && !c.error){
    const change=formattedStat("ms",item.value)+" → "+formattedStat("ms",value);
    return {title,change:change+(String(value)==="0"?" · Clears this best time.":"")+" Route results and counters stay unchanged."};
  }
  if(item.mode==="race_medal" && !c.error && item.options){
    const change=item.options[item.value]+" → "+item.options[value];
    return {title,change:[change,item.trialBest,"Medal edits leave best results and race totals alone."].filter(Boolean).join(" · ")};
  }
  if(item.mode==="character" && item.actionLabels?.[value])
    return {title,change:item.actionLabels[value]+(item.vest?" · Changes saved outfit or inventory":"")};
  if(item.mode==="weapon_discovery"){
    return {title,change:value?"Add to weapon compendium":"Remove from weapon compendium"};
  }
  if(item.mode==="variant_owner"){
    const operation=value?"Not owned → Owned":"Owned → Removed";
    const notes=[operation];
    if(item.hint)notes.push(item.hint);
    if(!value)notes.push((item.copyParents?.length===2?"Remove both copies":"Remove all copies")+" and attached customizations for "+item.label+".");
    if(!value && item.linkedAward)notes.push("Removes "+item.label+"’s linked award entry.");
    if(value && item.hasAwardRecipe && !item.linkedAward)notes.push("Preview checks the linked award.");
    if(Object.hasOwn(item,"rangeAwardRecorded") && !item.hasAwardRecipe)notes.push("Range award history stays separate.");
    notes.push("Equip status unverified.");
    return {title,change:notes.join(" · ")};
  }
  if (c.description) return {title, change:c.description};
  if (c.stuntState != null) {
    const states = item.stuntLocation?.choice==="base"
      ? {0:"Not landed", 1:"Landed", 3:"Landed under par"}
      : {0:"Not jumped", 1:"Jumped without challenge", 3:"Jumped with challenge"};
    return {title, change:states[item.expected] + " → " + states[c.stuntState]};
  }
  function show(v) {
    if (v == null) return "—";
    if (item.options && Object.hasOwn(item.options, v)) return item.options[v];
    if (typeof v === "boolean") return v ? "Yes" : "No";
    if (typeof v === "object") return JSON.stringify(v);
    const text = formattedStat(item.unit, v);
    if (item.mode === "travel_stat" && item.unit === "m") return text + " m";
    return ["money","dollars"].includes(item.unit) ? "$" + text : text;
  }
  const wallet=item.mode==="character" && item.unit==="money" && !c.error;
  if(wallet && item.walletCounter)return {title:item.label+" · "+item.recordName,
    change:show(item.value)+" → "+show(value)+" · Manual counter override after linked updates. This field does not move money."};
  if(wallet && item.accountKind)return {title:"Wallet · "+item.recordName,
    change:show(item.value)+" → "+show(value)+" · "+accountEffect(item)+(item.accountWarning?" "+item.accountWarning:"")};
  if(wallet && item.emptyWallet)return {title,change:show(item.value)+" → "+show(value)+
    " · Adds the first cash entry to "+item.label+"’s empty wallet and updates linked totals."};
  if(item.mode==="travel_stat" && item.recordName==="Taxi passenger · Uses")
    return {title:"Taxi passenger · Uses",change:show(item.value)+" → "+show(value)+" · Ride count · Purchases and fares unchanged"};
  if(item.consumptionHistory && !c.error){
    const manual=item.label==="Total"?" · Manual total":"";
    return {title:item.recordName+" · "+item.label,
      change:show(item.value)+" → "+show(value)+manual+(item.gameType==="int64"?" · Raw time":"")};
  }
  if(isTravelPurchase(item) && !c.error){
    const explicitTotal=[...state.pending.values()].some(p=>p.item.purchaseCount &&
      p.item.moneyName===item.moneyName && p.item.label==="Total");
    const effect=item.linkedTotal && !explicitTotal?" · Total changes by "+(BigInt(value)>BigInt(item.value)?"+":"")+
      (BigInt(value)-BigInt(item.value)):"";
    return {title:item.moneyName+" · "+item.label+" · Purchase count",
      change:show(item.value)+" → "+show(value)+effect+" · Travel and Money history · Fares unchanged"};
  }
  if(item.robberyHistory && item.linkedTotal && !c.error){
    const difference=BigInt(value)-BigInt(item.value);
    return {title,change:show(item.value)+" → "+show(value)+" · Total "+
      (difference<0n?"−":"+")+show(String(difference<0n?-difference:difference))};
  }
  return {title, change:show(item.value) + " → " + (c.error ? String(value) : show(value)) +
    (wallet?" · "+BigInt(value)+" whole dollars in "+item.label+"’s wallet. Linked cash totals update.":"")};
}

function accountEffect(item){
  if(item.checkingStack)return "Explicit checking stack rewrite. Existing overflow rows are redistributed; the latest ledger balance and matching saved counters are reviewed.";
  return ({
    bank:"Updates matching totals and the latest checking ledger balance when present.",
    savings:"Savings are separate from checking and pocket cash.",
    pending:"Queued funds. Changes the pending ledger. Spending these funds in game is unverified.",
    stash:"Stored cash. Matching stash and combined totals update together."
  })[item.accountKind] || item.hint || "";
}

function buildChanges(pending){
    const changes = [];
    for (const mode of ["garage","wardrobe","variant_owner","base_weapon_grant","character"]) {
      const group=pending.filter(c=>c.item.mode===mode);
      if (!group.length) continue;
      const snapshot=mode==="garage"||mode==="wardrobe";
      if(snapshot && group.some(c=>c.item.expected!==group[0].item.expected))
        throw new Error("Discard outdated "+mode+" changes before applying.");
      changes.push({section:mode==="character"?"22a87829":"d3f59a5e",path:"/"+mode+"/batch",mode,
        value:Object.fromEntries(group.map(c=>[c.item.bulkWardrobe?c.item.path.replace("/item/","/bulkItem/"):c.item.path,c.value])),
        expected:snapshot?group[0].item.expected:Object.fromEntries(group.map(c=>[c.item.path,c.item.expected]))});
    }
    for (const {item,input,value,drivePath,expected,robberySum} of pending) {
      if (["character","variant_owner","base_weapon_grant","garage","wardrobe"].includes(item.mode)) continue;
      const path=(vehicleDiscoveryModes.has(item.mode)||item.mode==="animal_discovery")&&drivePath?drivePath:item.path;
      changes.push({section:item.section||state.selectedSection,path,value:item.shop&&value===true&&item.buyFit?"fit":item.shop&&item.ownOnly&&value===true?"own":value,
        expected:item.mode==="studio"?item.expected:expected??JSON.parse(input.dataset.expected),mode:item.mode||null,
        ...(["trial_time","trial_score"].includes(item.mode)&&hasTrialMap(item)?{expectedMapBest:item.mapBest}:{}),
        ...(item.bulkCollection?{collectionBulk:true}:{}),
        ...(item.activityAuto&&item.stuntLocation?{stuntAuto:true}:{}),
        ...(item.challengeBulk?{challengeBulk:true}:{}),
        ...(item.robberyBulk?{robberyBulk:true}:{}),
        ...(item.robberyCreate?{robberyCreate:true}:{}),
        ...(robberySum?{robberySum}:{}),
        ...(item.storyBulk?{storyBulk:true}:{})});
    }
    return changes;
}

function rewardDefault(offer){
  return !offer.mode.startsWith("challenge_");
}

function rewardDecisions(offers,choices){
  return offers.map(o=>(choices[o.mode]?o.action:o.action==="Remove"?"Keep":"Skip")+" "+o.name);
}

function matchesRewardPreview(result,offers,choices){
  const revised=result?.rewardOffers, echoed=result?.rewardChoices;
  return typeof result?.download?.sha256==="string" && /^[a-f0-9]{64}$/.test(result.download.sha256) &&
    Number.isSafeInteger(result.download.size) && result.download.size>0 &&
    Array.isArray(revised) && revised.length===offers.length &&
    new Set(offers.map(o=>o.mode)).size===offers.length &&
    echoed!=null && !Array.isArray(echoed) && Object.keys(echoed).length===offers.length &&
    offers.every(o=>revised.some(r=>r?.mode===o.mode && r.name===o.name && r.action===o.action) &&
      typeof choices[o.mode]==="boolean" && echoed[o.mode]===choices[o.mode]);
}

function inventoryCapacityLines(data){
  if(!data)return [];
  const lines=["Inventory entries · shared capacity"];
  for(const row of data.owners){
    const n=x=>x.toLocaleString();
    if(row.before&&row.after)lines.push(`${row.who}: ${n(row.before.items)} → ${n(row.after.items)} (${row.delta>=0?"+":""}${n(row.delta)}) · ${n(row.room)} room · ${n(row.after.cap)} allowance`);
    else if(row.before)lines.push(`${row.who}: ${n(row.before.items)} currently used · ${n(row.before.cap)} allowance`);
    else lines.push(row.who+": inventory count unavailable");
    if(row.aboveVerified)lines.push(`${row.who}: ${n(row.aboveVerified)} above the verified console size. Extra capacity is experimental.`);
  }
  if(data.failure)lines.push(`${data.failure.who}: remove at least ${data.failure.short.toLocaleString()} proposed entries and preview again.`);
  lines.push(`Both characters’ vehicles use Lucia’s inventory. Verified console size: ${data.verified.toLocaleString()}. Normal editor allowance: ${data.standardAllowance.toLocaleString()}. Larger existing inventories retain their size.`);
  return lines;
}
function renderInventoryCapacity(parent,data){
  if(!data)return;
  const add=(parent,tag,text)=>{const el=document.createElement(tag);if(text!=null)el.textContent=text;parent.append(el);return el;};
  const panel=add(parent,"section");panel.className="inventory-capacity-review";
  const lines=inventoryCapacityLines(data);
  add(panel,"h3",lines.shift());
  for(const line of lines)add(panel,"p",line);
  for(const row of data.owners){
    if(!row.before||!row.after)continue;
    const changed=Object.keys(row.after.groups).filter(k=>row.before.groups[k]!==row.after.groups[k]);
    if(!changed.length)continue;
    const details=add(panel,"details");details.open=true;
    add(details,"summary",row.who+" · changed inventory groups");
    for(const key of changed)add(details,"p",key[0].toUpperCase()+key.slice(1)+": "+row.before.groups[key].toLocaleString()+" → "+row.after.groups[key].toLocaleString());
  }
  if(data.blocked)add(panel,"p","Back to pending changes. Discard individual additions or revise bulk selections, then preview again.");
}

function confirmLinkedRewards(offers, summary, preferences={}, previewChoices){
  return new Promise(resolve=>{
    const dlg=document.createElement("dialog");
    dlg.className="linked-rewards";
    dlg.setAttribute("aria-label","Review linked rewards");
    const make=(parent,tag,text)=>{
      const el=document.createElement(tag);
      if(text!=null)el.textContent=text;
      parent.append(el);
      return el;
    };
    make(dlg,"h2","Review linked rewards");
    const notes=summary.length>3?make(dlg,"details"):dlg;
    if(notes!==dlg)make(notes,"summary",summary.length+" changes and checks");
    for(const line of summary)make(notes,"p",line);
    make(dlg,"p","Only checked rewards change. Cancel keeps your edits pending. Undo restores the whole batch.");
    const controls=make(dlg,"div");
    controls.className="reward-tools";
    const count=make(controls,"small");
    count.setAttribute("aria-live","polite");
    const choices={}, milestones=[], switches=[];
    const earned=o=>o.action==="Grant"||o.action==="Unlock";
    let unlockHint;
    if(offers.length>1){
      function bulk(label,select){
        const button=make(controls,"button",label);
        button.type="button";button.className="secondary";
        button.onclick=()=>{
          switches.forEach(set=>set(select));
          recount();
        };
      }
      if(offers.some(earned)){
        bulk("Select unlocks only",earned);
        unlockHint=make(controls,"small");
        unlockHint.style.flexBasis="100%";
        unlockHint.style.order="1";
      }
      bulk("Skip all rewards",()=>false);
    }
    const list=make(dlg,"div");
    list.className="reward-options";
    const confirmButton=document.createElement("button");
    confirmButton.className="confirm-rewards";
    const changed=make(dlg,"small");
    changed.setAttribute("role","status");
    const report=make(dlg,"div");
    report.className="reward-report";
    report.setAttribute("role","status");
    report.hidden=true;
    let reviewedHash=null, generation=0, previewButton;
    const recount=()=>{
      ++generation;
      const invalidate=!!reviewedHash || previewButton?.disabled;
      reviewedHash=null;
      report.hidden=!invalidate;
      report.replaceChildren();
      if(invalidate)report.textContent="Choices changed. Preview cleared.";
      if(previewButton)previewButton.disabled=false;
      confirmButton.disabled=false;
      const added=offers.filter(o=>o.discover && choices[o.mode]).length;
      for(const update of milestones)update(added);
      const n=Object.values(choices).filter(Boolean).length;
      count.textContent=n+" of "+offers.length+" selected";
      if(unlockHint){
        const grants=offers.filter(earned);
        const selected=grants.filter(o=>choices[o.mode]).length;
        unlockHint.textContent=selected+" of "+grants.length+" unlocks selected. Select unlocks only replaces your selection and clears removals.";
      }
      confirmButton.textContent=n===0?"Apply edits without rewards":
        "Apply edits + "+n+(n===1?" reward change":" reward changes");
      changed.hidden=!offers.some(o=>typeof preferences[o.mode]==="boolean"&&preferences[o.mode]!==choices[o.mode]);
      if(!changed.hidden){
        changed.textContent="Rewards differ from the staged preview. Activity edits remain selected.";
        confirmButton.textContent="Review updated rewards";
      }
    
    };
    for(const offer of offers){
      const label=make(list,"label");
      const box=make(label,"input");
      let selectReward=checked=>{box.checked=checked;refresh();};
      switches.push(select=>selectReward(select(offer)));
      box.type="checkbox";
      box.checked=preferences[offer.mode]??rewardDefault(offer);
      const text=make(label,"span");
      const heading=make(text,"span");
      heading.className="reward-heading";
      const name=make(heading,"strong",offer.action+" "+offer.name);
      name.id="reward-name-"+switches.length;
      box.setAttribute("aria-labelledby",name.id);
      const outcome=make(heading,"span");
      outcome.className="reward-outcome";
      if(offer.detail)make(text,"small",offer.detail);
      else if(offer.mode==="nitrous")make(text,"small","Stunt jumps · "+offer.before+" → "+offer.after+" · requires 50 · menu flag only");
      else make(text,"small",offer.group+" · "+offer.before+" → "+offer.after+" / "+offer.needed+" gold");
      const detail=text.querySelector("small");
      detail.id="reward-detail-"+switches.length;
      box.setAttribute("aria-describedby",detail.id);
      const refresh=()=>{
        choices[offer.mode]=box.checked;
        outcome.textContent=box.disabled?"Below threshold":!box.checked?"Unchanged":offer.action==="Remove"?"Will remove":"Selected";
        label.classList.toggle("reward-removal",box.checked&&offer.action==="Remove");
      };
      if(offer.limit && offer.cheat){
        let selected=box.checked;
        milestones.push(added=>{
          const total=offer.fixed+added;
          box.disabled=total<offer.limit;
          box.checked=selected && !box.disabled;
          text.querySelector("small").textContent=offer.before+" → "+total+" watches · requires "+offer.limit+" · menu flag only";
          refresh();
        });
        selectReward=checked=>{selected=checked;};
      }
      box.onchange=()=>{selectReward(box.checked);recount();};
      refresh();
    }
    recount();
    const footer=make(dlg,"footer");
    const cancel=make(footer,"button","Cancel");
    cancel.className="secondary";
    cancel.onclick=()=>dlg.close("cancel");
    if(previewChoices){
      previewButton=make(footer,"button","Preview choices");
      previewButton.className="secondary";
      previewButton.onclick=async()=>{
        const request=++generation;
        const selected={...choices};
        reviewedHash=null;
        previewButton.disabled=confirmButton.disabled=true;
        report.hidden=false;
        report.textContent="Checking the selected rewards…";
        try{
          const result=await previewChoices(selected);
          if(!dlg.open || request!==generation)return;
          if(!matchesRewardPreview(result,offers,selected))
            throw Error("Could not verify the selected rewards. Preview your choices again.");
          reviewedHash=result.download.sha256;
          report.replaceChildren();
          make(report,"strong","Preview only · "+result.download.size.toLocaleString()+" bytes");
          for(const decision of rewardDecisions(offers,selected))make(report,"small",decision);
          const details=make(report,"details");
          make(details,"summary","Download SHA-256");
          make(details,"code",reviewedHash);
          renderInventoryCapacity(report,result.inventoryCapacity);
          confirmButton.disabled=false;
          if(dlg.scrollHeight>dlg.clientHeight)footer.scrollIntoView({block:"nearest"});
        }catch(error){
          if(dlg.open && request===generation)report.textContent=error.message+" Cancel to return to your edits.";
        }finally{
          if(dlg.open && request===generation)previewButton.disabled=false;
        }
      };
    }
    footer.append(confirmButton);
    confirmButton.onclick=()=>dlg.close("apply");
    dlg.onclose=()=>{dlg.remove();resolve(dlg.returnValue==="apply"?{choices,reviewedHash}:null);};
    document.body.append(dlg);
    dlg.showModal();
  });
}

// A label is valid only for the exact transition seen in this browser session.
const historyNames=new Map();
function historyNotice(action,event,before,after){
  const label=historyNames.get(before+"/"+after)||event?.label;
  toast(action+(label?" · "+label:""));
}
function restoreHistoryFocus(preferred){
  const target=[preferred,"#undoButton","#redo","#switchSave"].map($)
    .find(el=>el && !el.disabled && el.getClientRects?.().length);
  target?.focus();
}

$("#applyChanges").addEventListener("click", async () => {
  if ($("#applyChanges").disabled) return;
  let canceled=false,committed=false,attemptedRewards=[],capacityIssue;
  const pending = [...state.pending.values()];
  const before=state.revision;
  const reviewTitle=draftReviewTitle(pending);
  const hoopIssues=[...new Set(pending.map(hoopWarning).filter(Boolean))];
  if(hoopIssues.length&&!confirm([...hoopIssues,"Keep this combination? Cancel to review."].join("\n")))return;
  if(reviewTitle){
    const lines=pending.map(c=>{
      const {title,change}=pendingDetails(c);
      return [draftArea(c),title,change].filter(Boolean).join(" · ");
    });
    if(!confirm([reviewTitle,...lines,
      pending.length===1?"Apply this edit? Cancel keeps the draft for review.":
      "Apply all together in one Undo step? Cancel keeps every draft for review."].join("\n")))return;
  }
  const outside=outsideStuntEdits();
  if(outside.length && !confirm(["Include stunt edits outside this page?",
      ...outside.map(c=>{const {title,change}=pendingDetails(c); return title+" · "+change;}),
      "Cancel to keep the changes pending."].join("\n"))) return;
  const places=pending.filter(c=>c.item.mode==="place_discovery");
  if (places.length && !confirm(["Discover every remaining location in these categories?",
      ...places.map(c=>c.item.place+" · "+c.item.remaining+" remaining"),
      "Undo reverses the entire batch. There is no individual reset."].join("\n"))) return;
  const venueChanges=pending.filter(c=>c.item.raceVenue);
  const access=pending.filter(c=>c.item.rangeAccess);
  if(access.length && !confirm(["Review shooting range access",
    ...access.map(c=>{const {title,change}=pendingDetails(c);return title+" · "+change;}),
    "Only selected fields change. Related counters and flags are independent.",
    "Apply all "+pending.length+" pending changes to the working copy?"].join("\n")))return;
  if (venueChanges.length) {
    const lines=venueChanges.map(({item,value})=>item.raceVenue+" · "+item.label+"  "+
      formattedStat(item.unit,item.value)+" → "+formattedStat(item.unit,value));
    if (!confirm(["Review venue totals",...lines,
      "These counters leave individual race records unchanged.",
      "Apply all "+pending.length+" pending changes to the working copy?"].join("\n"))) return;
  }
  const workshop=pending.filter(c=>c.workshop);
  const setups=pending.filter(c=>c.item.mode==="gun_setup");
  if(setups.length&&!confirm(["Review gun setup",...setups.map(c=>{
    const {title,change}=pendingDetails(c);
    return title+" · "+change;
  }),"Apply all pending changes to the working copy?"].join("\n")))return;
  if(workshop.length && !confirm(["Review workshop changes",
    ...workshop.map(c=>c.item.sectionName+" · "+c.item.label+"\n"+c.description),
    "Apply all "+pending.length+" pending changes to the working copy?"].join("\n\n"))) return;
  const warnings=[...new Set(pending.map(c=>c.item.independent).filter(Boolean))];
  if(warnings.length&&!confirm(warnings.join("\n")+"\n\nShop items and vehicle components are saved independently. A shop item may override a custom component in-game. Apply your selections?")) return;
  state.applying = true;
  $("#editorPanel").inert = true;
  refreshApplyButton();
  try {
    const changes=buildChanges(pending);
    const payload={working:state.working,revision:state.revision,changes,protectOutfits:!!state.protectOutfits};
    const preset=pending.find(c=>c.item.mode==="studio"&&c.item.path==="preset");
    if(preset){
      if(!/^[a-f0-9]{64}$/.test(preset.previewSha256||""))throw Error("Preview and stage the preset again before applying.");
      payload.previewSha256=preset.previewSha256;
    }
    const rangeResults=changes.some(c=>["range_medal","range_completed"].includes(c.mode));
    const accountEdits=pending.some(c=>c.item.accountKind || c.item.walletCounter);
    const hairEdits=changes.some(c=>c.mode==="story_hair");
    const tutorialEdits=changes.some(c=>c.mode==="shop_intro");
    const gateEdits=changes.some(c=>c.mode==="help_gate"||c.mode==="story_unlock"||c.mode==="key_cloner_access"||c.mode==="equipment_tool_access"||c.mode==="race_access"||c.mode==="treasure_unlock"||c.mode==="bank_payment_flag"||c.mode==="top_fun_numbered"||c.mode==="stunt_livery");
    const waiverEdits=changes.some(c=>c.mode==="range_waiver");
    const tattooEdits=changes.some(c=>c.mode==="tattoo_edit"||c.mode==="catalog_unlock");
    const huntingEdits=changes.some(c=>c.mode==="hunting_sale");
    const robberySumEdits=changes.some(c=>c.robberySum);
    const visitEdits=changes.some(c=>c.mode==="shop_stat"&&c.expected?.[0]===0xd283bea7||c.mode==="robbery"&&c.path.endsWith("/visits"));
    const vestEdits=changes.some(c=>c.mode==="vest_colour");
    const salonEdits=changes.some(c=>c.mode==="salon_edit");
    const radioEdits=changes.some(c=>c.mode==="radio_unlock");
    const barberEdits=changes.some(c=>c.mode==="barber_edit");
    const encounterEdits=changes.some(c=>c.mode==="encounter_expiry");
    const trainingEdits=pending.some(c=>c.item.mode==="character" && /\/(cardio|focus|muscle|weight|repair|muscleSessions|cardioSessions|musclePoints|cardioPoints|focusPoints)$/.test(c.item.path));
    const removals=pending.filter(c=>c.item.mode==="variant_owner" && c.value===false);
    const serviceEdits=changes.some(c=>c.mode==="garage_service"||c.mode==="garage_sales"||c.mode==="garage_listing"||c.mode==="property_reward");
    const heistEdits=changes.some(c=>c.mode==="heist_prep");
    const mapEdits=changes.some(c=>c.mode==="social_feed"||c.mode==="ambient_interaction"||c.mode==="region_visit"||c.mode==="studio"&&c.path==="fog");
    const inventoryEdits=changes.some(c=>String(c.section||"").toLowerCase().replace(/^0x/,"")==="d3f59a5e" || ["wardrobe","garage","gun_setup","variant_owner","base_weapon_grant","card","gym_membership","range_waiver","pocket_supply","tattoo_edit","barber_edit","salon_edit","vest_colour","story_hair","variant_award_history","range_award","preset_award"].includes(c.mode) || c.mode==="character"&&Object.keys(c.value||{}).some(path=>/\/(cash|vest|bank|bankStacks|savings|pending|stash)$/.test(path)) || c.mode==="studio"&&c.path==="preset");
    if (serviceEdits || heistEdits || mapEdits || inventoryEdits || huntingEdits || robberySumEdits || visitEdits || vestEdits || salonEdits || radioEdits || barberEdits || encounterEdits || tattooEdits || waiverEdits || gateEdits || tutorialEdits || hairEdits || accountEdits || trainingEdits || removals.length || rangeResults || pending.some(c=>c.item.linkedLoot||c.item.bulkWardrobe||c.item.bulkAnimalExamined||c.item.bulkCollection||c.item.activityAuto||c.item.contactBulk) || changes.some(c=>vehicleDiscoveryModes.has(c.mode)||["time_record","animal_discovery","weapon_discovery","base_weapon_grant","race_medal","cheat","challenge","stunt_jump","stunt_challenge"].includes(c.mode) || (c.mode==="studio"&&["clock","magazine_styles"].includes(c.path)) ||
        (c.mode==="studio" && c.path==="preset" && c.value.some(x=>["Race Challenges","Stunt jumps","WAiNK · Curiosities"].includes(x))))) {
      const check=await api("/api/studio/preview",{
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)
      });
      const summary=[...(check.effects||[]),...inventoryCapacityLines(check.inventoryCapacity)];
      const manualResults=rangeResults || changes.some(c=>c.mode==="race_medal");
      if((serviceEdits || heistEdits || mapEdits || check.inventoryCapacity || huntingEdits || robberySumEdits || visitEdits || vestEdits || salonEdits || radioEdits || barberEdits || encounterEdits || tattooEdits || waiverEdits || gateEdits || tutorialEdits || hairEdits || accountEdits || trainingEdits || manualResults) && !preset && !check.rewardOffers?.length){
        if(!/^[a-f0-9]{64}$/.test(check.download?.sha256||""))throw Error((tutorialEdits?"Tutorial":hairEdits?"Appearance":accountEdits?"Wallet":trainingEdits?"Training":"Activity")+" preview incomplete. Nothing applied.");
        payload.previewSha256=check.download.sha256;
      }
      if(removals.length){
        for(const entry of removals){
          const {title,change}=pendingDetails(entry);
          summary.push(title+" · "+change);
        }
        for(const row of check.awards||[])summary.push(row.name+" · Award IDs and counts "+row.state);
      }
      for(const {item,value} of pending){
        if(item.mode==="time_record"||item.mode==="studio"&&item.path==="clock")
          summary.push(item.label+" · "+item.value+" → "+value);
      }
      for(const change of changes){
        const name={coal_roll:"Coal Roll",red_headlights:"Red Headlights"}[change.mode];
        if(name)summary.push(name+" · manual choice · "+(String(change.value)==="13"?"Lock":"Unlock"));
      }
      const counts={race_medal:"Race medals",cheat:"Cheat flags",challenge:"Challenges"};
      for (const [mode,label] of Object.entries(counts)) {
        const n=changes.filter(c=>c.mode===mode).length;
        if (n) summary.push(label+" changed · "+n);
      }
      if(check.rewardOffers?.length){
        const decision=await confirmLinkedRewards(check.rewardOffers,summary,pending[0]?.rewardPreferences,
          preset?null:rewardChoices=>api("/api/studio/preview",{
            method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({...payload,rewardChoices})
          }));
        if(!decision){canceled=true;return;}
        payload.rewardChoices=decision.choices;
        if(decision.reviewedHash)payload.previewSha256=decision.reviewedHash;
        attemptedRewards=rewardDecisions(check.rewardOffers,payload.rewardChoices);
        if((preset&&check.rewardOffers.some(o=>payload.rewardChoices[o.mode]!==preset.rewardPreferences?.[o.mode]))||(!preset&&!decision.reviewedHash&&(inventoryEdits||check.inventoryCapacity||check.rewardOffers.some(o=>payload.rewardChoices[o.mode] && /^(kit_|watch_)/.test(o.mode))))){
          const updated=await api("/api/studio/preview",{
            method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)
          });
          if(!matchesRewardPreview(updated,check.rewardOffers,payload.rewardChoices)){
            throw Error("Could not verify the revised reward preview. Your original selection is still pending.");
          }
          const decisions=rewardDecisions(updated.rewardOffers,payload.rewardChoices);
          if(!confirm(["Updated reward preview",...decisions,...inventoryCapacityLines(updated.inventoryCapacity),"Keep the staged activity edits and apply these reward choices?","Cancel keeps your original selection pending."].join("\n"))){
            canceled=true;return;
          }
          payload.previewSha256=updated.download.sha256;
        }
      }else if ((check.rangeWarnings?.length || !changes.every(c=>["stunt_jump","stunt_challenge","range_medal","range_completed"].includes(c.mode))) && !confirm([pending.length===1?"Apply this change to the working copy?":"Apply all "+pending.length+" pending changes to the working copy?",...summary,
        "One Undo restores the whole batch."].join("\n"))) return;
    }
    await api("/api/studio/apply",{
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(payload)
    });
    committed=true;
    state.pending.clear();
    toast(pending.length + (pending.length === 1 ? " change applied" : " changes applied"));
  } catch (error) {
    capacityIssue=error.inventoryCapacity;
    if(attemptedRewards.length && ["stale_field","session_changed"].includes(error.code))
      $("#sessionWarning").textContent+=" Reward confirmation expired. Choose again after reload. Last choices · "+attemptedRewards.join(" · ");
    if(["stale_field","session_changed"].includes(error.code)){
      const warning=$("#sessionWarning");
      if(!warning.hidden){
        warning.tabIndex=-1;
        warning.focus({preventScroll:true});
        warning.scrollIntoView({block:"center"});
      }
    }
    toast(error.message, true);
  } finally {
    try {
      if(committed){
        await refreshStatus();
        if(before && state.revision!==before){
          const names=pending.slice(0,2).map(c=>c.item.path==="preset"?"999% Me":pendingDetails(c).title);
          historyNames.set(before+"/"+state.revision,names.join(", ")+(pending.length>2?" + "+(pending.length-2)+" more":""));
        }
        await loadFields();
      }
    } catch (error) {
      toast(error.message, true);
    }
    state.applying = false;
    $("#editorPanel").inert = false;
    refreshApplyButton();
    if(capacityIssue)globalThis.openInventoryCapacityReview?.(capacityIssue);
    if(canceled)$("#applyChanges").focus({preventScroll:true});
    if(committed && pending.length===1 && pending[0].item.mode==="variant_owner"){
      const controls=[...document.querySelectorAll('#fieldList input[data-mode="variant_owner"]')]
        .filter(input=>input.dataset.path===pending[0].item.path && !input.disabled);
      if(controls.length===1)controls[0].focus();
    }
  }
});

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

$("#desktopPick").addEventListener("click", async () => {
  const button = $("#desktopPick");
  button.disabled = true;
  $("#saveFile").disabled = true;
  $("#openError").textContent = "";
  $("#selectedFile").textContent = "Waiting for a file…";
  try {
    const result = await api("/api/pick", {method:"POST"});
    if (result.cancelled) {
      $("#selectedFile").textContent = "No file selected";
      return;
    }
    $("#selectedFile").textContent = result.editor.sourceName;
    await openEditor();
  } catch (error) {
    $("#openPanel").hidden = false;
    $("#editorPanel").hidden = true;
    $("#selectedFile").textContent = "";
    $("#openError").textContent = error.message;
  } finally {
    button.disabled = false;
    $("#saveFile").disabled = false;
  }
});

$("#saveFile").addEventListener("change", async () => {
  const file = $("#saveFile").files[0];
  if (!file) return;
  $("#saveFile").value="";
  if($("#openPanel").hidden)return;
  if(state.pending.size || state.applying || state.historyBusy || $("#openPanel").inert){
    toast("Finish active edits before opening another save.",true);
    return;
  }
  $("#selectedFile").textContent = file.name+" · Opening a working copy…";
  $("#openError").textContent = "";
  $("#openPanel").inert=true;
  try {
    const data = await fileToBase64(file);
    await api("/api/open-upload", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: file.name, data, snapshot:state.snapshot }),
    });
    await openEditor();
  } catch (error) {
    $("#openError").textContent = file.name+" · "+error.message;
  } finally {
    $("#openPanel").inert=false;
    $("#selectedFile").textContent=file.name;
  }
});

$("#sectionSelect").addEventListener("change", () => {
  const section = state.sections.find((item) => item.hash === $("#sectionSelect").value);
  if (section) selectSection(section);
});
$("#searchButton").addEventListener("click", () => {
  state.offset = 0;
  loadFields().catch((error) => toast(error.message, true));
});
function clearRecordFilter(){
  $("#fieldSearch").value="";
  $("#searchButton").click();
  $("#fieldSearch").focus();
}
$("#fieldSearch").addEventListener("search",event=>{
  const wardrobeSearch=state.selectedDomain==="wardrobe" && state.wardrobeView?.pages?.[state.selectedSubnav]?.search;
  if(!event.target.value&&(state.query||wardrobeSearch)&&!state.fieldRead)clearRecordFilter();
});
$("#fieldSearch").addEventListener("keydown", (event) => {
  if (event.key === "Escape" && (state.query||event.target.value)){
    event.preventDefault();
    clearRecordFilter();
  }
  if (event.key === "Enter") $("#searchButton").click();
});
$("#prevPage").addEventListener("click", () => {
  state.offset = Math.max(0, state.offset - state.limit);
  loadFields();
});
$("#nextPage").addEventListener("click", () => {
  state.offset += state.limit;
  loadFields();
});

$("#undoButton").addEventListener("click", async () => {
  if(state.applying||state.historyBusy) return;
  if(state.pending.size){
    if(!confirm("Discard all pending edits? Previously applied changes will stay.")) return;
    state.pending.clear();
    refreshApplyButton();
    renderFields();
    return;
  }
  state.historyBusy=true;
  $("#editorPanel").inert=true;
  refreshApplyButton();
  try {
    const after=state.revision;
    const result=await api("/api/undo", { method: "POST",headers:{"X-Editor-Snapshot":state.snapshot} });
    await refreshStatus();
    await loadFields();
    historyNotice("Undone",result?.undone,state.revision,after);
  } catch (error) {
    toast(error.message, true);
  } finally {
    state.historyBusy=false;
    $("#editorPanel").inert=false;
    refreshApplyButton();
    restoreHistoryFocus("#undoButton");
  }
});

$("#revertButton").addEventListener("click", async () => {
  if(state.applying||state.historyBusy) return;
  if (!confirm("Revert every change and restore the original working copy?")) return;
  state.historyBusy=true;
  $("#editorPanel").inert=true;
  refreshApplyButton();
  try {
    await api("/api/revert", { method: "POST",headers:{"X-Editor-Snapshot":state.snapshot} });
    state.pending.clear();
    refreshApplyButton();
    await refreshStatus();
    await loadFields();
    toast("All changes reverted");
  } catch (error) {
    toast(error.message, true);
  } finally {
    state.historyBusy=false;
    $("#editorPanel").inert=false;
    refreshApplyButton();
  }
});

async function initializeEditor() {
  try {
    const { editor } = await api("/api/status");
    if (editor) {
      await openEditor(true);
    }
  } catch (error) {
    $("#openError").textContent = error.message;
  }
}

function discardScope(mode,title){
  const entries=[...state.pending].filter(([,c])=>c.item.mode===mode);
  if(!entries.length)return;
  const names=entries.slice(0,5).map(([,entry])=>pendingDetails(entry).title);
  if(entries.length>names.length)names.push("And "+(entries.length-names.length)+" more");
  if(!confirm(["Discard "+entries.length+" pending "+title+" edit"+(entries.length===1?"":"s")+"?",
    ...names,"This includes edits outside the current view. Applied changes stay in your working copy."].join("\n")))return;
  for(const [key] of entries)state.pending.delete(key);
  refreshApplyButton();
  renderFields();
}

const wardrobeEvidenceOptions=[
  ["all","All catalogue records"],
  ["saved-row","Saved unlock row"],
  ["zero-state","Saved unlock state is zero"],
  ["no-row","No saved unlock row"],
  ["award-item","Award grants the item"],
  ["owned-zero","Owned with zero unlock state"],
  ["unavailable","Unlock data unavailable"],
];
function wardrobeEvidenceMatch(row,filter){
  return filter==="all"||filter==="saved-row"&&row.unlockRow===true||
    filter==="zero-state"&&row.unlockRow===true&&row.unlockState===0||
    filter==="no-row"&&row.unlockRow===false||filter==="award-item"&&row.awardItem===true||
    filter==="owned-zero"&&row.owned&&row.unlockRow===true&&row.unlockState===0||
    filter==="unavailable"&&row.unlockRow==null;
}
function wardrobeEvidenceLabel(row){
  if(row.unlockRow==null)return "Unlock data unavailable";
  if(!row.unlockRow)return "No saved unlock row";
  return row.unlockState===0?"Unlock row · Zero state":"Unlock row · Nonzero state";
}

function wardrobePrice(row){
  return Number.isSafeInteger(row.cataloguePrice)&&row.cataloguePrice>=0?row.cataloguePrice:null;
}
function wardrobePriceLabel(row){
  const price=wardrobePrice(row);
  return price===null?"Price unavailable":"$"+price.toLocaleString("en-US");
}
function planWardrobeBulk(pages, filter, options, pending) {
  const wardrobeDrafts=[...pending.values()].filter(change=>change.item.mode==="wardrobe");
  const bodyPending=wardrobeDrafts.some(change=>change.item.path.includes("/body/"));
  let extraReady=wardrobeDrafts.some(change=>change.item.bulkExtra);
  const output=[],budgeted=options.budget!==undefined&&options.budget!==null;
  if(budgeted&&(!Number.isSafeInteger(options.budget)||options.budget<0))return output;
  let budgetLeft=options.budget;
  const contexts=pages.map(page=>{
    const who=page.who;
    const alreadyAdding=new Set(wardrobeDrafts.filter(change=>change.item.path.startsWith(who+"/item/")&&change.value===true)
      .map(change=>change.item.path.split("/")[2]));
    return {page,planned:new Set(),remaining:(page.bulkRoom??0)-alreadyAdding.size,
      verifiedRemaining:(page.bulkVerifiedRoom??page.bulkRoom??0)-alreadyAdding.size};
  });
  const candidates=contexts.flatMap(context=>context.page.clothes.filter(row=>filter(row,context.page.who)).map(garment=>({context,garment})));
  if(budgeted)candidates.sort((a,b)=>(wardrobePrice(a.garment)??Infinity)-(wardrobePrice(b.garment)??Infinity));
  for(const {context,garment} of candidates){
    const {page,planned}=context,who=page.who;
    const {id,name,group}=garment;
    const row={id,name,group,who,owned:garment.owned,cataloguePrice:wardrobePrice(garment)};
    const item={mode:"wardrobe",section:"d3f59a5e",path:who+"/item/"+id,label:name,sectionName:who,
      expected:page.expected,value:garment.owned,bulkWardrobe:true,bulkExtra:garment.extra};
    const key=pendingKey(item);
    let reason="";
    if(planned.has(id)) reason="Same saved item already included";
    else if(pending.has(key)) reason="Already has a pending edit";
    else if(garment.owned) reason="Already owned";
    else if(bodyPending) reason="Apply the pending body change separately";
    else if(page.warning||garment.reason==="Unverified") reason="Ownership could not be verified";
    else if(garment.reason==="Wearing") reason="Currently worn without a verified inventory row";
    else if((garment.missionSensitive||garment.story)&&!options.story) reason="Mission-sensitive item";
    else if(garment.luxury&&!options.watches) reason="Luxury-watch reward";
    else if(garment.extra&&(!options.extra||options.scope!=="selected")) reason="Select an experimental item individually";
    else if(garment.extra&&extraReady) reason="Only one experimental database item per batch";
    else if(budgeted&&row.cataloguePrice===null) reason="Catalogue price unavailable";
    else if(budgeted&&row.cataloguePrice>budgetLeft) reason="Over budget";
    else if(context.remaining<=0) reason="Inventory capacity reserved or reached";
    if(reason) output.push({...row,reason});
    else{
      planned.add(id);
      context.remaining--;
      if(budgeted)budgetLeft-=row.cataloguePrice;
      if(garment.extra) extraReady=true;
      const warnings=[garment.missionSensitive||garment.story?"Mission-sensitive":null,
        garment.luxury?"May affect hideout credit":null,garment.experimental?"Experimental":null,
        context.verifiedRemaining--<=0?"Beyond verified console inventory size":null].filter(Boolean);
      output.push({...row,key,change:{item,value:true,description:["Give clothing",...warnings].join(" · "),
        origin:{area:"wardrobe",tab:who,wardrobe:group}}});
    }
  }
  return output;
}

function renderWardrobe(list) {
  const page=state.fields[0];
  $("#fieldTotal").textContent="";
  if (!page || page.problem) {
    list.textContent=page?.problem || "Wardrobe unavailable";
    return;
  }
  function add(parent,tag,cls="",text="") {
    const node=document.createElement(tag);
    node.className=cls;
    node.textContent=text;
    parent.append(node);
    return node;
  }
  function button(parent,text,action,selected=false) {
    const b=add(parent,"button",selected?"active":"",text);
    b.type="button";
    b.onclick=action;
    return b;
  }
  const who=page.who;
  const root=add(list,"div","wardrobe "+who);
  const view=state.wardrobeView ||= {
    group:({body:"Body",catalogue:"XENO catalogue"})[new URLSearchParams(location.search).get("view")] || "Wearing now",
    filter:"All",extra:true
  };
  const count=page.values[0].value;
  const headline=add(root,"div","wd-bar");
  add(headline,"strong","wd-count",count.toLocaleString()+" / "+page.values[1].value.toLocaleString()+" standard");
  const extras=page.clothes.filter(r=>r.extra);
  add(headline,"span","wd-count",extras.filter(r=>r.owned).length+" / "+extras.length+" experimental");
  if (!page.warning) add(headline,"span","muted",page.inUse+" / "+page.limit+" saved outfits");
  const discard=button(headline,"Discard wardrobe edits",()=>discardScope("wardrobe","wardrobe"));
  discard.className="wd-reset";
  const launch=button(headline,"Give clothing in bulk",()=>openBulk());
  launch.className="secondary wd-bulk-open";
  launch.setAttribute("aria-haspopup","dialog");
  if (page.warning) add(root,"p","muted",page.warning);
  if (!page.layers) {add(root,"p","muted","Restart the editor server to load the outfit tools.");return;}
  const tabs=add(root,"div","wd-bar wd-main");
  const categories=add(root,"div","wd-bar wd-categories");
  const filters=add(root,"div","wd-bar");
  const results=add(root,"div");
  const pages = view.pages ||= {};
  let {group,filter}=view;
  let evidence=view.evidence||"all";
  const target=state.reviewTarget;
  if(who==="lucia"&&target?.mode==="story_hair")group="Story hair";
  if(target?.mode==="tattoo_edit"||target?.mode==="catalog_unlock"&&page.tattooRewardSets?.some(g=>g.targets.some(t=>t.control?.path===target.path)))group="Tattoos";
  if(target?.mode==="catalog_unlock"&&page.clothingShop?.some(r=>r.control?.path===target.path))group="Shop availability";
  if(target?.mode==="barber_edit")group="Barber";
  if(who==="lucia"&&target?.mode==="salon_edit")group="Salon";
  let clothingTarget;
  const itemPrefix=who+"/item/";
  if(target?.mode==="wardrobe" && target.session===state.session && target.request===fieldRequest && target.path.startsWith(itemPrefix)){
    const matches=page.clothes.filter(item=>itemPrefix+item.id===target.path);
    if(matches.length===1){
      [clothingTarget]=matches;
      group=target.wardrobeGroup==="All"?"All":clothingTarget.group;
      filter="All";
      evidence="all";
      if(clothingTarget.extra)view.extra=true;
      $("#fieldSearch").value="";
    }
  }
  const search=$("#fieldSearch").value.trim();
  const query=search.toLowerCase();
  const match=(...words)=>words.join(" ").toLowerCase().includes(query);
  let styleView=null;
  function stage(input,kind,r,original) {
    const item={mode:"wardrobe",section:"d3f59a5e",path:who+"/"+kind+"/"+r.id,expected:page.expected,
      sectionName:who,label:kind==="slot"?"Outfit "+r.number+" · "+r.name:r.name,value:original};
    const key=pendingKey(item);
    const tick=kind==="item";
    const current=state.pending.get(key)?.value ?? original;
    if (tick) input.checked=current;
    else input.value=current;
    input.closest("tr").classList.toggle("changed",current!==original);
    input.onchange=()=>{
      const value=tick?input.checked:input.value;
      if (value===original) state.pending.delete(key);
      else {
        const description=tick?(value?"Give item":"Remove item"):
          (kind==="wear"?(garments.get(original)?.name||"Nothing worn")+" → ":"")+
          (input.selectedOptions?.[0]?.textContent || garments.get(value)?.name || (value?"Selected outfit":"Take off"));
        state.pending.set(key,{item,input,value,description});
      }
      input.closest("tr").classList.toggle("changed",value!==original);
      refreshApplyButton();
    };
  }
  function table(labels) {
    const t=add(results,"table","wd-table");
    const tr=add(add(t,"thead"),"tr");
    for (const label of labels) add(tr,"th","",label);
    return add(t,"tbody");
  }
  const garments=new Map(page.clothes.map(r=>[r.id,r]));
  const clothingGroups=new Set(page.clothes.map(r=>r.group));
  const owners=["lucia","jason"];
  const ownerLabel=owner=>owner[0].toUpperCase()+owner.slice(1);
  function openBulk(){
    const revision=state.revision;
    const queryScope=group==="All"||clothingGroups.has(group);
    const localFilter=(row)=>{
      if(group!=="All"&&row.group!==group) return false;
      if(row.extra&&!view.extra) return false;
      if(styleView ? (!row.styleFamily||JSON.stringify([row.layer,row.styleFamily])!==styleView.key)
        : !match(row.name,row.group,...row.aliases)) return false;
      return wardrobeEvidenceMatch(row,evidence)&&
        (filter==="All"||(filter==="Owned"?row.owned:filter==="Missing"?!row.owned:row.reason==="Wearing"));
    };
    const abort=new AbortController();
    const loaded=new Map([[who,Promise.resolve(page)]]);
    state.wardrobeSelection ??= new Set();
    const dialog=add(document.body,"dialog","wd-bulk-dialog");
    dialog.setAttribute("aria-label","Give clothing in bulk");
    add(dialog,"h2","","Give clothing in bulk");
    add(dialog,"p","muted","Add clothing without changing what either character wears or what’s in their saved outfits.");
    const controls=add(dialog,"div","wd-bulk-controls");
    const owner=add(add(controls,"label","","Character "),"select");
    for(const name of [...owners,"both"])add(owner,"option","",name==="both"?"Both characters":ownerLabel(name)).value=name;
    owner.value=who;
    const scope=add(add(controls,"label","","Scope "),"select");
    for(const [key,label] of [["current","Current category, search and filter"],["all","All clothing categories"],["selected","Pick individual items"],["reward-sets","Reward clothing sets"],["costume-packs","Catalogue clothing combinations"]]){
      const choice=add(scope,"option","",label);
      choice.value=key;
      if(key==="current") choice.disabled=!queryScope;
    }
    scope.value=queryScope?"current":"all";
    const settings=add(dialog,"div","wd-bulk-options");
    function option(label){
      const wrap=add(settings,"label");
      const tick=add(wrap,"input");
      tick.type="checkbox";
      add(wrap,"span","",label);
      return tick;
    }
    const story=option("Include mission-sensitive clothing · Early ownership may block missions");
    const watches=option("Include luxury watches · Early ownership may affect hideout credit");
    const extra=option("Include one extra database item when picked · The game may drop it");
    const budgetBox=add(dialog,"section","wd-budget-plan");
    const budgetToggle=add(add(budgetBox,"label","wd-budget-toggle"),"input");budgetToggle.type="checkbox";budgetToggle.setAttribute("aria-label","Use catalogue budget");
    add(budgetToggle.parentElement,"span","","Use catalogue budget");
    const budgetLabel=add(budgetBox,"label","wd-budget-input","Budget ($) ");
    const budgetInput=add(budgetLabel,"input");budgetInput.type="text";budgetInput.inputMode="numeric";budgetInput.value="1000";budgetInput.disabled=true;budgetInput.setAttribute("aria-label","Catalogue budget in dollars");
    add(budgetBox,"p","muted","Plan by lowest known base catalogue price first, within your scope and inventory room. Store offers may vary. Grants leave balances unchanged.");
    const budgetSummary=add(budgetBox,"p","wd-budget-summary");budgetSummary.setAttribute("aria-live","polite");
    const budgetValue=()=>!budgetToggle.checked?null:/^\d+$/.test(budgetInput.value.trim())?Number(budgetInput.value.trim()):NaN;
    const validBudget=()=>budgetValue()===null||Number.isSafeInteger(budgetValue())&&budgetValue()>=0;
    const manual=add(dialog,"section","wd-bulk-selection");
    const search=add(add(manual,"label","","Find clothing to select "),"input");
    search.type="search";
    search.value=query;
    const selectEvidence=add(add(manual,"label","wd-evidence-filter","Catalogue evidence "),"select");
    selectEvidence.setAttribute("aria-label","Catalogue evidence for selection");
    for(const [key,label] of wardrobeEvidenceOptions)add(selectEvidence,"option","",label).value=key;
    selectEvidence.value=evidence;
    const selectionTools=add(manual,"div","wd-selection-tools");
    const selectMatching=button(selectionTools,"Select matching missing",()=>setMatching(true));
    const clearMatching=button(selectionTools,"Clear matching",()=>setMatching(false));
    const clearAll=button(selectionTools,"Clear all picks",()=>{
      for(const {who,clothes} of activePages)for(const row of clothes)
        state.wardrobeSelection.delete(selectionKey(who,row.id));
      drawChoices();preview();
    });
    const choices=add(manual,"div","wd-bulk-choices");
    const pageTools=add(manual,"div","wd-bulk-picker-pages");
    const back=button(pageTools,"Previous",()=>{pickerPage--;drawChoices();back.focus();});
    const pageCount=add(pageTools,"span","muted");
    const next=button(pageTools,"Next",()=>{pickerPage++;drawChoices();next.focus();});
    const rewards=add(dialog,"section","wd-reward-picker");
    add(rewards,"p","muted","Each set groups clothing granted together. Preview the actual pieces and give only the missing eligible items.");
    const rewardSearch=add(add(rewards,"label","","Find reward clothing sets "),"input");
    rewardSearch.type="search";
    const rewardSelect=add(add(rewards,"label","","Reward clothing set "),"select");
    rewardSelect.setAttribute("aria-label","Reward clothing set");
    const rewardCount=add(rewards,"small","muted");
    rewardCount.setAttribute("aria-live","polite");
    const rewardContents=add(rewards,"div","wd-reward-contents");
    const packs=add(dialog,"section","wd-reward-picker");
    add(packs,"p","muted","Browse catalogue combinations by garment and select one or several looks. Shared pieces count once. Armour stays separate.");
    const packSearch=add(add(packs,"label","","Find catalogue combinations "),"input");packSearch.type="search";
    const packTools=add(packs,"div","wd-selection-tools");
    button(packTools,"Select matching looks",()=>setPackMatching(true));
    button(packTools,"Clear matching looks",()=>setPackMatching(false));
    button(packTools,"Clear all looks",()=>{selectedPacks.clear();drawPacks();preview();});
    const packCount=add(packs,"small","muted");packCount.setAttribute("aria-live","polite");
    const packList=add(packs,"div","wd-pack-list");
    const packDraft=add(packs,"div","wd-reward-picker");
    const count=add(dialog,"p","wd-bulk-count");
    count.setAttribute("aria-live","polite");
    const detail=add(dialog,"details","wd-bulk-details");
    add(detail,"summary","","Review changes and skips");
    const lines=add(detail,"ul");
    const actions=add(dialog,"div","wd-bulk-actions");
    button(actions,"Cancel",()=>dialog.close()).className="secondary";
    const stage=button(actions,"Add to changes",()=>{
      if(!validBudget())return;
      if(loading||state.revision!==revision||state.applying||state.historyBusy){
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      for(const {key,change} of plan().filter(row=>row.change))state.pending.set(key,change);
      dialog.close();
      draw();
      refreshApplyButton();
      launch.focus();
    });
    dialog.onclose=()=>{abort.abort();dialog.remove();if(launch.isConnected)launch.focus();};
    let loading=true, revisionRequest=0, activePages=[], pickerPage=0;
    let activeRewards=[],rewardChoice=null,activePacks=[];
    const selectedPacks=new Set();
    const matchingPacks=()=>activePacks.filter(pack=>pack.search.includes(packSearch.value.trim().toLowerCase()));
    function setPackMatching(on){
      for(const pack of matchingPacks())if(on)selectedPacks.add(pack.key);else selectedPacks.delete(pack.key);
      drawPacks();preview();
    }
    function drawPacks(){
      const matching=matchingPacks();packList.replaceChildren();
      packCount.textContent=`${matching.length} matching combinations · ${activePacks.filter(p=>selectedPacks.has(p.key)).length} selected`;
      for(const pack of matching){
        const line=add(packList,"div","wd-pack-row");
        const tick=add(line,"input");tick.type="checkbox";tick.checked=selectedPacks.has(pack.key);
        tick.setAttribute("aria-label","Select "+pack.label);
        const contents=add(line,"details");
        add(contents,"summary","",pack.label+` · ${pack.pieces.filter(r=>r.owned).length}/${pack.pieces.length} owned`);
        const rows=add(contents,"ul");
        for(const row of pack.pieces)add(rows,"li",row.owned?"good":"muted",row.name+" · "+(row.owned?"Owned":"Missing"));
        if(pack.armorExcluded)add(contents,"p","muted","Motocross Chest Guard stays separate under body armour.");
        tick.onchange=()=>{if(tick.checked)selectedPacks.add(pack.key);else selectedPacks.delete(pack.key);packCount.textContent=`${matching.length} matching combinations · ${activePacks.filter(p=>selectedPacks.has(p.key)).length} selected`;preview();};
      }
    }
    function loadPacks(){
      activePacks=activePages.flatMap(p=>{
        const clothes=new Map(p.clothes.map(row=>[row.id,row]));
        return (p.costumePacks||[]).map(pack=>{
          const pieces=pack.items.map(id=>clothes.get(id)).filter(Boolean);
          const names=pieces.map(row=>row.name).sort((a,b)=>a.localeCompare(b));
          return {...pack,pieces,label:`${ownerLabel(p.who)} · ${names.join(" / ")}`,
            search:[ownerLabel(p.who),...pieces.flatMap(row=>[row.name,row.group,...row.aliases])].join(" ").toLowerCase()};
        });
      }).sort((a,b)=>a.label.localeCompare(b.label));
      drawPacks();
    }
    function drawPackDraft(){
      packDraft.replaceChildren();
      const chosen=activePacks.filter(p=>selectedPacks.has(p.key));
      if(chosen.length!==1||chosen[0].who!==who)return;
      const pack=chosen[0];
      const changedSlot=s=>["pieces","slot","catalogue","copy"].some(kind=>pending(kind,s.id));
      const free=page.slots.filter(s=>s.empty&&!s.protected&&!changedSlot(s)&&!copying(s.id));
      const blocked=[...state.pending.values()].some(c=>c.item.mode==="wardrobe"&&c.item.path.startsWith(who+"/"));
      if(!pack.draft||blocked||!free.length||page.free<=page.slots.filter(s=>s.empty&&changedSlot(s)).length){
        add(packDraft,"small","muted","An outfit draft requires owned compatible pieces, an empty slot and no pending wardrobe edits for this character.");return;
      }
      const destination=add(add(packDraft,"label","","Empty outfit slot "),"select");
      destination.append(new Option("Choose a slot",""));
      for(const slot of free)destination.append(new Option("Slot "+slot.number,slot.id));
      const compose=button(packDraft,"Load owned pieces into outfit draft",()=>{
        const slot=free.find(s=>s.id===destination.value);if(!slot||state.revision!==revision||state.applying||state.historyBusy)return;
        dialog.close();group="Saved outfits";view.edit=slot.id;change("pieces",slot.id,pack.draft,slot.kits);
      });
      compose.disabled=true;destination.onchange=()=>{compose.disabled=!destination.value;};
      add(packDraft,"small","muted","Uses verified saved garment states. Review the draft before applying.");
    }
    const selectionKey=(owner,id)=>owner+"/item/"+id;
    const selectionFilter=(row,owner)=>state.wardrobeSelection.has(selectionKey(owner,row.id));
    const pickerMatches=row=>wardrobeEvidenceMatch(row,selectEvidence.value)&&
      [row.name,row.group,...row.aliases].join(" ").toLowerCase().includes(search.value.trim().toLowerCase());
    function setMatching(on){
      if(on){
        const candidates=planWardrobeBulk(activePages,pickerMatches,
          {scope:"selected",story:story.checked,watches:watches.checked,extra:extra.checked,budget:budgetValue()},state.pending);
        for(const candidate of candidates)if(candidate.change||budgetToggle.checked&&["Over budget","Catalogue price unavailable","Inventory capacity reserved or reached"].includes(candidate.reason))
          state.wardrobeSelection.add(selectionKey(candidate.who,candidate.id));
      }else{
        for(const {who,clothes} of activePages)for(const row of clothes)
          if(pickerMatches(row))state.wardrobeSelection.delete(selectionKey(who,row.id));
      }
      drawChoices();preview();
    }
    const rewardFilter=row=>rewardChoice?.ids.has(row.id)||false;
    const packFilter=(row,owner)=>activePacks.some(pack=>pack.who===owner&&selectedPacks.has(pack.key)&&pack.items.includes(row.id));
    const plan=()=>planWardrobeBulk(activePages,scope.value==="all"?()=>true:scope.value==="current"?localFilter:
      scope.value==="reward-sets"?rewardFilter:scope.value==="costume-packs"?packFilter:selectionFilter,
      {scope:scope.value,story:story.checked,watches:watches.checked,extra:extra.checked,budget:budgetValue()},state.pending);
    function preview(){
      extra.parentElement.hidden=scope.value!=="selected";
      if(loading) return;
      const data=plan();
      const ready=data.filter(row=>row.change);
      const subtotal=ready.reduce((sum,row)=>sum+BigInt(row.cataloguePrice??0),0n);
      const unpriced=ready.filter(row=>row.cataloguePrice===null).length;
      let totalLabel=`Catalogue subtotal $${subtotal.toLocaleString("en-US")}${unpriced?` · ${unpriced} selected without prices`:""}`;
      if(budgetToggle.checked){
        if(!validBudget())totalLabel="Enter a whole, non-negative dollar budget.";
        else totalLabel+=` · $${(BigInt(budgetValue())-subtotal).toLocaleString("en-US")} remaining · ${data.filter(row=>row.reason==="Over budget").length} over budget · ${data.filter(row=>row.reason==="Catalogue price unavailable").length} unpriced skipped`;
      }
      budgetSummary.textContent=totalLabel;
      count.textContent=ready.length+" to give · "+(data.length-ready.length)+" skipped"+
        (scope.value==="selected"?" · "+data.length+" selected":"")+
        (ready.some(row=>row.change.description.includes("Beyond verified console inventory size"))?
          " · Some grants exceed the verified console inventory size":"");
      stage.disabled=!ready.length||!validBudget();
      lines.replaceChildren();
      if(detail.open) for(const row of data)
        add(lines,"li",row.reason?"muted":"",ownerLabel(row.who)+" · "+row.name+" · "+wardrobePriceLabel(row)+" — "+(row.reason||row.change.description));
      if(scope.value==="costume-packs")drawPackDraft();
      if(scope.value==="reward-sets"){
        rewardContents.replaceChildren();
        if(!rewardChoice){add(rewardContents,"p","muted","Select a set to review its pieces.");return;}
        for(const who of activePages.map(p=>p.who)){
          const pieces=data.filter(row=>row.who===who);
          if(!pieces.length)continue;
          const owned=pieces.filter(row=>row.owned).length;
          const heading=add(rewardContents,"strong","",`${ownerLabel(who)} · ${owned}/${pieces.length} already owned`);
          heading.className="wd-reward-owner";
          const list=add(rewardContents,"ul");
          for(const row of pieces){
            const line=add(list,"li","wd-reward-piece");
            add(line,"span","",row.name+" · "+wardrobePriceLabel(row));
            add(line,"small",row.change?"good":"muted",row.reason||row.change.description);
          }
        }
      }
    }
    function drawRewardChoices(){
      const previous=rewardChoice?.key||"";
      const query=rewardSearch.value.trim().toLowerCase();
      const found=activeRewards.filter(set=>set.search.includes(query));
      rewardSelect.replaceChildren(new Option("Choose a reward set", ""));
      for(const set of found){
        const label=`${set.pieces.length} pieces · ${set.names.slice(0,2).join(" / ")}`;
        rewardSelect.append(new Option(label,set.key));
      }
      rewardSelect.value=found.some(set=>set.key===previous)?previous:"";
      rewardChoice=found.find(set=>set.key===rewardSelect.value)||null;
      rewardCount.textContent=found.length+" matching set"+(found.length===1?"":"s");
      preview();
    }
    function loadRewardChoices(){
      const wardrobeMaps=activePages.map(p=>new Map(p.clothes.map(row=>[row.id,row])));
      activeRewards=(page.rewardSets||[]).flatMap(set=>{
        const pieces=wardrobeMaps.flatMap(map=>set.items.map(id=>map.get(id)).filter(Boolean));
        if(!pieces.length)return [];
        const names=[...new Set(pieces.map(row=>row.name))].sort((a,b)=>a.localeCompare(b));
        return [{key:set.awards[0],ids:new Set(set.items),pieces,names,
          search:pieces.flatMap(row=>[row.name,...row.aliases,row.group]).join(" ").toLowerCase()}];
      }).sort((a,b)=>a.names[0].localeCompare(b.names[0]));
      drawRewardChoices();
    }
    function drawChoices(){
      choices.replaceChildren();
      const found=activePages.flatMap(({who,clothes})=>clothes.filter(pickerMatches).map(row=>({row,who})));
      const size=60;
      pickerPage=Math.max(0,Math.min(pickerPage,Math.ceil(found.length/size)-1));
      const offset=pickerPage*size;
      back.disabled=offset===0;
      next.disabled=offset+size>=found.length;
      pageCount.textContent=found.length?(offset+1)+"–"+Math.min(offset+size,found.length)+" of "+found.length:"No matching clothing";
      selectMatching.disabled=!found.some(({row})=>!row.owned);
      clearMatching.disabled=!found.some(({row,who})=>state.wardrobeSelection.has(selectionKey(who,row.id)));
      clearAll.disabled=!activePages.some(({who,clothes})=>clothes.some(row=>state.wardrobeSelection.has(selectionKey(who,row.id))));
      for(const {row,who} of found.slice(offset,offset+size)){
        const line=add(choices,"label","wd-bulk-pick");
        const tick=add(line,"input");
        tick.type="checkbox";
        const key=selectionKey(who,row.id);
        tick.checked=state.wardrobeSelection.has(key);
        const text=add(line,"span","",ownerLabel(who)+" · "+row.name);
        add(text,"small","muted",[row.owned?"Owned":"Missing",wardrobePriceLabel(row),wardrobeEvidenceLabel(row),row.awardItem?"Item grant in award catalogue":""].filter(Boolean).join(" · "));
        tick.onchange=()=>{
          if(tick.checked) state.wardrobeSelection.add(key);
          else state.wardrobeSelection.delete(key);
          clearMatching.disabled=!found.some(({row,who})=>state.wardrobeSelection.has(selectionKey(who,row.id)));
          clearAll.disabled=!activePages.some(({who,clothes})=>clothes.some(row=>state.wardrobeSelection.has(selectionKey(who,row.id))));
          preview();
        };
      }
    }
    async function read(name){
      if(!loaded.has(name))
        loaded.set(name,api("/api/fields?section=d3f59a5e&domain=wardrobe&subnav="+name,{signal:abort.signal})
                    .then(({fields})=>fields[0]).catch(error=>{loaded.delete(name);throw error;}));
      return loaded.get(name);
    }
    async function load(){
      const request=++revisionRequest;
      loading=true;
      stage.disabled=true;
      count.textContent="Reading clothing ownership…";
      lines.replaceChildren();
      manual.hidden=scope.value!=="selected";
      rewards.hidden=scope.value!=="reward-sets";
      packs.hidden=scope.value!=="costume-packs";
      choices.replaceChildren();
      try{
        const data=await Promise.all((owner.value==="both"?owners:[owner.value]).map(read));
        if(abort.signal.aborted||request!==revisionRequest)return;
        if(data.some(r=>!r||!Array.isArray(r.clothes)||r.expected!==page.expected))
          throw Error("The wardrobe changed or could not be read. Close the review and reload.");
        activePages=data;
        loading=false;
        pickerPage=0;
        if(!manual.hidden)drawChoices();
        if(!rewards.hidden)loadRewardChoices();
        if(!packs.hidden)loadPacks();
        preview();
        const unavailable=data.filter(r=>r.problem||r.warning).map(r=>ownerLabel(r.who));
        if(unavailable.length)count.textContent+=" · Unverified wardrobe for "+unavailable.join(", ");
      }catch(error){
        if(!abort.signal.aborted&&request===revisionRequest)count.textContent=error.message;
      }
    }
    owner.onchange=scope.onchange=load;
    story.onchange=watches.onchange=extra.onchange=preview;
    budgetToggle.onchange=()=>{budgetInput.disabled=!budgetToggle.checked;preview();};
    budgetInput.oninput=preview;
    search.oninput=selectEvidence.onchange=()=>{pickerPage=0;drawChoices();};
    packSearch.oninput=()=>{drawPacks();preview();};
    rewardSearch.oninput=drawRewardChoices;
    rewardSelect.onchange=()=>{rewardChoice=activeRewards.find(set=>set.key===rewardSelect.value)||null;preview();};
    detail.ontoggle=preview;
    dialog.showModal();
    load();
  }
  const field=(kind,id)=>({mode:"wardrobe",section:"d3f59a5e",path:who+"/"+kind+"/"+id,expected:page.expected});
  function slotTarget(control,kind,id){
    control.dataset.mode="wardrobe";
    control.dataset.path=field(kind,id).path;
    return control;
  }
  const pending=(kind,id)=>state.pending.get(pendingKey(field(kind,id)))?.value;
  const copyTarget=id=>page.slots.find(s=>pending("copy",s.id)===id);
  const copying=id=>pending("copy",id)||copyTarget(id);
  function change(kind,id,value,original) {
    const item=field(kind,id), key=pendingKey(item);
    if (JSON.stringify(value)===JSON.stringify(original)) state.pending.delete(key);
    else {
      const slot=page.slots?.find(s=>s.id===id);
      item.sectionName=who;
      item.label=slot?"Outfit "+slot.number+" · "+slot.name:"Body";
      let description;
      if(kind==="pieces"){
        const saved=new Map(original),draft=new Map(value);
        const names=ids=>ids.map(id=>pieceName(slot,id)).join(", ");
        const added=names([...draft.keys()].filter(id=>!saved.has(id)));
        const removed=names([...saved.keys()].filter(id=>!draft.has(id)));
        const styled=names([...draft.keys()].filter(id=>saved.has(id)&&saved.get(id)!==draft.get(id)));
        const ordered=original.filter(([id])=>draft.has(id));
        const moved=value.filter(([id])=>saved.has(id)).some(([id],i)=>ordered[i]?.[0]!==id);
        description=[added&&"Add "+added,removed&&"Remove "+removed,styled&&"Restyle "+styled,moved&&"Reorder pieces"].filter(Boolean).join(" · ");
      }
      else if(kind==="copy"){
        const from=page.slots.find(s=>s.id===value);
        description="Copy "+from.number+" · "+from.name+" to slot "+slot.number+" with all "+from.kits.length+" pieces";
      }
      else if(kind==="body")description=value.restore?"Restore original look":
        (page.body?.options.find(x=>x.id===value.preset)?.name||"Body preset")+" · "+value.parts.join(", ");
      else description="Replace with "+((kind==="catalogue"?page.catalogue?.rows:page.presets)?.find(x=>x.id===value)?.name||"selected outfit");
      state.pending.set(key,{item,value,description});
    }
    refreshApplyButton();
    draw();
  }
  function salonEditor(){
    const data=page.salon,box=add(results,"section","salon-editor");
    add(box,"h3","","Lucia’s nail salon");
    if(!data||data.problem){add(box,"p","muted",data?.problem||"Saved nail records unavailable.");return;}
    add(box,"p","muted","Browse 116 salon designs. Switch an equipped polish when its inventory item and saved appearance kits agree. Changes preserve the existing item’s identity and affect its matching looks. Buy a polish in-game first if no verified equipped polish exists. Experimental appearance edits.");
    const grid=add(box,"div","barber-grid");
    for(const [kind,g] of Object.entries(data.kinds)){
      const label=kind==="manicure"?"Manicure":"Pedicure",card=add(grid,"article","barber-card");
      add(card,"h4","",label+" · "+g.options.length+" designs");
      add(card,"p","barber-current","Saved appearance: "+(g.current.join(", ")||"No linked polish"));
      add(card,"p","muted",`${g.rows} saved polish items · ${g.looks} matching saved look kits`);
      if(!g.switch)add(card,"p","muted",g.keep?"Retain the equipped polish to clear duplicate inventory rows.":g.rows?"Polish records do not have a verified single equipped appearance link.":"Buy and apply a polish at the salon before switching it here.");
      const field={mode:"salon_edit",section:"9653b39d",path:"/salon_edit/"+kind,expected:data.expected,recordName:"Lucia",label};
      const key=pendingKey(field),draft=()=>state.pending.get(key)?.value;
      function stage(value,description){
        if(value===undefined)state.pending.delete(key);else state.pending.set(key,{item:field,value,expected:field.expected,description});
        refreshApplyButton();render();
      }
      const filters=add(card,"div","barber-controls");
      const search=add(filters,"input");search.type="search";search.placeholder="Find "+label.toLowerCase();search.setAttribute("aria-label","Find "+label);
      const size=add(filters,"select");size.setAttribute("aria-label",label+" nail length");size.add(new Option("All lengths",""));
      for(const s of [...new Set(g.options.map(r=>r.size))].sort())size.add(new Option(s[0].toUpperCase()+s.slice(1),s));
      const select=add(card,"select");select.setAttribute("aria-label","Choose "+label);select.dataset.mode="salon_edit";select.dataset.path=field.path;
      const preview=add(card,"p","barber-selection");const tools=add(card,"div","barber-actions");
      const sw=button(tools,"Stage "+label,()=>{const r=g.options.find(r=>r.id===select.value);if(r&&g.switch&&!r.owned&&r.available)stage(r.id,`${label} · ${r.name} · Replace equipped item and matching look kits`);});
      const repair=g.keep?button(tools,"Keep equipped polish",()=>stage("keep",label+" · Remove extra unequipped rows")):null;
      const clear=g.clear?button(tools,"Remove polish",()=>stage("clear",label+" · Clear polish items and matching appearance kits")):null;
      const discard=button(tools,"Discard choice",()=>stage(undefined));
      const pending=add(card,"p","muted");pending.setAttribute("aria-live","polite");
      let chosen=draft()||g.options.find(r=>r.applied)?.id||"";
      function render(){
        const shown=g.options.filter(r=>(!size.value||r.size===size.value)&&[r.name,r.size,r.design,r.variant].join(" ").toLowerCase().includes(search.value.trim().toLowerCase()));
        select.replaceChildren(new Option("Browse salon designs",""));
        for(const r of shown)select.add(new Option(`${r.name} · ${r.size}${r.variant?" · Variant "+r.variant:""}${r.applied?" · Equipped":r.owned?" · Owned":""}`,r.id));
        select.value=chosen;const selected=shown.find(r=>r.id===select.value);
        preview.textContent=selected?`${selected.name} · ${selected.size} nails${selected.applied?" · Equipped":selected.owned?" · Owned":selected.available?"":" · Already recorded elsewhere"}`:`${shown.length} matching designs`;
        sw.disabled=!selected||!g.switch||selected.owned||!selected.available;discard.disabled=draft()===undefined;
        if(repair)repair.disabled=draft()==="keep";if(clear)clear.disabled=draft()==="clear";
        pending.textContent=draft()?"Pending: "+(draft()==="keep"?"Keep equipped polish":draft()==="clear"?"Remove polish":g.options.find(r=>r.id===draft())?.name):"No pending choice";
      }
      search.oninput=size.onchange=render;select.onchange=()=>{chosen=select.value;render();};render();
    }
  }
  function barberEditor(){
    const data=page.barber, box=add(results,"section","barber-editor");
    const owner=who==="lucia"?"Lucia":"Jason";
    add(box,"h3","",owner+"’s barber");
    if(!data||data.problem){add(box,"p","muted","Saved barber records unavailable.");return;}
    add(box,"p","muted",`${data.records} eligible saved looks. Barber purchases replace or add the associated inventory item. Story and other character styles change appearance only. Colour samples are approximate. Appearance changes are experimental; review exact changes before applying.`);
    if(data.skipped.length) add(box,"p","muted",`${data.skipped.length} unusual saved looks will be skipped.`);
    if(data.doubled.length) add(box,"p","muted","Selecting a corresponding style, colour or beard can merge duplicate kits in a saved look.");
    if(data.rowsProblem) add(box,"p","muted","Some saved inventory rows could not be verified. Purchase options are unavailable.");
    const labels={style:"Hairstyle",colour:"Hair colour",brows:"Eyebrows",lashes:"Eyelashes",beard:"Beard",beardColour:"Beard colour"};
    const sources={barber:"Barber purchases",story:"Story styles",npc:"Other character styles"};
    const field=kind=>({mode:"barber_edit",section:"9653b39d",path:`/barber_edit/${who}/${kind}`,expected:data.expected,recordName:owner,label:labels[kind]||"Repair beard"});
    const draft=kind=>state.pending.get(pendingKey(field(kind)))?.value;
    function stage(kind,value,description){
      const item=field(kind),key=pendingKey(item);
      if(value===undefined)state.pending.delete(key);
      else state.pending.set(key,{item,value,expected:item.expected,description});
      refreshApplyButton();
    }
    if(who==="jason"){
      add(box,"p","muted",`${data.beardsOffered} of ${data.beardsSold} shop beard styles have verified appearance mappings. Other supported story beards are available below.`);
      if(data.beardStuck){
        const repair=add(box,"label","barber-repair");
        const cb=add(repair,"input");cb.type="checkbox";cb.checked=!!draft("beardReset");
        add(repair,"span","","Repair duplicate beard kits and facial/chest hair inventory rows");
        cb.onchange=()=>{stage("beardReset",cb.checked?true:undefined,"Repair duplicate beard records");draw();};
      }
    }
    const grid=add(box,"div","barber-grid");
    for(const [kind,offers] of Object.entries(data.offers)){
      const label=labels[kind],card=add(grid,"article","barber-card");
      add(card,"h4","",label+" · "+offers.length);
      add(card,"p","barber-current","Saved appearance: "+(data.current[kind]?.name|| (data.current[kind]?"Unlabelled kit":"No recorded kit")));
      const inventory=data.inventoryNames[kind];
      if(inventory) add(card,"p","muted","Saved inventory: "+(inventory.join(", ")||"No item"));
      const controls=add(card,"div","barber-controls");
      const search=add(controls,"input");search.type="search";search.placeholder="Find "+label.toLowerCase();search.setAttribute("aria-label","Find "+label);
      const source=add(controls,"select");source.setAttribute("aria-label",label+" source");source.add(new Option("All sources",""));
      for(const key of Object.keys(sources))if(offers.some(r=>r.source===key))source.add(new Option(sources[key],key));
      const select=add(card,"select");select.setAttribute("aria-label","Choose "+label);select.dataset.mode="barber_edit";select.dataset.path=field(kind).path;
      const summary=add(card,"p","barber-selection");summary.setAttribute("aria-live","polite");
      const swatches=add(card,"div","barber-swatches");
      const tools=add(card,"div","barber-actions");
      const apply=button(tools,"Stage "+label,()=>{const r=offers.find(r=>r.id===select.value);if(!r||blocked(r))return;stage(kind,r.id,`${owner} · ${label} · ${r.name} · ${r.row?"Inventory and appearance":"Appearance only"}`);render();});
      const clear=button(tools,"Discard choice",()=>{stage(kind,undefined);render();});
      const count=add(tools,"span","muted");
      const blocked=r=>r.row&&(data.rowsProblem||((inventory?.length||0)>1&&!(draft("beardReset")&&["beard","beardColour"].includes(kind))));
      let chosen=draft(kind)||offers.find(r=>r.primary)?.id||"";
      function render(){
        const shown=offers.filter(r=>(!source.value||r.source===source.value)&&[r.name,...(Array.isArray(r.worn)?r.worn:[])].join(" ").toLowerCase().includes(search.value.trim().toLowerCase()));
        select.replaceChildren(new Option("Choose a style or shade",""));
        for(const r of shown){const opt=new Option(r.name+(r.primary?" · Saved appearance":"")+(r.owned?" · Saved item":"")+" · "+sources[r.source],r.id);opt.disabled=!!blocked(r);select.add(opt);}
        select.value=chosen;const selected=shown.find(r=>r.id===select.value);
        swatches.replaceChildren();
        for(const r of shown.filter(r=>r.swatch)){
          const sw=button(swatches,"",()=>{chosen=r.id;render();},r.id===chosen);sw.title=r.name;sw.setAttribute("aria-label","Preview "+r.name);sw.disabled=!!blocked(r);
          const [a,b]=r.swatch;sw.style.background=b?`linear-gradient(90deg,${a} 50%,${b} 50%)`:a;
        }
        summary.textContent=selected?`${selected.name} · ${selected.row?"Inventory and appearance":"Appearance only"}${selected.source==="npc"?" · Experimental style":""}`:"Choose an option to preview its scope.";
        apply.disabled=!selected||!!blocked(selected);clear.disabled=draft(kind)===undefined;
        count.textContent=
          `${shown.length} matching${draft(kind)?" · Pending: "+offers.find(r=>r.id===draft(kind))?.name:""}`;
      }
      search.oninput=source.onchange=render;
      select.onchange=()=>{chosen=select.value;render();};render();
    }
  }
  function clothingShop(){
    const data=page.clothingShop||[];
    const box=add(results,"section","clothing-shop");
    add(box,"h3","",who==="lucia"?"Lucia’s clothing shop offers":"Jason’s clothing shop offers");
    if(!data.length){add(box,"p","muted","Saved shop offers could not be verified.");return;}
    add(box,"p","muted","Unlock saved offers for purchase. Ownership, current outfits and award history stay separate. Store appearance after editing is unverified.");
    const filters=add(box,"div","listing-tools");
    const search=add(filters,"input");search.type="search";search.placeholder="Find clothing offer";search.setAttribute("aria-label","Find clothing offer");
    const category=add(filters,"select");category.setAttribute("aria-label","Clothing shop category");category.add(new Option("All categories",""));
    for(const name of [...new Set(data.map(r=>r.category))].sort())category.add(new Option(name,name));
    const filter=add(filters,"select");filter.setAttribute("aria-label","Clothing shop status");
    for(const [v,n] of [["all","All offers"],["locked","Locked"],["available","Available"],["owned","Owned"],["unowned","Not owned"]])filter.add(new Option(n,v));
    const tools=add(box,"div","listing-tools");const bulk=add(tools,"button","secondary","Unlock matching offers");bulk.type="button";
    const status=add(tools,"span","muted");status.setAttribute("aria-live","polite");
    const table=add(add(box,"div","clothshop-wrap"),"table","phone-table");
    const head=add(add(table,"thead"),"tr");for(const label of ["Shop offer","Category","Saved availability","Ownership","Edit"])add(head,"th","",label).scope="col";
    const rows=add(table,"tbody");
    const item=r=>({...r.control,mode:"catalog_unlock",type:"integer",label:r.label+(r.detail?" · "+r.detail:""),recordName:r.label});
    const staged=r=>r.control&&state.pending.has(pendingKey(item(r)));
    function conflict(r){
      if(!r.control)return false;
      return [...state.pending.values()].some(c=>c.item.section===r.control.section&&c.item.path===r.control.path||c.item.mode==="wardrobe"&&(c.item.path.endsWith("/"+r.id)||c.value===r.id||Array.isArray(c.value)&&JSON.stringify(c.value).includes(r.id))||c.item.mode==="salon_edit"&&c.value===r.id);
    }
    const canUnlock=r=>r.control&&!conflict(r);
    const matches=()=>data.filter(r=>r.label.toLowerCase().includes(search.value.trim().toLowerCase())&&(!category.value||r.category===category.value)&&
      (filter.value==="all"||filter.value===r.state.toLowerCase()||filter.value==="owned"&&r.owned||filter.value==="unowned"&&!r.owned));
    function queue(chosen){
      for(const row of chosen.filter(canUnlock)){
        const field=item(row);state.pending.set(pendingKey(field),{item:field,expected:field.value,value:field.target,
          description:"Unlock clothing shop offer · "+field.label,origin:{area:"wardrobe",tab:who}});
      }
      draw();refreshApplyButton();
    }
    function draw(){
      const found=matches();rows.replaceChildren();const count=found.filter(canUnlock).length;
      status.textContent=found.length+" / "+data.length+" offers · "+count+" available to unlock";bulk.disabled=!count;
      for(const row of found){
        const tr=add(rows,"tr"),label=add(tr,"th","",row.label);label.scope="row";
        if(row.detail)add(label,"small","muted document-note",row.detail);
        add(tr,"td","muted",row.category);add(tr,"td",row.state==="Available"?"good":"muted",row.state);
        add(tr,"td",row.owned?"good":"muted",row.owned?"Owned":"Not owned");
        const cell=add(tr,"td");
        if(row.control){
          const button=add(cell,"button","secondary",staged(row)?"Unlock pending":conflict(row)?"Other pending edit":"Unlock offer");button.type="button";button.disabled=!canUnlock(row);
          button.setAttribute("aria-label","Unlock offer · "+row.label+(row.detail?" · "+row.detail:""));button.onclick=()=>queue([row]);
        }else add(cell,"span","muted",row.state==="Available"?"Saved":"Unverified");
      }
    }
    if(state.reviewTarget?.mode==="catalog_unlock")search.value=data.find(r=>r.control?.path===state.reviewTarget.path)?.label||"";
    search.oninput=category.onchange=filter.onchange=draw;bulk.onclick=()=>queue(matches());draw();
  }
  function tattooEditor(){
    const data=page.tattoos;
    const box=add(results,"section","tattoo-editor");
    add(box,"h3","",who==="lucia"?"Lucia’s tattoos":"Jason’s tattoos");
    if(!data||data.problem){add(box,"p","muted",data?.problem||"Tattoo records unavailable.");return;}
    add(box,"p","muted","Adding or removing a tattoo updates its inventory and appearance together. Select one style per design and review the projected look size.");
    if(page.tattooRewardSets?.length){
      const groups=page.tattooRewardSets;
      const panel=add(box,"details","tattoo-reward-sets");
      add(panel,"summary","","Tattoo shop reward sets · "+groups.length+" sets");
      panel.open=groups.some(g=>g.targets.some(t=>t.control&&t.control.path===state.reviewTarget?.path));
      add(panel,"p","muted","Unlock the linked shop offers for the wearers listed. Tattoo ownership, appearance, reward requirements and recorded award history are unchanged.");
      const filters=add(panel,"div","listing-tools");
      const find=add(filters,"input");find.type="search";find.placeholder="Find reward set";find.setAttribute("aria-label","Find tattoo reward set");
      const scope=add(filters,"select");scope.setAttribute("aria-label","Tattoo reward wearer");
      for(const [v,n] of [["all","All wearers"],["lucia","Includes Lucia"],["jason","Includes Jason"]])scope.add(new Option(n,v));
      const bulk=add(filters,"button","secondary","Unlock matching sets");bulk.type="button";
      const status=add(panel,"p","muted");status.setAttribute("aria-live","polite");
      const body=add(panel,"div","tattoo-reward-list");
      const item=t=>({...t.control,mode:"catalog_unlock",type:"integer",label:t.owner[0].toUpperCase()+t.owner.slice(1)+" · "+t.name,recordName:t.name});
      const pending=t=>t.control&&state.pending.has(pendingKey(item(t)));
      const blocked=t=>t.control&&[...state.pending.values()].some(c=>c.item.section===t.control.section&&c.item.path===t.control.path);
      const missing=g=>g.targets.filter(t=>t.control&&!blocked(t));
      const matches=()=>groups.filter(g=>(scope.value==="all"||g.targets.some(t=>t.owner===scope.value))&&g.title.toLowerCase().includes(find.value.trim().toLowerCase()));
      const queue=sets=>{
        for(const g of sets)for(const t of missing(g)){
          const field=item(t);state.pending.set(pendingKey(field),{item:field,expected:field.value,value:field.target,
            description:"Unlock tattoo shop offer · "+field.label,origin:{area:"wardrobe",tab:who}});
        }
        draw();refreshApplyButton();
      };
      function draw(){
        const found=matches();body.replaceChildren();const count=found.reduce((n,g)=>n+missing(g).length,0);
        status.textContent=found.length+" matching sets · "+count+" missing offers to unlock";bulk.disabled=count===0;
        for(const g of found){
          const row=add(body,"article","tattoo-reward-row"),info=add(row,"div");
          add(info,"strong","",g.title);
          const list=add(info,"ul");
          for(const t of g.targets){
            const owner=t.owner[0].toUpperCase()+t.owner.slice(1);
            add(list,"li",pending(t)?"good":"muted",owner+" · "+t.name+" · "+(pending(t)?"Unlock pending":blocked(t)?"Other pending edit":t.state));
          }
          add(info,"small","muted","Saved award history · "+Object.entries(g.history).map(([name,n])=>name[0].toUpperCase()+name.slice(1)+": "+(n==null?"Unknown":n)).join(" · "));
          const btn=add(row,"button","secondary","Unlock set");btn.type="button";btn.disabled=!missing(g).length;
          btn.setAttribute("aria-label","Unlock set · "+g.title);btn.onclick=()=>queue([g]);
        }
      }
      find.oninput=scope.onchange=draw;bulk.onclick=()=>queue(matches());draw();
    }
    const keyFor=row=>pendingKey({mode:"tattoo_edit",section:"d3f59a5e",path:"/tattoo_edit/"+who+"/"+row.id});
    const draft=row=>state.pending.get(keyFor(row))?.value;
    const saved=row=>row.owned&&row.worn?"Owned · Worn":row.owned?"Owned · Not worn":row.worn?"Worn · Inventory missing":row.present?"Other saved look only":"Not owned";
    const facts=add(box,"div","tattoo-facts");
    add(facts,"strong","",data.rows.length+" designs & styles");
    add(facts,"span","",data.owned+" owned · "+data.worn+" worn on base look");
    const projected=add(facts,"span");projected.setAttribute("aria-live","polite");
    const filters=add(box,"div","tattoo-filters");
    const search=add(filters,"input");search.type="search";search.placeholder="Find a tattoo";search.setAttribute("aria-label","Find a tattoo");
    const owned=add(filters,"select");owned.setAttribute("aria-label","Tattoo ownership");
    for(const [v,n] of [["all","All tattoos"],["owned","Owned"],["worn","Worn on base look"],["partial","Partially saved / other look"],["missing","Not owned"],["pending","Pending changes"]])owned.add(new Option(n,v));
    const style=add(filters,"select");style.setAttribute("aria-label","Tattoo style");style.add(new Option("All styles",""));
    for(const s of [...new Set(data.rows.map(r=>r.style||"Single style"))].sort())style.add(new Option(s,s));
    const zone=add(filters,"select");zone.setAttribute("aria-label","Tattoo zone");zone.add(new Option("All zones",""));
    for(const s of [...new Set(data.rows.map(r=>r.zone||"Unlabelled zone"))].sort())zone.add(new Option(s,s));
    const retired=add(filters,"select");retired.setAttribute("aria-label","Tattoo availability");
    for(const [v,n] of [["all","All offers"],["retired","Retired from shops"],["current","Current offers"]])retired.add(new Option(n,v));
    const tools=add(box,"div","tattoo-tools");
    const all=button(tools,"Select visible",()=>{for(const r of shown())selection.add(r.id);drawRows();});
    const clear=button(tools,"Clear selection",()=>{selection.clear();drawRows();});
    const give=button(tools,"Add selected",()=>bulk("add"));
    const remove=button(tools,"Remove selected",()=>bulk("remove"));
    const count=add(tools,"span","muted");count.setAttribute("aria-live","polite");
    const notice=add(box,"p","tattoo-notice");notice.setAttribute("aria-live","polite");
    const table=add(add(box,"div","tattoo-scroll"),"table","tattoo-table");
    const head=add(add(table,"thead"),"tr");for(const title of ["Select","Tattoo","Style / zone","Saved state","Edit"])add(head,"th","",title).scope="col";
    const rows=add(table,"tbody");
    const pages=add(box,"div","tattoo-tools");const prev=button(pages,"Previous",()=>{offset-=20;drawRows();});const pageCount=add(pages,"span","muted");const next=button(pages,"Next",()=>{offset+=20;drawRows();});
    let offset=0;
    const selection=new Set();
    const matching=()=>data.rows.filter(r=>[r.name,r.style,r.zone].join(" ").toLowerCase().includes(search.value.trim().toLowerCase())&&
      (owned.value==="all"||owned.value==="owned"&&r.owned||owned.value==="worn"&&r.worn||owned.value==="partial"&&r.present&&!(r.owned&&r.worn)||owned.value==="missing"&&!r.owned||owned.value==="pending"&&draft(r))&&
      (!style.value||style.value===(r.style||"Single style"))&&(!zone.value||zone.value===(r.zone||"Unlabelled zone"))&&
      (retired.value==="all"||retired.value==="retired"&&r.retired||retired.value==="current"&&!r.retired));
    const shown=()=>matching().slice(offset,offset+20);
    const groupConflict=(row,adds=[])=>row.design&&data.rows.some(r=>r.id!==row.id&&r.design===row.design&&((r.present&&draft(r)!=="remove")||draft(r)==="add"||adds.includes(r.id)));
    function set(row,value){
      const key=keyFor(row);
      if(!value)state.pending.delete(key);
      else if(value==="add"&&groupConflict(row))return false;
      else state.pending.set(key,{item:{mode:"tattoo_edit",section:"d3f59a5e",path:"/tattoo_edit/"+who+"/"+row.id,label:"Tattoo",recordName:row.name,expected:data.expected},value,expected:data.expected,description:(value==="add"?"Add or repair":"Remove")+" · "+(row.style||"Single style")});
      return true;
    }
    function bulk(value){
      const picked=data.rows.filter(r=>selection.has(r.id)&&r.actions.includes(value));
      let blocked=0;
      for(const row of picked){
        if(value==="add"&&(groupConflict(row,picked.map(r=>r.id)))){blocked++;continue;}
        if(!set(row,value))blocked++;
      }
      notice.textContent=blocked?blocked+" selections require choosing one style or removing its other style first.":"";
      refreshApplyButton();drawRows();
    }
    function drawRows(){
      const found=matching();offset=Math.min(offset,Math.max(0,Math.floor((found.length-1)/20)*20));rows.replaceChildren();
      for(const row of shown()){
        const tr=add(rows,"tr");tr.dataset.changed=String(!!draft(row));
        const tick=add(add(tr,"td"),"input");tick.type="checkbox";tick.checked=selection.has(row.id);tick.setAttribute("aria-label","Select "+row.name+(row.style?" · "+row.style:""));
        tick.onchange=()=>{if(tick.checked)selection.add(row.id);else selection.delete(row.id);update();};
        const name=add(tr,"th");name.scope="row";add(name,"strong","",row.name);if(row.retired)add(name,"small","muted","Retired from shops");if(row.other)add(name,"small","muted","Other saved tattoo · Removal only");
        add(tr,"td","muted",[row.style||"Single style",row.zone||"Zone unlabelled"].join(" · "));
        add(tr,"td",row.owned&&row.worn?"good":"muted",saved(row));
        const edit=add(add(tr,"td"),"select");edit.setAttribute("aria-label","Edit "+row.name+(row.style?" · "+row.style:""));edit.add(new Option("Keep as saved",""));
        if(row.actions.includes("add")){const op=new Option(row.present?"Repair / wear":"Add tattoo","add");op.disabled=!!groupConflict(row);edit.add(op);}
        if(row.actions.includes("remove"))edit.add(new Option("Remove tattoo","remove"));
        edit.value=draft(row)||"";edit.onchange=()=>{if(!set(row,edit.value))notice.textContent="Remove the other style of this design before adding this one.";else notice.textContent="";refreshApplyButton();drawRows();};
      }
      pageCount.textContent=found.length?(offset+1)+"–"+Math.min(offset+20,found.length)+" of "+found.length:"No matching tattoos";
      prev.disabled=offset===0;next.disabled=offset+20>=found.length;update();
    }
    function update(){
      const selected=data.rows.filter(r=>selection.has(r.id));
      const pending=data.rows.filter(r=>draft(r));
      const total=data.worn+pending.filter(r=>draft(r)==="add"&&!r.worn).length-pending.filter(r=>draft(r)==="remove"&&r.worn).length;
      const kits=data.lookKits+total-data.worn;
      projected.textContent="Projected "+total+" tattoos · "+kits+" total look kits · Observed up to "+data.seenMost+" / "+data.kitsMost;
      projected.className=total>data.seenMost||kits>data.kitsMost?"crew-warning":"muted";
      if(total>data.seenMost||kits>data.kitsMost)notice.textContent="Above observed look size. Additional tattoos may fail to render.";
      count.textContent=selected.length+" selected · "+pending.length+" pending";
      all.disabled=!shown().some(r=>!selection.has(r.id));clear.disabled=!selected.length;
      give.disabled=!selected.some(r=>r.actions.includes("add"));remove.disabled=!selected.some(r=>r.actions.includes("remove"));
    }
    search.oninput=owned.onchange=style.onchange=zone.onchange=retired.onchange=()=>{offset=0;drawRows();};
    drawRows();
  }
  function storyHairEditor(){
    const data=page.storyHair;
    const box=add(results,"section","story-hair-editor");
    add(box,"h3","","Lucia’s story hairstyles");
    if(!data||data.problem){add(box,"p","muted",data?.problem||"Saved hair information is unavailable.");return;}
    const current=data.current;
    const styleItem={mode:"story_hair",section:"9653b39d",path:"/story_hair/lucia/style",label:"Story hairstyle",recordName:"Lucia",expected:data.expected};
    const repairItem={mode:"story_hair",section:"9653b39d",path:"/story_hair/lucia/repair",label:"Repair saved look",recordName:"Lucia",expected:data.repairExpected};
    const colourItem={mode:"story_hair",section:"9653b39d",path:"/story_hair/lucia/colour",label:"Independent hair colours",recordName:"Lucia",expected:data.expected};
    const styleKey=pendingKey(styleItem),repairKey=pendingKey(repairItem),colourKey=pendingKey(colourItem);
    const draft=state.pending.get(styleKey);
    let repairTick=null;
    let refreshStyle=()=>{},refreshColour=()=>{};
    add(box,"p","muted","Changes Lucia’s saved hairstyle kits. Existing clothing ownership and other characters’ looks are kept.");
    const facts=add(box,"div","story-hair-facts");
    for(const [caption,value] of [["Saved primary style",current.styleName||"Unknown"],["Saved primary colour",current.colourName||"Unknown"],
      ["Eligible looks",String(current.records)],["Distinct saved styles / colours",current.styles.length+" / "+current.colours.length]]){
      const cell=add(facts,"div");add(cell,"small","muted",caption);add(cell,"strong","",value);
    }
    if(current.problem)add(box,"p","danger-text","No verified hairstyle record can be edited in this save.");
    else {
      const controls=add(box,"div","story-hair-controls");
      const search=add(controls,"input");search.type="search";search.placeholder="Find a hairstyle";search.setAttribute("aria-label","Find story hairstyle");
      const style=add(controls,"select");style.setAttribute("aria-label","Story hairstyle");
      const colour=add(controls,"select");colour.setAttribute("aria-label","Story hairstyle colour");
      colour.add(new Option("Keep each saved colour","keep"));colour.add(new Option("Story dark colour","story"));
      colour.value=draft?.value.colour||"keep";
      function fill(selected){
        style.replaceChildren();style.add(new Option("Choose a hairstyle…",""));
        const term=search.value.trim().toLowerCase();
        for(const row of data.styles.filter(row=>row.id===selected||row.name.toLowerCase().includes(term)))style.add(new Option(row.name+(row.tested?" · Console tested":""),row.id));
        style.value=selected;
      }
      fill(draft?.value.style||"");
      const indicator=add(box,"p","story-hair-status");indicator.setAttribute("aria-live","polite");
      const wrap=add(box,"div","story-hair-table-wrap");
      const table=add(wrap,"table","story-hair-table");
      const head=add(add(table,"thead"),"tr");
      for(const name of ["Look","Saved style","Saved colour","Preview"]){const th=add(head,"th","",name);th.scope="col";}
      const rows=add(table,"tbody");
      const buttons=add(box,"div","wd-bar");
      const stage=button(buttons,"Add hairstyle change",()=>{
        const pick=data.styles.find(r=>r.id===style.value);
        if(!pick)return;
        state.pending.set(styleKey,{item:styleItem,expected:styleItem.expected,value:{style:pick.id,colour:colour.value},
          description:indicator.textContent});
        refreshApplyButton();drawPreview();refreshColour();
      });
      const clear=button(buttons,"Discard hairstyle draft",()=>{state.pending.delete(styleKey);fill("");colour.value="keep";refreshApplyButton();drawPreview();refreshColour();});
      function drawPreview(){
        const pick=data.styles.find(r=>r.id===style.value);
        let changedStyles=0,changedColours=0;
        rows.replaceChildren();
        for(const row of data.rows){
          const tr=add(rows,"tr");
          add(tr,"th","",row.name).scope="row";
          add(tr,"td","",row.styleName);add(tr,"td","",row.colourName);
          const changeStyle=pick&&row.style!==pick.id;
          const changeColour=pick&&colour.value==="story"&&row.colour&&row.colour!==data.storyColour;
          if(changeStyle)changedStyles++;
          if(changeColour)changedColours++;
          add(tr,"td",changeStyle||changeColour?"hair-changed":"muted",pick?[changeStyle?pick.name:"Style kept",changeColour?"Story dark":"Colour kept"].join(" · "):"Choose a style");
        }
        const pending=state.pending.get(styleKey);
        const matches=pending?.value.style===style.value&&pending?.value.colour===colour.value;
        const blocked=state.pending.has(colourKey)||state.pending.has(repairKey)&&data.repair.some(row=>row.action==="base");
        indicator.textContent=pick?`${pick.name} · ${changedStyles} style changes · ${changedColours} colour changes across ${data.rows.length} eligible looks`+(matches?" · Pending":"")+(blocked?" · Apply the pending appearance change first":""):"Choose one of "+data.styles.length+" story hairstyles.";
        stage.disabled=!pick||(!changedStyles&&!changedColours)||matches||blocked;
        clear.disabled=!pending;
        if(repairTick)repairTick.disabled=!!pending&&data.repair.some(row=>row.action==="base");
      }
      search.oninput=()=>fill(style.value);style.onchange=colour.onchange=drawPreview;
      refreshStyle=drawPreview;
      drawPreview();
      if(current.otherState.length||current.twoColours.length||current.skipped.length)
        add(box,"p","crew-warning",`${current.skipped.length} looks skipped · ${current.otherState.length} special-state looks · ${current.twoColours.length} ambiguous colours. Preserved where their replacement cannot be verified.`);
    }
    if(data.shades){
      const section=add(box,"details","story-hair-repair story-hair-shades");
      section.open=state.pending.has(colourKey)||state.reviewTarget?.path===colourItem.path;
      add(section,"summary","","Independent hair recolour · "+Object.keys(data.shades).length+" shades");
      add(section,"p","muted","Keep every hairstyle and recolour one saved look or all eligible looks. Ambiguous or special-state colours are preserved.");
      const options=Object.entries(data.shades).sort((a,b)=>a[1].localeCompare(b[1]));
      const eligible=data.rows.filter(row=>row.colour);
      const targets={...(state.pending.get(colourKey)?.value||{})};
      const controls=add(section,"div","story-hair-controls");
      const bulk=add(controls,"select");bulk.setAttribute("aria-label","Shade for all eligible looks");
      bulk.add(new Option("Choose a shade for all looks…",""));
      for(const [id,name] of options)bulk.add(new Option(name+" · "+data.shadeSources[id],id));
      const all=button(controls,"Stage shade for all looks",()=>{for(const r of eligible){if(r.colour===bulk.value)delete targets[r.record];else targets[r.record]=bulk.value;}update();});
      const reset=button(controls,"Discard recolour draft",()=>{for(const key of Object.keys(targets))delete targets[key];update();});
      const status=add(section,"p","story-hair-status");status.setAttribute("aria-live","polite");
      const table=add(add(section,"div","story-hair-table-wrap"),"table","story-hair-table");
      const head=add(add(table,"thead"),"tr");for(const name of ["Look","Saved hairstyle","Saved colour","New shade"])add(head,"th","",name).scope="col";
      const body=add(table,"tbody"),inputs=[];
      for(const row of data.rows){
        const tr=add(body,"tr");add(tr,"th","",row.name).scope="row";add(tr,"td","",row.styleName);add(tr,"td","",row.colourName);
        const cell=add(tr,"td");
        if(!row.colour){add(cell,"span","muted","Preserved");continue;}
        const pick=add(cell,"select");pick.setAttribute("aria-label","Shade for "+row.name);pick.add(new Option("Keep saved colour",""));
        for(const [id,name] of options)pick.add(new Option(name+" · "+data.shadeSources[id],id));
        inputs.push({row,pick});pick.onchange=()=>{if(!pick.value||pick.value===row.colour)delete targets[row.record];else targets[row.record]=pick.value;update();};
      }
      function redraw(){
        const blocked=state.pending.has(styleKey)||state.pending.has(repairKey);
        for(const {row,pick} of inputs){pick.value=targets[row.record]||"";pick.disabled=blocked;}
        bulk.disabled=blocked;all.disabled=blocked||!bulk.value||!eligible.length;reset.disabled=!Object.keys(targets).length;
        status.textContent=Object.keys(targets).length+" of "+eligible.length+" eligible look colours pending"+(blocked?" · Apply the pending appearance change first":"");
      }
      function update(){
        if(Object.keys(targets).length)state.pending.set(colourKey,{item:colourItem,expected:colourItem.expected,value:{...targets},description:Object.keys(targets).length+" saved hair colours · Existing styles kept"});
        else state.pending.delete(colourKey);
        refreshApplyButton();redraw();refreshStyle();if(repairTick)repairTick.disabled=state.pending.has(colourKey);
      }
      bulk.onchange=redraw;refreshColour=redraw;redraw();
    }
    const repair=add(box,"details","story-hair-repair");
    add(repair,"summary","", "Optional look repair · "+data.repair.filter(row=>row.action==="removed").length+" stray piercing kits detected");
    if(!data.repair.length)add(repair,"p","muted","No verified stray piercing repair is available in this save.");
    else {
      repair.open=true;
      const count=data.repair.filter(row=>row.action==="removed").length;
      const states=data.repair.length-count;
      add(repair,"p","muted",count+" piercing kits in "+new Set(data.repair.filter(row=>row.action==="removed").map(row=>row.record)).size+" stored looks or outfits. "+states+" hairstyle states would also be restored.");
      const changes=add(repair,"ul");for(const row of data.repair)add(changes,"li","",row.name+" · "+(row.action==="removed"?"Remove stray piercing from "+row.where:"Restore base hair state"));
      const label=add(repair,"label");const tick=add(label,"input");tick.type="checkbox";tick.checked=state.pending.has(repairKey);tick.setAttribute("aria-label","Repair stray piercing kits");label.append("Stage look repair");
      repairTick=tick;
      tick.disabled=state.pending.has(colourKey)||state.pending.has(styleKey)&&states>0;
      tick.onchange=()=>{
        if(tick.checked)state.pending.set(repairKey,{item:repairItem,expected:repairItem.expected,value:true,description:count+" stray piercing kits · "+states+" hair states restored"});
        else state.pending.delete(repairKey);
        refreshApplyButton();draw();
      };
    }
  }
  function bodyEditor() {
    const data=page.body;
    if (!data || data.problem) {
      add(results,"p","muted",data?.problem||"Body tools require the updated editor server.");
      return;
    }
    const staged=pending("body","look");
    const selectLook=value=>change("body","look",value,null);
    const focus=view[who+"Focus"] ||= {id:data.options[0]?.id,category:"All",term:"",limit:60};
    const summary=add(results,"div","wd-now");
    const bar=add(summary,"div","wd-bar");
    add(bar,"strong","wd-count","Actual in save · "+data.name);
    add(bar,"span","muted",data.records+" appearance records");
    if(data.restore) button(bar,"Restore original look",()=>selectLook({restore:true}),!!staged?.restore);
    if(staged){
      add(summary,"p","","Pending · "+(staged.restore?"Restore starting appearance and worn outfit":
        data.options.find(x=>x.id===staged.preset)?.name+" · "+staged.parts.join(", ")));
      button(bar,"Discard body change",()=>selectLook(null));
    }
    add(summary,"p","muted","Changes appearance while keeping "+(who==="jason"?"Jason":"Lucia")+" as the story character. Apply separately from clothing edits. Restore uses this session’s original appearance and outfit.");
    const layout=add(results,"div","body-layout");
    const browse=add(layout,"div","body-card");
    const panel=add(layout,"div","body-card");
    const search=add(browse,"input");
    search.type="search";
    search.placeholder="Search Lucia and Jason · Alien, Mandy, Vicki…";
    search.setAttribute("aria-label","Find a body preset");
    search.value=focus.term;
    const types=add(browse,"div","wd-bar");
    const choices=add(browse,"div","body-choices");
    const other=who==="lucia"?"jason":"lucia";
    const otherName=other==="jason"?"Jason":"Lucia";
    const otherTab=state.domains.find(d=>d.id==="wardrobe")?.subnav?.find(x=>x.id===other);
    const normalize=s=>s.trim().toLowerCase().replace(/\bsc_alien\b/g,"alien");
    function details(look){
      panel.replaceChildren();
      if(!look){add(panel,"p","muted","No matching looks.");return;}
      const alien=look.category==="Alien";
      add(panel,"strong","",look.name);
      add(panel,"p","muted",look.category==="Community"?"Based on community saves. Check in-game before replacing your backup.":"Experimental · Verify on a spare slot.");
      if(look.blocked) {
        add(panel,"p","danger-text",look.reason||"Restore the original appearance before switching between human and alien builds.");
        return;
      }
      const reference=look.id==="alien_reference";
      if(reference) add(panel,"p","","Matches the untested Colonies SARC0003 file. Changes Jason’s head, eyes, upper and lower body, worn outfit and streamed wardrobe entries. Clears dirt and sweat, updates the armour cache flag and removes the matching Flow hairstyle if present.");
      else if(look.pool) add(panel,"p","","Full NPC piece set. Replaces the active outfit. Render data is incomplete for some pieces. Use a spare save and check after loading.");
      else if(alien) add(panel,"p","","Full alien head, upper and lower body. Replaces the active outfit. The separate eye mesh is experimental and its glow is unverified.");
      else add(panel,"p","","Choose which parts to replace. Unchecked parts stay as saved.");
      const parts=staged?.preset===look.id?[...staged.parts]:[...look.parts];
      const labels={face:"Face",hair:"Hair",body:"Body",outfit:"Worn outfit",full:"Full appearance"};
      for(const part of look.parts){
        const label=add(panel,"label","body-part");
        const check=add(label,"input");
        check.type="checkbox";
        check.checked=parts.includes(part);
        check.disabled=alien||look.pool;
        add(label,"span","",labels[part]);
        check.onchange=()=>{
          if(check.checked) parts.push(part);
          else parts.splice(parts.indexOf(part),1);
          queue.disabled=!parts.length;
          if(staged?.preset===look.id) selectLook(parts.length?{preset:look.id,parts}:null);
        };
      }
      const queue=button(panel,"Use "+look.name,()=>selectLook({preset:look.id,parts}));
      if(look.parts.includes("outfit")) add(panel,"p","muted","Worn outfit replaces current clothing. Your saved outfit slots stay intact.");
      if(alien&&!reference) add(panel,"p","muted","No matching streamed wardrobe data for this variant. The game may show incomplete parts or revert the look.");
    }
    function show(){
      types.replaceChildren();
      choices.replaceChildren();
      const term=normalize(search.value || query);
      if(term && otherTab && !page.otherLooks && !page.otherRequest){
        page.otherRequest=api("/api/fields?section=d3f59a5e&domain=wardrobe&subnav="+other)
          .then(payload=>{
            const body=payload.fields[0].body;
            if(!body?.options) throw new Error("Missing appearance records");
            page.otherLooks=body.options.map(({id,name,category})=>({id,name,category,other:true}));
          })
          .catch(()=>{page.otherFailed=true;})
          .finally(()=>{if(choices.isConnected) show();});
      }
      const pool=term ? data.options.concat(page.otherLooks||[]) : data.options;
      const rows=pool.filter(x=>normalize(x.name).includes(term));
      for(const t of ["All",...new Set(pool.map(x=>x.category))]){
        const count=rows.filter(x=>t==="All"||x.category===t).length;
        if(term && !count && t!=="All") continue;
        button(types,t+" · "+count,()=>{focus.category=t;focus.limit=60;show();},focus.category===t);
      }
      if(term && otherTab && !page.otherLooks)
        add(types,"span","muted",page.otherFailed?"Could not load "+otherName+"’s presets.":"Checking "+otherName+"…");
      const filtered=rows.filter(x=>focus.category==="All" || focus.category===x.category);
      const pick=filtered.slice(0,focus.limit).find(x=>!x.other && x.id===focus.id)||filtered[0];
      function switchTo(x){
        view[other+"Focus"]={id:x.id,term:search.value||query,category:"All",limit:Math.max(60,rows.indexOf(x)+1)};
        selectSubnav(otherTab);
      }
      for(const x of filtered.slice(0,focus.limit)){
        const btn=button(choices,x.name,()=>{
          if(x.other) return switchTo(x);
          focus.id=x.id;
          for(const node of choices.children) node.classList.toggle("active",node===btn);
          details(x);
        },x===pick);
        add(btn,"small","muted",x.other?"Switch to "+otherName:(who==="lucia"?"Lucia":"Jason")+" · "+(x.blocked?"View only":x.category));
      }
      if(filtered.length>focus.limit) button(choices,"Show more",()=>{focus.limit+=60;show();});
      if(pick?.other){
        panel.replaceChildren();
        add(panel,"strong","",pick.name);
        add(panel,"p","muted","This look belongs to "+otherName+"’s body catalogue. Switching characters leaves your save unchanged.");
        button(panel,"View on "+otherName,()=>switchTo(pick));
      } else details(pick);
    }
    search.oninput=()=>{focus.term=search.value;focus.category="All";focus.limit=60;show();};
    show();
  }
  function wearing() {
    add(results,"p","muted","Change a layer to swap pieces. Take off keeps the item in your wardrobe. Missing items are added when worn. Experimental · Some accessories may disappear on reload.");
    if (page.wornSlot) add(results,"p","danger-text","Also changes saved outfit "+page.wornSlot+".");
    const areas={"All":null,"Head":["Hats","Helmets","Eyewear","Headphones","Masks & wraps","Piercings"],
      "Top":["Tops","Gloves"],"Legs":["Bottoms","Underwear"],"Feet":["Shoes","Socks"],
      "Accessories":["Watches","Jewellery","Other"]};
    for (const name of Object.keys(areas)) button(filters,name,()=>{view.area=name;draw();},name===(view.area||"All"));
    button(filters,"Owned only",()=>{view.onlyOwned=!view.onlyOwned;draw();},!!view.onlyOwned);
    const body=table(["Layer","Actual in save","Change to"]);
    body.parentElement.className+=" wd-wearing";
    for (const layer of [...page.layers].sort((a,b)=>b.worn.length-a.worn.length)) {
      const current=layer.worn[0]||"";
      const area=areas[view.area];
      if(area && !page.clothes.some(r=>r.layer===layer.id && area.includes(r.group))) continue;
      const choices=page.clothes.filter(r=>r.layer===layer.id && r.canWear && r.id!==current);
      const label=layer.worn.map(k=>garments.get(k)?.name).join(" + ")||"—";
      const chosen=pending("wear",layer.id);
      const all=match(layer.name,label);
      const options=choices.filter(r=>r.id===chosen || ((!view.onlyOwned || r.owned) && (all || match(r.name,r.group,...r.aliases))));
      if ((!all && !options.length) || (!current && !choices.length)) continue;
      const tr=add(body,"tr");
      add(tr,"td","",layer.name);
      add(tr,"td",current?"wd-count":"muted",label);
      const cell=add(tr,"td");
      if(layer.worn.length>1){cell.textContent="Multiple layers · protected";continue;}
      const bar=add(cell,"div","wd-bar");
      const cycle=step=>{
        const values=[current,...options.map(r=>r.id)];
        sel.value=values[(Math.max(0,values.indexOf(sel.value))+step+values.length)%values.length];
        sel.onchange();
      };
      const prev=button(bar,"‹",()=>cycle(-1));
      prev.setAttribute("aria-label","Previous "+layer.name);
      const sel=add(bar,"select");
      sel.setAttribute("aria-label","Change "+layer.name);
      add(sel,"option","","Keep as saved").value=current;
      if(current) add(sel,"option","","Take off").value="";
      for (const r of options)
        add(sel,"option","",(r.owned?"":"Give + wear · ")+(r.story?"Story · ":"")+r.name).value=r.id;
      stage(sel,"wear",layer,current);
      const preview=add(cell,"small","wd-wear-preview");
      const updateWear=sel.onchange;
      const showWear=()=>{
        preview.hidden=sel.value===current;
        preview.textContent=preview.hidden?"":sel.selectedOptions?.[0]?.textContent||garments.get(sel.value)?.name||"Take off";
      };
      sel.onchange=()=>{updateWear();showWear();};
      showWear();
      const next=button(bar,"›",()=>cycle(1));
      next.setAttribute("aria-label","Next "+layer.name);
      prev.disabled=next.disabled=!options.length;
    }
    const known=new Set(page.layers.flatMap(l=>l.worn.map(k=>garments.get(k)?.name)));
    for(const name of page.current) if(!known.has(name) && match(name)) add(results,"p","muted",name+" · saved piece");
  }
  const npcWords=x=>[...(x.npcModels||[]),...(x.npcSearch||[])];
  function npcPieces() {
    add(results,"p","muted","Experimental · Add a piece to a saved outfit. An NPC model match identifies the piece in the game data. Pieces may still be hidden or removed after loading.");
    const all=page.costumes.filter(x=>x.source.startsWith("NPC"));
    const models=[...new Set(all.flatMap(x=>x.npcModels||[]))].sort((a,b)=>a.localeCompare(b));
    const modelFilters=view.npcModelByOwner ||= {};
    const selected=modelFilters[who]||"";
    if(models.length){
      const picker=add(filters,"select","wd-npc-model");
      picker.setAttribute("aria-label","Filter NPC pieces by model");
      picker.append(new Option("All NPC models",""));
      for(const model of models)picker.append(new Option(model,model));
      if(all.some(x=>npcWords(x).some(name=>name.toLowerCase().includes("scuba")))){
        picker.append(new Option("Scuba models","@scuba"));
        button(filters,"Scuba",()=>{
          modelFilters[who]=selected==="@scuba"?"":"@scuba";
          draw();
          filters.querySelector(".wd-npc-model")?.focus({preventScroll:true});
        },selected==="@scuba");
      }
      picker.value=selected;
      picker.onchange=()=>{
        modelFilters[who]=picker.value;
        draw();
        filters.querySelector(".wd-npc-model")?.focus({preventScroll:true});
      };
    }
    const changed=page.slots.find(s=>s.id===view.edit&&pending("pieces",s.id));
    if(changed)button(filters,"Review outfit "+changed.number,()=>{
      group="Saved outfits";
      draw();
      refreshApplyLabel();
      results.querySelector(".wd-compose")?.focus();
    });
    const rows=all.filter(x=>match(x.name,x.source,...npcWords(x)) && (!selected||
      (selected==="@scuba"?npcWords(x).some(name=>name.toLowerCase().includes("scuba")):x.npcModels?.includes(selected))));
    if(!rows.length){add(results,"p","muted","No matching NPC pieces.");return;}
    const body=table(["NPC piece · "+rows.length,"Type","Add to saved outfit"]);
    for (const x of rows) {
      const tr=add(body,"tr");
      const name=add(tr,"td","",x.name);
      if(x.npcModels?.length){
        const detail=add(name,"details","wd-npc-context");
        add(detail,"summary","","NPC models · "+x.npcModels.length);
        for(const model of x.npcModels)add(detail,"small","muted",model);
      }
      add(tr,"td","muted",x.source.slice(6));
      const cell=add(tr,"td");
      if(x.blocked){cell.textContent="Unsupported";continue;}
      const sel=add(cell,"select");
      sel.setAttribute("aria-label","Add "+x.name+" to outfit");
      add(sel,"option","","Choose slot…").value="";
      for(const s of page.slots){
        if(s.protected || copying(s.id) || pending("slot",s.id) || pending("catalogue",s.id) || (s.empty && !page.free)) continue;
        const kits=pending("pieces",s.id)??s.kits;
        const present=kits.some(k=>k[0]===x.id);
        const option=add(sel,"option","",s.number+" · "+s.name+(present?" · Included":""));
        option.value=s.id;
        option.disabled=present;
        if(present) add(cell,"small","wd-count","Included in "+s.number+" · "+s.name);
      }
      sel.onchange=()=>{
        const s=page.slots.find(s=>s.id===sel.value);
        if(!s) return;
        view.edit=s.id;
        change("pieces",s.id,[...(pending("pieces",s.id)??s.kits),[x.id,x.state]],s.kits);
      };
    }
  }
  // Catalogue paging uses 40 results and stays independent of clothing's 60.
  let offset=0;
  function catalogue() {
    add(results,"p","muted","Pre-made outfits by XenonKing.");
    if(!page.catalogue) {
      const note=add(results,"p","muted","Reading the local catalogue…");
      page.fetchCatalogue ||= api("/api/outfit-catalogue?who="+who);
      page.fetchCatalogue.then(data=>{
        page.catalogue=data;
        if(note.isConnected && group==="XENO catalogue") draw();
      }).catch(e=>{page.fetchCatalogue=null;note.textContent=e.message;});
      return;
    }
    const {rows,faces,labels}=page.catalogue;
    const selected=view.source||"All";
    const modes=["All","Saved definitions","Experimental","Faces"];
    for (const mode of modes)
      button(filters,mode,()=>{view.source=mode;view.poolGroup="";offset=0;draw();},selected===mode);
    const faceMode=selected==="Faces";
    let matches;
    if(faceMode) {
      matches=faces.filter(f=>match(f.name));
      add(results,"p","muted","A matching head enables the engine’s face preset. Hair, body and outfit stay unchanged. Apply separately from clothing.");
    } else {
      const groupSelect=add(filters,"select");
      groupSelect.setAttribute("aria-label","Outfit category");
      add(groupSelect,"option","","All categories").value="";
      for(const name of [...new Set(rows.map(x=>x.group))].sort())
        add(groupSelect,"option","",name).value=name;
      groupSelect.value=view.poolGroup||"";
      if(groupSelect.selectedIndex<0) view.poolGroup=groupSelect.value="";
      groupSelect.onchange=()=>{view.poolGroup=groupSelect.value;offset=0;draw();};
      button(filters,"Selectable only",()=>{view.availableOnly=!view.availableOnly;offset=0;draw();},view.availableOnly);
      matches=rows.filter(x=>(!view.poolGroup||view.poolGroup===x.group)
        && (!view.availableOnly||!x.reason) && (selected==="All"||x.exact===(selected==="Saved definitions"))
        && (!query||match(x.name,x.group)||x.pieces.some(p=>match(labels[p]))));
      add(results,"p","muted","Saved definitions use the original pieces. Experimental combinations use clothing from the preview and may disappear in-game. Choosing a slot replaces that outfit and may add missing garments.");
    }
    const size=40;
    if(offset>=matches.length) offset=0;
    const pager=add(results,"div","wd-bar");
    button(pager,"‹ Previous",()=>{offset-=size;draw();}).disabled=!offset;
    add(pager,"strong","wd-count",matches.length?(offset+1)+"–"+Math.min(offset+size,matches.length)+" of "+matches.length.toLocaleString():"No matches");
    button(pager,"Next ›",()=>{offset+=size;draw();}).disabled=offset+size>=matches.length;
    if(faceMode) {
      const body=table(["NPC face","Change appearance"]);
      for(const f of matches.slice(offset,offset+size)){
        const row=add(body,"tr");
        add(row,"td","",f.name);
        const cell=add(row,"td","wd-bar");
        const option=page.body?.options?.find(x=>x.id===f.preset);
        if(!option || option.blocked || !option.parts.includes("face")){cell.textContent="No compatible face preset";continue;}
        const active=pending("body","look")?.preset===f.preset;
        button(cell,active?"Discard face change":"Use face",()=>change("body","look",active?null:{preset:f.preset,parts:["face"]},null),active);
      }
      return;
    }
    for(const s of page.slots){
      const id=pending("catalogue",s.id);
      if(!id) continue;
      const label=rows.find(x=>x.id===id)?.name;
      button(pager,"Discard · "+s.number+" → "+label,()=>change("catalogue",s.id,"",""),true);
    }
    const body=table(["Outfit","Category","Pieces","Replace slot"]);
    for(const x of matches.slice(offset,offset+size)){
      const row=add(body,"tr");
      const name=add(row,"td","",x.name);
      add(name,"small","muted",x.exact?"Saved definition":"Experimental");
      add(row,"td","muted",x.group);
      const detail=add(add(row,"td"),"details");
      add(detail,"summary","",String(x.pieces.length));
      for(const p of x.pieces) add(detail,"small","",labels[p]);
      const cell=add(row,"td");
      if(x.reason){cell.textContent=x.reason;continue;}
      const sel=add(cell,"select");
      sel.setAttribute("aria-label","Save "+x.name+" to slot");
      add(sel,"option","","Choose slot…").value="";
      const current=page.slots.find(s=>pending("catalogue",s.id)===x.id);
      for(const s of page.slots){
        if(s.protected||copying(s.id)||pending("slot",s.id)||pending("pieces",s.id)||(s.empty&&!page.free)) continue;
        const opt=add(sel,"option","",s.number+" · "+s.name);
        opt.value=s.id;
        opt.disabled=!!pending("catalogue",s.id)&&current!==s;
      }
      if(current){sel.value=current.id;row.className="changed";}
      sel.onchange=()=>{
        if(current) state.pending.delete(pendingKey(field("catalogue",current.id)));
        if(sel.value) change("catalogue",sel.value,x.id,"");
        else {refreshApplyButton();draw();}
      };
    }
  }
  function library() {
    const rows=page.presets.filter(x=>match(x.name,x.category,...x.pieces));
    const cat=view.cat||"All";
    for(const c of ["All","Available","Saved","Story","Modded","NPC"]){
      button(filters,c,()=>{view.cat=c;draw();},cat===c);
    }
    add(results,"p","muted","Choose a destination to stage a whole look. Replacing a slot overwrites its pieces and can add missing clothing. Story gear may affect missions.");
    const body=table(["Look","Pieces","Save to"]);
    for(const x of rows) {
      if(cat!=="All" && !(cat==="Saved"?x.reason==="Saved":cat==="Available"?!x.reason:x.category===cat)) continue;
      const tr=add(body,"tr");
      const title=add(tr,"td","",x.name);
      add(title,"small","muted",x.category);
      const details=add(add(tr,"td"),"details");
      add(details,"summary","",x.pieces.length+" pieces");
      for(const p of x.pieces) add(details,"small","",p);
      const cell=add(tr,"td");
      if(x.reason){cell.textContent=x.reason;continue;}
      const sel=add(cell,"select");
      sel.setAttribute("aria-label","Destination for "+x.name);
      add(sel,"option","","Choose slot…").value="";
      const active=page.slots.find(s=>pending("slot",s.id)===x.id);
      for(const s of page.slots) if(!s.protected && !copying(s.id) && (!s.empty || page.free>0) && !pending("pieces",s.id) && !pending("catalogue",s.id))
        add(sel,"option","",s.number+" · "+s.name).value=s.id;
      if(active){sel.value=active.id;tr.className="changed";}
      sel.onchange=()=>{
        if(active) state.pending.delete(pendingKey(field("slot",active.id)));
        change("slot",sel.value||active.id,sel.value?x.id:"","");
      };
    }
  }
  const costumeNames=new Map(page.costumes.map(x=>[x.id,x.name]));
  const pieceName=(s,id)=>garments.get(id)?.name||costumeNames.get(id)||s.pieces[s.kits.findIndex(p=>p[0]===id)]||"Unidentified piece";
  function pieces(s) {
    const kits=pending("pieces",s.id)??s.kits;
    const box=add(results,"section","wd-now wd-compose");
    box.tabIndex=-1;
    box.setAttribute("aria-label","Edit outfit "+s.number);
    const bar=add(box,"div","wd-bar");
    add(bar,"strong","","Slot "+s.number+" · "+s.name);
    add(bar,"span","wd-count",kits.length+" pieces"+(pending("pieces",s.id)?" · Pending":""));
    button(bar,"Reset pieces",()=>change("pieces",s.id,s.kits,s.kits)).disabled=!pending("pieces",s.id);
    button(bar,"Close",()=>{view.edit=null;draw();results.querySelector('[data-path="'+field("pieces",s.id).path+'"]')?.focus();});
    add(box,"p","muted","Missing clothes can be added when you apply. NPC pieces are experimental and may disappear in game.");
    const controls=add(box,"div","wd-compose-controls");
    function control(text,tag="select"){
      const label=add(controls,"label");
      add(label,"span","",text);
      return add(label,tag);
    }
    const replace=control("Change");
    replace.setAttribute("aria-label","Choose piece to replace");
    add(replace,"option","","Add a piece").value="";
    kits.forEach(([id,st],i)=>{
      const label=pieceName(s,id);
      add(replace,"option","","Replace · "+label).value=i;
    });
    const category=control("Source");
    category.setAttribute("aria-label","Piece type");
    for(const c of ["Wardrobe","NPC","Costume"]) add(category,"option","",c);
    const subset=control("Category");
    const search=control("Search","input");
    search.placeholder="Find a piece";
    const picker=control("Piece");
    picker.setAttribute("aria-label","New piece");
    const available=()=>category.value==="Wardrobe"?page.clothes.filter(x=>x.kitState):
      page.costumes.filter(x=>x.source.startsWith("NPC") === (category.value==="NPC"));
    function chooseGroup(group=""){
      subset.replaceChildren(new Option("All categories",""));
      for(const key of [...new Set(available().map(x=>x.source||x.group))].sort()){
        subset.append(new Option(key,key,false,key===group));
      }
      fill();
    }
    function fill(){
      picker.replaceChildren();
      add(picker,"option","","Choose a piece…").value="";
      const q=search.value.toLowerCase().trim();
      for(const x of available()){
        if(subset.value && subset.value!==(x.source||x.group))continue;
        const label=(x.source||x.group)+" · "+x.name+(x.owned===false?" · Missing":"");
        if(![label,...npcWords(x)].join(" ").toLowerCase().includes(q) || kits.some(k=>k[0]===x.id)) continue;
        const opt=add(picker,"option","",label+(x.blocked?" · unsupported":""));
        opt.disabled=!!x.blocked;
        opt.value=JSON.stringify([x.id,x.state||x.kitState]);
      }
      picker.options[0].textContent=picker.options.length===1?"No matching pieces":(picker.options.length-1)+" choices";
    }
    const cache=view.pieceFilter?.who===who?view.pieceFilter:null;
    if(cache?.slot===s.id){
      category.value=cache.source;
      search.value=cache.text;
    }
    chooseGroup(cache?.slot===s.id?cache.group:"");
    function remember(){
      view.pieceFilter={who,slot:s.id,source:category.value,group:subset.value,text:search.value};
    }
    category.onchange=()=>{chooseGroup();remember();};
    subset.onchange=search.oninput=()=>{fill();remember();};
    button(controls,"Clear filters",()=>{
      category.value="Wardrobe";
      search.value="";
      chooseGroup();
      remember();
      search.focus();
    });
    picker.onchange=()=>{
      if(!picker.value) return;
      const next=kits.slice();
      next[replace.value===""?next.length:Number(replace.value)]=JSON.parse(picker.value);
      change("pieces",s.id,next,s.kits);
    };
    const message=state.pending.get(pendingKey(field("pieces",s.id)))?.description;
    if(message)add(box,"p","wd-piece-changes",message).setAttribute("role","status");
    const grid=add(box,"div","wd-piece-list");
    const layers=new Map(page.layers.map(l=>[l.id,l.name]));
    kits.forEach((p,i)=>{
      const item=garments.get(p[0]),name=pieceName(s,p[0]);
      const line=add(grid,"div","wd-bar wd-piece");
      const order=add(line,"div","wd-order");
      add(order,"b","",String(i+1));
      for(const delta of [-1,1]){
        const dest=i+delta,caption=delta<0?"earlier":"later";
        const move=button(order,delta<0?"Earlier":"Later",()=>{
          const next=kits.slice();
          [next[i],next[dest]]=[next[dest],next[i]];
          change("pieces",s.id,next,s.kits);
          const target=results.querySelectorAll(".wd-piece")[dest];
          const again=target?.querySelector('[data-move="'+caption+'"]');
          (again&&!again.disabled?again:target?.querySelector(".wd-order button:enabled"))?.focus({preventScroll:true});
          target?.scrollIntoView({block:"nearest"});
        });
        move.dataset.move=caption;
        move.title="Move "+name+" "+caption+" in the saved order";
        move.setAttribute("aria-label",move.title);
        move.disabled=dest<0 || dest>=kits.length;
      }
      const details=add(line,"span");
      add(details,"strong",item?.luxury?"wd-gold":"",name);
      const old=s.kits.findIndex(([id])=>id===p[0]);
      if(old!==i)add(details,"small","wd-position",old<0?"New piece":"Saved position "+(old+1));
      const source=page.costumes.find(x=>x.id===p[0]&&x.state===p[1])?.source;
      const layer=layers.get(item?.layer)||item?.group||(source?"Costume · "+source:"Outfit piece");
      const conflict=item?.layer && kits.some(([id],j)=>j!==i && garments.get(id)?.layer===item.layer);
      add(details,"small",conflict?"danger-text":"muted",[layer,conflict?"Shared layer":"",item?(item.owned?"Owned":"Missing"):"",s.kits.some(([id,state])=>id===p[0]&&state===p[1])?"":"Pending"].filter(Boolean).join(" · "));
      const meta=s.kitDetails?.find(k=>k.id===p[0]);
      const stateOptions=meta?.stateOptions||item?.exactStates||[];
      if(stateOptions.length){
        const statePick=add(details,"select");
        statePick.setAttribute("aria-label","Style for "+name);
        const initial=meta?.state||item?.kitState;
        if(initial&&!stateOptions.some(option=>option.value===initial))add(statePick,"option","",(meta?.stateLabel||"Initial style")+(meta?" · Saved":"")).value=initial;
        for(const option of stateOptions)add(statePick,"option","",option.label+(option.source?" · "+option.source:"")).value=option.value;
        statePick.value=p[1];
        const selectedState=stateOptions.find(option=>option.value===p[1]);
        if(selectedState?.source)add(details,"small","muted",selectedState.label+" · "+selectedState.source);
        statePick.onchange=()=>{
          const next=kits.slice();
          next[i]=[p[0],statePick.value];
          change("pieces",s.id,next,s.kits);
        };
      }
      button(line,"Replace",()=>{
        replace.value=String(i);
        category.value=item?"Wardrobe":source?.startsWith("NPC")?"NPC":"Costume";
        search.value="";
        chooseGroup(item?.group||"");
        if(picker.options.length===1)chooseGroup();
        remember();
        search.focus();
        controls.scrollIntoView({block:"nearest"});
      }).setAttribute("aria-label","Replace "+name);
      const remove=button(line,"Remove",()=>change("pieces",s.id,kits.filter((_,j)=>i!==j),s.kits));
      remove.disabled=kits.length===1;
      remove.setAttribute("aria-label","Remove "+name);
    });
  }
  function outfits() {
    add(results,"p","muted","Choose Copy in the destination menu to duplicate a saved outfit. Replacing an outfit can add missing clothing. Worn and unidentified slots are protected.");
    const edit=page.slots.find(s=>s.id===view.edit && !s.protected && !copying(s.id) && !pending("slot",s.id) && !pending("catalogue",s.id));
    if(edit) pieces(edit);
    const body=table(["Slot","Saved outfit","Pieces","Action"]);
    body.parentElement.className+=" wd-outfits";
    const changedSlot=s=>["pieces","slot","catalogue","copy"].some(kind=>pending(kind,s.id));
    const empty=page.free>page.slots.filter(s=>s.empty&&changedSlot(s)).length &&
      page.slots.find(s=>s.empty&&!s.protected&&!changedSlot(s)&&match(s.name,...s.pieces));
    let emptyImport;
    for (const s of page.slots) {
      const draft=pending("pieces",s.id);
      const source=page.slots.find(other=>other.id===pending("copy",s.id));
      const shown=source?source.pieces:draft?draft.map(([id])=>pieceName(s,id)):s.pieces;
      if (!match("Slot "+s.number,s.name,source?.name||"",...s.pieces,...shown)) continue;
      const row=add(body,"tr");
      add(row,"td","",s.number);
      add(row,"td","",source?s.name+" → "+source.name:s.name+(s.worn?" · Wearing":""));
      const details=add(add(row,"td"),"details");
      add(details,"summary","",draft||source?s.pieces.length+" → "+shown.length:String(shown.length));
      for (const p of shown) add(details,"p","muted",p);
      const cell=add(row,"td");
      const edited=changedSlot(s);
      const dest=copyTarget(s.id);
      if(source||dest){
        row.classList.add("changed");
        add(cell,"span","wd-count",source?"Pending · "+source.number+" "+source.name+" → "+s.number+" · "+source.kits.length+" pieces":"Source for slot "+dest.number+" · kept unchanged");
        const discard=button(cell,"Discard copy",()=>change("copy",(dest||s).id,"",""));
        if(source)slotTarget(discard,"copy",s.id);
        continue;
      }
      if (s.kits?.length) button(cell,edited?"Export saved pieces":"Export pieces",()=>{
        if(!edited||confirm("Export the last applied pieces for outfit "+s.number+"? Pending changes will be excluded."))
          globalThis.outfitIO?.(who,s);
      });
      if (s.protected) {
        add(cell,"span","muted",who+" · Slot "+s.number+" protected · "+(s.worn?"Currently worn":"Unidentified pieces"));
        if(empty)button(cell,"Go to empty slot "+empty.number,()=>emptyImport?.focus());
        continue;
      }
      if (!edited && (!s.empty || page.free)){
        const action=button(cell,"Import pieces",event=>globalThis.outfitIO?.(who,s,kits=>change("pieces",s.id,kits,s.kits),event.currentTarget));
        if(s===empty)emptyImport=action;
      }
      if (pending("catalogue",s.id)) {
        slotTarget(row,"catalogue",s.id).tabIndex=-1;
        button(cell,"Discard catalogue change",()=>change("catalogue",s.id,"",""));
        continue;
      }
      const tools=add(cell,"div","wd-bar");
      slotTarget(button(tools,pending("pieces",s.id)?"Pieces changed":"Edit pieces",()=>{view.edit=s.id;draw();const box=results.querySelector(".wd-compose");box?.focus();box?.scrollIntoView({block:"start"});},edit===s),"pieces",s.id)
        .disabled=!!pending("slot",s.id);
      const select=add(cell,"select");
      select.disabled=!!pending("pieces",s.id);
      select.setAttribute("aria-label","Outfit slot "+s.number);
      slotTarget(select,"slot",s.id);
      add(select,"option","","Keep as saved").value="";
      if (!s.empty) add(select,"option","","Clear slot").value="clear";
      if(!edited&&(!s.empty||empty)){
        const sources=page.slots.filter(other=>other!==s&&!other.empty&&!other.protected&&other.kits?.length&&!changedSlot(other)&&!copying(other.id));
        if(sources.length){
          const copies=add(select,"optgroup");
          copies.label="Copy outfit from another slot";
          for(const other of sources)add(copies,"option","","Copy "+other.number+" · "+other.name+" ("+other.kits.length+" pieces)").value="copy/"+other.id;
        }
      }
      if (!s.empty || page.free>0) {
        for (const [id,label] of Object.entries(page.looks))
          add(select,"option","",(s.empty?"Add · ":"Replace · ")+label).value=id;
      }
      stage(select,"slot",s,"");
      const update=select.onchange;
      select.onchange=()=>{
        if(select.value.startsWith("copy/")){
          change("copy",s.id,select.value.slice(5),"");
          results.querySelector('[data-path="'+field("copy",s.id).path+'"]')?.focus();
        }else{update();draw();}
      };
    }
    if (!body.children.length) add(results,"p","muted","No matching outfits.");
  }
  function draw() {
    tabs.replaceChildren();
    categories.replaceChildren();
    filters.replaceChildren();
    results.replaceChildren();
    const clothes=page.clothes.filter(r=>!r.extra || view.extra);
    const groups=[...new Set(clothes.map(r=>r.group))].sort();
    const main=["Wearing now","Body",...(who==="lucia"?["Story hair","Salon"]:[]),"Barber","Tattoos","Shop availability","Saved outfits","Outfit library","XENO catalogue","NPC pieces","All"];
    if (!main.includes(group) && !groups.includes(group)) group="All";
    Object.assign(view,{group,filter,evidence});
    for (const name of [...main,...groups]) {
      button(main.includes(name)?tabs:categories,name,()=>{styleView=null;group=name;draw();refreshApplyLabel();},group===name);
    }
    if (group==="Saved outfits") return outfits();
    if (group==="XENO catalogue") return catalogue();
    if (group==="Body") return bodyEditor();
    if (group==="Story hair") return storyHairEditor();
    if (group==="Tattoos") return tattooEditor();
    if (group==="Shop availability") return clothingShop();
    if (group==="Barber") return barberEditor();
    if (group==="Salon") return salonEditor();
    if (group==="Wearing now") return wearing();
    if (group==="Outfit library") return library();
    if (group==="NPC pieces") return npcPieces();
    const db=add(categories,"label","wd-extra","Show experimental catalogue");
    const toggle=add(db,"input");
    toggle.type="checkbox";
    toggle.checked=view.extra;
    toggle.onchange=()=>{styleView=null;view.extra=toggle.checked;draw();};
    const category=clothes.filter(r=>group==="All" || r.group===group);
    const familyKey=r=>r.styleFamily&&r.layer?JSON.stringify([r.layer,r.styleFamily]):"";
    const families=new Map();
    for(const r of category){
      const key=familyKey(r);
      if(key)families.set(key,(families.get(key)||0)+1);
    }
    if(styleView){
      button(filters,"‹ Back to results",()=>{
        filter=styleView.returnFilter;
        evidence=styleView.returnEvidence;
        pages[who]=styleView.page;
        styleView=null;
        draw();
      });
      add(filters,"strong","wd-count",styleView.name+" · All styles");
    }
    const set=category.filter(r=>styleView?familyKey(r)===styleView.key:match(r.name,r.group,...r.aliases));
    const evidenceRows=set.filter(r=>wardrobeEvidenceMatch(r,evidence));
    const data={"All":evidenceRows,"Owned":evidenceRows.filter(r=>r.owned),"Missing":evidenceRows.filter(r=>!r.owned),
      "Wearing":evidenceRows.filter(r=>r.reason==="Wearing")};
    for (const [name,rows] of Object.entries(data))
      button(filters,name+" · "+rows.length,()=>{filter=name;draw();},filter===name);
    const evidenceControl=add(add(filters,"label","wd-evidence-filter","Catalogue evidence "),"select");
    evidenceControl.setAttribute("aria-label","Catalogue evidence");
    const ownershipRows=set.filter(r=>filter==="All"||(filter==="Owned"?r.owned:filter==="Missing"?!r.owned:r.reason==="Wearing"));
    for(const [key,label] of wardrobeEvidenceOptions)
      add(evidenceControl,"option","",label+" · "+ownershipRows.filter(r=>wardrobeEvidenceMatch(r,key)).length).value=key;
    evidenceControl.value=evidence;
    evidenceControl.onchange=()=>{evidence=evidenceControl.value;draw();filters.querySelector('[aria-label="Catalogue evidence"]')?.focus();};
    const rows=data[filter];
    const size=60;
    const context=JSON.stringify([group,filter,evidence,view.extra,query,styleView?.key]);
    const last=Math.max(0,Math.ceil(rows.length/size)-1);
    const previous=pages[who];
    let number=previous?.context===context?Math.min(previous.number,last):0;
    if(clothingTarget){
      const position=rows.findIndex(item=>item.id===clothingTarget.id);
      if(position>=0)number=Math.floor(position/size);
      clothingTarget=null;
    }
    const offset=number*size;
    pages[who]={context,number,search};
    if (!rows.length) {add(results,"p","muted","No matching clothing in this view.");return;}
    if (rows.length>size) {
      const pager=add(filters,"div","wd-bar wd-pager");
      function turn(next,focus){
        pages[who].number=next;
        draw();
        const preferred=filters.querySelector(focus);
        (preferred?.disabled ? filters.querySelector(".wd-page-select") : preferred)?.focus({preventScroll:true});
        refreshApplyLabel();
      }
      const back=button(pager,"‹ Previous",()=>turn(number-1,".wd-page-prev"));
      back.className="wd-page-prev";
      back.disabled=number===0;
      add(pager,"span","muted",`${offset+1}–${Math.min(offset+size,rows.length)} of ${rows.length}`);
      const chooser=add(pager,"select","wd-page-select");
      chooser.setAttribute("aria-label","Clothing page");
      for (let i=0;i<=last;i++){
        const start=i*size;
        chooser.append(new Option(`Page ${i+1} of ${last+1} · ${start+1}–${Math.min(start+size,rows.length)}`,String(i+1)));
      }
      chooser.value=String(number+1);
      chooser.onchange=()=>turn(Number(chooser.value)-1,".wd-page-select");
      const next=button(pager,"Next ›",()=>turn(number+1,".wd-page-next"));
      next.className="wd-page-next";
      next.disabled=number>=last;
    }
    add(results,"p","muted","Tick to give, untick to remove. Worn items come off first. Story items can affect missions, and saved outfits may still reference removed pieces. Individual grants can also repair existing clothing and weapon unlock flags. Catalogue award links and saved unlock rows are separate from actual ownership.");
    if (view.extra) add(results,"p","muted","The list includes experimental catalogue items. The game may drop them after loading.");
    const body=table(["Clothing","Category","Actual in save","Own"]);
    for (const r of rows.slice(offset,offset+size)) {
      const row=add(body,"tr");
      const name=add(row,"td",r.luxury?"wd-gold":"",r.displayName||r.name);
      if(r.displayName&&r.displayName!==r.name)
        add(name,"small","muted",r.name.slice(r.displayName.length+2));
      const family=familyKey(r);
      if(!styleView && families.get(family)>1){
        const related=button(name,"Compare styles · "+families.get(family),()=>{
          styleView={key:family,name:r.styleFamily,returnFilter:filter,returnEvidence:evidence,page:pages[who]};
          filter="All";
          evidence="all";
          draw();
          filters.scrollIntoView({block:"nearest"});
        });
        related.className="wd-related";
        related.setAttribute("aria-label","Compare styles of "+r.styleFamily);
      }
      if (r.story) add(name,"small","danger-text","Mission-sensitive · Changing ownership may block progress.");
      else if (r.luxury && !r.owned) add(name,"small","","Adding early may prevent hideout credit.");
      else if (r.extra) add(name,"small","","Experimental catalogue");
      else if (r.experimental && !r.owned) add(name,"small","","Experimental");
      add(row,"td","muted",r.group);
      const status=add(row,"td",r.owned?"wd-count":"",r.owned?"Owned":"Missing");
      if (r.reason) add(status,"small","muted",r.reason);
      add(status,"small",r.owned&&r.unlockRow===true&&r.unlockState===0?"wd-evidence-warning":"wd-evidence",wardrobeEvidenceLabel(r));
      if(r.awardItem)add(status,"small","wd-award-link","Item grant in award catalogue");
      const tick=add(add(row,"td"),"input");
      tick.type="checkbox";
      tick.disabled=r.reason==="Unverified";
      tick.setAttribute("aria-label","Own "+r.name);
      slotTarget(tick,"item",r.id);
      stage(tick,"item",r,r.owned);
    }
  }
  draw();
}

function plateIssue(text) {
  if(text==="        ")return "";
  if(!text)return "Enter a plate or discard this edit.";
  if(/[^A-Z0-9 ]/.test(text))return "Use uppercase A–Z, digits and spaces.";
  if(text.length>8 || text.endsWith(" "))return "Use up to eight positions. Leave the last character filled.";
  if(text.trim().replace(/ +/g," ")==="BOB RU")return "This plate is reserved by the game.";
  if(text.length===8 || /^[A-Z0-9]{4,7}$/.test(text) || /^[A-Z0-9]{1,3} +[A-Z0-9]{1,3}$/.test(text))return "";
  return "Use 4–8 characters or two groups of 1–3, like QA1 23A.";
}

function platePositions(text){
  if(text.length===8)return text;
  if(text.length===7 && !text.includes(" "))return text.padStart(8);
  const [left,right]=text.includes(" ")?text.split(/ +/):[text.slice(0,-3),text.slice(-3)];
  return left.padEnd(3)+"  "+right.padStart(3);
}

function plateCaption(text){
  if(!text)return "No custom plate";
  if(text==="        ")return "Blank plate (experimental)";
  return text.replaceAll(" ","·");
}

const garageMaintenanceActions = {
  repair: "Repair damage and clear any saved repair cost",
  clean: "Clean",
  refuel: "Refuel to 100%",
  untrack: "Remove tracker",
};

function garageTrackerNote(car) {
  if(car.trackerExp)return "Experimental removal in safehouse parking. Verify the car after reloading.";
  if(!car.tracker)return "";
  if(car.trackerAttachmentMismatch)return "The tracker attachment is saved in a slot for a different vehicle model.";
  return ({
    impound:"Tracker removal is unavailable while the vehicle is impounded.",
    not_parked:"Tracker removal requires a verified garage or safehouse parking space.",
    no_record:"The tracker is present but this vehicle has no saved parts record.",
    shared:"The tracker is present but the saved parts record is missing or shared.",
    layout:"The tracker is present but its attachment or vehicle record does not match the supported layout."
  })[car.trackerWhy]||"";
}

function planGarageMaintenance(page, cars, action, pending) {
  if (!Object.hasOwn(garageMaintenanceActions, action)) return [];
  const garageDrafts = [...pending.values()].filter(change => change.item.mode === "garage");
  return cars.map(car => {
    const path = car.guid + "/" + action;
    const owner=car.owner && car.owner[0].toUpperCase()+car.owner.slice(1);
    const name = [car.variant || car.name, car.plate, owner].filter(Boolean).join(" · ");
    const spec = page.controls[path];
    const skip = reason => ({name, reason, condition:car.condition});
    const prefix = car.guid + "/";
    const blockingEdit = /^(move$|replace$|remove$|preset$|renumber$|tireSet$|repairCost$|append|(?:trunk|direct|component|resist|word|bytes|column|shop|color)\/)/;
    const typedPath={refuel:"condition/fuel",clean:"condition/dirt"}[action];
    if(typedPath&&garageDrafts.some(({item})=>item.path===prefix+typedPath))
      return skip("A typed condition value is already pending");
    const conflict = garageDrafts.some(({item, value}) =>
      (item.path.startsWith(prefix) && blockingEdit.test(item.path.slice(prefix.length))) ||
      (car.spot && item.path.endsWith("/move") && value === car.spot));
    if (conflict) return skip("Another pending edit must be applied separately");
    const knownNoChange = {
      repair: car.condition?.damaged === false && car.repairCost === 0,
      clean: car.condition?.dirt === 0,
      refuel: car.condition?.fuel >= 1,
      untrack: car.tracker === null,
    }[action];
    if (!spec || spec.value !== false || !car.edits.includes(path))
      return skip(knownNoChange ? "Already in target state" :
        action==="untrack"&&garageTrackerNote(car)||"No supported change in this save");
    const item = {mode:"garage", section:"d3f59a5e", path, expected:page.expected,
      sectionName:name, label:spec.label, value:spec.value};
    const key = pendingKey(item);
    if (pending.has(key)) return skip("Already pending");
    const description=garageMaintenanceActions[action]+(action==="untrack"&&car.trackerExp?" · Experimental safehouse parking":"");
    return {name, key, condition:car.condition, change:{item, value:true, description}};
  });
}

function planGarageUnlocks(page, pending, scope="standard", selected=new Set()) {
  return page.locations.filter(place=>scope!=="selected"||selected.has(place.propertyId)).map(place => {
    const name=place.label;
    if (place.owned) return {name, reason:"Already unlocked"};
    if (place.reference) return {name, reason:"Unverified layout · Review individually"};
    if (place.unlockWarning) return {name, reason:"Review individually"};
    const path=place.unlock;
    const spec=page.controls[path];
    if (!path || spec?.value !== false) return {name, reason:"No supported unlock in this save"};
    if (place.nonVanilla && scope==="standard") return {name, reason:"Non-vanilla garage · outside selected scope"};
    if (!place.nonVanilla && scope==="non-vanilla") return {name, reason:"Standard garage · outside selected scope"};
    const item={mode:"garage", section:"d3f59a5e", path, expected:page.expected,
      sectionName:name, label:spec.label, value:spec.value};
    const key=pendingKey(item);
    if (pending.has(key)) return {name, reason:"Already pending"};
    return {name, key, change:{item, value:true,
      description:place.nonVanilla?"Unlock non-vanilla garage":"Unlock garage"}};
  });
}

function renderBatchPreview(review, rows, describe) {
  review.replaceChildren();
  for (const row of [...rows].sort((a,b)=>Number(!!b.change)-Number(!!a.change))) {
    const entry=document.createElement("li");
    if(!row.change)entry.className="muted";
    const details=document.createElement("span");
    const label=document.createElement("strong");
    label.textContent=row.name;
    const note=document.createElement("small");
    note.textContent=describe(row);
    details.append(label,note);
    entry.append(details);
    review.append(entry);
  }
  review.scrollTop=0;
}

function renderGarage(list, page=state.fields[0], selectedCars=null) {
  if (!page || page.problem) {
    list.textContent = page?.problem || "Garage data unavailable. Reopen the editor.";
    return;
  }
  function add(parent, tag, cls, text) {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text != null) el.textContent = text;
    parent.append(el);
    return el;
  }
  const title = s => s ? s[0].toUpperCase()+s.slice(1) : "Unknown";
  const root = list && add(list,"div","garage");
  const places = page.locations;
  const links=new Map();
  for(const car of page.cars)if(car.spot)links.set(car.spot,1+(links.get(car.spot)||0));
  const freeSlots=new Set(places.flatMap(p=>p.spaces.filter(s=>s.free).map(s=>s.id)));
  const conflict=car=>Boolean(car.slotConflict||car.spot&&(links.get(car.spot)>1||freeSlots.has(car.spot)));
  const owned = places.filter(p => p.owned);
  const pendingGarage=path=>state.pending.get(pendingKey({mode:"garage",section:"d3f59a5e",path}));
  if (selectedCars) {
    studio(selectedCars);
    return;
  }
  const spaces = owned.flatMap(p => p.spaces).filter(s => !s.outdoor);
  const destinations = new Map(owned.flatMap(p => p.spaces.filter(s=>s.add).map(s =>
    [s.add,{...s,place:p.label,kind:p.kind}])));
  const query = $("#fieldSearch").value.trim().toLowerCase();
  const matches = (...words) => words.join(" ").toLowerCase().includes(query);
  const bar = add(root,"div","garage-bar");
  const body = add(root,"div","garage-body");
  const panels = [
    ["Owned vehicles",page.cars.length],
    ["Unlocked locations",owned.length],
    ["Locked locations",places.length-owned.length],
    ["Wyman’s cars",page.wyman.filter(r=>r.owned).length+" / "+page.wyman.length]
  ];
  panels.forEach(([label,n],i) => {
    const b = add(bar,"button",i === (state.garageTab || 0) ? "active" : "",label+" · "+n);
    b.type="button";
    b.onclick=()=>{state.garageTab=i; renderFields();refreshApplyLabel();};
  });
  const reset = add(bar,"button","garage-discard","Discard garage edits");
  reset.hidden=![...state.pending.values()].some(change=>change.item.mode==="garage");
  reset.type="button";
  reset.onclick=()=>discardScope("garage","garage");
  const free = spaces.filter(s=>s.free).length;
  const usable=spaces.filter(s=>s.add).length;
  add(body,"p","muted",`${spaces.length-free} of ${spaces.length} indoor parking records occupied or reserved · ${usable} available to add${free>usable?" · "+(free-usable)+" empty but unsupported":""}. Outdoor parking is listed separately.`);
  if(page.catalogueListings&&(!query||"garage catalogue availability listings".includes(query)||page.catalogueListings.rows.some(r=>r.label.toLowerCase().includes(query)))){
    const data=page.catalogueListings;
    const panel=add(body,"details","garage-catalogue-listings");
    const heading=add(panel,"summary","",`Garage catalogue availability · ${data.rows.filter(r=>r.state==="Listed").length} / ${data.rows.length} listed`);
    panel.open=!!query||data.rows.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
    add(panel,"p","muted","Saved listing flags are independent of parking ownership, vehicles and purchase history. Menu visibility after editing is unverified. Non-vanilla listings require explicit inclusion in bulk.");
    const tools=add(panel,"div","listing-tools");
    const search=add(tools,"input");search.type="search";search.placeholder="Find catalogue listing";search.setAttribute("aria-label","Find catalogue listing");
    const filter=add(tools,"select");filter.setAttribute("aria-label","Catalogue listing filter");
    for(const [key,label] of [["all","All listings"],["listed","Listed in save"],["unlisted","Unlisted in save"],["owned","Owned parking"],["unowned","No owned parking"],["nonvanilla","Non-vanilla"]])filter.add(new Option(label,key));
    const include=add(tools,"label","listing-opt");const tick=add(include,"input");tick.type="checkbox";tick.setAttribute("aria-label","Include non-vanilla in bulk");include.append("Include non-vanilla in bulk");
    const actions=add(panel,"div","listing-tools");
    const mark=add(actions,"button","secondary","List matching"),clear=add(actions,"button","secondary","Clear matching listings");mark.type=clear.type="button";
    const count=add(actions,"span","muted");count.setAttribute("aria-live","polite");
    const table=add(add(panel,"div","phone-table-wrap"),"table","phone-table");
    const head=add(add(table,"thead"),"tr");for(const label of ["Garage listing","Saved availability","Parking ownership","Listed"])add(head,"th","",label).scope="col";
    const rows=add(table,"tbody");
    const conflict=item=>[...state.pending.values()].some(p=>{
      if(p.item.mode!=="garage"||!p.value)return false;
      const key=item.path.split("/").at(-1),path=p.item.path;
      return path===`give/${key}`||path===`unown/${key}`||path===`remove/${key}`||path.startsWith(`add/${key}:`);
    });
    const match=()=>data.rows.filter(r=>(!query||"garage catalogue availability listings".includes(query)||r.label.toLowerCase().includes(query))&&r.label.toLowerCase().includes(search.value.trim().toLowerCase())&&
      (filter.value==="all"||filter.value==="listed"&&r.state==="Listed"||filter.value==="unlisted"&&r.state==="Unlisted"||filter.value==="owned"&&r.owned===true||filter.value==="unowned"&&r.owned===false||filter.value==="nonvanilla"&&r.nonVanilla));
    const current=item=>state.pending.get(pendingKey(item))?.value??item.value;
    const scoped=()=>match().filter(r=>r.control&&(!r.nonVanilla||tick.checked)&&!conflict(r.control));
    function update(){
      const available=scoped();mark.disabled=!available.some(r=>!current(r.control));clear.disabled=!available.some(r=>current(r.control));
      count.textContent=`${available.length} editable in bulk · ${match().filter(r=>r.control&&state.pending.has(pendingKey(r.control))).length} pending in matching rows`;
    }
    function draw(){
      rows.replaceChildren();
      for(const row of match()){
        const tr=add(rows,"tr"),label=add(tr,"th","",row.label);label.scope="row";
        if(row.nonVanilla)add(label,"small","listing-nonvanilla","Non-vanilla");else if(row.story)add(label,"small","muted document-note","Story-associated location");
        add(tr,"td",row.state==="Listed"?"good":"muted",row.state);
        add(tr,"td",row.owned?"good":"muted",row.owned==null?"Unknown":row.owned?"Owned":"Not owned");
        const cell=add(tr,"td");
        if(row.control){
          const item=row.control,wrap=add(cell,"label"),input=inputFor(item);
          input.setAttribute("aria-label","Catalogue listed · "+row.label);wrap.append(input);
          const status=add(wrap,"span","","Saved");
          bindPendingInput(input,item);input.disabled=conflict(item);
          if(input.disabled)add(cell,"small","muted","Review pending ownership or parking edit separately.");
          const refresh=()=>{const pending=state.pending.get(pendingKey(item));status.textContent=pending?(pending.value?"List pending":"Clear pending"):"Saved";update();};
          input.addEventListener("change",refresh);refresh();
        }else add(cell,"small","muted",row.reason);
      }
      update();
    }
    function setMatching(desired){
      for(const {control:item} of scoped()){
        const key=pendingKey(item);if(desired===item.value)state.pending.delete(key);
        else if(current(item)!==desired)state.pending.set(key,{item,expected:item.expected,value:desired,origin:{area:"garage"}});
      }
      draw();refreshApplyButton();
    }
    search.oninput=filter.onchange=draw;tick.onchange=update;
    mark.onclick=()=>setMatching(true);clear.onclick=()=>setMatching(false);draw();
  }
  if(page.propertyRewards?.length&&(!query||"property reward availability".includes(query)||page.propertyRewards.some(r=>r.label.toLowerCase().includes(query)))){
    const data=page.propertyRewards;
    const panel=add(body,"details","garage-catalogue-listings property-rewards");
    add(panel,"summary","",`Property reward availability · ${data.filter(r=>!r.stash&&r.state==="Available").length} / 6 garage rewards available`);
    panel.open=!!query||data.some(r=>r.control&&(state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path));
    add(panel,"p","muted","Change the observed property reward flags, including the linked Salton container. Parking ownership, vehicles, story access, safehouse condition and chapter progress are separate. Changing these flags alone does not grant parking or story access.");
    const tools=add(panel,"div","listing-tools");const search=add(tools,"input");search.type="search";search.placeholder="Find property reward";search.setAttribute("aria-label","Find property reward");
    const filter=add(tools,"select");filter.setAttribute("aria-label","Property reward filter");
    for(const [key,label] of [["all","All property rewards"],["garages","Garage rewards"],["stash","Stash reward"],["missing","Missing garage rewards"]])filter.add(new Option(label,key));
    const include=add(tools,"label","listing-opt");const tick=add(include,"input");tick.type="checkbox";tick.setAttribute("aria-label","Include non-vanilla Salton in bulk");include.append("Include non-vanilla Salton in bulk");
    const bulk=add(tools,"button","secondary","Unlock matching garage rewards");bulk.type="button";
    const count=add(panel,"p","muted");count.setAttribute("aria-live","polite");
    const table=add(add(panel,"div","phone-table-wrap"),"table","phone-table");const head=add(add(table,"thead"),"tr");for(const label of ["Property reward","Saved availability","Saved ownership","New state"])add(head,"th","",label).scope="col";
    const rows=add(table,"tbody");
    const conflict=item=>[...state.pending.values()].some(p=>{
      if(p.item.mode!=="garage"||!p.value)return false;
      const key=item.path.split("/").at(-1),path=p.item.path;
      return path===`give/${key}`||path===`unown/${key}`||path===`remove/${key}`||path.startsWith(`add/${key}:`);
    });
    const current=item=>state.pending.get(pendingKey(item))?.value??item.value;
    const matches=()=>data.filter(r=>(!query||"property reward availability".includes(query)||r.label.toLowerCase().includes(query))&&r.label.toLowerCase().includes(search.value.trim().toLowerCase())&&
      (filter.value==="all"||filter.value==="garages"&&!r.stash||filter.value==="stash"&&r.stash||filter.value==="missing"&&!r.stash&&r.state==="Off"));
    const eligible=()=>matches().filter(r=>r.control&&!r.stash&&(!r.nonVanilla||tick.checked)&&!conflict(r.control)&&!state.pending.has(pendingKey(r.control))&&r.control.value!==r.availableState);
    function stage(item,value){
      const key=pendingKey(item);if(value===item.value)state.pending.delete(key);else state.pending.set(key,{item,expected:item.expected,value,origin:{area:"garage"}});
    }
    function update(){const ready=eligible();bulk.disabled=!ready.length;count.textContent=matches().length+" matching rewards · "+ready.length+" garage rewards to unlock · "+matches().filter(r=>r.control&&state.pending.has(pendingKey(r.control))).length+" pending shown";}
    function draw(){
      rows.replaceChildren();for(const row of matches()){
        const tr=add(rows,"tr"),label=add(tr,"th","",row.label);label.scope="row";add(label,"small","muted document-note",row.note);
        add(tr,"td",row.state==="Available"?"good":"muted",row.state+(row.control?" · "+row.control.value:""));
        add(tr,"td",row.owned?"good":"muted",row.owned==null?"Unknown":row.owned?"Owned":"Not owned");
        const cell=add(tr,"td");if(row.control){
          const item=row.control,select=add(cell,"select");select.setAttribute("aria-label","Reward state · "+row.label);
          for(const [key,name] of Object.entries(item.options))select.add(new Option(name+" · "+key,key));
          select.value=String(current(item));select.disabled=conflict(item);
          const status=add(cell,"small","muted document-note",select.disabled?"Other pending ownership or parking edit":state.pending.has(pendingKey(item))?"Pending":"Saved");
          select.onchange=()=>{stage(item,Number(select.value));status.textContent=state.pending.has(pendingKey(item))?"Pending":"Saved";update();refreshApplyButton();};
        }else add(cell,"small","muted",row.reason);
      }update();
    }
    search.oninput=filter.onchange=draw;tick.onchange=update;bulk.onclick=()=>{for(const row of eligible())stage(row.control,row.availableState);draw();refreshApplyButton();};draw();
  }
  if(page.shopServices&&(!query||"garage shop services vehicle registration tracker removal vehicle sales".includes(query)||page.shopServices.rows.some(r=>r.title.toLowerCase().includes(query))||page.shopServices.sales?.title.toLowerCase().includes(query))){
    const data=page.shopServices;
    const panel=add(body,"details","garage-shop-services");
    const sales=data.sales;
    const heading=add(panel,"summary","",`Mod shop services · ${data.rows.filter(r=>r.state==="Available").length} / ${data.rows.length} available`);
    panel.open=!!query||Boolean(sales?.control&&(state.pending.has(pendingKey(sales.control))||state.reviewTarget?.path===sales.control.path))||data.rows.some(r=>[r.unlockControl,r.historyControl].some(c=>c&&(state.pending.has(pendingKey(c))||state.reviewTarget?.path===c.path)));
    add(panel,"p","muted","Unlock the registration pair or standard tracker removal service. Existing cars, their trackers, advanced tracker storyline and registration records stay separate. Award history is an optional additional edit.");
    const bulk=add(panel,"button","secondary","Unlock both missing services");bulk.type="button";
    const grid=add(panel,"div","shop-service-grid"),entries=[];
    for(const row of data.rows){
      const card=add(grid,"section","shop-service-card");
      add(card,"h4","",row.title);const savedStatus=add(card,"strong",row.state==="Available"?"good":"muted",row.state);
      for(const member of row.members)add(card,"small","muted",member.label+" · "+(member.value==null?"Unknown":member.value===0?"Unavailable":(member.value&14)===14?"Available":"Unverified"));
      add(card,"small","muted","Saved award history · Lucia "+(row.history.lucia??"Unknown")+" · Jason "+(row.history.jason??"Unknown"));
      if(row.reason)add(card,"p","caution",row.reason);
      if(row.historyReason)add(card,"p","caution",row.historyReason);
      const entry={row,savedStatus};entries.push(entry);
      for(const [kind,item] of [["unlock",row.unlockControl],["history",row.historyControl]]){
        if(!item)continue;
        const label=add(card,"label","shop-service-control");const tick=inputFor(item);
        tick.setAttribute("aria-label",item.label);label.append(tick);
        add(label,"span","",kind==="unlock"?item.label:"Record missing history · both characters");
        bindPendingInput(tick,item);tick.addEventListener("change",update);
        entry[kind]={item,tick};
      }
    }
    let saleTick,saleStatus;
    if(sales){
      const card=add(grid,"section","shop-service-card");add(card,"h4","",sales.title);
      saleStatus=add(card,"strong",sales.state==="Available"?"good":"muted",sales.state);
      add(card,"p","muted","Shared sales availability. Editing does not sell a vehicle, change your balance or record history. Story effects are unverified.");
      if(sales.control){
        const item=sales.control,label=add(card,"label","shop-service-control");saleTick=inputFor(item);saleTick.setAttribute("aria-label",item.label);label.append(saleTick);add(label,"span","","Enable vehicle sales");
        bindPendingInput(saleTick,item);saleTick.disabled=[...state.pending.values()].some(p=>p.item.mode!==item.mode&&p.item.section===item.section&&p.item.path===item.path);saleTick.addEventListener("change",update);
      }else add(card,"small","muted","Saved availability unverified");
    }
    function update(){
      let missing=0,pending=0;
      if(saleTick){const edit=state.pending.get(pendingKey(sales.control));saleTick.checked=edit?.value??sales.control.value;
        saleStatus.textContent=sales.state+(edit?(edit.value?" · Unlock pending":" · Lock pending"):"");if(edit)pending++;}
      for(const {row,unlock,history,savedStatus} of entries){
        const unlocked=row.state==="Available"||!!(unlock&&state.pending.has(pendingKey(unlock.item)));
        if(unlock){unlock.tick.checked=state.pending.has(pendingKey(unlock.item));if(!unlock.tick.checked)missing++;else pending++;}
        savedStatus.textContent=row.state+(unlock?.tick.checked?" · Unlock pending":"");
        if(history){
          if(!unlocked)state.pending.delete(pendingKey(history.item));
          history.tick.disabled=!unlocked;history.tick.checked=state.pending.has(pendingKey(history.item));if(history.tick.checked)pending++;
        }
      }
      bulk.disabled=!missing;bulk.textContent="Unlock missing services · "+missing;
      heading.textContent=`Mod shop services · ${data.rows.filter(r=>r.state==="Available").length} / ${data.rows.length} available`+(sales?` · Vehicle sales ${sales.state.toLowerCase()}`:"")+(pending?` · ${pending} pending`:"");
      refreshApplyButton();
    }
    bulk.onclick=()=>{for(const {unlock} of entries)if(unlock&&!state.pending.has(pendingKey(unlock.item))){const item=unlock.item;state.pending.set(pendingKey(item),{item,expected:item.expected,value:true,origin:{area:"garage"}});}update();};
    update();
  }
  if(page.shopIntros&&(!query||"mod shop tutorials".includes(query)||page.shopIntros.rows.some(r=>r.name.toLowerCase().includes(query)))){
    const data=page.shopIntros;
    const panel=add(body,"details","garage-shop-intros");
    const heading=add(panel,"summary","",data.problem?"Mod shop tutorials":"Mod shop tutorials · "+data.seen+" / "+data.rows.length+" seen");
    panel.open=!!query||data.rows.some(r=>state.pending.has(pendingKey(r.control))||state.reviewTarget?.path===r.control.path);
    if(data.problem)add(panel,"p","muted",data.problem);
    else {
      add(panel,"p","muted","Mark tutorials seen to skip introductions, or uncheck a seen record to allow replay. Shop availability and purchases are separate. In-game replay has yet to be verified.");
      if(data.unlabelled)add(panel,"p","muted",data.unlabelled+" unlabelled saved tutorial records are preserved.");
      const tools=add(panel,"div","shop-intro-tools");
      const search=add(tools,"input");search.type="search";search.setAttribute("aria-label","Find mod shop tutorial");search.placeholder="Find a mod shop";
      const mark=add(tools,"button","secondary","Mark matching seen");mark.type="button";
      const clear=add(tools,"button","secondary","Clear matching drafts");clear.type="button";
      const status=add(tools,"span","muted");status.setAttribute("aria-live","polite");
      const rows=add(panel,"div","shop-intro-grid");
      const matches=()=>data.rows.filter(r=>(!query||"mod shop tutorials".includes(query)||r.name.toLowerCase().includes(query))&&r.name.toLowerCase().includes(search.value.trim().toLowerCase()));
      const value=r=>state.pending.get(pendingKey(r.control))?.value??r.seen;
      const update=()=>{
        const found=matches();
        const pending=data.rows.filter(r=>state.pending.has(pendingKey(r.control))).length;
        mark.disabled=!found.some(r=>!value(r));clear.disabled=!found.some(r=>state.pending.has(pendingKey(r.control)));
        status.textContent=found.length+" matching · "+pending+" pending";
        heading.textContent="Mod shop tutorials · "+data.seen+" / "+data.rows.length+" seen"+(pending?" · "+pending+" pending":"");
        for(const [index,line] of [...rows.children].entries()){
          const row=found[index],draft=state.pending.get(pendingKey(row.control));
          line.dataset.changed=String(!!draft);
          line.querySelector("small").textContent=(row.seen?"Saved · Seen":"Saved · Not seen")+(draft?(draft.value?" · Seen pending":" · Replay pending"):"");
        }
      };
      function draw(){
        rows.replaceChildren();
        for(const row of matches()){
          const item={...row.control,sectionName:"Mod shop tutorials"};
          const line=add(rows,"label","shop-intro-row");
          const tick=inputFor(item);line.append(tick);tick.setAttribute("aria-label",row.name+" tutorial seen");
          const name=add(line,"span");add(name,"strong","",row.name);add(name,"small",row.seen?"good":"muted",row.seen?"Saved · Seen":"Saved · Not seen");
          bindPendingInput(tick,item);tick.addEventListener("change",update);
        }
        update();
      }
      mark.onclick=()=>{
        for(const row of matches()){
          const item={...row.control,sectionName:"Mod shop tutorials"},key=pendingKey(item);
          if(row.seen)state.pending.delete(key);
          else state.pending.set(key,{item,value:true,expected:item.expected});
        }
        draw();refreshApplyButton();
      };
      clear.onclick=()=>{for(const r of matches())state.pending.delete(pendingKey(r.control));draw();refreshApplyButton();};
      search.oninput=draw;draw();
    }
  }
  function ratingPicker(parent,input,vehicle) {
    const ratings=page.modelRatings||{};
    const entries=Object.entries(page.models).filter(([id])=>ratings[id]);
    if(!entries.length)return;
    const box=add(parent,"details","garage-ratings");
    add(box,"summary","","Compare stock ratings · "+entries.length+" models");
    add(box,"p","muted","Stock model points from the game catalogue. Custom builds may differ. Choose a vehicle explicitly to stage it.");
    const filters=add(box,"div","garage-rating-filters");
    const search=add(filters,"input");
    search.type="search";search.placeholder="Find a model";search.setAttribute("aria-label","Find rated vehicles");
    const category=add(filters,"select");category.setAttribute("aria-label","Vehicle rating category");
    add(category,"option","","All categories").value="";
    for(const group of [...new Set(entries.map(([id])=>ratings[id].group))].sort())add(category,"option","",group).value=group;
    const surface=add(filters,"select");surface.setAttribute("aria-label","Rating surface");
    add(surface,"option","","On-road points").value="road";
    add(surface,"option","","Off-road points").value="offroad";
    const metric=add(filters,"select");metric.setAttribute("aria-label","Rank by rating");
    const measures=["overall","speed","handling","acceleration","brakes"];
    for(const key of measures)add(metric,"option","",title(key)+" · highest first").value=key;
    add(metric,"option","","Strength · highest first").value="strength";
    add(metric,"option","","Name · A–Z").value="name";
    const summary=add(box,"p","garage-rating-summary");summary.setAttribute("aria-live","polite");
    const scroller=add(box,"div","garage-rating-scroll");
    const table=add(scroller,"table","garage-rating-table");
    const head=add(add(table,"thead"),"tr");
    for(const label of ["Model",...measures.map(title),"Strength","Selection"])add(head,"th","",label).scope="col";
    const rows=add(table,"tbody");
    const footer=add(box,"div","garage-rating-pages");
    const previous=add(footer,"button","secondary","Previous");previous.type="button";
    const status=add(footer,"span","muted");status.setAttribute("aria-live","polite");
    const next=add(footer,"button","secondary","Next");next.type="button";
    let offset=0;
    const points=n=>n.toLocaleString("en-US",{maximumFractionDigits:1,minimumFractionDigits:1});
    const normalize=text=>text.toLowerCase();
    const rank=id=>metric.value==="strength"?ratings[id].strength:ratings[id][surface.value][metric.value];
    function describe(id,label){
      const score=ratings[id]?.[surface.value];
      return score?label+" · "+measures.map(key=>title(key)+" "+points(score[key])).join(" · ")+" · Strength "+ratings[id].strength:label+" · No exact stock rating";
    }
    function draw(){
      const selected=input.value;
      summary.replaceChildren();
      if(vehicle)add(summary,"span","",describe(vehicle.model,"Saved "+vehicle.name));
      if(selected)add(summary,"span","",describe(selected,input.selectedOptions[0]?.textContent||"Selected vehicle"));
      else add(summary,"span","muted","No replacement or addition selected.");
      const terms=normalize(search.value.trim()).split(/\s+/);
      const filtered=entries.filter(([id,name])=>(!category.value||ratings[id].group===category.value)&&terms.every(term=>normalize(name+" "+ratings[id].group).includes(term)));
      filtered.sort((a,b)=>metric.value==="name"?a[1].localeCompare(b[1]):rank(b[0])-rank(a[0])||a[1].localeCompare(b[1]));
      const size=8;
      offset=Math.min(offset,Math.max(0,Math.floor((filtered.length-1)/size)*size));
      rows.replaceChildren();
      for(const [id,name] of filtered.slice(offset,offset+size)){
        const row=add(rows,"tr",selected===id?"chosen":"");
        const label=add(row,"th","",name);label.scope="row";
        for(const key of measures)add(row,"td",key===metric.value?"ranked":"",points(ratings[id][surface.value][key]));
        add(row,"td",metric.value==="strength"?"ranked":"",String(ratings[id].strength));
        const pick=add(add(row,"td"),"button","secondary",selected===id?"Selected":"Choose");
        pick.type="button";pick.disabled=selected===id;pick.setAttribute("aria-label","Choose "+name);
        pick.onclick=()=>{input.value=id;input.dispatchEvent(new Event("input",{bubbles:true}));};
      }
      status.textContent=filtered.length?(offset+1)+"–"+Math.min(offset+size,filtered.length)+" of "+filtered.length+" models":"No matching models";
      previous.disabled=offset===0;next.disabled=offset+size>=filtered.length;
    }
    function reset(){offset=0;draw();}
    search.oninput=category.onchange=surface.onchange=metric.onchange=reset;
    previous.onclick=()=>{offset-=8;draw();};next.onclick=()=>{offset+=8;draw();};
    input.addEventListener("input",draw);
    box.addEventListener("toggle",()=>{if(box.open)draw();});
  }
  function field(parent,path,standard=false) {
    const spec = page.controls[path];
    const item = {mode:"garage",section:"d3f59a5e",path,expected:page.expected,label:spec.label,value:spec.value};
    if(spec.propertyLabel)item.sectionName=spec.propertyLabel;
    const [vehicleId,kind,part]=path.split("/");
    const vehicle=page.cars.find(c=>c.guid===vehicleId);
    const component=kind==="word"&&vehicle?.componentChoices?.find(ref=>ref.path===path);
    if(component)item.label=component.slotLabel;
    const destination=destinations.get(path);
    const snoop=destination?.dubsta && page.dubsta?.available;
    if(destination) item.sectionName=destination.place+" · Space "+destination.number;
    if(vehicle) item.sectionName=[vehicle.variant,vehicle.name,vehicle.plate].filter(Boolean).join(" · ");
    if(kind==="shop" || kind==="direct" || kind==="tireSet"){
      const car=page.cars.find(c=>c.guid===vehicleId);
      const family=part?.startsWith("glass")?"glass":"tyre";
      const shop=car?.shopFields?.[family];
      if(shop) item.independent=(car.variant||car.name)+" · "+page.controls[shop].label+" · "+page.controls[shop].options[page.controls[shop].value];
    }
    const key = pendingKey(item);
    const label = add(parent,"label","garage-field",spec.label);
    const options = spec.options === "models" ? page.models : spec.options;
    const input = add(label,options ? "select" : "input");
    input.dataset.garagePath=path;
    const tick = typeof spec.value === "boolean";
    const current = state.pending.get(key)?.value ?? spec.value;
    if (options) {
      if (!Object.hasOwn(options,spec.value)) {
        const [guid,kind,slot]=path.split("/");
        const actual=kind==="mod" && page.cars.find(c=>c.guid===guid)?.installed?.[slot];
        add(input,"option","",actual || (spec.value ? "Installed · name unknown" : "Keep as saved")).value=spec.value;
      }
      if (snoop) {
        const group=add(input,"optgroup");
        group.label="Mission vehicles";
        add(group,"option","",page.dubsta.name).value=page.dubsta.value;
      }
      if (spec.options==="models" && standard) {
        const group=add(input,"optgroup");
        group.label="Wyman’s restoration rewards";
        for (const r of page.wyman.filter(r=>r.available)) add(group,"option","",r.name).value=r.value;
      }
      if (path.endsWith("/mod/livery")) {
        const model=page.cars.find(c=>c.guid===path.split("/")[0]).modelVinyls;
        const own=add(input,"optgroup");
        own.label="Model and standout designs";
        const shared=add(input,"optgroup");
        shared.label="Shared vinyls · experimental";
        for (const id of model) add(own,"option","",options[id]).value=id;
        for (const [id,name] of Object.entries(options)) if(!model.includes(id)) add(shared,"option","",name).value=id;
      } else if (spec.modelOptions && Object.keys(spec.modelOptions).length) {
        if(Object.hasOwn(options,""))add(input,"option","",options[""]).value="";
        const own=add(input,"optgroup");
        own.label="Seen on this model";
        const other=add(input,"optgroup");
        other.label="Other choices · fit unknown";
        for(const [id,name] of Object.entries(options))
          if(id!=="")add(Object.hasOwn(spec.modelOptions,id)?own:other,"option","",name).value=id;
        if(!other.children.length)other.remove();
        const note=add(label,"small","studio-note");
        note.setAttribute("role","status");
        const updateSource=()=>{
          note.textContent=own.children.length+" listed for this model · "+
            (input.value ? spec.modelOptions[input.value] || "Selected fit unverified" : "No explicit component");
        };
        input.addEventListener("input",updateSource);
        input.value=current;
        updateSource();
      } else {
        for (const [id,name] of Object.entries(options)) add(input,"option","",name).value=id;
      }
      input.value=current;
    } else if (tick) {
      input.type="checkbox";
      input.checked=current;
      if(spec.propertyLabel)input.setAttribute("aria-label",spec.label+" · "+spec.propertyLabel);
    } else {
      input.type="text";
      input.maxLength=path.includes("/bytes/") ? spec.value.length : path.endsWith("/append") ? 1152 : path.includes("/column/") ? 21 : 8;
      input.value=current;
    }
    const priceHelp=kind==="repairCost"?add(label,"small","muted"):null;
    const conditionHelp=kind==="condition"?add(label,"small","muted"):null;
    function checkCondition(){
      if(!conditionHelp)return "";
      const valid=/^(?:100(?:\.0{1,2})?|(?:0|[1-9][0-9]?)(?:\.[0-9]{1,2})?)$/.test(input.value);
      const message=valid?"":"Use 0–100 with up to two decimal places.";
      conditionHelp.textContent=message||"0–100%";
      conditionHelp.className=message?"danger-text":"muted";
      input.setCustomValidity(message);
      return message;
    }
    if(conditionHelp){
      label.classList.add("garage-condition-field");
      input.removeAttribute("maxlength");
      input.inputMode="decimal";
      input.setAttribute("aria-label",spec.label);
      checkCondition();
    }
    const trunkQty=kind==="trunk" && part==="quantity";
    const trunkHelp=trunkQty?add(label,"small","muted","1–99"):null;
    function checkTrunkQuantity(){
      if(!trunkHelp) return "";
      const error=/^[1-9]\d?$/.test(input.value) ? "" : "Use a whole quantity from 1 to 99.";
      trunkHelp.textContent=error||"1–99";
      trunkHelp.className=error?"danger-text":"muted";
      input.setCustomValidity(error);
      return error;
    }
    if(trunkQty){
      input.inputMode="numeric";
      checkTrunkQuantity();
    }
    function checkPrice(){
      if(!priceHelp)return "";
      const valid=/^(0|[1-9]\d{0,5})$/.test(input.value)&&BigInt(input.value)<=100000n;
      const message=valid?"":"Enter whole dollars from 0 to 100,000.";
      priceHelp.textContent=message||"Saved price only. Zero clears the cost and leaves damage unchanged.";
      priceHelp.className=message?"danger-text":"muted";
      input.setCustomValidity(message);
      return message;
    }
    if(priceHelp){
      input.removeAttribute("maxlength");
      input.inputMode="numeric";
      input.setAttribute("aria-label","Repair cost in dollars");
      checkPrice();
    }
    const presetNote=snoop?add(label,"small","garage-preset-note"):null;
    function showPreset(){
      if(!presetNote)return;
      presetNote.hidden=input.value!==page.dubsta.value;
      presetNote.textContent="Mall Rats · Registered · SNOOP plate · No tracker. Adds base discovery if needed."+
        (destination.kind==="edition"?" Edition garage. Check the ’55 Stanier after reloading.":destination.kind==="safehouse"?" Penthouse parking. Verify after reloading.":"");
    }
    showPreset();
    const note=kind==="plate"?add(label,"small","muted"):null;
    function validatePlate(){
      if(!note)return "";
      const problem=input.value===spec.value?"":plateIssue(input.value);
      input.setCustomValidity(problem);
      const saved=input.value===spec.value;
      const preview=problem?"":plateCaption(saved?spec.value:platePositions(input.value));
      note.textContent=problem||(input.value?(saved?"Saved · ":"Preview · ")+preview+" (· = space)":"A–Z and 0–9. Eight positions keep exact spacing.");
      note.className=problem?"danger-text":"muted";
      return problem;
    }
    if(note){
      input.setAttribute("aria-label","Plate");
      input.removeAttribute("maxlength");
      input.placeholder="No custom plate";
      input.spellcheck=false;
      note.setAttribute("aria-live","polite");
      validatePlate();
    }
    label.classList.toggle("changed",state.pending.has(key));
    input.oninput=()=>{
      const value=tick ? input.checked : input.value;
      if(spec.warning && value===true && !state.pending.has(key) &&
         !confirm(spec.propertyLabel+"\n\n"+spec.warning+"\n\nStage this individual change?")){
        input.checked=false;
        return;
      }
      if(snoop && value===page.dubsta.value){
        const other=[...destinations.keys()].find(p=>p!==path && pendingGarage(p)?.value===value);
        if(other){
          const prior=pendingGarage(other);
          if(!confirm("The SNOOP Dubsta is pending at "+prior.item.sectionName+". Move that pending addition to "+item.sectionName+"?")){
            input.value=pendingGarage(path)?.value??spec.value;
            showPreset();
            return;
          }
          state.pending.delete(pendingKey(prior.item));
          for(const el of body.querySelectorAll("select[data-garage-path]")){
            if(el.dataset.garagePath===other){
              el.value=page.controls[other].value;
              el.dispatchEvent(new Event("input"));
            }
          }
        }
      }
      showPreset();
      const error=validatePlate()||checkPrice()||checkTrunkQuantity()||checkCondition();
      if (value === spec.value || (note && !error && platePositions(value)===spec.value) ||
          (conditionHelp&&!error&&Number(value)===Number(spec.value))) state.pending.delete(key);
      else {
        const change={item,input,value,error};
        if(spec.warning)change.description=spec.warning;
        if(priceHelp&&!error)change.description="$"+spec.value+" → $"+value+" · Repair price only";
        if(conditionHelp&&!error)change.description=spec.value+"% → "+value+"%";
        if(spec.liveryReference&&!value)change.description="Remove component · "+spec.liveryReference.label;
        if(component&&Object.hasOwn(component.options,value))
          change.description=component.options[spec.value]+" → "+component.options[value];
        if(note && !error)change.description=plateCaption(spec.value)+" → "+plateCaption(platePositions(value));
        if(options){
          const saved=Array.from(input.options).find(o=>o.value===String(spec.value));
          const from=saved?.textContent||"Saved setting";
          const to=input.selectedOptions[0]?.textContent||"Unknown option";
          change.description=from+" → "+to;
          if(snoop && value===page.dubsta.value) change.description+=" · "+presetNote.textContent;
          if(kind==="mod"){
            const linked=spec.catalogItems?.[value];
            const effect=linked===false||!value ? "Removes any attached shop item in this slot." :
              linked===true ? "Updates the attached shop item." : "The matching shop slot may also change.";
            change.description+=" · "+effect;
            if(linked!==undefined) change.description+=" Fit on this variant is unconfirmed.";
            change.workshop=true;
          }
        }
        state.pending.set(key,change);
      }
      label.classList.toggle("changed",state.pending.has(key));
      refreshApplyButton();
    };
    if(spec.options==="models")ratingPicker(parent,input,vehicle);
    return input;
  }
  function addPanel() {
    const box=add(body,"details","garage-add");
    const empty=owned.flatMap(p=>p.spaces.filter(s=>s.add).map(s=>({...s,label:p.label,nonVanilla:p.nonVanilla,standard:p.kind==="garage"})));
    const options=[...empty,...page.planned.map(s=>({...s,standard:true}))];
    const count=options.filter(s=>pendingGarage(s.add)).length;
    add(box,"summary","",count ? "Add vehicle · "+count+" pending" : "+ Add vehicle");
    add(box,"p","muted","Choose a space first, then a vehicle. Unlocking a property changes the property count. Non-vanilla garages are outside normal story progression.");
    if (!options.length) {add(box,"p","","No eligible indoor spaces.");return;}
    const slots=add(box,"select");
    slots.setAttribute("aria-label","Destination space");
    add(slots,"option","","Choose an empty space…").value="";
    for (const s of options) {
      const label=(s.unlock?"Unlock · ":"")+s.label+" · Space "+s.number+(s.nonVanilla?" · Non-vanilla":s.reference?" · Reference layout":"")+(s.dubsta && page.dubsta?.available?" · SNOOP available":"");
      add(slots,"option","",label).value=s.add;
    }
    const controls=add(box,"div","garage-controls");
    slots.onchange=()=>{
      controls.replaceChildren();
      const s=options.find(x=>x.add===slots.value);
      if (!s) return;
      if (s.unlock) field(controls,s.unlock);
      field(controls,s.add,s.standard);
    };
    if (count) {
      slots.value=options.find(s=>pendingGarage(s.add)).add;
      slots.onchange();
    }
    add(box,"p","muted","Wyman builds use the stored restoration preset. The Revival Kit Car uses a different inventory item from the historical save. Verify it in-game.");
  }
  function isPart(k) {
    return /\/(mod\/|upgrade\/|color\/|finish$|police$|protection$|tireSet$|direct\/|component\/|shop\/|resist\/|word\/|column\/|bytes\/|append$|trunk\/)/.test(k);
  }
  function studio(cars) {
    const dlg=add(document.body,"dialog","garage studio");
    dlg.setAttribute("aria-label","Vehicle editor");
    const header=add(dlg,"header","studio-top");
    const portrait=add(header,"img","garage-portrait");
    portrait.alt="";
    portrait.onerror=()=>{portrait.hidden=true;};
    const identity=add(header,"div");
    add(identity,"small","studio-kicker","WHITESHARK  /  VEHICLE EDITOR");
    const name=add(identity,"h2");
    const where=add(identity,"span","muted");
    const picker=cars.length>1 ? add(header,"select") : null;
    const location=c=>{
      const place=places.find(p=>p.spaces.some(s=>s.id===c.spot));
      const space=place?.spaces.find(s=>s.id===c.spot);
      return [place?.label || (c.where==="exclusive"?"Edition vehicle":title(c.storage||c.where)),
        space && "Space "+space.number,c.plate,title(c.owner),conflict(c)&&"Slot conflict"].filter(Boolean).join(" · ");
    };
    const close=add(header,"button","secondary","✕  Close");
    const nav=add(dlg,"nav","studio-nav");
    const body=add(dlg,"div","studio-body");
    const foot=add(dlg,"footer","studio-foot");
    add(foot,"span","muted","Close keeps your selections. Apply writes all pending changes to the working copy.");
    const apply=$("#applyChanges");
    const anchor=document.createComment("global apply");
    apply.before(anchor);
    foot.append(apply);
    function exit() {
      anchor.replaceWith(apply);
      apply.removeEventListener("click",exit,true);
      dlg.close();
      dlg.remove();
    }
    close.onclick=exit;
    dlg.oncancel=e=>{e.preventDefault();exit();};
    apply.addEventListener("click",exit,true);
    function draw(c) {
      portrait.hidden=!c.photo;
      if(c.photo)portrait.src=c.photo;
      name.textContent=c.variant || c.name;
      where.textContent=location(c);
      nav.replaceChildren();
      body.replaceChildren();
      const keys=c.edits.filter(isPart);
      const left=new Set(keys);
      function tab(symbol,text,pattern,info) {
        const panel=add(body,"section","studio-page");
        const button=add(nav,"button");
        panel.activateTab=()=>{
          button.click();
          button.scrollIntoView({block:"nearest",inline:"nearest"});
        };
        button.type="button";
        add(button,"span","studio-icon",symbol).setAttribute("aria-hidden","true");
        add(button,"span","",text);
        button.onclick=()=>{
          for (const el of body.children) el.hidden=el!==panel;
          for (const el of nav.children) el.setAttribute("aria-pressed",String(el===button));
          if(dlg.open)button.scrollIntoView({block:"nearest",inline:"nearest"});
          body.scrollTop=0;
        };
        add(panel,"h3","",text);
        if(c.modWhy && pattern) add(panel,"p","studio-note",c.modWhy==="not_parked" ?
          "Outside regular parking. Workshop slots are unavailable. Direct edits may reset when the vehicle respawns." :
          "The workshop could not verify the part slots. Check direct controls and developer fields.");
        if(info) info(panel);
        if (!pattern) return panel;
        const grid=add(panel,"div","garage-controls");
        for (const k of [...left]) {
          if (!pattern.test(k)) continue;
          partField(grid,k);
        }
        if (!grid.children.length && !panel.querySelector(".studio-facts,.studio-note")) add(panel,"p","muted","No verified choices for this build.");
        return panel;
      }
      function partField(grid,k) {
          const el=field(grid,k);
          left.delete(k);
          el.setAttribute("aria-label",page.controls[k].label);
          const linked = page.controls[k].catalogItems;
          if (linked) {
            const note=add(el.parentElement,"small","studio-note");
            note.setAttribute("role","status");
            const explain=()=>{
              note.hidden=!Object.hasOwn(linked,el.value);
              if (note.hidden) { note.textContent=""; return; }
              const effect=k.includes("/component/") ? "Direct edit changes only the vehicle record." :
                linked[el.value] ? "Workshop edit also updates the attached shop item." :
                "No matching shop item. Applying this part removes the previous item from this slot.";
              note.textContent=effect+" Catalog name only. Fit on this variant is unconfirmed.";
            };
            el.addEventListener("input",explain);
            explain();
          }
          if (el.options && el.options.length>40) {
            const filter=add(el.parentElement,"input","part-search");
            filter.type="search";
            filter.placeholder="Filter "+page.controls[k].label.toLowerCase();
            filter.setAttribute("aria-label",filter.placeholder);
            filter.oninput=()=>{
              const words=normalize(filter.value.trim()).split(/\s+/);
              for (const opt of el.options) opt.hidden=!opt.selected && !words.every(w=>normalize(opt.text).includes(w));
            };
          }
      }
      function facts(panel,values) {
        const grid=add(panel,"div","studio-facts");
        for (const [label,value] of Object.entries(values)) {
          if (value==null || value==="") continue;
          const item=add(grid,"div");
          add(item,"small","muted",label);
          add(item,"strong","garage-saved",value);
        }
        if(!grid.children.length)grid.remove();
      }
      const parts={...c.installed};
      for(const path of keys.filter(k=>k.includes("/component/"))){
        const spec=page.controls[path];
        if(spec.value) parts[path.split("/")[2]] ??= spec.options[spec.value];
      }
      function directFields(panel,pattern) {
        const selected=[...left].filter(k=>pattern.test(k));
        if(!selected.length) return;
        add(panel,"h4","","Direct components · experimental");
        if(selected.some(k=>k.includes("/shop/"))) add(panel,"p","studio-note","The installed shop item is stored separately. Changing it leaves the individual components below intact. Review both before applying.");
        add(panel,"p","studio-note","These edit the vehicle record directly. Choices span models and may conflict with installed shop parts. Apply separately from workshop edits on this car.");
        const grid=add(panel,"div","garage-controls");
        for(const k of selected) partField(grid,k);
        if(!c.modWhy) add(panel,"h4","","Workshop");
      }
      tab("✦","Presets",null,panel=>{
        facts(panel,{"Saved preset":c.presetName,"Registration item":c.registrationItem?"Present":"Absent",...c.armor,
          "Tracker":c.tracker==="integrated"?"Standard":c.tracker?title(c.tracker):"None","Saved vinyl":parts.livery,
          "Sidewall":c.tires?.Sidewall,"Trunk contents":c.cargo.join(", ")||"Empty"});
        const path=c.guid+"/preset";
        if (!page.controls[path]) {
          add(panel,"p","studio-note","No verified full preset replacement for this model and parking space.");
          return;
        }
        add(panel,"p","studio-note","Select a complete build for this model, even if its preset is missing. To change only the design, use Vinyls & paint.");
        const select=field(add(panel,"div","garage-controls"),path);
        const armorPath=c.guid+"/extraArmor";
        const armor=page.controls[armorPath] ? field(panel,armorPath) : null;
        const warning=add(panel,"p","danger-text");
        const details=add(panel,"div");
        const preview=()=>{
          const build=c.builds[select.value];
          if (armor) {
            const available=build?.Plate==="FCMC";
            armor.parentElement.style.display=available?"":"none";
            if (!available && armor.checked) {armor.checked=false;armor.oninput();}
          }
          details.replaceChildren();
          if (build) {
            add(details,"h4","garage-part-title","Selected build");
            facts(details,armor?.checked ? {...build,"Body armor":"Added","Run-flat tires":"Added"} : build);
          }
          warning.textContent=select.value ? "Apply will replace this vehicle with "+select.selectedOptions[0].text+
            " in the same space. The owner stays. Custom parts, plate and trunk contents are replaced. Apply this separately from other edits on this car." : "";
        };
        if (armor) armor.addEventListener("change",preview);
        select.addEventListener("input",preview);
        preview();
      });
      tab("◈","Vinyls & paint",/\/(livery|finish|light_tint_front|light_tint_rear|lights_front|exhaust_vfx|respray_ext_.+)$/,panel=>{
        directFields(panel,/\/component\/(livery|respray_ext_.*|light_tint_.*)\//);
        facts(panel,{"Saved vinyl":parts.livery || "No vinyl identified","Additional layers":c.layers?.join(" · "),
          "Paint finish":c.finish,"Factory paint":parts.manufacturer_paint,"Window tint":parts.manufacturer_window_tints,
          "Custom paint":parts.paynspray_paint,"Headlight tint":parts.light_tint_front});
        if(keys.some(k=>k.endsWith("/livery"))) add(panel,"p","studio-note","Vinyl changes the design only. Shared designs are experimental. Additional layers and the vehicle preset stay separate.");
      });
      tab("◐","Windows & glass",/\/manufacturer_window_tints$/,panel=>{
        directFields(panel,/\/(shop\/glass\/|direct\/glass|resist\/glass$|component\/manufacturer_window_tints\/)/);
        facts(panel,{"Factory tint":parts.manufacturer_window_tints,"Saved layers":c.windows?.join(" · ")});
      });
      if (c.colors) tab("◐","Paint colors",/\/color\//,panel=>{
        facts(panel,{...c.colors,"Window tint layers":c.windows.join(" · ")});
        add(panel,"p","studio-note",keys.some(k=>k.includes("/color/")) ?
          "Each color changes the matching color and reflection pair together. The finish stays unchanged. Apply colors separately from other edits on this vehicle. Experimental." :
          "Read only · No matching editable paint pair for this vehicle. Custom finishes and mismatched reflections are preserved.");
      });
      tab("◉","Wheels & tyres",/\/(tireSet|tyre_presets|rims|wheel_rim_size|tyres_sidewall_sticker|respray_wheel_brake_caliper|brakediscs)$/,panel=>{
        directFields(panel,/\/(shop\/tyre\/|direct\/|resist\/tyres$|component\/(rims|wheel_rim_size|tyre_presets|tyres_sidewall_sticker|brakediscs|respray_wheel_brake_caliper)\/)/);
        facts(panel,{"Saved tire preset":parts.tyre_presets,...c.tires,"Rims":parts.rims,"Wheel size":parts.wheel_rim_size,
          "Tire lettering":parts.tyres_sidewall_sticker,"Brake discs":parts.brakediscs});
        add(panel,"p","studio-note",keys.some(k=>k.endsWith("/tireSet")) ?
          "Tire sets use four matching components from another build of this model. Apply a tire swap separately. Console testing is pending." :
          "No alternate matching four-part donor set. Tyre lettering only changes the sidewall text.");
      });
      tab("⚙","Performance",/\/(upgrade\/|engine$|transmission$|induction$|boost$|police$|protection$)/,panel=>{
        directFields(panel,/\/resist\/body$|\/component\/(engine|transmission|induction|boost)\//);
        facts(panel,{...Object.fromEntries(Object.entries(c.perf||{}).map(([k,v])=>[title(k),v])),
          "Upgrades":c.upgrades?.map(title).join(" · "),...c.armor});
        if(keys.some(k=>k.endsWith("/protection"))) add(panel,"p","studio-note","Protection changes glass, run-flat tires and body armor together. Stacked uses both grades. Experimental.");
      });
      tab("▱","Body & trim",/\/mod\//,panel=>{
        directFields(panel,/\/component\//);
        facts(panel,{"Body kit":parts.body_kit,"Seats":parts.seats});
      });
      const panel=tab("⌂","Garage & service");
      const finder=add(panel,"section","garage-finder");
      garageActions(panel,c);
      if (c.trunkFields) tab("▣","Trunk",null,wrap=>{
        const trunk=c.trunkFields;
        wrap.classList.add("cargo-workshop");
        const box=add(wrap,"div","cargo-overview");
        const meter=add(box,"div","cargo-meter");
        add(meter,"strong","",trunk.size==null?"Capacity unknown":trunk.slots.length+" of "+trunk.size+" spaces occupied");
        const strip=add(meter,"div","cargo-strip");
        strip.setAttribute("role","group");
        strip.setAttribute("aria-label","Jump to a saved trunk space");
        const spaces=[];
        function space(index,heading,target,occupied){
          if(!Number.isInteger(index)||index<1)return;
          const button=add(strip,"button",occupied?"filled":"secondary",String(index));
          button.type="button";
          button.title=heading;
          button.setAttribute("aria-label",heading);
          button.onclick=()=>{
            target.querySelector("input,select")?.focus({preventScroll:true});
            target.scrollIntoView({block:"center",behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth"});
          };
          spaces.push([index,button]);
        }
        if(trunk.sizePath) field(box,trunk.sizePath);
        add(wrap,"p","muted","Apply cargo edits separately from other work on this vehicle. New items start at 1. Apply before adjusting their quantity.");
        if(!trunk.slots.length) add(wrap,"p","muted","No saved cargo.");
        function item(parent,row){
          const line=add(parent,"div","cargo-line");
          if(row.qtyPath) field(line,row.qtyPath);
          else add(line,"span","muted",row.label+" · "+(row.quantity??"Unknown quantity")+" saved");
          if(row.removePath) field(line,row.removePath);
        }
        for(const row of trunk.slots){
          const group=add(wrap,"section","garage-trunk-slot");
          add(group,"h4","",row.label);
          space(row.position,row.label,group,true);
          item(group,row);
          for(const child of row.contents) item(group,child);
          if(row.contents.length) add(group,"small","muted","Empty this bag before removing it.");
          if(row.addPath) field(group,row.addPath);
        }
        const empty=Object.values(trunk.add);
        if(empty.length){
          add(wrap,"h4","","Empty spaces");
          const controls=add(wrap,"div","cargo-empty");
          for(const [number,path] of Object.entries(trunk.add)){
            const cell=add(controls,"div");
            field(cell,path);
            space(Number(number),"Space "+number+" · Empty",cell,false);
          }
        }
        strip.replaceChildren(...spaces.sort((a,b)=>a[0]-b[0]).map(pair=>pair[1]));
      });
      if (c.audit) tab("≡","Saved components",null,wrap=>{
        const {components,children,inventory,slots}=c.audit;
        const unknown=components.filter(x=>!x.name).length;
        facts(wrap,{"Inventory fields":Object.keys(inventory).length,"Attached items":children.length,
          "Record components":components.length,"Unresolved":unknown,"Part slots":Object.keys(slots).length,
          "Locked slots":c.lockedParts.join(", ")});
        if(!c.audit.linked) add(wrap,"p","studio-note","No verified link to a vehicle record. Only inventory data is available.");
        const toolbar=add(wrap,"div","studio-lookup");
        const search=add(toolbar,"input");
        search.type="search";
        search.placeholder="Find a component or group";
        search.setAttribute("aria-label",search.placeholder);
        const exportButton=add(toolbar,"button","secondary","Export vehicle JSON");
        exportButton.type="button";
        exportButton.onclick=()=>{
          const blob=new Blob([JSON.stringify({name:c.name,variant:c.variant,location:location(c),...c.audit},null,2)],{type:"application/json"});
          const link=document.createElement("a");
          link.href=URL.createObjectURL(blob);
          link.download=(c.variant||c.name).replace(/[^a-z0-9]+/gi,"-")+"-"+c.guid.slice(-6)+".json";
          link.click();
          setTimeout(()=>URL.revokeObjectURL(link.href),30000);
        };
        add(wrap,"p","muted","Saved values before pending edits. JSON contains internal IDs. Component labels come from the hash catalog.");
        const table=add(wrap,"div","studio-components");
        const rows=components.map(x=>[x.group,x.name,x.candidate]);
        for(const child of children) rows.push(["Attached item",child.item||child.slot,false]);
        function render(){
          const q=search.value.toLowerCase().trim();
          table.replaceChildren();
          for(const [group,part,candidate] of rows){
            const text=part ? part.replace(/^(cmn_|vehiclemod_)/,"").replaceAll("_"," ") : "Unresolved";
            if(![group,text,part].join(" ").toLowerCase().includes(q)) continue;
            const row=add(table,"div");
            add(row,"span","muted",group);
            add(row,"span","",text+(candidate?" · candidate":""));
          }
          if(!table.children.length) add(table,"p","muted","No matching components.");
        }
        search.oninput=render;
        render();
      });
      if(c.developer) tab("⌘","Developer fields",null,panel=>{
        add(panel,"p","studio-note","Experimental. Component words use eight hex digits. Clear one to remove it. Byte fields use saved byte order. Use unsigned decimal for item IDs and signed decimal for other editable integers. Structural links are locked. Use a spare slot.");
        const search=add(panel,"input","part-search");
        search.type="search";
        search.placeholder="Filter by field, part, index or saved value";
        search.setAttribute("aria-label",search.placeholder);
        const groups=[];
        function section(title,entries){
          if(!entries.length)return;
          const box=add(panel,"details","garage-dev");
          add(box,"summary","",title+" · "+entries.length);
          const grid=add(box,"div","garage-controls");
          for(const {key,label,value} of entries){
            if(key) field(grid,key);
            else add(grid,"div","garage-field",label+" · "+value+" (linked)");
          }
          groups.push({box,grid,entries});
        }
        const fields=pattern=>keys.filter(k=>pattern.test(k)).map(key=>({key,...page.controls[key]}));
        section("Record bytes",fields(/\/bytes\//));
        section("Ordered components",fields(/\/(word\/|append$)/));
        section("Vehicle inventory",c.developer.filter(x=>x.label.startsWith("Vehicle")));
        section("Attached items",c.developer.filter(x=>x.label.startsWith("Attachment")));
        groups[0].box.open=true;
        search.oninput=()=>{
          const q=search.value.toLowerCase().trim();
          for(const {box,grid,entries} of groups){
            let count=0;
            entries.forEach(({label,value},i)=>{
              const show=(label+" "+value).toLowerCase().includes(q);
              grid.children[i].style.display=show?"":"none";
              if(show) count++;
            });
            box.hidden=!count;
            if(q && count) box.open=true;
          }
        };
      });
      // Link to the live controls. Never duplicate a field or its pending edit.
      const normalize=text=>text.toLowerCase().replace(/tyres?|tires?/g,"tire").replace(/liveries|livery/g,"vinyl")
        .replace(/armour/g,"armor").replace(/colours?/g,"color").replace(/windows?/g,"glass");
      const controls=[];
      for(const section of body.querySelectorAll(".studio-page")){
        const area=section.querySelector("h3").textContent;
        const advanced=area==="Developer fields";
        for(const el of section.querySelectorAll("[data-garage-path]")){
          const spec=page.controls[el.dataset.garagePath];
          if(!spec)continue;
          const saved=typeof spec.value==="boolean"?(spec.value?"Yes":"No"):
            (el.options?Array.from(el.options).find(o=>o.value===String(spec.value))?.text:null)??spec.value;
          const display=saved==null||saved===""?"":String(saved);
          const label=spec.label;
          const origin=advanced?"Developer":el.dataset.garagePath.includes("/component/")?"Direct component":
            el.dataset.garagePath.includes("/mod/")?"Workshop":"";
          controls.push({section,el,area,advanced,label,display,origin,search:normalize([area,label,origin,display].join(" "))});
        }
      }
      const find=add(finder,"input");
      const groups=new Map();
      for(const ref of c.componentChoices||[]){
        const entry=controls.find(x=>x.el.dataset.garagePath===ref.path);
        if(!entry)continue;
        const title=ref.slotLabel.replace(/^CALIPERS REAR$/,"Rear calipers").replace(/^BRAKEDISCS REAR$/,"Rear brake discs");
        const area=/brake|caliper|caps|rims/i.test(title)?"Wheels & tyres":
          /window|sun strip|windscreen/i.test(title)?"Windows & glass":
          /sticker|livery/i.test(title)?"Vinyls & paint":"Body & trim";
        const section=[...body.querySelectorAll(".studio-page")].find(s=>s.querySelector("h3").textContent===area);
        if(!section)continue;
        if(!groups.has(area)){
          const block=add(section,"div","garage-decals garage-options");
          section.querySelector("h3").after(block);
          add(block,"h4","","Swap installed parts");
          add(block,"small","muted","Experimental · Replaces one component with a part listed for this model and slot. Check the fit in game.");
          groups.set(area,block);
        }
        const row=add(groups.get(area),"label","garage-decal");
        const info=add(row,"div");
        add(info,"strong","",title);
        const el=entry.el, saved=String(page.controls[ref.path].value);
        add(info,"small","muted","Saved · "+ref.options[saved]);
        const select=add(row,"select");
        select.setAttribute("aria-label","Swap "+title);
        const custom=new Option("Edited directly","");
        custom.disabled=true;
        select.add(custom);
        for(const [id,name] of Object.entries(ref.options))select.add(new Option(name,id));
        const sync=()=>{
          custom.text=el.value?"Edited directly":"Part removed";
          select.value=Object.hasOwn(ref.options,el.value)?el.value:"";
          row.classList.toggle("changed",el.value!==saved);
        };
        select.onchange=()=>{
          el.value=select.value;
          el.dispatchEvent(new Event("input",{bubbles:true}));
        };
        el.addEventListener("input",sync);
        sync();
        entry.swap={section,el:select};
        Object.assign(entry,{label:title,area,origin:"Installed part",display:ref.options[saved]});
        entry.search+=" "+normalize([title,...Object.values(ref.options)].join(" "));
      }
      const decals=(c.liveryReferences||[]).map(ref=>({ref,entry:controls.find(x=>x.el.dataset.garagePath===ref.path)}))
        .filter(x=>x.entry);
      if(decals.length){
        const paint=[...body.querySelectorAll(".studio-page")].find(s=>s.querySelector("h3").textContent==="Vinyls & paint");
        const block=add(paint,"div","garage-decals");
        paint.querySelector("h3").after(block);
        add(block,"h4","","Installed parts with decal rules");
        add(block,"small","muted","A rule can depend on other parts. Removing a component clears the entire saved part, including its decal. Experimental.");
        for(const {ref,entry} of decals){
          const {el}=entry;
          entry.search+=" "+normalize([ref.label,ref.slotLabel,"decal"].join(" "));
          const row=add(block,"div","garage-decal");
          const info=add(row,"div","");
          add(info,"strong","",ref.label);
          const caption=[ref.slotLabel,ref.ruleRows+(ref.ruleRows===1?" rule":" rules")];
          if(ref.layers.length)caption.push("Layer "+ref.layers.join(", "));
          if(ref.requiredRows)caption.push(ref.requiredRows+" conditional");
          if(ref.blockedRows)caption.push(ref.blockedRows+" with exclusions");
          add(info,"small","muted",caption.join(" · "));
          const inspect=add(row,"button","secondary","Inspect field");
          inspect.type="button";
          inspect.onclick=()=>reveal(entry,true);
          const toggle=add(row,"button","secondary");
          toggle.type="button";
          const saved=String(page.controls[ref.path].value);
          const sync=()=>{
            toggle.disabled=el.value!==saved && el.value!=="";
            toggle.textContent=toggle.disabled?"Edited directly":el.value===""?"Restore part":"Remove part";
            row.classList.toggle("changed",el.value!==saved);
          };
          toggle.onclick=()=>{
            el.value=el.value===""?saved:"";
            el.dispatchEvent(new Event("input",{bubbles:true}));
          };
          el.addEventListener("input",sync);
          sync();
        }
      }
      find.type="search";
      find.placeholder="Find a field, part or available option";
      find.setAttribute("aria-label",find.placeholder);
      const chips=add(finder,"div","garage-shortcuts");
      const status=add(finder,"small","muted");
      status.setAttribute("role","status");
      const matches=add(finder,"div","garage-hits");
      function reveal(entry,raw=false){
        const {el,section}=raw?entry:(entry.swap||entry);
        section.activateTab();
        const details=el.closest("details");
        if(details){
          const filter=section.querySelector('input[type="search"]');
          if(filter?.value){filter.value="";filter.dispatchEvent(new Event("input"));}
          details.open=true;
        }
        el.focus({preventScroll:true});
        el.scrollIntoView({block:"center",inline:"nearest"});
      }
      function showMatches(){
        const q=normalize(find.value.trim()).split(/\s+/);
        matches.replaceChildren();
        if(!q[0]){
          const raw=controls.filter(x=>x.advanced).length;
          status.textContent=(controls.length-raw)+" vehicle controls · "+raw+" developer fields";
          return;
        }
        const results=[],alternatives=[];
        for(const entry of controls){
          const missing=q.filter(word=>!entry.search.includes(word));
          if(!missing.length){results.push({entry});continue;}
          if(!entry.el.options)continue;
          entry.choices??=Array.from(entry.el.options,o=>({text:o.text,search:normalize(o.text)}));
          const choices=entry.choices.filter(o=>missing.every(word=>o.search.includes(word)));
          if(choices.length)alternatives.push({entry,choices});
        }
        results.push(...alternatives);
        status.textContent=results.length?results.length+(results.length===1?" match":" matches")+" · Select a field to edit it":"No matching controls for this vehicle";
        for(const {entry,choices} of results){
          const hit=add(matches,"button");
          hit.type="button";
          add(hit,"strong","",entry.label);
          if(choices)add(hit,"small","", "Option · "+choices[0].text+(choices.length>1?" (+"+(choices.length-1)+" more)":""));
          add(hit,"small","",[entry.area,entry.origin,entry.display&&"Saved · "+entry.display].filter(Boolean).join(" · "));
          hit.onclick=()=>{
            const filter=entry.el.parentElement.querySelector(".part-search");
            if(filter){
              filter.value=choices?q.filter(w=>!entry.search.includes(w)).join(" "):"";
              filter.dispatchEvent(new Event("input"));
            }
            reveal(entry);
          };
        }
      }
      for(const text of ["Tyres","Glass","Vinyl","Plate","Tracker","Repair"]){
        if(!controls.some(x=>x.search.includes(normalize(text))))continue;
        const chip=add(chips,"button","secondary",text);
        chip.type="button";
        chip.onclick=()=>{find.value=text;showMatches();find.focus();};
      }
      find.oninput=showMatches;
      find.onkeydown=e=>{
        if(e.key==="Enter"){e.preventDefault();matches.querySelector("button")?.click();}
        if(e.key==="Escape"&&find.value){e.preventDefault();find.value="";showMatches();}
      };
      showMatches();
      const changes=tab("✎","This vehicle");
      const changeTab=nav.lastElementChild;
      const changeLabel=changeTab.lastElementChild;
      const summary=add(changes,"p","muted");
      const queue=add(changes,"div","garage-review");
      const byPath=new Map(controls.map(entry=>[entry.el.dataset.garagePath,entry]));
      function changedFields(){
        return [...state.pending.values()].filter(d=>d.item.mode==="garage"&&d.item.path.startsWith(c.guid+"/"));
      }
      function showCount(){
        const n=changedFields().length;
        changeLabel.textContent="Changes · "+n;
        changeTab.classList.toggle("has-change",n>0);
      }
      function showChanges(){
        const pending=changedFields();
        const others=state.pending.size-pending.length;
        summary.textContent=(pending.length?"Select a field to edit it or restore its saved value.":"No pending edits for this vehicle.")+
          (others?" Apply changes also includes "+others+" other pending "+(others===1?"edit.":"edits."):"");
        queue.replaceChildren();
        for(const draft of pending){
          const entry=byPath.get(draft.item.path);
          const line=add(queue,"div");
          const open=add(line,"button","secondary");
          open.type="button";
          add(open,"strong","",draft.item.label);
          if(entry)add(open,"small","muted",entry.area);
          const display=v=>typeof v==="boolean"?(v?"Yes":"No"):String(v??"")||"Empty";
          add(open,"span",draft.error?"danger-text":"",draft.error||draft.description||
            (display(entry?.display||draft.item.value)+" → "+display(draft.value)));
          if(!entry){open.disabled=true;continue;}
          open.onclick=()=>reveal(entry);
          const restore=add(line,"button","secondary","Restore");
          restore.type="button";
          restore.setAttribute("aria-label","Restore "+entry.label);
          restore.onclick=()=>{
            const el=entry.el;
            if(el.type==="checkbox")el.checked=!!draft.item.value;
            else el.value=draft.item.value??"";
            el.dispatchEvent(new Event("input",{bubbles:true}));
            showCount();
            showChanges();
            (queue.querySelector("button")||changeTab).focus();
          };
        }
      }
      body.oninput=body.onchange=showCount;
      changeTab.addEventListener("click",showChanges);
      showCount();
      // Start with ordinary garage operations. Keep specialist pages last.
      const pages=Array.from(nav.children);
      const service=pages.find(b=>b.textContent.includes("Garage & service"));
      if(service){
        nav.prepend(service);
        service.after(changeTab);
        const cargo=pages.find(b=>b.lastElementChild?.textContent==="Trunk");
        if(cargo)changeTab.after(cargo);
        service.click();
      }else pages[0]?.click();
      const advanced=pages.find(b=>b.textContent.includes("Saved components")||b.textContent.includes("Developer fields"));
      if(advanced)advanced.classList.add("advanced-start");
      globalThis.vehicleStyle?.(nav,c,page,()=>draw(c));
    }
    if (picker) {
      picker.setAttribute("aria-label","Saved vehicle");
      cars.forEach((c,i)=>add(picker,"option","",(c.variant||c.name)+" · "+location(c)).value=i);
      picker.onchange=()=>draw(cars[picker.selectedIndex]);
    }
    draw(cars[0]);
    dlg.showModal();
  }
  function vehicle(parent,c,where,slot,onSelectionChanged=null) {
    const row=add(parent,"details","garage-car");
    row.dataset.vehicleId=c.guid;
    const head=add(row,"summary","garage-grid");
    const identity=add(head,"span","garage-id");
    if (onSelectionChanged) {
      const selectCar=add(identity,"input","garage-pick");
      selectCar.type="checkbox";
      selectCar.checked=state.garageSelection.has(c.guid);
      selectCar.setAttribute("aria-label","Select "+[c.variant||c.name,c.plate].filter(Boolean).join(" · "));
      selectCar.onchange=()=>{
        if(selectCar.checked) state.garageSelection.add(c.guid);
        else state.garageSelection.delete(c.guid);
        onSelectionChanged();
      };
    }
    if (c.photo) photoTile(identity,c);
    const names=add(identity,"span");
    add(names,"strong",c.variant ? "exotic" : "",c.variant || c.name);
    if (c.variant) add(names,"small","muted",c.name);
    if (c.installed?.livery) add(names,"small","garage-saved","Vinyl · "+c.installed.livery);
    const spec=[["Tyres","tyre_presets"],["Rims","rims"],["Glass","manufacturer_window_tints"]]
      .filter(([,key])=>c.installed?.[key]).map(([label,key])=>label+" · "+c.installed[key]);
    if(spec.length)add(names,"small","fleet-spec",spec.join("  /  "));
    const condition=c.condition;
    const notes=[condition?.damaged===true&&"Damaged",condition?.fuel!=null&&"Fuel "+Math.round(condition.fuel*100)+"%",c.cargo?.length&&"Trunk · "+c.cargo.length].filter(Boolean);
    const location=add(head,"span","",where);
    if(conflict(c))add(location,"small","danger-text","Check slot links · "+links.get(c.spot)+" linked");
    if(c.propertyLabel)add(location,"small","muted","Vehicle record · "+c.propertyLabel);
    if(notes.length)add(location,"small",condition?.damaged?"danger-text":"muted",notes.join(" / "));
    if (slot) add(location,"small","muted",slot);
    add(head,"span","",title(c.owner));
    add(head,"span","",c.plate || "—");
    const tracker=add(head,"label","garage-tracker");
    const box=add(tracker,"input");
    box.type="checkbox";
    box.setAttribute("aria-label","Tracker installed on "+(c.variant || c.name));
    const path=c.guid+"/untrack";
    box.disabled=!c.tracker || !c.edits.includes(path);
    if (!box.disabled) box.dataset.garagePath=path;
    box.checked=Boolean(c.tracker) && !pendingGarage(path);
    const kind=c.tracker==="integrated" ? "Standard" : title(c.tracker);
    const status=add(tracker,"span");
    const trackerNote=garageTrackerNote(c);
    if(trackerNote)add(status,"small","garage-tracker-note",trackerNote);
    const short=add(status,"span");
    status.prepend(short);
    function showTracker() {
      const removing=c.tracker && !box.checked;
      tracker.classList.toggle("changed",Boolean(removing));
      short.textContent=removing ? "Removing" : c.tracker ? kind : "None";
      tracker.title=trackerNote||(box.disabled ? (c.tracker ? "Removal unavailable for this vehicle" : "No tracker installed")
        : removing ? "Check to cancel removal" : "Uncheck to remove the "+kind.toLowerCase()+" tracker");
    }
    showTracker();
    box.onchange=()=>{
      const item={mode:"garage",section:"d3f59a5e",path,expected:page.expected,
        sectionName:c.variant||c.name,label:"Tracker",value:false};
      const key=pendingKey(item);
      if (box.checked) state.pending.delete(key);
      else state.pending.set(key,{item,input:box,value:true,description:kind+" → Removed"+(c.trackerExp?" · Experimental safehouse parking":"")});
      showTracker();
      refreshApplyButton();
    };
    add(head,"span","garage-arrow","Edit");
    head.setAttribute("aria-haspopup","dialog");
    head.onclick=e=>{
      if(e.target.closest(".garage-tracker,.garage-pick")) return;
      e.preventDefault();
      studio([c]);
    };
  }
  function garageActions(panel,c) {
    panel.classList.add("service-page");
    const service=add(panel,"section","service-workbench");
    service.setAttribute("aria-label","Vehicle condition and service");
    const meters=add(service,"div","service-readings");
    const {fuel,dirt,damaged}=c.condition||{};
    for(const [name,value] of [["Fuel",fuel],["Dirt",dirt]]){
      if(!Number.isFinite(value))continue;
      const cell=add(meters,"div","service-level");
      add(cell,"span","",name);
      add(cell,"strong","",Number((value*100).toFixed(2))+"%");
      const bar=add(cell,"meter");
      bar.max=1;
      bar.value=value;
      bar.setAttribute("aria-label",name);
      if(name==="Dirt")bar.classList.add("dirt-level");
    }
    if(damaged!=null)add(meters,"span",damaged?"service-damage needs-repair":"service-damage",damaged?"Damage recorded":"No damage recorded");
    if(!meters.childElementCount)meters.remove();
    const controls=add(service,"div","garage-controls service-controls");
    if(c.audit) {
      const info=add(panel,"div","studio-facts service-facts");
      for (const [label,value] of Object.entries({"Last radio station":c.radio,"Last used flag":c.lastUsed?"Yes":"No",
        "Equipped flag":c.equipped?"Yes":"No","Saved repair cost":c.repairCostControl?"$"+c.repairCost.toLocaleString("en-US"):"Price unverified",
        "Red tag":c.tagged?"Present":"Absent","Record link":c.linked?"Verified":"Unverified"})){
        const item=add(info,"div");
        add(item,"small","muted",label);
        add(item,"strong","garage-saved",value);
      }
    }
    if (c.parts.length) add(panel,"p","muted","Installed · "+c.parts.join(", "));
      const standard=places.some(p=>p.kind==="garage" && p.spaces.some(s=>s.id===c.spot));
      const links=c.linked ? "Vehicle record linked" : "Record link unverified";
      add(panel,"p","muted",[links,c.parked && !conflict(c) && "Parking verified",c.clash ? "Shared record number" :
        c.unique && "Unique serial and record number","Shop registration unverified"].filter(Boolean).join(" · "));
      if (c.clash) add(panel,"p","","Another car has the same record number. This alone does not mean either car is broken. Changing it is optional and experimental.");
      const tools=add(panel,"div","garage-controls garage-actions");
      for (const k of c.edits.filter(k=>/\/(move|replace|remove|renumber)$/.test(k))) {
        field(tools,k,standard);
      }
      if(!tools.childElementCount)tools.remove();
      if (c.edits.some(k=>k.endsWith("/replace"))) {
        add(panel,"p","danger-text","Replace and Remove discard this car’s custom parts and trunk contents. Replacements get a new record and retain the owner. Apply one action per car.");
      }
      if (c.edits.some(k=>k.endsWith("/move"))) {
        add(panel,"p","muted","Selecting another occupied space swaps both vehicles within this garage. Select the destination on one car only.");
      } else if (c.active || c.where==="exclusive") {
        add(panel,"p","muted","Active and edition vehicles cannot be replaced or removed here.");
      }
      const facts=[c.active && "Active vehicle",c.where==="exclusive" && "Edition vehicle",
        c.finish && c.finish+" finish",c.capacity != null && "Trunk capacity "+c.capacity];
      for (const [k,v] of Object.entries(c.perf || {})) if (v != null) facts.push(title(k)+" "+v);
      add(panel,"p","",facts.filter(Boolean).join(" · "));
      if (c.capacity != null) add(panel,"p","","Trunk · "+(c.cargo.join(", ") || "Empty"));
      const trackerPath=c.guid+"/untrack";
      const trackerNote=garageTrackerNote(c);
      if(trackerNote)add(service,"p","garage-tracker-note",trackerNote);
      if(c.edits.includes(trackerPath)){
        const action=field(controls,trackerPath);
        action.setAttribute("aria-label","Remove tracker");
        action.addEventListener("input",()=>{
          const outer=root?.querySelector('[data-garage-path="'+trackerPath+'"]');
          if(outer){
            outer.checked=!action.checked;
            outer.dispatchEvent(new Event("change",{bubbles:true}));
          }
        });
      }
      const conditionOrder=["condition/fuel","condition/dirt","refuel","clean"].map(key=>c.guid+"/"+key);
      for (const k of [...conditionOrder.filter(key=>c.edits.includes(key)),...c.edits.filter(key=>!conditionOrder.includes(key))]) {
        if (isPart(k) || /\/(move|remove|replace|renumber|untrack|preset|extraArmor)$/.test(k)) continue;
        field(controls,k);
      }
      if(!controls.childElementCount)controls.remove();
      if(!service.childElementCount)service.remove();
  }
  const slotText=s=>(s.outdoor?"Outdoor ":"Space ")+s.number;
  const carMatches=(c,label)=>matches(c.name,c.variant,c.owner,c.plate,label,c.tracker,c.storage,c.where,...c.cargo,...Object.values(c.installed||{}));
  if (!state.garageTab || state.garageTab===3) {
    if (state.garageTab===3) {
      add(body,"p","muted","Garage inventory only. These edits leave restoration missions, collectible progress and discovery unchanged.");
      for (const r of page.wyman.filter(r=>!r.owned)) {
        add(body,"p","exotic",r.name+(r.available?" · Not stored":" · Not stored · Edition not detected"));
      }
    }
    addPanel();
    const installed=page.cars.filter(c=>c.tracker && (state.garageTab!==3 || c.wyman)).length;
    if (installed) add(body,"p","muted",`Trackers installed · ${installed}. Uncheck a tracker to remove it, then use Apply changes.`);
    const tools=add(body,"div","s-row fleet-tools");
    const filters=[
      ["All vehicles",()=>true],["Jason",c=>c.owner==="jason"],["Lucia",c=>c.owner==="lucia"],
      ["Shared",c=>c.owner==="shared"],["Tracker installed",c=>!!c.tracker],
      ["Damaged",c=>c.condition?.damaged===true],["Fuel under 25%",c=>c.condition?.fuel!=null&&c.condition.fuel<.25],
      ["Trunk in use",c=>c.cargo?.length],["Active",c=>c.active],["Edition",c=>c.where==="exclusive"],
      ["Slot conflicts",conflict]
    ];
    const select=add(tools,"select");
    select.setAttribute("aria-label","Filter saved vehicles");
    const fleet=page.cars.filter(c=>state.garageTab!==3||c.wyman);
    for(const [label,test] of filters)add(select,"option","",label+" · "+fleet.filter(test).length).value=label;
    select.value=state.fleetFilter||filters[0][0];
    select.onchange=()=>{state.fleetFilter=select.value;renderFields();};
    const show=filters.find(([label])=>label===select.value)?.[1]||filters[0][1];
    const visible=[];
    const browse=add(tools,"button","secondary","Browse parts");
    browse.type="button";browse.onclick=()=>studio(visible);
    state.garageSelection ??= new Set();
    const allIds=new Set(page.cars.map(car=>car.guid));
    for (const id of state.garageSelection) if (!allIds.has(id)) state.garageSelection.delete(id);
    const maintenance=add(tools,"button","secondary garage-maintenance","Bulk maintenance");
    maintenance.type="button";
    maintenance.setAttribute("aria-haspopup","dialog");
    const selectionLabel=add(tools,"span","muted garage-selection");
    const clearSelection=add(tools,"button","secondary garage-clear-selection","Clear selection");
    clearSelection.type="button";
    clearSelection.onclick=()=>{state.garageSelection.clear();renderFields();$(".garage-maintenance")?.focus();};
    function showSelection(){
      const selected=state.garageSelection.size;
      const hidden=selected-visible.filter(c=>state.garageSelection.has(c.guid)).length;
      selectionLabel.textContent=selected ? selected+" selected"+(hidden?" · "+hidden+" outside current view":"") : "";
      clearSelection.hidden=!selected;
    }
    maintenance.onclick=()=>{
      const dialog=add(document.body,"dialog","garage studio garage-maintenance-dialog");
      dialog.setAttribute("aria-label","Bulk vehicle maintenance");
      add(dialog,"h2","","Bulk vehicle maintenance");
      add(dialog,"p","muted","Review the vehicles below. Condition edits are experimental. Use Apply changes after adding your selection.");
      const controls=add(dialog,"div","garage-controls");
      const scope=add(add(controls,"label","garage-field","Vehicles"),"select");
      const selected=page.cars.filter(c=>state.garageSelection.has(c.guid));
      const scopes={all:page.cars,visible,selected};
      for (const [key,label] of [["all","All owned vehicles"],["visible","Current view"],["selected","Selected vehicles"]]){
        const option=add(scope,"option","",label+" · "+scopes[key].length);
        option.value=key;
        option.disabled=!scopes[key].length;
      }
      scope.value=selected.length?"selected":visible.length?"visible":"all";
      const operation=add(add(controls,"label","garage-field","Action"),"select");
      for (const [key,label] of Object.entries(garageMaintenanceActions)) add(operation,"option","",label).value=key;
      const count=add(dialog,"p","garage-maintenance-count");
      count.setAttribute("aria-live","polite");
      const review=add(dialog,"ul","garage-maintenance-preview");
      const buttons=add(dialog,"div","garage-controls");
      const cancel=add(buttons,"button","secondary","Cancel");
      const stage=add(buttons,"button","","Add to changes");
      cancel.type=stage.type="button";
      cancel.onclick=()=>dialog.close();
      const plan=()=>planGarageMaintenance(page,scopes[scope.value],operation.value,state.pending);
      function preview(){
        const rows=plan();
        const ready=rows.filter(row=>row.change).length;
        count.textContent=ready+" to change · "+(rows.length-ready)+" skipped";
        stage.disabled=!ready;
        renderBatchPreview(review,rows,row=>{
          const action=operation.value;
          if (row.reason==="No supported change in this save" && !row.condition && action!=="untrack")
            return "No saved condition record";
          if (row.reason) return row.reason;
          if (action==="refuel" && row.condition?.fuel!=null)
            return "Fuel "+Number((row.condition.fuel*100).toFixed(2))+"% → 100%";
          return garageMaintenanceActions[action];
        });
      }
      scope.onchange=operation.onchange=preview;
      stage.onclick=()=>{
        const staged=plan().filter(row=>row.change);
        if (!staged.length) {preview();return;}
        for (const {key,change} of staged) state.pending.set(key,change);
        dialog.close();
        renderFields();
        refreshApplyButton();
        $(".garage-maintenance")?.focus();
      };
      dialog.onclose=()=>{dialog.remove();if(maintenance.isConnected) maintenance.focus();};
      preview();
      dialog.showModal();
    };
    const summary=add(tools,"span","muted");
    const header=add(body,"div","garage-grid garage-heading");
    for (const name of ["Vehicle","Location","Owner","Plate","Tracker"]) add(header,"span","",name);
    for (const c of page.cars) {
      if ((state.garageTab===3 && !c.wyman)||!show(c)) continue;
      const p=places.find(p=>p.spaces.some(s=>s.id===c.spot));
      const where=p?.label || (c.where==="storage" ? title(c.storage)+" storage" :
        c.where==="impound" ? "Impound" : c.where==="exclusive" ? "Edition · No verified space" : "Location unknown");
      if (!carMatches(c,where))continue;
      visible.push(c);
      vehicle(body,c,where,p ? slotText(p.spaces.find(s=>s.id===c.spot)) : "",showSelection);
    }
    browse.disabled=!visible.length;
    maintenance.disabled=!page.cars.length;
    showSelection();
    summary.textContent=visible.length+" shown · Search by vehicle, plate, location or installed part";
    if(!visible.length){
      const reset=add(tools,"button","secondary","Clear filters");
      reset.type="button";reset.onclick=()=>{state.fleetFilter="";$("#fieldSearch").value="";renderFields();};
    }
  } else {
    if (state.garageTab===2) {
      const unlock=add(body,"button","secondary garage-unlock-all","Unlock all garages");
      unlock.type="button";
      unlock.setAttribute("aria-haspopup","dialog");
      unlock.onclick=()=>{
        const dialog=add(document.body,"dialog","garage studio garage-maintenance-dialog garage-unlock-dialog");
        dialog.setAttribute("aria-label","Unlock all garages");
        add(dialog,"h2","","Unlock all garages");
        add(dialog,"p","muted","Only eligible garages in this save can be unlocked. Review the list before adding them to your pending changes.");
        const scopeLabel=add(dialog,"label","garage-unlock-scope","Garage scope");
        const scope=add(scopeLabel,"select");
        for (const [value,label] of [["standard","Standard garages"],["all","Standard and non-vanilla garages"],["non-vanilla","Non-vanilla garages only"]]){
          add(scope,"option","",label).value=value;
        }
        add(scope,"option","","Select locations").value="selected";
        const selected=new Set();
        const picker=add(dialog,"section","garage-location-picker");
        const searchLabel=add(picker,"label","","Search locations by name or area");
        searchLabel.htmlFor="garageLocationSearch";
        const search=add(picker,"input");
        search.id="garageLocationSearch";
        search.type="search";
        const selectionTools=add(picker,"div","garage-picker-tools");
        const selectMatching=add(selectionTools,"button","secondary","Select matching");
        const clearMatching=add(selectionTools,"button","secondary","Clear matching");
        selectMatching.type=clearMatching.type="button";
        const selectedLabel=add(selectionTools,"label","garage-picker-selected");
        const showSelected=add(selectedLabel,"input");
        showSelected.type="checkbox";
        add(selectedLabel,"span","","Show selected");
        const selectionSummary=add(selectionTools,"small","muted");
        selectionSummary.setAttribute("aria-live","polite");
        const choices=add(picker,"div","garage-picker-choices");
        const count=add(dialog,"p","garage-maintenance-count");
        count.setAttribute("aria-live","polite");
        const review=add(dialog,"ul","garage-maintenance-preview");
        const buttons=add(dialog,"div","garage-controls");
        const cancel=add(buttons,"button","secondary","Cancel");
        const stage=add(buttons,"button","","Add to changes");
        cancel.type=stage.type="button";
        cancel.onclick=()=>dialog.close();
        const refreshPlan=()=>{
          const plan=planGarageUnlocks(page,state.pending,scope.value,selected);
          const ready=plan.filter(row=>row.change).length;
          count.textContent=ready+" to unlock · "+(plan.length-ready)+" skipped";
          stage.disabled=!ready;
          renderBatchPreview(review,plan,row=>row.reason||row.change.description);
          picker.hidden=scope.value!=="selected";
          review.hidden=scope.value==="selected";
        };
        const eligible=()=>planGarageUnlocks(page,state.pending,"all").map((plan,i)=>({plan,place:places[i]}));
        const matching=()=>{
          if(showSelected.checked)return eligible().filter(({place})=>selected.has(place.propertyId));
          const term=search.value.trim().toLowerCase();
          return eligible().filter(({place})=>[place.label,place.areaAlias,place.kind,place.nonVanilla?"Non-vanilla": "Standard"].join(" ").toLowerCase().includes(term));
        };
        function summarize(){
          selectionSummary.textContent=selected.size+" selected";
          const visible=matching();
          selectMatching.disabled=!visible.some(({plan,place})=>plan.change&&!selected.has(place.propertyId));
          clearMatching.disabled=!visible.some(({place})=>selected.has(place.propertyId));
          refreshPlan();
        }
        function renderChoices(){
          choices.replaceChildren();
          for(const {place,plan} of matching()){
            const label=add(choices,"label","garage-picker-row");
            const tick=add(label,"input");
            tick.type="checkbox";
            tick.checked=selected.has(place.propertyId);
            tick.disabled=!plan.change;
            tick.setAttribute("aria-label",place.label);
            const detail=add(label,"span");
            add(detail,"strong","",place.label);
            const meta=[place.areaAlias&& !place.label.toLowerCase().includes(place.areaAlias.toLowerCase())?place.areaAlias:"",plan.reason||plan.change.description].filter(Boolean).join(" · ");
            add(detail,"small","muted",meta);
            tick.onchange=()=>{
              if(tick.checked)selected.add(place.propertyId);
              else selected.delete(place.propertyId);
              if(showSelected.checked)renderChoices();
              else summarize();
            };
          }
          if(!choices.children.length)add(choices,"p","muted","No locations match this search.");
          summarize();
        }
        selectMatching.onclick=()=>{
          for(const {place,plan} of matching())if(plan.change)selected.add(place.propertyId);
          renderChoices();
        };
        clearMatching.onclick=()=>{
          for(const {place} of matching())selected.delete(place.propertyId);
          renderChoices();
        };
        search.oninput=renderChoices;
        showSelected.onchange=()=>{search.disabled=showSelected.checked;renderChoices();};
        scope.onchange=()=>scope.value==="selected"?renderChoices():refreshPlan();
        refreshPlan();
        stage.onclick=()=>{
          for (const {key,change} of planGarageUnlocks(page,state.pending,scope.value,selected).filter(row=>row.change))
            state.pending.set(key,change);
          dialog.close();
          renderFields();
          refreshApplyButton();
          $(".garage-unlock-all")?.focus();
        };
        dialog.onclose=()=>{dialog.remove();if(unlock.isConnected) unlock.focus();};
        dialog.showModal();
      };
    }
    for (const p of places) {
      if (p.owned !== (state.garageTab===1)) continue;
      const here=page.cars.filter(c=>p.spaces.some(s=>s.id===c.spot));
      if (!matches(p.label,p.areaAlias,p.kind) && !here.some(c=>carMatches(c,p.label))) continue;
      const box=add(body,"section","garage-location");
      const head=add(box,"div","garage-place garage-property-head");
      const identity=add(head,"div","garage-property-identity");
      add(identity,"strong","",p.label);
      const facts=add(identity,"div","garage-property-facts");
      const kind=({garage:"Garage",safehouse:"Safehouse",edition:"Edition",unavailable:"Special"})[p.kind];
      add(facts,"span","muted",[p.area && "Area label",kind].filter(Boolean).join(" · "));
      if(p.areaAlias&&!p.label.toLowerCase().includes(p.areaAlias.toLowerCase()))add(facts,"span","muted",p.areaAlias);
      if (p.nonVanilla) add(facts,"span","garage-property-tag","Non-vanilla");
      add(facts,"span",p.owned?"garage-actual":"",p.owned ? (p.unlockWarning?"Parking record present":"Unlocked") : "Locked");
      if (p.reference) add(facts,"span","muted","Reference layout");
      for (const [outdoor,label] of [[false,"Indoor"],[true,"Outdoor"]]){
        const spaces=p.spaces.filter(s=>s.outdoor===outdoor);
        const occupied=spaces.filter(s=>here.some(c=>c.spot===s.id)).length;
        const free=spaces.filter(s=>s.free && !here.some(c=>c.spot===s.id)).length;
        if (spaces.length) add(facts,"span","",label+" parking records · "+occupied+" occupied · "+free+" empty");
      }
      if (p.estate) add(facts,"span","muted","Estate flag · "+p.estate);
      if (p.unlock) field(head,p.unlock);
      if (p.unlockWarning) add(identity,"small","muted",p.unlockWarning);
      if (p.owned && !p.spaces.length) add(box,"p","muted","No verified spaces");
      for (const s of p.spaces) {
        const cars=here.filter(c=>c.spot===s.id);
        if(cars.some(conflict)){
          add(box,"p","caution",slotText(s)+" · Conflicting records. "+cars.length+" vehicles link to this space. Move, replace, rebuild and remove are unavailable.");
        }
        for (const c of cars) vehicle(box,c,slotText(s),null);
        if (!cars.length) {
          const line=add(box,"div","garage-place muted",slotText(s)+(s.free?" · Empty":" · Reserved"));
          if (s.add) field(line,s.add,p.kind==="garage");
        }
      }
    }
  }
  if (!body.querySelector(".garage-location,.garage-car,.garage-shop-intros")) add(body,"p","muted",query?"No matches in this view.":"No records in this view.");
}

function planCharacterSkills(rows, target, pending) {
  if(!Number.isInteger(target)||target<1||target>99) return [];
  return rows.map(({person,key,field})=>{
    const result={person,key,label:field?.row?.label||"Skill "+key.slice(5)};
    const item=field?.item;
    if(!item||item.readOnly||typeof item.value!=="number"||target>item.maximum)
      return {...result,reason:"No verified edit at this target"};
    if(pending.has(pendingKey(item))) return {...result,reason:"Already has a pending edit"};
    if(item.value>=target) return {...result,reason:"Already "+item.value+" · Kept"};
    return {...result,from:item.value,to:target};
  });
}

function renderCharacter(list) {
  function add(parent, tag, cls = "", text = "") {
    const node = document.createElement(tag);
    node.className = cls;
    if (text) node.textContent = text;
    parent.append(node);
    return node;
  }
  function button(parent, label, fn, title = label) {
    const b = add(parent, "button", "", label);
    b.type = "button";
    b.title = title;
    b.setAttribute("aria-label", title);
    b.addEventListener("click", fn);
    return b;
  }
  const query = ($("#fieldSearch").value || "").trim().toLowerCase();
  const root = add(list, "div", "crew");
  const people = ["Lucia", "Jason"];
  const training = ["muscle", "cardio", "focus"];
  const bars = ["healthmax", "staminamax", "meleestaminamax", "specialabilitymax"];
  const skills = Array.from({length:7}, (_, i) => "skill" + (i + 1));
  const controls = new Map();
  const trainingSessions=state.fields.flatMap(row=>row.values.map(v=>v.trainingMeter).filter(Boolean));
  const trainingPoints=state.fields.flatMap(row=>row.values.map(v=>v.trainingPointControl).filter(Boolean));
  const histories=state.fields.flatMap(row=>row.values.flatMap(v=>v.trainingHistory||[]));
  const stacks=state.fields.flatMap(row=>row.values.map(v=>v.checkingStackControl).filter(Boolean));
  const characterRows=[...state.fields,...[...trainingSessions,...trainingPoints,...histories,...stacks].map(v=>({label:v.recordName,values:[v]}))];
  for (const row of characterRows) for (const item of row.values) {
    if (!item.path || item.readOnly) continue;
    item.recordName=row.label;
    const input = inputFor(item);
    input.min = String(item.minimum);
    input.max = String(item.maximum);
    input.setAttribute("aria-label", item.label + " · " + row.label);
    input.title = "Saved " + item.value + "  /  Range " + input.min + " to " + input.max;
    bindPendingInput(input, item);
    controls.set(item.path, {item, input, row});
  }
  const get = (person, key) => controls.get("/character/" + person.toLowerCase() + "/" + key);
  function set(person, key, value) {
    const field = get(person, key);
    if (!field) return;
    field.input.value = String(value);
    field.input.dispatchEvent(new Event("input"));
  }
  function max(person, keys) {
    for (const k of keys) if (get(person,k)) set(person,k,get(person,k).item.maximum);
  }
  const skillPlan=(owners,target,keys=skills)=>planCharacterSkills(owners.flatMap(person=>keys.map(key=>
    ({person,key,field:get(person,key)}))),target,state.pending);
  function raiseSkills(owners,target,keys=skills) {
    const plan=skillPlan(owners,target,keys).filter(entry=>entry.to!==undefined);
    for (const {person,key,to} of plan) set(person,key,to);
    return plan.length;
  }
  function professional(person) {
    set(person, "profileLevel", 0);
    set(person, "profile", 4);
  }
  function watch(field, fn) {
    field.input.addEventListener("input", fn);
    fn();
  }
  function mark(cell, field, showHint=true) {
    const note = add(cell,"small","crew-change");
    watch(field, () => {
      const changed = state.pending.has(pendingKey(field.item));
      note.hidden = !changed;
      note.textContent = changed ? "Saved " + field.item.value : "";
      cell.dataset.changed = String(changed);
    });
    if(field.item.capacityCopies){
      const detail=add(cell,"small","crew-warning");
      watch(field,()=>{
        const draft=state.pending.get(pendingKey(field.item));
        detail.textContent=draft && !draft.error ? capacitySummary(field.item,draft.value) : field.item.hint;
        detail.hidden=!detail.textContent;
      });
    }else if (showHint && field.item.hint) add(cell,"small","crew-warning",field.item.hint);
  }
  function action(cell, person, key, code, label, enabled) {
    const f = get(person,key);
    (f.item.actionLabels??={})[code]=label;
    const b = button(cell,label,()=>set(person,key,+f.input.value === code ? 0 : code),person+" · "+label);
    b.dataset.reviewPath=f.item.path;
    b.disabled = !enabled;
    watch(f, () => {
      const active = +f.input.value === code;
      b.setAttribute("aria-pressed", String(active));
      b.textContent = active ? "Undo · " + label : label;
    });
  }
  function value(cell, person, key, steps = false) {
    const f = get(person,key);
    if (!f) return add(cell,"small","","Unavailable");
    const {input,item,row} = f;
    const line = add(cell,"div","crew-line");
    if (steps) {
      const buttons = add(line,"div","crew-levels");
      for (let n = 1; n <= item.maximum; n++) {
        const b = button(buttons,String(n),()=>set(person,key,n),person+" · "+row.label+" level "+n);
        if(key==="weight")b.dataset.reviewPath=item.path;
        watch(f, () => {
          b.dataset.filled = String(n <= +input.value);
          b.setAttribute("aria-pressed",String(n === +input.value));
        });
        if (key === "weight" && n > 1 && get(person,"muscle")) {
          const strength = get(person,"muscle");
          watch(strength,()=>{ b.disabled = +strength.input.value === strength.item.maximum; });
        }
      }
      if (key === "muscle") input.addEventListener("input",()=>{
        if (+input.value === item.maximum) set(person,"weight",1);
      });
      if (key !== "weight") line.append(input);
    } else {
      const bar = add(line,"input");
      bar.type = "range";
      bar.min = input.min;
      bar.max = input.max;
      bar.step = item.type === "number" ? "any" : "1";
      bar.setAttribute("aria-label",person+" · "+row.label+" slider");
      bar.addEventListener("input",()=>set(person,key,bar.value));
      watch(f,()=>{
        bar.value = input.value;
        const pct = Math.max(0, Math.min(100, 100*(+input.value-item.minimum)/(item.maximum-item.minimum)));
        bar.setAttribute("style","--pct:"+(pct||0)+"%");
      });
      line.append(input);
    }
    if (key !== "weight") add(line,"small","crew-limit","/ "+item.maximum);
    mark(cell,f);
    return line;
  }
  const tabs = add(root,"div","crew-tabs");
  const sections = [];
  function panel(name) {
    const body = add(root,"section","crew-panel");
    body.dataset.page=name;
    const tab = button(tabs,name,()=>show(name));
    tab.dataset.draftKey="character/panel/"+name;
    sections.push({name,body,tab});
    return body;
  }
  function show(name) {
    state.characterPage = name;
    for (const s of sections) {
      s.body.hidden = s.name !== name;
      s.tab.setAttribute("aria-pressed",String(s.name === name));
    }
    refreshApplyLabel();
    list.scrollTop = 0;
  }
  const core = panel("Vitals & training");
  const talent = panel("Skills");
  add(talent,"p","crew-foot","Experimental attributes · Names are inferred. Higher values may have unwanted effects.");
  const gear = panel("Profile & gear");
  const wallet = panel("Wallet");
  const wallets=add(wallet,"div","wallet-grid");
  const accounts=state.fields.filter(r=>r.values.some(v=>v.accountKind));
  const balances=people.map(person=>({person,caption:person+" · Cash on hand",f:get(person,"cash"),
    saved:state.fields.find(r=>r.label==="Cash on hand")?.values.find(v=>v.label===person)}));
  let accountGrid;
  if(accounts.length){
    add(wallet,"h3","account-heading","Accounts & stored cash");
    accountGrid=add(wallet,"div","account-grid");
    for(const row of accounts)for(const saved of row.values){
      if(saved.accountKind)balances.push({caption:row.label,f:controls.get(saved.path),saved});
    }
  }
  for(const {person,caption,f,saved} of balances){
    const account=saved?.accountKind;
    const box=add(account?accountGrid:wallets,"div","crew-stat wallet-box "+(account?"account-box":person.toLowerCase()));
    add(box,"strong","",caption);
    if(!f){
      if(saved && /^\d+$/.test(saved.value))add(box,"strong","","$"+formattedStat("money",saved.value));
      if(/^-?\d+$/.test(saved?.pocketStat))add(box,"small","","Pocket counter · $"+formattedStat("money",saved.pocketStat));
      add(box,"small","",saved?.hint||"Wallet unavailable");
      continue;
    }
    const line=add(box,"div","wallet-amount");
    add(line,"span","","$");
    line.append(f.input);
    for(const event of ["focus","blur","input"])
      f.input.addEventListener(event,()=>requestAnimationFrame(revealWalletAmount));
    f.input.title="Whole dollars · 12500, 12.500 or 12,500";
    const hint=add(box,"small","",(f.item.emptyWallet?"Empty wallet. Applying a positive amount adds the first cash entry. ":"")+
      "Limit $"+formattedStat("money",f.item.maximum)+" · "+(account?accountEffect(f.item):"Whole dollars only. 12.500 and 12,500 both mean 12500."));
    hint.id="wallet-"+(account||person);
    if(f.item.accountWarning){
      const notice=add(box,"small","crew-warning",f.item.accountWarning);
      notice.id=hint.id+"-warning";
      hint.append(document.createTextNode(" "),notice);
    }
    f.input.dataset.hint=hint.id;
    f.input.setAttribute("aria-describedby",hint.id);
    const summary=add(box,"div","wallet-summary");
    const amount=add(summary,"span","wallet-saved","In save · $"+formattedStat("money",f.item.value));
    const delta=add(amount,"small","wallet-delta");
    const updateCash=value=>{
      set(person||"shared",account||"cash",formattedStat("money",value));
      f.input.focus({preventScroll:true});
    };
    const limit=button(summary,"Max",()=>updateCash(f.item.maximum),account?caption+" · Max":person+" · Set cash to the wallet limit");
    const reset=button(summary,"Reset",()=>updateCash(f.item.value),account?caption+" · Reset":person+" · Reset cash to the saved amount");
    let stackEnabled=false;
    const syncCash=()=>{
      const draft=state.pending.get(pendingKey(f.item));
      reset.disabled=!draft;
      f.input.disabled=stackEnabled||!!f.item.stackRewriteRequired;
      limit.disabled=f.input.disabled||(!draft?.error && String(draft?.value??f.item.value)===String(f.item.maximum));
      box.dataset.changed=String(!!draft);
      delta.hidden=!draft || !!draft.error;
      if(!delta.hidden){
        const change=BigInt(draft.value)-BigInt(f.item.value);
        delta.textContent=(change<0n?"−":"+")+"$"+formattedStat("money",change<0n?-change:change)+" pending";
      }
    };
    watch(f,syncCash);
    f.input.addEventListener("change",syncCash);
    if(account==="savings"){
      const planner=add(box,"section","savings-tier-planner");
      add(planner,"strong","","Savings tier planner");
      const facts=add(planner,"div","savings-tier-facts");
      const savedTier=add(facts,"div"),draftTier=add(facts,"div");
      const title=add(planner,"label","","Choose a balance threshold");title.htmlFor="savings-tier-target";
      const row=add(planner,"div","savings-tier-select");
      const targets=add(row,"select");targets.id="savings-tier-target";targets.setAttribute("aria-label","Savings tier threshold");
      targets.add(new Option("Choose a threshold…",""));
      for(const amount of savingsThresholds(f.item.minimum,f.item.maximum)){
        const tier=savingsTier(amount);
        targets.add(new Option(`Tier ${tier.tier} · $${formattedStat("money",amount)}`,String(amount)));
      }
      const stage=button(row,"Set threshold",()=>{if(targets.value!=="")updateCash(targets.value);},"Set savings tier threshold");
      add(planner,"small","muted","Catalogue base-rate values are reference data. Payout timing and amount require in-game verification.");
      function describe(host,label,amount){
        host.replaceChildren();add(host,"small","muted",label);
        const tier=savingsTier(amount);
        if(!tier){add(host,"strong","","Outside observed bands");return;}
        add(host,"strong","","Tier "+tier.tier+" / 6");
        const range="$"+formattedStat("money",tier.lower)+(tier.lower===tier.upper?"":" – $"+formattedStat("money",tier.upper));
        add(host,"small","",range);
        add(host,"small","muted","Base rate value · "+formattedStat("money",tier.baseRate));
      }
      describe(savedTier,"Saved",f.item.value);
      function syncTier(){
        const draft=state.pending.get(pendingKey(f.item));
        draftTier.hidden=!draft;
        if(draft?.error){draftTier.replaceChildren();add(draftTier,"small","crew-warning","Pending amount is invalid");}
        else if(draft)describe(draftTier,"Pending",draft.value);
        stage.disabled=targets.value===""||(!draft?.error&&String(draft?.value??f.item.value)===targets.value);
      }
      targets.onchange=syncTier;
      watch(f,syncTier);f.input.addEventListener("change",syncTier);
    }
    if(account==="bank"&&f.item.checkingStackInfo){
      const info=f.item.checkingStackInfo;
      const facts=add(box,"small","wallet-stack-facts");
      facts.textContent=(info.tier?info.tier[0].toUpperCase()+info.tier.slice(1)+" tier · ":"")+info.stacks+" extra checking stacks · "+info.extraRows+" additional rows outside stack box";
      if(info.extraRows||info.stuck||info.stacks||info.foreignBoxes){
        add(box,"small","crew-warning","Stored rows may show on the phone without being spendable. Bank boxes total $"+formattedStat("money",info.spendable)+". Other-box amount $"+formattedStat("money",info.stuck)+".");
      }
      const stack=get("shared","bankStacks");
      if(stack){
        const details=add(box,"details","wallet-stack-editor");
        add(details,"summary","", "Checking stack edit");
        const existing=state.pending.has(pendingKey(stack.item));
        details.open=existing||f.item.stackRewriteRequired||state.reviewTarget?.path===stack.item.path;
        add(details,"p","muted","Limit with additional stacks $"+formattedStat("money",stack.item.maximum)+". Each added stack holds up to $85,000; these rows may not be spendable in every game state.");
        if(f.item.stackRewriteRequired)add(details,"p","crew-warning","Changing this balance rearranges checking rows and empties overflow rows outside the stack box. Review the effects before applying.");
        const opt=add(details,"label","wallet-stack-opt");
        const tick=add(opt,"input");tick.type="checkbox";tick.checked=existing;tick.setAttribute("aria-label","Enable checking stack rewrite");
        opt.append("Enable checking stack rewrite");
        const amount=add(details,"div","wallet-amount");add(amount,"span","","$");amount.append(stack.input);
        stack.input.setAttribute("aria-label","Stacked checking amount");
        const status=add(details,"small","wallet-stack-preview");status.setAttribute("aria-live","polite");
        const actions=add(details,"div","wallet-stack-actions");
        const stackMax=button(actions,"Stack limit",()=>set("shared","bankStacks",formattedStat("money",stack.item.maximum)),"Set stacked checking to supported limit");
        const cancel=button(actions,"Reset",()=>{
          state.pending.delete(pendingKey(stack.item));stack.input.value=formattedStat("money",stack.item.value);sync();refreshApplyButton();
        },"Reset stacked checking draft");
        function sync(){
          stackEnabled=tick.checked;const draft=state.pending.get(pendingKey(stack.item));
          tick.disabled=state.pending.has(pendingKey(f.item));
          stack.input.disabled=stackMax.disabled=!stackEnabled;
          cancel.disabled=!draft;syncCash();
          if(draft&&!draft.error){
            const excess=BigInt(draft.value)-BigInt(f.item.maximum);
            const needed=excess>0n?(excess+84999n)/85000n:0n;
            status.textContent="Target $"+formattedStat("money",draft.value)+" · "+needed+" funded extra stack"+(needed===1n?"":"s")+" · Review saved counter effects before applying.";
          }else status.textContent="Choose a target to see the required stack count.";
        }
        tick.onchange=()=>{
          if(!tick.checked){state.pending.delete(pendingKey(stack.item));stack.input.value=formattedStat("money",stack.item.value);}
          sync();refreshApplyButton();
        };
        f.input.addEventListener("input",sync);stack.input.addEventListener("input",sync);sync();
      }
    }
  }
  add(wallet,"p","muted","Edit balances independently. Apply changes saves all pending amounts together.");
  const counters=state.fields.filter(r=>r.values.some(v=>v.walletCounter));
  if(counters.length){
    const details=add(wallet,"details","wallet-counters");
    const edited=counters.some(r=>r.values.some(v=>v.path && state.pending.has(pendingKey(v))));
    details.open=edited || !!query;
    add(details,"summary","","Advanced · Stored cash counters");
    add(details,"p","muted","These counters normally follow balance edits. A manual entry overrides the linked result when you apply. It does not change spendable funds.");
    const grid=add(details,"div","wallet-counter-grid");
    const dollars=n=>"$"+formattedStat("money",n);
    const savedNumber=f=>f && /^\d+$/.test(String(f.item.value)) ? BigInt(f.item.value) : null;
    for(const person of people){
      const box=add(grid,"div","crew-stat wallet-counter-owner "+person.toLowerCase());
      add(box,"strong","",person+" · Stored counters");
      for(const row of counters){
        const item=row.values.find(v=>v.label===person && v.walletCounter);
        if(!item)continue;
        const f=controls.get(item.path);
        const line=add(box,"div","wallet-counter-row");
        add(line,"span","",row.label);
        if(!f){add(line,"small","",item.hint||"Unavailable");continue;}
        const amount=add(line,"div","wallet-amount");
        add(amount,"span","","$");
        amount.append(f.input);
        f.input.title="Stored counter · Whole dollars";
        const saved=add(line,"small","muted","Saved "+dollars(item.value));
        const reset=button(line,"Reset",()=>set(person,item.walletCounter,formattedStat("money",item.value)),
          person+" · Reset "+row.label);
        watch(f,()=>{
          const dirty=state.pending.has(pendingKey(item));
          reset.disabled=!dirty;
          line.dataset.changed=String(dirty);
          saved.textContent="Saved "+dollars(item.value)+(dirty?" · Manual override":"");
        });
      }
      const showSum=(name,keys,kind)=>{
        const values=keys.map(([owner,k])=>savedNumber(get(owner,k)));
        const stored=savedNumber(get(person,kind));
        if(values.includes(null)||stored===null)return;
        const sum=values.reduce((a,b)=>a+b,0n);
        const diff=stored-sum;
        const note=add(box,"div","wallet-derived");
        add(note,"small","muted","Calculated from saved values · "+name);
        add(note,"strong","",dollars(sum));
        add(note,"small",diff?"crew-warning":"muted",diff?
          "Stored counter is "+dollars(diff<0n?-diff:diff)+(diff>0n?" higher":" lower"):"Matches stored counter");
      };
      showSum("Checking + pending",[["shared","bank"],["shared","pending"]],"moneyownednowbank");
      showSum("Pocket + stored checking + stored stash",[[person,"cash"],[person,"moneyownednowbank"],[person,"moneyownednowstash"]],"moneyownednow");
    }
  }
  const vestName = v => ({stored:"Stored",worn:"Worn",can_add:"Owned · Empty",no_vest:"No vest"})[v?.state] || "Unverified";
  const summary = add(core,"div","crew-summary");
  for (const [key,label,description] of [
    ["health","Current health",state.fields.find(r=>r.label==="Health")?.description || "Active character · Above 100 is boosted"],
    ["armour","Armour","Both vests · Visible when worn"],
    ["love","Love",state.fields.find(r=>r.label==="Love")?.description || "Relationship score"]
  ]) {
    const f = get("Shared",key);
    const cell = add(summary,"div","crew-stat "+key);
    const top = add(cell,"div","crew-top");
    add(top,"strong","",label);
    if (!f) {
      const saved = state.fields.find(r=>r.label===label)?.values[0]?.value;
      add(cell,"strong","",String(saved ?? "Unavailable"));
    } else if (key === "armour") {
      const {amount,limit} = f.item;
      if(limit>0)action(top,"Shared",key,1,amount>=limit?"Full":"Fill armour",amount<limit);
      else if(!query)button(top,"Manage vests",()=>{
        show("Profile & gear");
        const target=gear.querySelector(".crew-vest");
        target?.scrollIntoView({block:"center"});
        target?.focus({preventScroll:true});
      });
      add(cell,"strong","crew-amount",limit>0?amount+" / "+limit:"No armour stored");
      add(cell,"small","",people.map(p=>p+" · "+vestName(get(p,"vest")?.item.vest)).join("   /   "));
      continue;
    } else {
      button(top,key==="love"?"Max Love":"Max",()=>max("Shared",[key]),"Max "+label);
      value(cell,"Shared",key);
    }
    add(cell,"small","",description);
  }
  function table(panel,title,actionLabel,run,hint) {
    const t = add(panel,"table","crew-table");
    const header = add(add(t,"thead"),"tr");
    add(header,"th","",title);
    for (const person of people) {
      const cell = add(header,"th",person.toLowerCase());
      const head = add(cell,"div","crew-head");
      const portrait = add(head,"img");
      portrait.src = "/photos/"+(person==="Lucia"?"lucia-caminos":"jason-duval")+".avif";
      portrait.alt = "";
      const identity=add(head,"div","crew-identity");
      add(identity,"strong","",person);
      const detail=add(identity,"small","crew-status");
      const scope=panel===core?training:panel===talent?skills:["profile","profileLevel"];
      const inputs=scope.map(k=>get(person,k)).filter(Boolean);
      const status=()=>{
        if(inputs.length!==scope.length){detail.textContent="Partial records";return;}
        if(inputs.some(f=>state.pending.get(pendingKey(f.item))?.error)){detail.textContent="Check values";return;}
        if(panel===gear){
          const [score,level]=inputs;
          detail.textContent=score.item.presets?.find(x=>x.value===+score.input.value&&x.level===+level.input.value)?.name || "Custom score";
        }else{
          const full=inputs.filter(f=>Number(f.input.value)===f.item.maximum).length;
          detail.textContent=full+" / "+inputs.length+(panel===core?" levels at max":" skills at max");
        }
      };
      for(const field of inputs)field.input.addEventListener("input",status);
      status();
      button(head,actionLabel,()=>run(person),person+" · "+hint);
    }
    return add(t,"tbody");
  }
  function row(body,label,description,render) {
    const tr = add(body,"tr");
    const name = add(tr,"th","",label);
    if (description) add(name,"small","",description);
    for (const person of people) render(add(tr,"td",person.toLowerCase()),person);
  }
  function group(body,title,keys,label) {
    row(body,title,"",(cell,p)=>button(cell,label,()=>max(p,keys),p+" · "+label));
    body.children[body.children.length-1].className="crew-group";
  }
  function canMaxProfile(p) {
    return ["profile","profileLevel"].every(key=>{
      const item=get(p,key)?.item;
      return item && item.value>=item.minimum && item.value<=item.maximum;
    });
  }
  for(const p of people){
    if(canMaxProfile(p))continue;
    const score=get(p,"profile")?.item;
    const reason=score && (score.value<score.minimum || score.value>score.maximum)
      ? "Saved score "+score.value+" is outside "+score.minimum+" to "+score.maximum+"."
      : "Profile data is incomplete or outside the editable range.";
    const message=p+" · "+reason+" Max everything skips the profile. Use Profile & gear for explicit changes.";
    add(core,"p","crew-warning",message);
    add(gear,"p","crew-warning",message);
  }
  const main = table(core,"Attribute","Max everything",p=>{
    max(p,[...training,...bars,"meter"]);
    raiseSkills([p],99);
    if(canMaxProfile(p))professional(p);
  },"Max training, bars, attribute 24 and seven experimental attributes. Set Professional for supported profiles and weight 1. Excludes vest and shared values.");
  group(main,"Training · Experimental",training,"Max training");
  for (const [i,k] of training.entries()) {
    const name=["Strength","Cardio","Focus"][i];
    row(main,name,i===0?"Max strength sets weight to 1.":"",(cell,p)=>value(cell,p,k,true));
    row(main,name+" points",k==="muscle"?"Advanced · observed saves had zero points.":"Configured next-level target",(cell,p)=>{
      const saved=trainingPoints.find(m=>m.label===p&&m.trainingPoints===k);
      const f=get(p,k+"Points"),level=get(p,k);
      if(!f||!level){
        add(cell,"span","",String(saved?.value??"Unavailable"));
        if(saved?.hint)add(cell,"small","",saved.hint);
        return;
      }
      const line=add(cell,"div","crew-line training-points");
      line.append(f.input);
      const guide=add(cell,"small","points-guide");
      const actions=add(line,"div","points-actions");
      const nextTarget=()=>{
        const n=Number(level.input.value);
        return Number.isInteger(n)&&n>=1&&n<level.item.maximum?f.item.requirements[n-1]?.[0]:null;
      };
      const oneShort=button(actions,"One short",()=>{
        const target=nextTarget();
        if(target>0)set(p,k+"Points",target-1);
      },p+" · "+name+" points one short");
      const reset=button(actions,"Reset 0",()=>set(p,k+"Points",0),p+" · "+name+" points reset");
      const dependencies=[level,...(k==="muscle"?[get(p,"weight"),get(p,"repair")].filter(Boolean):[])];
      const resetByLevel=()=>dependencies.some(dep=>{
        const draft=state.pending.get(pendingKey(dep.item));
        return draft&&!draft.error;
      });
      function refresh(){
        const draft=state.pending.get(pendingKey(f.item));
        const automatic=resetByLevel();
        if(!draft)f.input.value=String(automatic?0:f.item.value);
        const target=nextTarget(),value=Number(f.input.value);
        oneShort.disabled=!(target>0)||dependencies.some(dep=>state.pending.get(pendingKey(dep.item))?.error);
        reset.disabled=value===0&&!draft?.error;
        cell.dataset.changed=String(!!draft);
        if(draft?.error||dependencies.some(dep=>state.pending.get(pendingKey(dep.item))?.error)){
          guide.textContent="Check points and level values.";
          return;
        }
        const progress=target>0?value+" / "+target+(value<target?" · "+(target-value)+" short":" · Target reached"):
          +level.input.value===level.item.maximum?"Maximum level · Points stay editable":"Next-level target unavailable";
        const context=draft?"Saved "+f.item.value+" · Manual override":
          automatic?"Saved "+f.item.value+" · Resets to 0":"";
        guide.textContent=[progress,context].filter(Boolean).join(" · ");
      }
      function syncBaseline(){
        f.input.dataset.expectedDisplay=String(resetByLevel()?0:f.item.value);
        const draft=state.pending.get(pendingKey(f.item));
        if(draft&&!draft.error&&String(draft.value)===f.input.dataset.expectedDisplay){
          state.pending.delete(pendingKey(f.item));
          refreshApplyButton();
        }
        refresh();
      }
      watch(f,refresh);
      dependencies.forEach(dep=>watch(dep,syncBaseline));
      if(k==="muscle")add(cell,"small","crew-warning","Effects of changing Strength points are unverified in-game.");
    });
    if(!trainingSessions.some(m=>m.trainingSession===k))continue;
    row(main,name+" sessions","Toward next level",(cell,p)=>{
      const saved=trainingSessions.find(m=>m.label===p && m.trainingSession===k);
      const f=get(p,k+"Sessions"),level=get(p,k);
      if(!f || !level){
        add(cell,"span","",String(saved?.value??"Unavailable"));
        if(saved?.hint)add(cell,"small","",saved.hint);
        return;
      }
      const line=add(cell,"div","crew-line sessions");
      const steps=add(line,"div","crew-levels");
      const buttons=[0,1,2].map(n=>button(steps,String(n),()=>set(p,k+"Sessions",n),p+" · "+name+" sessions "+n));
      line.append(f.input);
      const guide=add(cell,"small","session-guide");
      function refresh(){
        const draft=state.pending.get(pendingKey(f.item));
        const change=state.pending.get(pendingKey(level.item));
        const changed=change && !change.error;
        const reset=changed&&!draft;
        if(!draft)f.input.value=String(reset?0:f.item.value);
        const display=reset?0:Number(f.input.value);
        for(const [n,b] of buttons.entries())b.setAttribute("aria-pressed",String(n===display));
        cell.dataset.changed=String(!!draft);
        guide.textContent=draft?"Saved "+f.item.value+" · Manual override":reset?"Saved "+f.item.value+" · Resets to 0 on level change":
          +level.input.value===level.item.maximum?"Max level · No further level to earn":"Sessions toward the next level";
      }
      watch(f,refresh);
      watch(level,()=>{
        const change=state.pending.get(pendingKey(level.item));
        f.input.dataset.expectedDisplay=String(change&&!change.error?0:f.item.value);
        const pending=state.pending.get(pendingKey(f.item));
        if(pending&&!pending.error&&String(pending.value)===f.input.dataset.expectedDisplay){
          state.pending.delete(pendingKey(f.item));
          refreshApplyButton();
        }
        refresh();
      });
    });
  }
  row(main,"Weight","Level 1 is lightest.",(cell,p)=>{
    value(cell,p,"weight",true);
    const f=get(p,"repair");
    if (f?.item.available){
      action(cell,p,"repair",1,"Repair body",true);
      if(f.item.hint)add(cell,"small","crew-warning",f.item.hint);
    }
    else add(cell,"small","",f?.item.known?"Saved body values agree":"Body check unavailable");
    const strength=get(p,"muscle"),weight=get(p,"weight"),appearance=weight?.item.appearancePreview;
    if(!strength||!weight||!appearance)return;
    const preview=add(cell,"div","appearance-preview");
    const title=add(preview,"small","appearance-title");
    const muscle=add(preview,"span","appearance-value");
    const fat=add(preview,"span","appearance-value");
    function updateAppearance(){
      const dependencies=[strength,weight,f].filter(Boolean);
      const drafts=dependencies.map(dep=>state.pending.get(pendingKey(dep.item)));
      const changed=drafts.some(d=>d&&!d.error);
      if(drafts.some(d=>d?.error)||drafts[2]&&(drafts[0]||drafts[1])){
        title.textContent="Check body changes";muscle.textContent=fat.textContent="";return;
      }
      let level=drafts[2]?f.item.expected.pick:Number(strength.input.value)-1;
      let weightLevel=Number(weight.input.value)-1;
      if(level===strength.item.maximum-1)weightLevel=0;
      const m=changed?appearance.muscle[level]:appearance.saved.muscle;
      const w=changed?appearance.weight[weightLevel]:appearance.saved.weight;
      title.textContent=changed?"Appearance after Apply":"Saved appearance";
      muscle.textContent="Muscle · "+(m??"Unavailable");
      fat.textContent="Weight · "+(w??"Unavailable");
    }
    [strength,weight,f].filter(Boolean).forEach(dep=>watch(dep,updateAppearance));
  });
  for(const key of [...training,"weight"]){
    const fields=histories.filter(h=>h.trainingAttribute===key);
    if(!fields.length)continue;
    const name=({muscle:"Strength",cardio:"Cardio",focus:"Focus",weight:"Weight"})[key];
    row(main,name+" history",key==="muscle"?"Independent of level changes.":"Level changes update these counts. Manual edits override them.",(cell,person)=>{
      const pair=add(cell,"div","crew-history");
      const level=get(person,key);
      const counters=["LevelUps","LevelDowns"].map((suffix,i)=>{
        const field=get(person,key+suffix);
        const box=add(pair,"label","",i?"Level downs":"Level ups");
        if(!field){add(box,"small","","Unavailable");return;}
        box.append(field.input);
        mark(box,field,false);
        return field;
      });
      if(!level||!counters.every(Boolean)||!counters[0].item.linkedLevel)return;
      const status=add(cell,"small","history-status");
      const reset=button(cell,"Use automatic counts",()=>{
        for(const f of counters){
          f.input.value=String(f.item.value);
          f.input.dispatchEvent(new Event("input",{bubbles:true}));
        }
      },person+" · "+name+" · Use automatic counts");
      reset.className="history-reset";
      function update(){
        const drafts=counters.map(f=>state.pending.get(pendingKey(f.item)));
        const target=state.pending.get(pendingKey(level.item));
        reset.hidden=!drafts.some(Boolean);
        if(drafts.some(d=>d?.error)||target?.error){
          status.textContent="Check the highlighted values";
          return;
        }
        const desired=Number(target?.value??level.item.value)-1;
        let [up,down]=counters.map(f=>Number(f.item.value));
        if(target){
          if(up-down<desired)up=desired+down;
          else if(up-down>desired)down=up-desired;
        }
        up=Number(drafts[0]?.value??up);
        down=Number(drafts[1]?.value??down);
        const matches=up-down===desired;
        status.classList.toggle("crew-warning",!matches);
        status.textContent=!matches?"Counts differ from level "+(desired+1):
          target?"After Apply · "+up+" up / "+down+" down":"Matches level "+(desired+1);
      }
      for(const field of [...counters,level])watch(field,update);
    });
  }
  group(main,"Capacity",bars,"Max bars");
  for (const [i,k] of bars.entries()) row(main,["Health bar","Stamina bar","Melee bar","Focus bar"][i],
    i===0?"Changing bar length leaves current health unchanged.":"",(cell,p)=>value(cell,p,k));
  row(main,"Attribute 24","Possibly health regeneration. Effect unconfirmed.",(cell,p)=>{
    const line=value(cell,p,"meter");
    if (get(p,"meter")) button(line,"Max",()=>max(p,["meter"]),p+" · Max attribute 24");
  });
  add(core,"p","crew-foot","Max everything also raises seven experimental attributes and sets Professional for supported profiles. Higher values may have unwanted effects. Shared values and vests stay separate.");
  const linked=[...training,"weight",...bars].filter(key=>people.some(p=>get(p,key)?.item.linkedStats?.length));
  if(linked.length){
    const details=add(core,"details","crew-links");
    add(details,"summary","","Saved training and bar details");
    add(details,"p","muted","Read-only values for each character in the working copy. Levels start at 1. Edit the controls above to update linked records.");
    for(const key of linked){
      const line=add(details,"div","crew-link-row");
      add(line,"strong","",people.map(p=>get(p,key)?.row.label).find(Boolean));
      for(const person of people){
        const cell=add(line,"div",person.toLowerCase());
        add(cell,"strong","",person);
        const item=get(person,key)?.item;
        if(!item?.linkedStats?.length){add(cell,"small","","Unavailable");continue;}
        for(const stat of item.linkedStats)add(cell,"small","",stat.label+" · "+stat.saved);
      }
    }
  }
  const skillBulk=add(talent,"div","crew-skill-tools");
  const bulkSkills=button(skillBulk,"Auto Set skills",()=>{
    const revision=state.revision;
    const dialog=add(document.body,"dialog","crew-skill-dialog");
    dialog.setAttribute("aria-label","Auto Set skills");
    add(dialog,"h2","","Auto Set skills");
    add(dialog,"p","muted","Names are inferred. Higher values may have unwanted effects. Existing higher values and pending edits are kept.");
    const settings=add(dialog,"div","crew-skill-settings");
    const owners=add(add(settings,"label","","Character "),"select");
    for(const choice of ["Both characters",...people]) add(owners,"option","",choice).value=choice;
    const target=add(add(settings,"label","","Raise skills to "),"input");
    target.type="number";
    target.min="1";
    target.max="99";
    target.step="1";
    target.value="99";
    const choices=add(dialog,"fieldset","crew-skill-choices");
    add(choices,"legend","","Skills to raise");
    function skillCheck(parent,caption,className){
      const label=add(parent,"label",className);
      const tick=add(label,"input");
      tick.type="checkbox";
      tick.checked=true;
      add(label,"span","",caption);
      return tick;
    }
    const all=skillCheck(choices,"All skills","crew-skill-option crew-skill-all");
    const options=add(choices,"div","crew-skill-options");
    const ticks=skills.map((key,i)=>{
      const label=people.map(person=>get(person,key)?.row.label).find(Boolean)||"Skill "+(i+1);
      const tick=skillCheck(options,label,"crew-skill-option");
      tick.value=key;
      tick.onchange=draw;
      return tick;
    });
    const selectedKeys=()=>ticks.filter(tick=>tick.checked).map(tick=>tick.value);
    all.onchange=()=>{
      for(const tick of ticks)tick.checked=all.checked;
      draw();
    };
    const listed=add(dialog,"ul","crew-skill-preview");
    const count=add(dialog,"p","crew-skill-count");
    count.setAttribute("aria-live","polite");
    const actions=add(dialog,"div","crew-skill-actions");
    button(actions,"Cancel",()=>dialog.close());
    const stage=button(actions,"Add to changes",()=>{
      if(state.revision!==revision||state.applying||state.historyBusy){
        count.textContent="The working save changed. Close this review and open it again.";
        return;
      }
      if(raiseSkills(selectedOwners(),Number(target.value),selectedKeys())) dialog.close();
      else draw();
    });
    const selectedOwners=()=>owners.value==="Both characters"?people:[owners.value];
    function draw(){
      const desired=Number(target.value);
      const valid=Number.isInteger(desired)&&desired>=1&&desired<=99;
      const keys=selectedKeys();
      all.checked=keys.length===skills.length;
      all.indeterminate=keys.length>0&&!all.checked;
      const plan=valid?skillPlan(selectedOwners(),desired,keys):[];
      const ready=plan.filter(entry=>entry.to!==undefined).length;
      count.textContent=!valid ? "Choose a whole number from 1 to 99." :
        !keys.length ? "Choose at least one skill." : ready+" to raise · "+(plan.length-ready)+" kept";
      stage.disabled=!ready;
      listed.replaceChildren();
      for(const row of plan) add(listed,"li",row.reason?"muted":"",row.person+" · "+row.label+" — "+
        (row.reason||row.from+" → "+row.to));
    }
    for(const [caption,n] of [["Raise to 60",60],["Max 99",99]]) button(settings,caption,()=>{
      target.value=String(n);
      draw();
    });
    owners.onchange=target.oninput=draw;
    dialog.onclose=()=>{dialog.remove();if(bulkSkills.isConnected)bulkSkills.focus();};
    draw();
    dialog.showModal();
  });
  bulkSkills.setAttribute("aria-haspopup","dialog");
  const skillRows = table(talent,"Skill","Max skills",p=>raiseSkills([p],99),"Max all seven skills");
  row(skillRows,"Raise together","Only raises lower values.",(cell,p)=>{
    const line=add(cell,"div","crew-line");
    const target=add(line,"input"); target.value="99";
    target.setAttribute("aria-label",p+" · Raise skills to");
    function raise(n) {
      if (!Number.isInteger(n)||n<1||n>99) return toast("Choose a skill level from 1 to 99",true);
      target.value=String(n);
      raiseSkills([p],n);
    }
    button(line,"Raise",()=>raise(+target.value));
    for (const n of [60,99]) button(line,String(n),()=>raise(n));
  });
  for (const [i,k] of skills.entries()) {
    const name=people.map(person=>get(person,k)?.row.label).find(Boolean);
    row(skillRows,name||"Skill "+(i+1),"",(cell,p)=>value(cell,p,k));
  }
  add(talent,"p","crew-foot","Names are inferred from the attribute order. Skill 5 is separate from training Strength.");
  const profiles=table(gear,"Criminal profile","Professional",professional,"Professional");
  row(profiles,"Preset","Professional sets +4 and clears breaking points.",(cell,p)=>{
    const score=get(p,"profile"), level=get(p,"profileLevel");
    if (!score || !level) return add(cell,"small","","Unavailable");
    const select=add(cell,"select");
    select.setAttribute("aria-label",p+" · Profile preset");
    add(select,"option","","Custom score").value="";
    for (const preset of score.item.presets) add(select,"option","",preset.name).value=preset.key;
    select.addEventListener("change",()=>{
      const preset=score.item.presets.find(x=>x.key===select.value);
      if (preset) {set(p,"profile",preset.value);set(p,"profileLevel",preset.level);}
    });
    const sync=()=>{select.value=score.item.presets.find(x=>x.value===+score.input.value&&x.level===+level.input.value)?.key||"";};
    watch(score,sync); watch(level,sync);
  });
  row(profiles,"Custom score","",(cell,p)=>value(cell,p,"profile"));
  row(profiles,"Breaking points","Experimental",(cell,p)=>value(cell,p,"profileLevel"));
  row(profiles,"Vest","Wearing a vest changes the saved outfit. Removing it takes it out of inventory.",(cell,p)=>{
    const vest=get(p,"vest")?.item.vest;
    if (!vest) return add(cell,"small","","Unavailable");
    cell.parentElement.classList.add("crew-vest");
    cell.parentElement.tabIndex=-1;
    add(cell,"strong","",vestName(vest)+(vest.max>0?" · "+(vest.armour??"–")+" / "+vest.max:""));
    const actions=add(cell,"div","crew-line");
    if (vest.state==="can_add") action(actions,p,"vest",3,"Fill vest",true);
    action(actions,p,"vest",1,"Wear vest",vest.canWear);
    action(actions,p,"vest",2,"Remove vest",vest.canRemove);
    add(cell,"small","crew-warning","Wearing a vest is experimental.");
  });
  row(profiles,"Vest colours","Give a first vest, or recolour an exact saved vest. Worn looks follow the associated wardrobe row.",(cell,p)=>{
    const data=get(p,"vest")?.item.vestColours;
    if(!data||data.problem)return add(cell,"small","crew-warning",data?.problem||"Vest colour records unavailable.");
    const who=p.toLowerCase(),panel=add(cell,"div","vest-colours");
    const swatches={"Black":"#26292c","Earthy Green":"#616743","Brown":"#795739","Brown Camo":"repeating-linear-gradient(45deg,#795739 0 7px,#393324 7px 12px,#ad9770 12px 19px)"};
    const field=(path,label)=>({mode:"vest_colour",section:"9653b39d",path:`/vest_colour/${who}/${path}`,expected:data.expected,recordName:p,label});
    function stage(item,val,description){
      const key=pendingKey(item);
      if(val===undefined)state.pending.delete(key);else state.pending.set(key,{item,value:val,expected:item.expected,description,origin:{area:"character",tab:state.selectedSubnav,page:"Profile & gear"}});
      refreshApplyButton();
    }
    function picker(parent,item,options,first=false,current=null){
      const draft=()=>state.pending.get(pendingKey(item))?.value;
      const select=add(parent,"select");select.setAttribute("aria-label",p+" · "+item.label);select.dataset.mode=item.mode;select.dataset.path=item.path;
      select.add(new Option(first?"Choose a vest colour":"Keep saved colour",""));
      for(const opt of options)select.add(new Option(opt.name,opt.id));
      const sample=add(parent,"span","vest-swatch");sample.setAttribute("aria-hidden","true");sample.title="Approximate colour swatch";
      let wear;
      if(first){const wrap=add(parent,"label","vest-wear");wear=add(wrap,"input");wear.type="checkbox";wear.setAttribute("aria-label",p+" · Wear first vest");wrap.append("Wear now (experimental)");}
      const buttons=add(parent,"div","crew-line");
      const give=button(buttons,first?"Stage first vest":"Stage colour",()=>{
        const opt=options.find(o=>o.id===select.value);if(!opt)return;
        stage(item,first?{colour:opt.id,wear:wear.checked}:opt.id,`${item.label} · ${opt.name}${first?` · ${wear.checked?"Wear":"Store"} with 150 armour`:""}`);sync();
      },p+" · "+(first?"Stage first vest":`Stage ${item.label}`));
      const clear=button(buttons,"Discard",()=>{stage(item,undefined);select.value="";if(wear)wear.checked=false;sync();},p+" · Discard "+item.label);
      const status=add(parent,"small","muted");status.setAttribute("aria-live","polite");
      const existing=draft();select.value=first?existing?.colour||"":existing||"";if(wear)wear.checked=!!existing?.wear;
      function sync(){const opt=options.find(o=>o.id===select.value);const name=opt?.name||current;sample.hidden=!name;sample.style.background=swatches[name]||"transparent";give.disabled=!opt;clear.disabled=draft()===undefined;const saved=draft();status.textContent=saved?"Pending · "+(options.find(o=>o.id===(first?saved.colour:saved))?.name||""):"";}
      select.onchange=sync;sync();
    }
    if(data.first){
      const first=add(panel,"div","vest-colour-card");add(first,"strong","","First body armour · 150");
      picker(first,field("first","First vest colour"),data.options,true);
    }else if(!data.rows.length)add(panel,"small","muted","No verified first vest or stored vest record.");
    for(const row of data.rows){
      const card=add(panel,"div","vest-colour-card");
      add(card,"strong","",row.location+" · "+row.name);
      add(card,"small","muted",`${row.equipped?"Worn":"Stored"} · ${row.looks} linked looks`);
      if(row.options.length)picker(card,field("recolour/"+row.index,row.location+" colour"),row.options,false,row.name);
      else add(card,"small","crew-warning","No verified replacement for this row.");
    }
  });
  row(profiles,"Stored vest armour","Saved amount for each vest.",(cell,p)=>{
    if(!get(p,"vestArmour")){
      const saved=state.fields.find(r=>r.label==="Stored vest armour")?.values.find(v=>v.label===p);
      add(cell,"small","muted",saved?.hint||"No verified armour record.");
      return;
    }
    const line=value(cell,p,"vestArmour");
    button(line,"Fill",()=>max(p,["vestArmour"]),p+" · Fill stored vest armour");
  });
  if (!query) {
    const target=state.reviewTarget;
    markPendingTabs();
    const match=["character","vest_colour"].includes(target?.mode) && target.request===fieldRequest && target.session===state.session
      ? sections.find(s=>Array.from(s.body.querySelectorAll("[data-path],[data-review-path]"))
        .some(el=>el.dataset.path===target.path || el.dataset.reviewPath===target.path))
      : null;
    show(match?.name || state.characterPage || sections[0].name);
  }
  else {
    tabs.hidden=true;
    let visible=0;
    for (const s of sections) {
      const all=(s.name+" Lucia Jason").toLowerCase().includes(query);
      for (const el of s.body.querySelectorAll(".crew-stat,tbody tr")) {
        el.hidden=!all && !el.textContent.toLowerCase().includes(query);
        if (!el.hidden) visible++;
      }
      s.body.hidden=!s.body.querySelector(".crew-stat:not([hidden]),tbody tr:not([hidden])");
      const t=s.body.querySelector("table");
      if(t)t.hidden=!t.querySelector("tbody tr:not([hidden])");
    }
    if (!visible) add(list,"p","muted","No matching character controls.");
  }
  $("#fieldTotal").textContent=state.fields.length+" records";
}

initializeEditor();

// Progression review shares the normal pending queue and Apply changes.
function progressionButton(list){
  const button=document.createElement("button");
  button.type="button"; button.className="secondary progression-open";
  button.textContent=({"challenges":"Profile & action awards",cheats:"Review cheat requirements",
    collections:"Explore collection groups","story-recap":"Compare story branches"})[state.selectedDomain];
  button.onclick=()=>openProgression(button);
  list.append(button);
}

async function openProgression(opener,mission=""){
  const revision=state.revision,session=state.session,domain=state.selectedDomain;
  const tabs={profile:"Profile awards",action:"Action awards",cheats:"Cheats",counters:"Auto-set counters",collections:"Collections",named:"Shop unlocks",linkedShop:"Linked shop offers",advancedReward:"Advanced reward flags",unlocks:"Unlocks",saved:"Advanced states",story:"Story"};
  let active=({challenges:"profile",cheats:"cheats",collections:"collections","story-recap":"story"})[domain];
  const add=(parent,tag,text="",cls="")=>{
    const el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el;
  };
  const dialog=add(document.body,"dialog","","progression");
  dialog.setAttribute("aria-label","Progression review");
  const head=add(dialog,"header");
  add(head,"h2","Progression review");
  const close=add(head,"button","Close","secondary");
  close.onclick=()=>dialog.close();
  const valid=()=>dialog.open&&state.revision===revision&&state.session===session;
  dialog.onclose=()=>{dialog.remove();opener.focus();};
  const loading=add(dialog,"p","Comparing catalogue records with this save…");
  dialog.showModal();
  try{
    const report=await api("/api/progression");
    if(!valid()||report.revision!==revision)throw Error("Save changed. Reopen this review.");
    loading.remove();
    const nav=add(dialog,"nav"),help=add(dialog,"p","","muted");
    const filters=add(dialog,"div","","pg-filters");
    const search=add(filters,"input");search.type="search";search.placeholder="Filter by name or requirement";
    search.setAttribute("aria-label","Filter progression");
    const status=add(filters,"select");status.setAttribute("aria-label","Progress filter");
    const count=add(filters,"strong");count.setAttribute("aria-live","polite");
    const linked=add(dialog,"label","","pg-linked");
    const linkCheck=add(linked,"input");linkCheck.type="checkbox";
    linkCheck.setAttribute("aria-label","Include linked menu unlocks");
    add(linked,"span","Include linked menu unlocks");
    const linkCount=add(linked,"small","", "muted");
    const area=add(dialog,"div","","pg-rows");
    const review=add(dialog,"details","","pg-review");
    const selection=add(review,"summary");
    const breakdown=add(review,"ul");
    const footer=add(dialog,"footer");
    const select=add(footer,"button","Select visible","secondary");
    const lockVisible=add(footer,"button","Lock visible","secondary");
    const clear=add(footer,"button","Clear selection","secondary");
    const stage=add(footer,"button","Add to changes","primary");
    const picks=new Map();
    const suppressedLinks=new Set();
    const pretty=s=>s.replace(/^collectiblecards(.+)set$/,"Cards · $1").replace(/^photoopsexcons/,"Photos · ")
      .replace(/_/g," ").replace(/\b\w/g,c=>c.toUpperCase());
    const fmt=v=>v==null?"—":typeof v==="number"?v.toLocaleString("en-US"):v;
    const mark=v=>v==null?"Unknown":v?"Complete":"Incomplete";
    const mappings={streetartaholtrash:"Ahol street art",basketballcollectible:"Basketball hoops",
      watchesunique:"Unique watches",destructiblepinkflamingos:"Pink flamingos",vehiclemod:"Vehicle modifications",vehiclespec:"Vehicle specifications",vehiclepreset:"Vehicle presets",
      weapondeco:"Weapon finishes",weaponmod:"Weapon modifications",weaponspec:"Weapon specifications",weaponkit:"Weapon kits",
      hatsunique:"Unique hats",masksunique:"Unique masks",glassesunique:"Unique glasses",uniquetattoos:"Unique tattoos",
      vehiclesambient:"Ambient vehicles",divespotnorth:"Dive spots · North",divespotwest:"Dive spots · West",
      kentoncharterdivespot:"Kenton charter dive spots",musicmixlocationshaitian:"Music mix · Haitian",
      musicmixlocationsthevaultradio:"Music mix · The Vault Radio",golddoubloons:"Gold doubloons",
      wymanprojectvehicles:"Wyman project vehicles",wymanmambaparts:"Wyman · Mamba parts",wymanriataparts:"Wyman · Riata parts",
      wymantransgressorparts:"Wyman · Transgressor parts",wymankitcarparts:"Wyman · Kit car parts",
      photoopsexconsunderwaterdiscoveries:"Underwater discoveries",photoopsexconscuriosities:"WAiNK · Curiosities",
      photoopsexconslandmarks:"WAiNK · Landmarks",photoopsexconssculptures:"WAiNK · Sculptures",
      photoopspuzzumpsu:"No Flusher tags",photoopspuzzbp:"Peewees billboards",photoopspuzzsap:"1010 murals",
      garment:"Clothing",uniquelooksjason:"Jason · Unique looks",
      cosmetic:"Cosmetics",groom:"Hair styles",groomset:"Hair and beard sets",
      uniquelookslucia:"Lucia · Unique looks",librarybooks:"Library books",ambientreadables:"World reading material"};
    const title=r=>mappings[r.name]||pretty(r.name.replace(/^shipwreck00/,"Shipwreck ").replace(/^photoopspuzz/,"Photo puzzle · "));
    const branchLabels={
      ft_up_mmrent_manager_initial:"Initial meeting with the manager",
      ft_up_mmrent_manager_late_no_cops:"Late payment · No police",
      ft_up_mmrent_manager_late_cops:"Late payment · Police involved",
      ft_up_mmrent_janitor:"Janitor",ft_up_mmrent_manager_confronted:"Manager confronted",
      bil_pick_night_time_start:"Nighttime start",mtl_mont_autolaunch:"Automatic start",
      mtl_mont_normal:"Normal start",bil_motel_autolaunch:"Automatic start",
      clb_video_jason:"Jason video",clb_video_lucia:"Lucia video",air_final_data_hack_failed:"Data hack failed"
    };
    const counters=new Map();
    for(const r of report.cheats.filter(r=>r.counterField)){
      const key=pendingKey(r.counterField);
      if(!counters.has(key))counters.set(key,{...r,names:[],targets:[],conditions:[]});
      const c=counters.get(key);
      c.names.push(r.name);c.targets.push(r.threshold);c.conditions.push(r.condition);
      c.threshold=Math.max(c.threshold,r.threshold);
    }
    const sections={
      profile:["Local profile records only. Completing an award changes the save and does not grant a platform trophy.",
        ["Award","Saved status","Stored progress"],report.awards.filter(r=>r.kind==="profile").map(r=>({
          cells:[r.name,mark(r.done),r.scores.join(" · ")||"—"],state:mark(r.done),
          item:r.done===false?{section:"3000010d",mode:"profile_award",path:"/profile_award/"+r.id,value:false}:null}))],
      action:["Edit stored progress where the save contains a single numeric score. Completion, linked rewards and gameplay counters stay unchanged.",
        ["Action","Saved status","Stored progress","New value","Reward link"],report.awards.filter(r=>r.kind==="action").map(r=>({
          cells:[r.name,mark(r.done),r.scores.join(" · ")||"—",r.field?"":"—",r.rewardLinked?"Linked":"—"],state:mark(r.done),item:r.field,proposed:r.field?.value}))],
      cheats:["Check to unlock and uncheck to lock. Bulk actions affect only the filtered list. Tracker history and gameplay counters stay independent.",
        ["Cheat and requirement","Target","Score","Counter","Tracker","Saved menu"],report.cheats.map(r=>({
          cells:[r.name,fmt(r.threshold),fmt(r.savedScore),fmt(r.counter),mark(r.trackerDone),r.unlocked?"Unlocked":"Locked"],
          note:r.condition,state:r.unlocked?"Unlocked":r.trackerDone?"Completed but locked":r.eligible?"Target met":"Locked",
          item:r.control,cheat:true,cheatTab:r.tab}))],
      counters:["Select gameplay counters to set. Adjust the suggestions before applying. Stored tracker scores stay separate. Shared counters use the highest target. Times use milliseconds. Only directly linked counters are listed.",
        ["Requirement","Saved","Target","New value"],[...counters.values()].map(r=>({
          cells:[r.names.join(" / "),fmt(r.counter),r.targets.map(fmt).join(" / "),""],note:r.conditions.join(" · "),state:BigInt(r.counter)<BigInt(r.threshold)?"Below target":"Target reached",
          item:{...r.counterField,label:r.names.join(" / ")+" · Gameplay counter"},proposed:String(BigInt(r.counter)>BigInt(r.threshold)?r.counter:r.threshold)}))],
      collections:["Found includes returned items. Matched counts unique save records. Review individual records or a card team.",
        ["Collection","Found","Matched","Definitions"],report.collectionGroups.map(r=>({cells:[title(r),r.present?r.found:"—",r.present,r.total],cards:r.cards,records:r.records,state:r.cards.length?"Card teams":"Other collections"}))],
      unlocks:["Grouped by item family. A saved record can still be locked. Award and price links describe the game catalogue.",
        ["Family","Saved records","Definitions","Award links","Price links"],report.unlockGroups.map(r=>({cells:[title(r),r.present,r.total,r.awardCount,r.priceCount]}))],
      named:["Make the selected catalogue entries visible, unlocked and purchasable. This changes their saved shop availability flags. Inventory, fitted parts, appearance and award history stay separate.",
        ["Item","Category","Saved availability","State preview"],(report.namedUnlocks||[]).map(r=>({
          cells:[r.label,title({name:r.family}),r.value===r.target?"Available":(r.value&14)?"Partial":"Locked",
            r.value===r.target?"Kept":`${r.value} → ${r.target}`],note:r.detail,state:r.family,
          item:r.value===r.target?null:{section:r.section,path:r.path,label:r.label+" · "+r.detail,type:"integer",value:r.value,target:r.target,mode:"catalog_unlock"},
          proposed:r.value===r.target?null:String(r.target)}))],
      linkedShop:["Select individual offers or use the group filter to unlock all matching missing offers. The Elegy preset changes visibility only. Ownership, discovery, equipped parts and award history remain separate.",
        ["Offer","Reward group","Saved availability","State preview"],(report.linkedShopOffers||[]).map(r=>({
          cells:[r.label,r.group,r.state,r.value==null?"—":r.value===r.target?"Kept":`${r.value} → ${r.target}`],note:r.detail,state:r.group,
          item:r.control?{...r.control,label:r.group+" · "+r.label+" · "+r.detail,type:"integer",mode:"catalog_unlock",visibilityOnly:r.visibilityOnly}:null,proposed:r.control?String(r.target):null}))],
      advancedReward:["Change the saved reward flags only. In-game consequences are unverified. Select the Kenton charter separately; bulk selection excludes this story flow flag.",
        ["Reward flag","Saved availability","State preview"],(report.advancedRewardFlags||[]).map(r=>({
          cells:[r.label,r.state,r.value==null?"—":r.value===r.target?"Kept":`${r.value} → ${r.target}`],note:r.detail,state:r.state,individualOnly:r.individualOnly,
          item:r.control?{...r.control,label:r.label,type:"integer",mode:"catalog_unlock",visibilityOnly:r.visibilityOnly,advancedReward:true}:null,proposed:r.control?String(r.target):null}))],
      saved:["Advanced · These numbers combine several flags. Use a known state for the same item. A value of 1 does not mean unlocked for every family. Edit these separately from other changes.",
        ["Saved item","Family","State","New state","Catalogue links"],report.savedUnlocks.map(r=>({
          cells:[pretty(r.name),title({name:r.family}),r.value,"",[r.award?"Award":"",r.price?"Price":""].filter(Boolean).join(" · ")||"—"],
          state:r.family,item:{section:r.section,path:r.path,label:pretty(r.name),type:"integer",value:r.value,maximum:255,packed:true,mode:"catalog_state"},
          proposed:String(r.value)}))],
      story:["A completion record belongs to the individual entry. Shared statistics can link related events without establishing a choice or prerequisite.",
        ["Mission","Chapter","Evidence","Completion record","Type"],report.branches.map(r=>({
          cells:[r.title,pretty(r.chapter.replace(/-/g," ")),pretty(r.evidence),r.completed==null?"Unknown":r.completed?"Present":"Absent",r.kind?pretty(r.kind):"—"],
          note:branchLabels[r.name]||(r.name?pretty(r.name):"Unnamed entry"),
          replayDescription:r.replayDescription,
          state:r.completed==null?"Unknown":r.completed?"Present":"Absent"}))]
    };
    const cheatRows=sections.cheats[2];
    function setCheatDesired(row,wanted){
      const key=pendingKey(row.item);
      if(state.pending.has(key))return;
      if(wanted) suppressedLinks.delete(key);
      else suppressedLinks.add(key);
      if(wanted===row.item.value)picks.delete(key);
      else picks.set(key,{...row,wanted});
    }
    function cheatDesired(row, selected){
      const key=pendingKey(row.item);
      return state.pending.get(key)?.value??selected.get(key)?.wanted??row.item.value;
    }
    let visible=[],busy=false;
    function openCollectionRecords(row, opener){
      if(picks.size){help.textContent="Stage or clear your other selections before reviewing records.";return;}
      const panel=add(document.body,"dialog","","progression pg-collection-records");
      panel.setAttribute("aria-label","Review collection records");
      const heading=add(panel,"header");
      add(heading,"h2",row.cells[0]);
      const back=add(heading,"button","Back","secondary");
      back.onclick=()=>panel.close();
      panel.onclose=()=>{panel.remove();opener.focus();};
      add(panel,"p","Select missing records to mark them found. Existing pickups and returned items keep their history.","muted");
      const filters=add(panel,"div","","pg-filters");
      const search=add(filters,"input");
      search.type="search";
      search.placeholder="Filter records";
      search.setAttribute("aria-label","Filter records");
      const summary=add(filters,"strong");
      summary.setAttribute("aria-live","polite");
      const records=add(panel,"div","","pg-rows");
      const footer=add(panel,"footer");
      const selectMissing=add(footer,"button","Select missing","secondary");
      const clear=add(footer,"button","Clear selection","secondary");
      const stage=add(footer,"button","Add to changes (0)","primary");
      const warning=add(panel,"p","","muted");
      warning.setAttribute("role","status");
      const chosen=new Set();
      const entries=[...row.records].sort((a,b)=>a.label.localeCompare(b.label,undefined,{numeric:true}));
      for(const route of new Map(entries.filter(r=>r.route).map(r=>[r.route.label,r.route])).values()){
        const link=add(heading,"button",route.label,"secondary");
        heading.insertBefore(link,back);
        link.onclick=()=>{
          const destination=state.domains.find(d=>d.id===route.area);
          if(!destination)return;
          if(chosen.size){warning.textContent="Stage or clear your selected records before leaving.";return;}
          panel.close();dialog.close();selectDomain(destination,route.tab);
        };
      }
      if(!entries.some(r=>r.values.length)){
        selectMissing.hidden=clear.hidden=stage.hidden=true;
        panel.querySelector("p").textContent=entries.some(r=>r.route)?"Use the shortcut above for linked edits.":"No missing records can be added here. Review the saved status below.";
      }
      const plans=()=>entries.map(r=>{
        const plan=r.reason?{reason:r.reason}:planCollectionBulk([{row:r,group:row.cells[0]}],"found",state.pending)[0];
        return {...plan,row:r};
      });
      const filtered=all=>all.filter(({row:r,reason})=>
        [r.label,r.status,reason||""].join(" ").toLowerCase().includes(search.value.trim().toLowerCase()));
      function render(){
        const all=plans();
        const visible=filtered(all);
        const eligible=all.filter(p=>p.change);
        const picked=eligible.filter(p=>chosen.has(p.key));
        summary.textContent=picked.length+" selected · "+eligible.length+" available · "+visible.length+" shown";
        selectMissing.disabled=!visible.some(p=>p.change&&!chosen.has(p.key));
        clear.disabled=!chosen.size;
        stage.disabled=!picked.length;
        stage.textContent="Add to changes ("+picked.length+")";
        records.replaceChildren();
        const table=add(records,"table");
        const headings=add(add(table,"thead"),"tr");
        for(const label of ["Select","Record","Saved status","Action"])add(headings,"th",label);
        const body=add(table,"tbody");
        for(const p of visible){
          const tr=add(body,"tr"),cell=add(tr,"td");
          if(p.change){
            const check=add(cell,"input");
            check.type="checkbox";
            check.checked=chosen.has(p.key);
            check.setAttribute("aria-label",p.row.label);
            check.onchange=()=>{
              if(check.checked)chosen.add(p.key);else chosen.delete(p.key);
              updateSelection();
            };
          }else cell.textContent="—";
          add(tr,"td",p.row.label);
          add(tr,"td",p.row.status,["Found","Returned / sold"].includes(p.row.status)?"pg-good":"");
          const action=add(tr,"td",p.reason||p.change.description,p.reason?"muted":"");
        }
        if(!visible.length)add(records,"p","No matching records.");
        function updateSelection(){
          const n=eligible.filter(p=>chosen.has(p.key)).length;
          summary.textContent=n+" selected · "+eligible.length+" available · "+visible.length+" shown";
          selectMissing.disabled=!visible.some(p=>p.change&&!chosen.has(p.key));
          clear.disabled=!chosen.size;
          stage.disabled=!n;
          stage.textContent="Add to changes ("+n+")";
        }
      }
      search.oninput=render;
      selectMissing.onclick=()=>{for(const p of filtered(plans()))if(p.change)chosen.add(p.key);render();};
      clear.onclick=()=>{chosen.clear();render();};
      stage.onclick=()=>{
        if(!valid()||state.applying||state.historyBusy){warning.textContent="Save changed. Reopen this review.";return;}
        const selected=plans().filter(p=>p.change&&chosen.has(p.key));
        if(!selected.length||selected.length!==chosen.size){
          warning.textContent="Selection changed. Clear the selection and review again.";
          return;
        }
        for(const {row:r,key,change} of selected){
          change.origin={area:"collections",tab:r.tab};
          state.pending.set(key,change);
        }
        panel.close();dialog.close();renderFields();refreshApplyButton();
      };
      render();
      panel.showModal();
    }
    function selectedChanges(){
      const chosen=new Map(picks);
      if(linkCheck.checked)for(const cheat of report.cheats){
        if(!cheat.counterField||!cheat.control||cheat.unlocked!==false)continue;
        const row=picks.get(pendingKey(cheat.counterField));
        if(!row||!/^[0-9]{1,19}$/.test(row.proposed)||BigInt(row.proposed)<BigInt(cheat.threshold))continue;
        const item=cheat.control;
        const key=pendingKey(item);
        if(!state.pending.has(key)&&!chosen.has(key)&&!suppressedLinks.has(key))
          chosen.set(key,{item,linked:cheat.name,wanted:true});
      }
      return chosen;
    }
    linkCheck.onchange=draw;
    function pendingItem(item){
      return state.pending.has(pendingKey(item))||item.mode==="catalog_unlock"&&[...state.pending.values()].some(c=>
        c.item.section===item.section&&c.item.path===item.path);
    }
    function update(){
      const selected=selectedChanges();
      const grants=[...selected.values()].filter(r=>r.linked).map(r=>r.linked);
      linked.hidden=active!=="counters"&&!grants.length;
      linkCount.textContent=linkCheck.checked?(grants.length?grants.join(" · "):"No additional unlocks"):"";
      const changed=[...selected.values()].filter(r=>!r.item.maximum||r.proposed!==String(r.item.value));
      review.hidden=!changed.length;
      selection.textContent="Review selection across tabs · "+changed.length;
      breakdown.replaceChildren();
      for(const row of changed){
        const li=add(breakdown,"li");
        const label=row.linked||(row.item.mode==="catalog_unlock"?row.item.label:row.cells[0]);
        add(li,"span",row.linked?"Linked unlock · "+label:label+" · "+
          (row.cheat?(row.wanted?"Unlock":"Lock"):row.proposed!=null?row.item.value+" → "+row.proposed:row.item.mode==="profile_award"?"Complete":"Unlock"));
        const remove=add(li,"button","Remove","secondary");
        remove.setAttribute("aria-label","Remove "+label);
        remove.onclick=()=>{
          const key=pendingKey(row.item);
          if(row.cheat||row.linked)suppressedLinks.add(key);
          picks.delete(key);draw();
        };
      }
      stage.textContent="Add to changes ("+changed.length+")";stage.disabled=busy||!changed.length;
      const editableCheats=visible.filter(r=>r.cheat&&r.item&&!state.pending.has(pendingKey(r.item)));
      select.disabled=active==="cheats"?!editableCheats.some(r=>!cheatDesired(r,selected)):
        !visible.some(r=>r.item&&!r.individualOnly&&(!r.item.maximum||String(r.item.value)!==r.proposed)&&!pendingItem(r.item)&&!picks.has(pendingKey(r.item)));
      lockVisible.disabled=!editableCheats.some(r=>cheatDesired(r,selected));
      clear.disabled=!picks.size;
    }
    function draw(){
      const [description,columns,rows]=sections[active];
      help.textContent=description;
      const editable=active==="action"||active==="profile"||active==="cheats"||active==="counters"||active==="saved"||active==="named"||active==="linkedShop"||active==="advancedReward";
      select.hidden=!editable||active==="saved"||active==="action";footer.hidden=!editable&&!picks.size;
      select.textContent=active==="advancedReward"?"Unlock visible except charter":active==="cheats"||active==="named"||active==="linkedShop"?"Unlock visible":"Select visible";
      lockVisible.hidden=active!=="cheats";
      visible=rows.filter(r=>(!status.value||r.state===status.value)&&(!mission||active!=="story"||r.cells[0]===mission)&&[...r.cells,r.note,r.replayDescription].join(" ").toLowerCase().includes(search.value.trim().toLowerCase()));
      count.textContent=visible.length+" / "+rows.length;
      area.replaceChildren();
      const table=add(area,"table"),header=add(add(table,"thead"),"tr");
      if(editable)add(header,"th",active==="cheats"?"Unlocked":"Select");
      for(const col of columns)add(header,"th",col);
      const body=add(table,"tbody");
      const drawPage=(start=0)=>{
      for(const row of visible.slice(start,start+100)){
        const tr=add(body,"tr");
        if(editable){
          const box=add(tr,"td");
          if(row.item){
            const key=pendingKey(row.item);
            if(row.cheat){
              const check=add(box,"input");
              check.type="checkbox";
              check.checked=cheatDesired(row,selectedChanges());
              check.setAttribute("aria-label",row.cells[0]);
              check.disabled=state.pending.has(key);
              const preview=add(box,"small","","pg-cheat-pending");
              const showChoice=()=>{
                preview.textContent=check.disabled?"Pending":check.checked===row.item.value?"":check.checked?"Unlock":"Lock";
                preview.hidden=!preview.textContent;
              };
              showChoice();
              check.onchange=()=>{setCheatDesired(row,check.checked);showChoice();update();};
            }else if(pendingItem(row.item))box.textContent="Pending";
            else{
              const check=add(box,"input");check.type="checkbox";check.checked=picks.has(key);
              check.setAttribute("aria-label",row.item.mode==="catalog_unlock"?"Unlock "+row.item.label:row.cells[0]);if(row.item.maximum||row.item.mode==="action_score")check.disabled=row.proposed===String(row.item.value);
              check.onchange=()=>{if(check.checked)picks.set(key,row);else picks.delete(key);update();};
            }
          }else box.textContent="—";
        }
        row.cells.forEach((v,i)=>{
          const cell=add(tr,"td",String(v));
          if((active==="counters"||active==="saved"||active==="action"&&row.item)&&i===3){
            const key=pendingKey(row.item);
            const input=add(cell,"input");
            input.type="text";input.inputMode=row.item.gameType==="float"?"decimal":"numeric";input.style.width="115px";
            input.setAttribute("aria-label",(active==="saved"?"New state for ":active==="action"?"Score for ":"New counter for ")+row.cells[0]);
            input.value=row.proposed;input.disabled=state.pending.has(key);
            input.oninput=()=>{
              row.proposed=input.value.trim();
              const check=tr.querySelector("input[type=checkbox]");
              check.disabled=row.proposed===String(row.item.value);
              check.checked=!check.disabled;
              if(check.checked)picks.set(key,row);else picks.delete(key);
              update();
            };
          }
          if(active==="collections"&&i===0&&row.cards.length===row.cells[3]){
            const review=add(cell,"button","Review team","secondary");
            review.onclick=async()=>{
              if(picks.size){help.textContent="Stage or clear your other selections before reviewing a team.";return;}
              review.disabled=true;
              try{
                const data=await api("/api/fields?section=e4fcc5fa&domain=collections&subnav=collectible-cards&limit=500");
                const members=data.fields.flatMap(r=>r.detailRows||[r]).filter(r=>row.cards.includes(r.cardKey));
                if(!valid()||members.length!==row.cards.length||new Set(members.map(r=>r.cardKey)).size!==row.cards.length)
                  throw Error("The card team does not match the saved records.");
                const entries=members.map(r=>({row:r,group:r.editGroup}));
                const panel=add(document.body,"dialog","","progression");
                panel.setAttribute("aria-label","Review team");
                add(panel,"h2",row.cells[0]);
                add(panel,"p","Existing stacks, sales and ownership stay intact. Missing pickups for found cards can be repaired.","muted");
                const operation=add(panel,"select");operation.setAttribute("aria-label","Card action");
                for(const [id,label] of [["pickup","Repair missing pickups"],["jason","Give missing cards to Jason"],["lucia","Give missing cards to Lucia"],["found","Mark found"]])add(operation,"option",label).value=id;
                const summary=add(panel,"strong"),preview=add(panel,"div","","pg-rows"),buttons=add(panel,"footer");
                const cancel=add(buttons,"button","Back","secondary"),apply=add(buttons,"button","Add to changes","primary");
                const plans=()=>planCollectionBulk(entries,operation.value,state.pending);
                const refresh=()=>{
                  const plansNow=plans(),ready=plansNow.filter(r=>r.change).length;
                  summary.textContent=ready+" changes · "+(entries.length-ready)+" skipped";apply.disabled=!ready;
                  preview.replaceChildren();const t=add(preview,"table");
                  for(const r of plansNow){const tr=add(t,"tr");add(tr,"td",r.name);add(tr,"td",r.reason||r.change.description,r.reason?"muted":"pg-good");}
                };
                operation.onchange=refresh;cancel.onclick=()=>panel.close();panel.onclose=()=>panel.remove();
                apply.onclick=()=>{
                  if(!valid()||state.applying||state.historyBusy){summary.textContent="Save changed. Reopen this review.";return;}
                  for(const {key,change} of plans())if(change){
                    change.origin={area:"collections",tab:"collectible-cards"};state.pending.set(key,change);
                  }
                  panel.close();dialog.close();renderFields();refreshApplyButton();
                };
                refresh();panel.showModal();
              }catch(e){help.textContent=e.message;}finally{review.disabled=false;}
            };
          }
          if(active==="collections"&&i===0&&row.records?.length){
            const review=add(cell,"button","Review records","secondary");
            review.onclick=()=>openCollectionRecords(row,review);
          }
          if(active==="unlocks"&&i===0&&row.cells[1]){
            const drill=add(cell,"button","Inspect","secondary");
            drill.onclick=()=>{const group=report.unlockGroups.find(r=>title(r)===row.cells[0]);switchTab("saved");status.value=group.name;draw();};
          }
          if(i===0&&row.note)add(cell,"small",row.note,"muted");
          if(active==="story"&&i===0&&row.replayDescription){
            const details=add(cell,"details","","story-replay-text");
            add(details,"summary","Replay description · Spoilers");
            add(details,"p",row.replayDescription);
          }
          if(["Complete","Present","Unlocked","Available","Visible"].includes(v))cell.className="pg-good";
        });
      }
      if(start+100<visible.length){
        const more=add(area,"button","Show next 100","secondary");
        more.onclick=()=>{more.remove();drawPage(start+100);};
      }
      };
      drawPage();
      if(!visible.length)add(area,"p","No matches. Try another filter.");
      update();
    }
    function switchTab(key){
      if(key!==active)mission=""; active=key;search.value="";area.scrollTop=0;
      for(const b of nav.children)b.setAttribute("aria-pressed",String(b.dataset.key===key));
      status.replaceChildren();add(status,"option","All records").value="";
      for(const v of new Set(sections[key][2].map(r=>r.state).filter(Boolean)))add(status,"option",["saved","named"].includes(active)?title({name:v}):v).value=v;
      status.hidden=status.options.length<2;draw();
    }
    for(const [key,name] of Object.entries(tabs)){
      const b=add(nav,"button",name,"secondary");b.dataset.key=key;b.onclick=()=>switchTab(key);
    }
    search.oninput=()=>{mission="";draw();};status.onchange=draw;
    select.onclick=()=>{
      if(active==="cheats"){
        for(const row of visible)if(row.item)setCheatDesired(row,true);
      }else for(const r of visible)if(r.item&&!r.individualOnly&&(!r.item.maximum||String(r.item.value)!==r.proposed)&&!pendingItem(r.item))picks.set(pendingKey(r.item),r);
      draw();
    };
    lockVisible.onclick=()=>{for(const row of visible)if(row.item)setCheatDesired(row,false);draw();};
    clear.onclick=()=>{picks.clear();suppressedLinks.clear();draw();};
    stage.onclick=async()=>{
      if(busy)return;
      busy=true;stage.disabled=true;
      try{
        const chosen=selectedChanges(),changes=[];
        if([...chosen.values()].some(r=>r.item.packed)&&(state.pending.size||[...chosen.values()].some(r=>!r.item.packed)))
          throw Error("Apply advanced states separately. Clear the other selections or apply pending changes first.");
        const desired=new Map([...chosen].filter(([,r])=>["cheat","cheat_extra"].includes(r.item.mode))
          .map(([key,r])=>[key,r.wanted]));
        if(desired.size){
          const rows=cheatRows.filter(r=>r.item).map(r=>({label:r.cells[0],cheatTab:r.cheatTab,values:[r.item]}));
          for(const plan of planCheatBulk(rows,state.pending,desired))if(plan.change)changes.push(plan);
        }
        for(const [key,r] of chosen)if(r.item.mode==="profile_award"){
          const item={...r.item,label:r.cells[0],recordName:r.cells[0]};
          changes.push({key,change:{item,expected:false,value:true,description:r.cells[0]+" · Complete local award",origin:{area:"challenges",tab:"combat"}}});
        }
        for(const [key,r] of chosen)if(r.item.mode==="action_score"){
          const item={...r.item,recordName:r.cells[0]};
          const pattern=item.gameType==="float"?/^[0-9]{1,13}(?:[.][0-9]{1,6})?$/:/^[0-9]{1,10}$/;
          if(!pattern.test(r.proposed))throw Error("Check the score for "+r.cells[0]+".");
          changes.push({key,change:{item,expected:item.expected,value:r.proposed,
            description:item.label+" · "+item.value+" → "+r.proposed,origin:{area:"challenges",tab:"combat"}}});
        }
        for(const [key,r] of chosen)if(r.item.mode==="catalog_unlock"){
          if(pendingItem(r.item))throw Error("Another edit already targets "+r.item.label+".");
          const item={...r.item,recordName:r.cells[0]},value=item.target??(item.value|14);
          changes.push({key,change:{item,expected:item.value,value,
            description:item.label+(item.visibilityOnly?" · Make visible only · ":" · Make visible, unlocked and purchasable · ")+item.value+" → "+value,
            origin:{area:domain,tab:state.selectedSubnav}}});
        }
        for(const [key,r] of chosen)if(r.item.maximum){
          if(!/^(0|[1-9][0-9]{0,18})$/.test(r.proposed)||BigInt(r.proposed)>BigInt(r.item.maximum))
            throw Error(r.cells[0]+" needs a whole number from 0 to "+r.item.maximum+".");
          const item={...r.item,recordName:r.cells[0]},value=r.item.packed?Number(r.proposed):r.proposed;
          changes.push({key,change:{item,expected:item.value,value,
            description:item.label+" · "+item.value+" → "+value,origin:{area:r.item.packed?"challenges":"cheats",tab:r.item.packed?"combat":"player"}}});
        }
        const current=selectedChanges();
        if(current.size!==chosen.size||[...chosen.keys()].some(key=>!current.has(key)))throw Error("Selection changed. Review and add again.");
        if(!valid()||state.historyBusy||state.applying||changes.length!==chosen.size||changes.some(c=>state.pending.has(c.key)))
          throw Error("Selection changed or overlaps a pending edit. Reopen the review.");
        for(const c of changes)if(c.change.value!==c.change.expected)state.pending.set(c.key,c.change);
        dialog.close();renderFields();refreshApplyButton();
      }catch(e){busy=false;help.textContent=e.message;update();}
    };
    switchTab(active);
    if(mission){search.value=mission;draw();}
  }catch(e){loading.textContent=e.message;}
}
