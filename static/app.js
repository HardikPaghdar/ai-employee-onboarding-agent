const $ = id => document.getElementById(id);
let cfg, current;
const make=(tag,txt,cls)=>{const n=document.createElement(tag); if(txt!==undefined)n.textContent=txt; if(cls)n.className=cls; return n};
async function request(url, options={}) {
  const response=await fetch(url,{headers:{"Content-Type":"application/json"},...options});
  const payload=await response.json();
  if(!response.ok)throw Error(typeof payload.detail==="string"?payload.detail:JSON.stringify(payload.detail));
  return payload;
}
function populate() { for(const f of cfg.fields) $("field-"+f.name).value=cfg.sample[f.name]; $("error").textContent=""; }
function render(r) {
  current=r; $("output-status").textContent="COMPLETE"; $("output-status").classList.add("done");
  const body=make("div",undefined,"result-content"), top=make("div",undefined,"result-top");
  top.append(make("h3",r.title),make("span",r.status,"result-status"));body.append(top,make("p",r.summary,"summary"));
  const metrics=make("div",undefined,"metrics");
  r.metrics.forEach(([label,value])=>{const card=make("div",undefined,"metric");card.append(make("small",label),make("b",value));metrics.append(card)});body.append(metrics);
  const rows=make("div",undefined,"rows");r.rows.forEach(([label,value])=>{const line=make("div",undefined,"data-row");line.append(make("span",label),make("b",value));rows.append(line)});if(r.rows.length)body.append(rows);
  if(r.chart){
    const chart=make("section",undefined,"chart-card");
    chart.append(make("h4",r.chart.title),make("p",r.chart.unit+" · latest 14 historical days and up to 14 forecast days","chart-caption"));
    const legend=make("div",undefined,"legend");legend.append(make("span","History","legend-history"),make("span","Forecast","legend-forecast"));chart.append(legend);
    const values=[...r.chart.history,...r.chart.forecast], max=Math.ceil(Math.max(1,...values));
    chart.append(make("p","Scale: 0–"+Math.ceil(max)+" "+r.chart.unit,"chart-caption"));
    const bars=make("div",undefined,"chart-bars");bars.setAttribute("aria-label","History and predicted daily sales");
    values.forEach((v,i)=>{const bar=make("div",undefined,"bar-column");const fill=make("div",undefined,i<r.chart.history.length?"bar-history":"bar-forecast");fill.style.height=(v/max*100)+"%";bar.title=(i<r.chart.history.length?"History":"Forecast")+" "+v+" units";bar.append(fill);bars.append(bar)});chart.append(bars);
    const detail=make("details");detail.append(make("summary","View numeric chart values"),make("p","History: "+r.chart.history.join(", ")),make("p","Forecast: "+r.chart.forecast.join(", ")));chart.append(detail);body.append(chart);
  }
  if(r.tasks){
    const tasks=make("section",undefined,"task-card");tasks.append(make("h4","Review checklist"));
    r.tasks.forEach(t=>{const line=make("div",undefined,"task-row");const left=make("div");left.append(make("b",t.title),make("small",t.owner));line.append(left,make("span",t.state,"task-status"));tasks.append(line)});body.append(tasks);
  }
  const trace=make("div",undefined,"trace");trace.append(make("strong","DECISION TRACE"),make("p",r.stages.join(" → ")),make("p",r.model.kind==="forecast"?"Model: "+r.model.label.replaceAll("_"," ")+" · "+r.model.detail:"Local intent model: "+r.model.label.replaceAll("_"," ")+" · score "+Math.round(r.model.confidence*100)+"% (not calibrated)"));body.append(trace);
  const actions=make("div",undefined,"actions");
  r.actions.forEach(a=>{const button=make("button",a,"action");button.onclick=async()=>{button.disabled=true;try{render(await request("/api/runs/"+r.id+"/action",{method:"POST",body:JSON.stringify({action:a})}));await history()}catch(e){$("error").textContent=e.message}finally{button.disabled=false}};actions.append(button)});
  const link=make("a",cfg.pdf?"Download estimate PDF":"Export run JSON","secondary download");link.href="/api/runs/"+r.id+"/download";actions.append(link);
  if(r.speech && "speechSynthesis" in window){const b=make("button","Play simulated reply","secondary");b.onclick=()=>{window.speechSynthesis.cancel();window.speechSynthesis.speak(new SpeechSynthesisUtterance(r.speech))};actions.append(b)}
  body.append(actions);$("result").replaceChildren(body);
}
async function history(){const runs=await request("/api/runs");const container=$("records");container.replaceChildren();if(!runs.length){container.append(make("div","No runs yet. Start with the sample workflow.","no-records"));return}const list=make("div",undefined,"records");runs.forEach(r=>{const b=make("button",undefined,"record");b.append(make("b",r.id),make("span",r.status),make("span",new Date(r.created).toLocaleString()));b.onclick=()=>{render(r);$("result").scrollIntoView({behavior:"smooth",block:"nearest"})};list.append(b)});container.append(list)}
async function init(){
  try{
  cfg=await request("/api/config");document.title=cfg.title;document.documentElement.style.setProperty("--accent",cfg.accent);document.documentElement.style.setProperty("--tint",cfg.tint);
  [["brand-icon",cfg.icon],["brand-name",cfg.brand],["breadcrumb",cfg.brand],["eyebrow",cfg.industry],["title",cfg.title],["description",cfg.description],["form-title",cfg.form_title],["form-subtitle",cfg.form_subtitle]].forEach(([id,value])=>$(id).textContent=value);
  cfg.steps.forEach(([name,description],i)=>{const step=make("div",undefined,"step"),text=make("div");text.append(make("b",name),make("small",description));step.append(make("div",String(i+1).padStart(2,"0"),"step-num"),text);$("flow").append(step)});
  cfg.fields.forEach(f=>{const wrapper=make("div",undefined,"field"),label=make("label",f.label);label.htmlFor="field-"+f.name;let input;
  if(f.options){input=make("select");f.options.forEach(op=>{const n=make("option",op);n.value=op;input.append(n)})}else if(f.type==="textarea"){input=make("textarea");input.rows=2}else{input=make("input");input.type=f.type||"text";if(f.type==="number"){input.min=f.min;input.max=f.max;input.step=1}}
  input.id=label.htmlFor;input.name=f.name;input.required=true;wrapper.append(label,input);$("fields").append(wrapper)});
  populate();$("sample").onclick=populate;$("refresh").onclick=()=>history().catch(e=>$("error").textContent=e.message);
  $("form").onsubmit=async e=>{e.preventDefault();$("error").textContent="";$("run").disabled=true;try{const data=Object.fromEntries(new FormData(e.target));render(await request("/api/runs",{method:"POST",body:JSON.stringify(data)}));await history()}catch(error){$("error").textContent=error.message}finally{$("run").disabled=false}};
  await history();
  }catch(e){$("error").textContent=e.message}
}
init();
