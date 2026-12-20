import React,{useState} from "react";
import {createRoot} from "react-dom/client";
import {GraduationCap,LayoutDashboard,MessageSquareText,Blocks,ArrowUp,ArrowUpRight,Clock3,CalendarDays,TriangleAlert,Download,BookOpen,ChevronDown,FileText,Plus,CheckCircle2,Orbit,BrainCircuit,Network,Sparkles,Printer,Upload,Trash2,Search} from "lucide-react";
const root=createRoot(document.getElementById("root"));
const icons=[Orbit,BrainCircuit,Network];
const nav=[["Vue d’ensemble",LayoutDashboard],["Assistant",MessageSquareText],["Catalogue",Blocks],["Documents",FileText]];
function download(text){
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([text],{type:"text/plain;charset=utf-8"}));
  a.download="Rapport-Master.txt";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),500);
}
function Trace({trace}){
 return <details><summary>{trace.length} appel{trace.length!==1?"s":""} d’outil · Voir les étapes <ChevronDown size={15}/></summary>
 {trace.map((t,i)=><div className="step" key={i}><b>{i+1}. {t.outil}</b>
 <pre>{JSON.stringify(t.entrees,null,2)}</pre>Résultat<pre>{JSON.stringify(t.resultat??t.erreur,null,2)}</pre></div>)}</details>
}

