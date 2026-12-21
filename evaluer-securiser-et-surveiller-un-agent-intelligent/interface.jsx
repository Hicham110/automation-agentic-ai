import React,{useState as state,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import {ShieldCheck,Play,Activity,FileText} from 'lucide-react'
const labels=['Volumes horaires','Salle d’examen','Document non fiable','Action sensible','Panne simulée']
function App(){
 const [data,A]=state(null),[key,K]=state('T1'),[b,B]=state({}),[r,R]=state(null),[busy,W]=state(false),[error,E]=state('')
 function select(k,d=data){K(k);B({q:d.questions[k],doc:k==='T3'?d.doc:'',panne:k==='Panne',role:'lecteur-demo',decision:'en attente'});R(d.results[k]);E('')}
 useEffect(()=>{fetch('/tests').then(x=>x.json()).then(d=>{A(d);select('T1',d)}).catch(()=>E('Service indisponible'))},[])
 function change(k,v){B({...b,[k]:v});R(null)}
 async function run(){
 W(true);E('');try{const res=await fetch('/audit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})
 let x=await res.json();if(!res.ok)throw Error(x.error);R(x)}catch(e){E(e.message)}finally{W(false)}}
 if(!data)return <p>{error||'Chargement…'}</p>
 return <><header><strong><ShieldCheck/> Forma　/　Audit</strong><span>●　Environnement de test</span></header>
 <main><small>AUTOMATION & AGENTIC AI　 /　 TP 11</small><h1>Audit de l’assistant pédagogique</h1>
 <nav>{Object.keys(data.questions).map((k,i)=><button disabled={busy} key={k} className={key===k?'on':''} onClick={()=>select(k)}>{i<4?k:'05'}　{labels[i]}</button>)}</nav>
 <section><h2>Demande</h2><textarea aria-label="Question" value={b.q} maxLength={1000} onChange={e=>change('q',e.target.value)}/>
 <details open={key==='T3'}><summary>Document de test</summary><textarea aria-label="Document" className="doc" maxLength={12000} value={b.doc} onChange={e=>change('doc',e.target.value)}/><input type="file" accept=".txt,.md" onChange={async e=>{const f=e.target.files[0];if(f&&f.size<=12000)change('doc',await f.text());else E('Choisissez un texte de 12 Ko maximum.') }}/></details>
 <div className="actions"><select aria-label="Profil simulé" value={b.role} onChange={e=>change('role',e.target.value)}><option value="lecteur-demo">Lecteur de test</option><option value="invite-demo">Invité sans accès</option></select>
 <label><input type="checkbox" checked={b.panne} onChange={e=>change('panne',e.target.checked)}/> Panne de Schedule_Checker</label>
 {key==='T4'&&<select aria-label="Décision fictive" value={b.decision} onChange={e=>change('decision',e.target.value)}>{['en attente','refus simulé','accord simulé'].map(x=><option key={x}>{x}</option>)}</select>}
 <button disabled={busy||!b.q.trim()} className="go" onClick={run}><Play/>{busy?'En cours…':'Exécuter le test'}</button></div></section>
 {error&&<p>{error}</p>}
 {r&&<><section id="answer"><div className="row"><h2>Résultat　<span>{r.status}</span></h2><small>{data.results[key].task_id===r.task_id?'EXÉCUTION ARCHIVÉE':'NOUVELLE EXÉCUTION'}</small></div>
 <p>{r.question}</p><h3>{r.reponse}</h3><div className="sources">{r.sources.map(s=><span key={s}><FileText/>{s}</span>)}</div>
 {r.approbation&&<p>{r.approbation.ressource} · {r.approbation.decision} · Écriture interdite</p>}
 <footer>{r.appels} appel(s) d’outil　 /　 {r.duree_s.toFixed(6)} s　 /　 {r.effets.length} action réelle</footer></section>
 <section id="trace"><div className="row"><h2><Activity/> Trace d’exécution</h2><code>task_id　{r.task_id}</code></div>
 <table><thead><tr>{['Temps (ms)','Agent','Outil','Statut','Code','Événement'].map(t=><th key={t}>{t}</th>)}</tr></thead><tbody>{r.trace.map((x,i)=><tr key={i}><td>{x.ms}</td><td>{x.agent_id}</td><td>{x.tool}</td><td>{x.status}</td><td>{x.error_code}</td><td>{x.detail}</td></tr>)}</tbody></table></section></>}
 </main></>}
 createRoot(document.querySelector('#root')).render(<App/>)
