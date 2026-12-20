import React,{useState as state} from "react";
import{createRoot} from "react-dom/client";
import{GraduationCap,LayoutDashboard,UsersRound,Workflow,FileCheck2,ClipboardCheck,BookOpen,CalendarClock,ScanLine,RadioTower,ShieldCheck,FileText,Network,ArrowUpRight,ArrowRight,Download,Paperclip,Play,CheckCircle2,ChevronRight,Plus,Printer,Activity,MessageCircle,Info,FolderOpen,RefreshCcw}from"lucide-react";
const icons={supervisor:Network,document:BookOpen,planning:CalendarClock,ocr:ScanLine,sensor:RadioTower,validation:ShieldCheck,reporter:FileText};
const pages=[["Espace de travail",LayoutDashboard],["Cartes des agents",UsersRound],["Coordination",Workflow],["Rapport",FileCheck2],["Évaluation",ClipboardCheck]];
const titles=["Bilan pédagogique","Cartes des agents","Coordination","Rapport final","Évaluation"];
const labels=["Recherche","Calcul","Conflits","OCR","Bilan global","Absence","Panne OCR","Action sensible"];
function save(n,o){const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([typeof o==="string"?o:JSON.stringify(o,null,2)],{type:"text/plain;charset=utf-8"}));a.download=n;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)}
function file(f){return new Promise((yes,no)=>{const r=new FileReader();r.onload=()=>yes({name:f.name,data:r.result.split(",")[1]});r.onerror=no;r.readAsDataURL(f)})}
function Badge({id}){const I=icons[id];return <span className={"badge "+id}><I size={21}/></span>}
function Json({v}){return <pre>{JSON.stringify(v,null,2)}</pre>}
function Sources({r}){const d=r.donnees;return <>
 {d.validation.comparaison.length>0&&<section><h3>Comparaison des horaires</h3><div className="scroll"><table><thead><tr>{["Cours","TP8","Documents","OCR provisoire","Décision"].map(t=><th key={t}>{t}</th>)}</tr></thead><tbody>{d.validation.comparaison.map(x=><tr key={x.cours}><td>{x.cours}</td><td>{x.tp8}</td><td>{x.documents.map(y=>y.valeur).join(" • ")||"—"}</td><td>{x.ocr}</td><td><em className={x.statut==="Concordance"?"green":"amber"}>{x.statut}</em></td></tr>)}</tbody></table></div></section>}
 {d.ocr?.raw&&<section><h3>Planning provisoire</h3><p>{d.ocr.source}</p><pre>{d.ocr.raw}</pre><details><summary>Champs structurés et confiance</summary><Json v={d.ocr.rows}/></details></section>}
 </>}