const stop=new Set("avec ces cette comment cours dans des document documents donne donner elle est exemple faire fichiers fichier les leur leurs moi nos nous par pdf pour pourquoi que quel quelle quelles quels qui selon sont sur une vos vous explique expliquer est ce que dit disent contient propos peux peut pourrait doit dois demande".split(" "));
const norm=t=>t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const words=t=>Array.from(new Set((norm(t).match(/[\p{L}\d_]+/gu)||[]).filter(w=>w.length>1&&!stop.has(w)).map(w=>w.length>4?w.replace(/s$/,""):w)));
function retrouver(question,docs){
 const keys=words(question), all=docs.flatMap(d=>d.blocs.map(b=>({...b,nom:d.nom})));
 const resume=/\b(resume|resumer|synthese|synthétise)\b/.test(norm(question));
 const terms=keys.filter(k=>!["resume","resumer","synthese","synthetise"].includes(k));
 const df=new Map(terms.map(k=>[k,0]));
 for(const b of all){
   const vocab=new Set(words(b.texte));
   b.hits=terms.filter(k=>vocab.has(k));
   for(const k of b.hits)df.set(k,df.get(k)+1);
 }
 const rank=b=>b.hits.reduce((a,k)=>a+1+Math.log((1+all.length)/(1+df.get(k))),0);
 let top=all.filter(b=>b.hits.length).sort((a,b)=>rank(b)-rank(a));
 if(resume&&!terms.length)top=docs.flatMap(d=>d.blocs.slice(0,3).map(b=>({...b,nom:d.nom})));
 const best=top.slice(0,6);
 const phrases=best.flatMap(b=>b.texte.split(/(?<=[.!?])\s+/).map(t=>({t,score:words(t).filter(x=>terms.includes(x)).length})));
 const answer=resume?best.slice(0,3).map(b=>b.texte.split(/(?<=[.!?])\s+/)[0]).join("\n"):phrases.sort((a,b)=>b.score-a.score)[0]?.t;
 return {ok:!!best.length,question,reponse:answer?"Extrait"+(resume?"s de synthèse":" le plus pertinent")+"\n"+answer:"Aucun extrait correspondant. Essayez les mots du document ou sélectionnez une autre source.",sources:best,
 trace:[{outil:"Recherche documentaire",entrees:{question,fichiers:docs.map(d=>d.nom)},resultat:best.map(b=>b.nom+" · "+b.source)}]};
}
function App({data}){
 const [view,set]=useState(0),[q,change]=useState(""),[history,save]=useState([]),[busy,wait]=useState(false);
 const [selected,choose]=useState(0);

 const [docs,store]=useState([]),[reading,loading]=useState(false),[errs,errors]=useState([]),[modeDoc,toggle]=useState(false);
 const active=docs.filter(d=>d.active);
 const useDocs=modeDoc&&active.length>0&&view===1;
 async function importer(files){
  if(reading||!files.length)return;
  loading(true);errors([]);
  const problems=[];
  for(const f of files){
   try{
    if(f.size>20*1024*1024)throw Error("Maximum 20 Mo par fichier.");
    const ext=f.name.split(".").pop().toLowerCase();
    const r=await fetch("/api/import/"+encodeURIComponent(ext),{method:"POST",body:f,headers:{"Content-Type":"application/octet-stream"}});
    const data=await r.json();
    if(!r.ok)throw Error(data.erreur);
    store(old=>[...old.filter(d=>d.nom!==f.name),{nom:f.name,blocs:data.blocs,active:true}]);
    toggle(true);
   }catch(e){problems.push(f.name+" — "+e.message)}
  }
  errors(problems);loading(false);
 }
 const library=<div className="chat">
  <section className="drop" onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();importer(Array.from(e.dataTransfer.files))}}>
  <span className="symbol c0"><Upload/></span>
  <h2>Déposez vos cours et vos supports ici</h2>
  <p>PDF avec texte, Word (.docx), PowerPoint (.pptx), TXT, Markdown ou CSV · 20 Mo par fichier</p>
  <input id="upload" type="file" multiple hidden accept=".pdf,.docx,.pptx,.txt,.md,.csv" onChange={e=>{importer(Array.from(e.target.files));e.target.value=""}}/>
  <button className="primary" disabled={reading} onClick={()=>document.getElementById("upload").click()}><Plus size={18}/>{reading?"Lecture en cours…":"Importer des documents"}</button>
  {errs.map((e,i)=><p role="alert" className="err" key={i}>{e}</p>)}
  </section>
  <section><div className="row dochead"><h2>Sources sélectionnées ({active.length}/{docs.length})</h2>
  <button className="plain" disabled={!active.length||reading} onClick={()=>{toggle(true);set(1)}}><Search size={16}/>Interroger mes documents</button></div>
  <p>Les fichiers restent dans cet onglet jusqu’au rechargement. Un nouvel import du même nom remplace le précédent.</p>
  {docs.map(d=><div className="docrow" key={d.nom}><div className="row">
   <label><input type="checkbox" checked={d.active} onChange={()=>store(old=>old.map(x=>x===d?{...x,active:!x.active}:x))}/> {d.nom}</label>
   <button aria-label={"Retirer "+d.nom} onClick={()=>{store(old=>old.filter(x=>x!==d));save(old=>old.filter(r=>!r.sources))}}><Trash2 size={17}/></button>
  </div><details><summary>Aperçu · {d.blocs.length} extraits</summary><p>{d.blocs[0].source} — {d.blocs[0].texte}</p></details></div>)}
  </section></div>;
 const {volumes,total,checks}=data.bilan.trace.at(-1).entrees;
 const courses=Object.keys(volumes);
 const conflicts=checks.flatMap(x=>x.conflicts.map(c=>({...c,day:x.day})));
 const ask=async (question,doc=false)=>{
   if(!question.trim()||busy)return;
   set(1);change("");toggle(doc);
   let sources;
   if(doc){
    const picks=retrouver(question,active).sources;
    const other=active.flatMap(d=>d.blocs.map(b=>({...b,nom:d.nom})));
    const items=[...picks,...active.map(d=>({...d.blocs[0],nom:d.nom})),...other];
    sources=Array.from(new Map(items.map(({nom,source,texte})=>[JSON.stringify([nom,source,texte]),{nom,source,texte}])).values()).slice(0,10)
   }
   wait(true);
   try{
    const response=await fetch("/api/agent",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question,sources})});
    if(!response.ok)throw Error();
    const r=await response.json(); save(h=>[{...r,question},...h]);
   }catch{save(h=>[{question,reponse:"Serveur inaccessible. Relancez serveur.py et réessayez.",trace:[],ok:false},...h])}
   finally{wait(false)}
 };
 const composer=<form onSubmit={e=>{e.preventDefault();ask(q,useDocs)}}>
 <MessageSquareText size={20}/><input maxLength={500} aria-label="Votre demande" placeholder={useDocs?"Rechercher une information dans les documents…":"Posez une question sur les cours ou le planning…"} value={q} onChange={e=>change(e.target.value)}/>
 <button className="send" aria-label="Envoyer" disabled={busy||!q.trim()}><ArrowUp size={21}/></button></form>;
 const samples=<div className="samples">{["Heures d’AI Agentic","Volume total","Conflits du lundi","Rapport global"].map((t,i)=><button key={i} onClick={()=>ask(data.questions[i])}>{t}<ArrowUpRight size={14}/></button>)}</div>;
 return <><header><div className="wrap top"><div className="brand"><span><GraduationCap size={26}/></span>Forma</div>
 <nav>{nav.map(([t,I],i)=><button key={t} className={view===i?"active":""} onClick={()=>set(i)}><I size={17}/>{t}</button>)}</nav>
 <div className="status"><i/>{data.ia.configure?"Groq · IA":"Clé Groq requise"}</div></div></header>
 <main className="wrap"><p>{data.ia.configure?"IA · "+data.ia.modele+" · Les questions et les extraits sélectionnés sont envoyés à Groq.":"Configuration requise : ajoutez GROQ_API_KEY dans .env puis actualisez la page."}</p><div className="heading"><div><small>MASTER M2I &nbsp; / &nbsp; SEMESTRE 3</small>
 <h1>{["Pilotage des cours","Assistant pédagogique","Catalogue des outils","Mes documents"][view]}</h1></div>
 {view===0?<button className="primary" onClick={()=>ask(data.questions[3])}><FileText size={17}/>Générer le rapport</button>:view===1?<button className="plain" disabled={busy} onClick={()=>{save([]);change("")}}><Plus size={16}/>Nouvelle discussion</button>:null}</div>
 {view===0&&<>
 <section className="hero"><svg aria-hidden="true" viewBox="0 0 440 260">{Array.from({length:38},(_,i)=><ellipse key={i} cx="260" cy="125" rx={88+i*2} ry={30+i*1.65} transform={"rotate("+(i*3-66)+" 260 125)"} fill="none" stroke="white" strokeOpacity=".28" strokeWidth=".9"/>)}</svg>
 <div className="heroContent"><h2><Sparkles size={21}/>Interroger l’assistant</h2>{composer}{samples}</div></section>
 <div className="stats">{[[Clock3,"Volume total",total+" h","sur l’ensemble du semestre"],[BookOpen,"Cours",courses.length,Object.values(data.courses).reduce((a,b)=>a+b.sessions,0)+" séances au programme"],[TriangleAlert,"Conflits",conflicts.length,"dans les créneaux fournis"]].map(([I,t,n,h],i)=><section key={t}><div className={"symbol c"+i}><I size={22}/></div><div><span>{t}</span><strong>{n}</strong><label>{h}</label></div></section>)}</div>
 <div className="grid"><section><h2>Volume par cours</h2><p>Choisissez un cours pour voir le calcul.</p>
 {courses.map((nom,i)=>{const I=icons[i];return <button className="course" key={nom} onClick={()=>ask("Quel est le volume horaire de "+nom+" ?")}><span className={"symbol c"+i}><I size={21}/></span><div><b>{nom}</b><div className="bar"><div className={"b"+i} style={{width:(volumes[nom]/Math.max(...Object.values(volumes))*100)+"%"}}/></div></div><b>{volumes[nom]} h</b><ArrowUpRight size={16}/></button>})}
 </section><section><div className="row"><h2>Emploi du temps</h2><CalendarDays size={20}/></div>
 <div className="days">{checks.map((c,i)=><button key={c.day} className={selected===i?"on":""} onClick={()=>choose(i)}>{c.day}</button>)}</div>
 {data.schedule.filter(x=>data.jours[x.day]===checks[selected].day).map(x=><div className="slot" key={x.course}><span>{x.start} h – {x.end} h</span><b>{x.course}</b></div>)}
 {checks[selected].conflicts.length?checks[selected].conflicts.map((x,i)=><button className="warn" key={i} onClick={()=>ask("Conflits du "+checks[selected].day)}><TriangleAlert size={17}/>Chevauchement de {x.start} h à {x.end} h<ArrowUpRight size={15}/></button>):<div className="good"><CheckCircle2 size={16}/>Aucun conflit</div>}</section></div></>}
 {view===3&&library}
 {view===1&&<div className="chat"><section>
 <div className="modes"><button className={!useDocs?"primary":"plain"} onClick={()=>toggle(false)}>Données du TP8</button>
 <button className={useDocs?"primary":"plain"} onClick={()=>active.length?toggle(true):set(3)}>Mes documents ({active.length})</button>
 <button className="plain" onClick={()=>set(3)}><Upload size={15}/>Importer</button></div>
 {useDocs&&<p>Groq · Jusqu’à 10 extraits sont envoyés au modèle · {active.map(d=>d.nom).join(", ")}. Les calculs du tableau de bord utilisent les données du TP8.</p>}
 {composer}{!useDocs&&samples}</section>
 {busy&&<section role="status">Analyse par Groq en cours…</section>}
 {!history.length&&!busy&&!useDocs&&<section><h2>Exemples du TP8</h2>{data.questions.map(t=><button key={t} className="example" onClick={()=>ask(t)}>{t}<ArrowUpRight size={17}/></button>)}<p>Calculs acceptés : 12 + 8, 6 × 3 ou 49 / 3. Chaque demande est indépendante.</p></section>}
 {history.map((r,i)=><section key={history.length-i}><small>GROQ · DEMANDE {history.length-i} · {r.sources?"DOCUMENTS":"TP8"}</small><h2>{r.question}</h2><div className={r.ok?"answer":"answer err"}>{r.reponse}</div>
 {r.sources?.map((b,j)=><details className="citation" open={j===0} key={j}><summary>{b.nom} · {b.source}</summary><p>{b.texte}</p></details>)}
 {r.ok&&r.plan?.rapport&&<div className="actions"><button className="primary" onClick={()=>download(r.reponse)}><Download size={16}/>Télécharger le rapport</button><button className="plain" onClick={()=>{save([r,...history.filter(x=>x!==r)]);setTimeout(()=>window.print(),100)}}><Printer size={16}/>Imprimer / PDF</button></div>}
 {r.plan&&<details><summary>Plan choisi par Groq</summary><pre>{JSON.stringify(r.plan,null,2)}</pre></details>}{r.trace.length>0&&<Trace trace={r.trace}/>}</section>)}</div>}
 {view===2&&<div className="grid tools">{data.catalogue.map((t,i)=><section key={t.name}><small>OUTIL 0{i+1}</small><h2>{t.name}</h2><p>{t.description}</p>{Object.entries(t.parameters).map(([k,v])=><div className="row param" key={k}>{k}<code>{v}</code></div>)}<div className="row param">Résultat<code>{t.returns}</code></div><button className="plain" onClick={()=>ask(["Machine Learning","49 / 3",data.questions[2],data.questions[3]][i])}>Tester cet outil <ArrowUpRight size={15}/></button></section>)}</div>}
 <footer>TP 08 &nbsp; · &nbsp; Automation &amp; Agentic AI &nbsp; / &nbsp; Données de l’énoncé</footer></main></>
}
fetch("/api/master").then(r=>r.json()).then(data=>root.render(<App data={data}/>)).catch(()=>root.render(<p>Serveur indisponible. Relancez serveur.py.</p>));
