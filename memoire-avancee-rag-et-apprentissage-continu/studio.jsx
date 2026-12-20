import React,{useState as state,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import {Layers,Search,BookOpen,Network,ClipboardCheck,ArrowUpRight,Upload} from 'lucide-react'
const examples=['Quels sont les volumes horaires des trois cours du TP9 ?','Que remettre pour le dépôt ?','RRF','Quels cours du Master ?','Comment transformer les retours en signal exploitable ?']
const tabs=['Recherche','Mémoire','Graphe','Évaluation']
function App(){
 const [tab,T]=state(0),[q,Q]=state(examples[0]),[mode,M]=state('Auto'),[day,D]=state('2026-12-02'),[scope,S]=state('Tous'),[ia,I]=state(false),[data,A]=state(null),[r,R]=state(null),[busy,B]=state(false),[msg,N]=state(''),[txt,F]=state(''),[mid,H]=state('')
 async function send(op,args={}){
 B(true);N('')
 try{
 const key=localStorage.tp10 ||= crypto.randomUUID()
 const res=await fetch('/rag',{method:'POST',headers:{'Content-Type':'application/json','X-Session':key},body:JSON.stringify({op,...args})})
 const d=await res.json();if(!res.ok)throw Error(d.error)
 A(d)
 if(op==='ask'){R(d.result);F('');H('')}
 if(op==='upload'){S('Mes imports');R(null);N(d.result.count+' passages privés indexés. Posez votre question.');Q('')}
 if(op==='feedback')N(d.result.status+' · '+d.result.diagnostic)
 if(op==='save')N('Fait enregistré en mémoire privée.')
 }catch(e){N(e.message)}finally{B(false)}
 }
 useEffect(()=>{send('init')},[])
 const select=(name,list,val,set)=><label>{name}<select value={val} onChange={e=>set(e.target.value)}>{list.map(x=><option key={x}>{x}</option>)}</select></label>
 return <><header><strong><Layers/> Forma <small>TP10</small></strong><nav>{tabs.map((t,i)=>{let Icon=[Search,BookOpen,Network,ClipboardCheck][i];return <button key={t} className={i===tab?'active':''} onClick={()=>{T(i);N('')}}><Icon/>{t}</button>})}</nav><a href="/tp9">Studio TP9 <ArrowUpRight/></a></header>
 <main><small>MASTER IADS　 /　 AUTOMATION & AGENTIC AI</small><h1>{['Interroger les documents','Mémoire privée','Relations entre les cours','Tests et performances'][tab]}</h1>
 {msg&&<p role="status">{msg}</p>}
 {tab===0&&<div className="grid"><div><section>
 <form onSubmit={e=>{e.preventDefault();send('ask',{q,mode,day,scope,ia})}}>
 <textarea required placeholder="Votre question…" value={q} onChange={e=>Q(e.target.value)}/>
 <div className="line">{select('Stratégie',['Auto','BM25','Vecteur','Hybride'],mode,M)}{select('Corpus',['Tous','Mes imports'],scope,S)}<label>Date de référence<input required type="date" value={day} onChange={e=>D(e.target.value)}/></label><button className="go" disabled={busy}><Search/>{busy?'Recherche…':'Rechercher'}</button></div>
 <p><input id="ia" type="checkbox" disabled={!data?.ia.configure} checked={ia} onChange={e=>I(e.target.checked)}/> <label htmlFor="ia">Groq {data?.ia.configure?'· sélection des extraits pour les questions ouvertes':'· clé non configurée'}</label></p>
 {ia&&<small>La question et les extraits candidats peuvent être transmis à Groq.</small>}</form></section>
 {r&&<><section><small>{r.status}　 /　 {r.strategy.join(' + ')}</small><h2>{r.question}</h2><p className="answer">{r.answer}</p>{r.sources.map((x,i)=><details key={i}><summary>{x.ref} · v{x.version} · {x.status}</summary><p>{x.text}</p>Rangs BM25 / vecteur　{x.bm25||'–'} / {x.vecteur||'–'}　 Score {x.score}</details>)}
 <p>{r.stop} · {r.controls.join(' → ')}</p><details><summary>Parcours de recherche</summary><pre>{JSON.stringify(r.trace,null,2)}</pre></details></section>
 <section><h3>Proposer une correction</h3><input placeholder="AI Agentic : 18 h" value={txt} onChange={e=>F(e.target.value)}/><select value={mid} onChange={e=>H(e.target.value)}><option value="">Retour simple</option>{data.memory.filter((m,i,l)=>l.findIndex(x=>x.memory_id===m.memory_id)===i).map(m=><option key={m.memory_id} value={m.memory_id}>{m.content}</option>)}</select><button disabled={!txt||busy} onClick={()=>send('feedback',{rid:r.id,text:txt,mid})}>Vérifier le retour</button></section></>}</div>
 <aside><section><h3>Bibliothèque</h3>{['Chapitre 11 · Mémoire et RAG','TP9 · Système multi-agents','TP8 · Données des cours','Annexe A · 2 fiches fictives',...data?.imports||[]].map(s=><p key={s}>{s}</p>)}<label className="upload"><Upload/>Importer un document<input hidden type="file" accept=".pdf,.docx,.pptx,.txt,.csv,.md" onChange={e=>{let f=e.target.files[0];if(!f)return;if(f.size>11000000)return N('Maximum 11 Mo');let rd=new FileReader();rd.onload=()=>send('upload',{name:f.name,data:rd.result.split(',')[1]});rd.readAsDataURL(f);e.target.value=''}}/></label></section>
 <section><h3>Questions suggérées</h3>{examples.map(x=><button className="ex" key={x} onClick={()=>{Q(x);S('Tous');R(null)}}>{x}</button>)}</section></aside></div>}
 {tab===1&&<><section><form className="line" onSubmit={e=>{e.preventDefault();send('save',Object.fromEntries(new FormData(e.target)))}}><label>Fait candidat<input name="text" required placeholder="AI Agentic : 17 h"/></label><label>Source<input required name="source" placeholder="Document et page"/></label><button className="go">Enregistrer</button></form></section>{data?.memory.map(m=><section key={m.created_at}><small>{m.status} · v{m.version} · {m.memory_type}</small><h3>{m.content}</h3>{m.source_ref} · {m.created_at}</section>)}</>}
 {tab===2&&<section><h3>Quels cours appartiennent au niveau Master ?</h3>{data?.graph.map(g=><p className="row" key={g.subject+g.relation}><b>{g.subject}</b><span>→　{g.relation}　→</span><b>{g.object}</b>{g.source}</p>)}</section>}
 {tab===3&&data&&<><section><h3>Six questions · médiane de 15 essais par question</h3>{data.tests.metrics.map(m=><p className="row" key={m.mode}><b>{m.mode}</b> P@1　{m.p1} <span>R@3　{m.r3}</span>{m.ms} ms</p>)}</section><section><h3>Dernière exécution de validation.py</h3>{data.tests.tests.map(x=><details key={x.test}><summary>{x.test}　{x.question}　·　{x.control}</summary><pre>{JSON.stringify(x,null,2)}</pre></details>)}</section></>}
 </main></>}
createRoot(document.querySelector('#root')).render(<App/>)
