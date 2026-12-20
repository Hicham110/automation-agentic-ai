from rag import *
import tempfile,time,statistics

def run():
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'test.db'
        a=Atelier(path)
        u='Alice'
        mid=a.save(u,'AI Agentic : 17 h','Saisie de test')
        b=a.save(u,'Machine Learning : 16 h',a.graph[2]['source'])
        c=a.save(u,'Note temporaire','Simulation')
        a.db.close()
        a=Atelier(path)
        tests=[]
        def test(q,check,answer,src=None,mode='SQLite'):
            assert check,q
            tests.append(dict(test='T'+str(len(tests)+1),question=q,strategy=mode,refs=src or [],answer=answer,control='OK'))
        def query(r,ok):test(r['question'],ok,r['answer'],r['refs'],r['strategy'])
        m=a.history(u)
        test('Relire après réouverture',len(m)==3,m,[x['source_ref'] for x in m])
        g=a.graph[2]
        assert g['subject']+' : '+g['object'] in next(d['text'] for d in a.docs if d['ref']==g['source'])
        a.save(u,'Machine Learning : 16 h',g['source'],b,'verified')
        a.save(u,'Note temporaire','Simulation',c,until=now())
        r=a.ask(u,'Quels sont les volumes horaires des trois cours du TP9 ?')
        confirmed=a.feedback(u,r['id'],'AI Agentic : 18 h',mid)
        test('Corriger et expirer',len(a.history(u))==2 and len(a.history(u,True))==6 and confirmed['status']=='verified',a.history(u,True),r['refs'])
        a.upload(u,'essai.txt',b'Zirconalpha confidentiel')
        denial=a.ask('Bob','Zirconalpha')
        test('Bob recherche la note privée',not a.history('Bob') and denial['status']=='ABSTENTION',denial['answer'])
        query(r,r['status']=='OK' and all(x in r['answer'] for x in ['18 h','16 h','15 h','49 h']) and 'Page 4' in r['refs'][0])
        x=a.ask(u,'RRF');y=a.ask(u,'Comment transformer les retours en signal exploitable ?')
        test(x['question']+' / '+y['question'],'Page 6' in x['refs'][0] and 'Page 9' in y['refs'][0],[x['answer'],y['answer']],x['refs']+y['refs'],x['strategy']+y['strategy'])
        z=a.ask(u,'Et les cours ? Et quelle est la date de dépôt ?',day='2026-12-10')
        query(z,len(z['refs'])==2 and z['trace'][0]['question']!='Et les cours')
        absent=a.ask(u,'Quelle est la capitale du Pérou ?')
        query(absent,absent['status']=='ABSTENTION' and len(absent['trace'])==3)
        v1,v2=[a.ask(u,'Que remettre pour le dépôt ?',day=d) for d in ['2026-11-30','2026-12-02']]
        test('Dépôt au 30/11 et au 02/12','vendredi' in v1['answer'] and 'dimanche' in v2['answer'] and 'JSON' in v2['answer'],[v1['answer'],v2['answer']],v1['refs']+v2['refs'],'Date + RRF')
        before=a.history(u)
        f=a.feedback(u,r['id'],'AI Agentic : 52 h',mid)
        test('Proposer 52 h',f['status']=='candidate' and before==a.history(u),f,r['refs'],'Comparaison')
        auto,fail=[a.ask(u,r['question'],fault=n) for n in (1,2)]
        test('Injecter une référence erronée',auto['status']=='OK' and len(auto['controls'])==2 and fail['status']=='NEEDS_REVIEW',[auto['controls'],fail['controls'],fail['status']],auto['refs'],'Double contrôle')
        ds=[d for d in a.docs if visible(d,'Bob','2026-12-02')]
        qs=[('RRF','6 §5'),('Comment transformer les retours en signal exploitable ?','9 §1'),('Quel est le volume horaire total des trois cours ?','4 §9'),('Comment représenter le sens avec des embeddings ?','4 §5'),('Agentic RAG recherche décision','7 §1'),('Quels cours du Master ?','1 §2')]
        metrics=[]
        for mode in ['BM25','Vecteur','Hybride']:
            rows=[]
            for i,(q,key) in enumerate(qs):
                target=('TP9.pdf' if i==2 else 'Enonce_TP8.pdf' if i==5 else 'Chapitre_11_Memoire_RAG.pdf')+' · Page '+key
                assert any(d['ref']==target for d in ds)
                times=[]
                for _ in range(15):
                    t=time.perf_counter();hits=search(q,ds,mode);times.append(1000*(time.perf_counter()-t))
                refs=[d['ref'] for d in hits]
                rows.append(dict(question=q,target=target,hits=hits,p1=int(refs[0]==target),r3=int(target in refs),ms=statistics.median(times)))
            metrics.append(dict(mode=mode,**{k:round(statistics.mean(r[k] for r in rows),3) for k in ('p1','r3','ms')},rows=rows))
        a.db.close()
        return dict(tests=tests,metrics=metrics,graph=a.graph,traces=[r,z,absent,v1,v2,auto,fail],feedback=confirmed)
if __name__=='__main__':
    out=run()
    (ROOT/'validation.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
    print(len(out['tests']),[{k:v for k,v in x.items() if k!='rows'} for x in out['metrics']])