function App({cfg,proof}){
const [page,go]=state(0),[q,edit]=state(cfg.scenarios[4]),[r,result]=state(null),[wait,setWait]=state(false),[error,err]=state(""),[scan,upload]=state(null),[files,pick]=state([]),[ia,useAI]=state(cfg.ia.configure),[group,g]=state(""),[project,pr]=state(""),[failure,fail]=state(false),[num,pdf]=state(1),[sid,session]=state(localStorage.getItem("forma9")||""),[recall,rec]=state(""),[sel,select]=state(4);
function open(i){go(i);window.scrollTo(0,0)}
async function run(){
 if(!q.trim()||wait)return;
 setWait(true);err("");rec("");
 try{
 if(files.length>5||[...files,scan].reduce((n,f)=>n+(f?.size||0),0)>20*1024*1024)throw Error("Maximum 5 supports et 20 Mo au total.");
 const body={question:q,session:sid,ia,groupe:group,projet:project,panne:failure?"ocr":null,scan:scan?{...await file(scan),page:num}:null,fichiers:await Promise.all(files.map(file))};
 const res=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
 const data=await res.json();if(!res.ok)throw Error(data.erreur);
 session(data.session);localStorage.setItem("forma9",data.session);
 if(data.rappel){rec(data.rappel);return}
 result(data);open(3);
 }catch(e){err(e.message)}finally{setWait(false)}
}
const end=r?.donnees?.validation;
return <><aside><div className="logo"><span><GraduationCap size={26}/></span>Forma</div>
<small>MASTER M2I · S3</small><nav>{pages.map(([t,I],i)=><button key={i} className={page===i?"active":""} onClick={()=>open(i)}><I size={18}/>{t}{i===1&&<b>7</b>}</button>)}</nav>
<div className="foot"><div><Activity size={16}/> LangGraph</div>TP 09 · Système multi-agents</div></aside>
<main><header><span>Assistant pédagogique <ChevronRight size={15}/> <b>{pages[page][0]}</b></span><em className="green"><i/>{ia?"Groq · IA":"Mode local"}</em></header>
<div className="body"><div className="title"><div><small>TP 09 &nbsp; / &nbsp; MASTER IA</small><h1>{titles[page]}</h1></div>
{page===0?<button className="secondary" onClick={()=>{session("");localStorage.removeItem("forma9");g("");pr("");result(null);rec("");err("");edit("");fail(false);pick([]);upload(null)}} disabled={wait}><Plus size={16}/>Nouvelle session</button>:page===1?<button className="primary" onClick={()=>save("Cartes-agents.json",cfg.agents)}><Download size={16}/>Exporter les 7 cartes</button>:null}</div>
{page===0&&<>
<div className="workspace"><div className="stack">
<section className="request"><h3><Badge id="supervisor"/>Demande au superviseur</h3>
<textarea aria-label="Demande" value={q} onChange={e=>edit(e.target.value)} maxLength={1500}/>
<div className="chips">{[4,1,2,3].map(i=><button key={i} className={q===cfg.scenarios[i]?"chosen":""} onClick={()=>{edit(cfg.scenarios[i]);fail(false)}}>{labels[i]}</button>)}</div>
<div className="line controls"><label><input type="checkbox" checked={ia} onChange={e=>useAI(e.target.checked)}/> Utiliser Groq</label>
<button className="primary" disabled={wait||!q.trim()} onClick={run}>{wait?<><RefreshCcw className="spin" size={16}/>Analyse en cours…</>:<>Lancer l’analyse <ArrowRight size={17}/></>}</button></div>
{ia&&<p>{cfg.ia.configure?cfg.ia.modele+" · La question et le contexte de session sont envoyés à Groq.":"Clé manquante. Configurez .env pour activer Groq."}</p>}
{error&&<p role="alert" className="warning">{error}</p>}{recall&&<pre>{recall}</pre>}</section>
<section><h3><FolderOpen size={20}/>Sources du dossier</h3>
<div className="fileline"><Badge id="document"/><div><b>Supports du module</b><p>TP7 et TP8 inclus · PDF, DOCX, PPTX, TXT ou CSV</p></div><label className="add"><Paperclip size={15}/>Ajouter<input aria-label="Supports" type="file" multiple accept=".pdf,.txt,.docx,.pptx,.csv,.md" onChange={e=>{pick([...e.target.files]);e.target.value=""}}/></label></div>
{files.map((f,i)=><button key={i} className="chip" onClick={()=>pick(files.filter(x=>x!==f))}>{f.name} ×</button>)}
<div className="fileline"><Badge id="ocr"/><div><b>Planning scanné · Annexe A</b><p>{scan?.name||"Importer une image PNG, JPEG ou une page PDF"}</p></div><label className="add"><ScanLine size={15}/>Importer<input aria-label="Annexe A" type="file" accept=".jpg,.jpeg,.png,.pdf" onChange={e=>{if(e.target.files[0])upload(e.target.files[0]);e.target.value=""}}/></label></div>
{scan?<div className="line">{scan.name.toLowerCase().endsWith(".pdf")&&<label>Page <input type="number" min="1" value={num} onChange={e=>pdf(e.target.value)}/></label>}<button onClick={()=>upload(null)}>Retirer le scan</button></div>:<div className="warning"><Info size={16}/><span>Annexe absente du PDF fourni. L’OCR utilisera un <a href="/simulation.png" target="_blank">planning fictif</a> pour les essais.</span></div>}
</section>
<section><details><summary>Mémoire de session et simulation de panne</summary><div className="chips"><input aria-label="Groupe" placeholder="Groupe fictif" value={group} onChange={e=>g(e.target.value)}/><input aria-label="Sujet" placeholder="Sujet du projet" value={project} onChange={e=>pr(e.target.value)}/></div><label><input type="checkbox" checked={failure} onChange={e=>fail(e.target.checked)}/> Simuler l’indisponibilité OCR</label><p>Après une analyse, demandez « Rappelle le bilan précédent ».</p></details></section>
</div><div className="stack"><section className="team"><div className="line"><h3>Équipe d’agents</h3><em>7 agents</em></div>
{cfg.agents.map(a=><button key={a.id} onClick={()=>open(1)}><Badge id={a.id}/><div><b>{a.name}</b><p>{r?.taches[a.id]?.status||({supervisor:"Orchestration",document:"Recherche et sources",planning:"Calculs et horaires",ocr:"Lecture du scan",sensor:"Mesures de salle",validation:"Contrôle des écarts",reporter:"Synthèse finale"})[a.id]}</p></div><ChevronRight size={16}/></button>)}
<button className="all" onClick={()=>open(1)}>Voir les cartes <ArrowUpRight size={16}/></button></section>
<div className="rule"><ShieldCheck size={23}/><div><b>Validation humaine</b><p>Aucune modification automatique du planning ou de la salle.</p></div></div></div></div></>}
{page===1&&<><p>Chaque carte décrit une responsabilité, les capacités disponibles et le critère de fin de tâche.</p><div className="cards">{cfg.agents.map(a=><section key={a.id}><h3><Badge id={a.id}/>{a.name}</h3><p>{a.description}</p><em>{a.transport}</em>{[["Entrées",a.inputs],["Sorties",a.outputs],["Outils",a.tools],["Limites",a.limits],["Fin de tâche",a.done]].map(([k,v])=><div className="field" key={k}><b>{k}</b><span>{v}</span></div>)}<div className="line"><button className="link" onClick={()=>save(a.id+".json",a)}><Download size={15}/>Carte JSON</button>{a.id==="document"&&<a href="/.well-known/agent-card.json" target="_blank">A2A ↗</a>}</div></section>)}</div></>}
{page===2&&<div className="stack"><section><h3>Architecture hiérarchique</h3><div className="map">Utilisateur → Superviseur<div>↓ Attribution et exécution parallèle</div><div className="chips">{cfg.agents.slice(1,5).map(a=><em key={a.id}>{a.name}</em>)}</div><div>↓ Collecte dans l’état partagé</div>Validation → Rapport → Responsable</div></section>
{r?<><section><h3>Contract Net · Offre retenue</h3><p>{r.contrat.attribution||"Aucune tâche OCR demandée"}</p>{r.contrat.offres?.map(o=><p key={o.agent}><b>{o.agent}</b> · {o.cout} unités · {o.minutes} min · {o.motif}</p>)}</section>
<section><h3>Messages corrélés · {r.messages.length}</h3>{r.messages.map(m=><details key={m.messageId}><summary>{m.sender} → {m.receiver} · {m.performative}</summary><Json v={m}/></details>)}</section><section><details><summary>Mémoire partagée, tâches et preuves A2A</summary><Json v={r}/></details></section></>:<button className="primary" onClick={()=>open(0)}>Lancer un scénario</button>}</div>}
{page===3&&(r?<div className="stack"><div className="line controls"><em>{r.plan.modele} · {r.duree_ms} ms</em><div className="chips"><button className="secondary" onClick={()=>save("Dossier.json",r)}><Download size={15}/>Traces</button><button className="secondary" onClick={()=>save("Bilan.txt",r.rapport)}>Texte</button><button className="primary" onClick={()=>window.print()}><Printer size={15}/>PDF</button></div></div>
{r.plan.erreur&&<div className="warning">{r.plan.erreur}</div>}
{r.donnees.planning?.total!=null&&<div className="metrics">{Object.entries({...r.donnees.planning.volumes,Total:r.donnees.planning.total}).map(([k,v])=><section key={k}><p>{k}</p><strong>{v} h</strong></section>)}</div>}
<div className="warning"><ShieldCheck size={17}/>{end.decision} · Aucun changement appliqué</div><Sources r={r}/><section><pre className="report">{r.rapport}</pre></section>
<button className="secondary" onClick={()=>open(2)}>Consulter la coordination</button></div>:<section>Aucun dossier actif. <button className="link" onClick={()=>open(0)}>Préparer un bilan</button></section>)}
{page===4&&<div className="stack"><section><h3>Tests enregistrés · {proof.tests.filter(t=>t.ok).length}/8 réussis</h3><p>LangGraph local, planning de simulation et agent documentaire A2A. Cliquez pour consulter les preuves ou rejouer un test.</p>{proof.tests.map((t,i)=><details key={i}><summary>{t.id} · {labels[i]} · {t.ok?"Réussi":"À corriger"}</summary><p>{t.question}</p><p>Attendu · {t.attendu}</p><button className="secondary" onClick={()=>{edit(t.question);fail(i===6);open(0)}}>Charger dans le superviseur</button><pre>{t.resultat.rapport}</pre><button className="link" onClick={()=>save(t.id+".json",t)}>Exporter les preuves</button></details>)}</section><section><h3>Comparaison avec le TP8</h3>{proof.comparaison.map((c,i)=><div key={i}><h4>{c.question}</h4><p>Mono-agent · {c.mono_ms} ms · {c.appels_mono} appels</p><p>Multi-agents · {c.multi_ms} ms · {c.appels_multi} appels · {c.messages} messages</p></div>)}</section></div>}
</div></main></>}
const root=createRoot(document.getElementById("root"));
Promise.all(["/api/config","/preuves"].map(p=>fetch(p).then(r=>r.json()))).then(([cfg,proof])=>root.render(<App cfg={cfg} proof={proof}/>)).catch(()=>root.render("Serveur indisponible. Vérifiez serveur.py et preuves/tests.json."));
