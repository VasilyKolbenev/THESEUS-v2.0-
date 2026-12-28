"""Reproducible, bounded PubMed bibliography. Reads metadata only from NCBI E-utilities."""
from datetime import datetime, timezone
from pathlib import Path
import csv, json, time, urllib.parse, urllib.request, re
from html import unescape

HERE=Path(__file__).resolve().parent
LIMIT_DATE='2026/12/21'
QUERIES={
 'lancet':('The Lancet и журналы семейства', '(Lancet[jour] OR "Lancet Neurol"[jour] OR "Lancet Psychiatry"[jour] OR "Lancet Healthy Longev"[jour] OR "Lancet Respir Med"[jour]) AND (consciousness[ti] OR unconsciousness[ti] OR "near death"[tiab] OR "intraoperative awareness"[tiab] OR "awareness during"[tiab] OR lucidity[tiab] OR "vegetative state"[ti] OR "minimally conscious"[ti] OR "minimally conscious state"[tiab] OR "conscious brain"[ti])'),
 'nde':('Околосмертные переживания', '"near death experience*"[tiab] OR "near death phenomena"[tiab] OR "recalled experience* of death"[tiab] OR "out of body experience*"[ti] OR "veridical perception*"[tiab]'),
 'cpr':('Остановка сердца и реанимация', '(resuscitation[tiab] OR "cardiac arrest"[tiab] OR CPR[tiab]) AND ("CPR-induced consciousness"[tiab] OR "resuscitation-induced consciousness"[tiab] OR "awareness during resuscitation"[tiab] OR "consciousness during"[tiab] OR "consciousness in cardiac arrest"[tiab] OR "consciousness during resuscitation"[tiab] OR "awareness during cardiac arrest"[tiab] OR "near death"[tiab] OR "recalled experiences"[tiab] OR "AWARE II"[tiab])'),
 'dying':('Активность умирающего мозга', '"dying brain"[tiab] OR "brain during dying"[tiab] OR "terminal spreading depolarization"[tiab] OR (("withdrawal of life support"[tiab] OR "circulatory arrest"[tiab] OR "withdrawal of life-sustaining"[tiab] OR "cardiac arrest"[ti]) AND (gamma[tiab] OR "electrocerebral silence"[tiab] OR "brain activity"[tiab] OR "cortical activity"[tiab]))'),
 'anaesthesia':('Наркоз, связь и воспоминания', '"intraoperative awareness"[tiab] OR "awareness during general anaesthesia"[tiab] OR "awareness during general anesthesia"[tiab] OR "accidental awareness"[tiab] OR "isolated forearm technique"[tiab] OR "connected consciousness"[tiab] OR "awareness with recall"[tiab] OR "intraoperative recall"[tiab]'),
 'lucid':('Ясность при деменции и в конце жизни', '"terminal lucidity"[tiab] OR "paradoxical lucidity"[tiab] OR "lucid episode*"[tiab] OR "episodes of lucidity"[tiab] OR "unexpected lucidity"[tiab] OR "terminal rally"[tiab] OR ((dementia[tiab] OR Alzheimer*[tiab] OR dying[tiab] OR hospice[tiab]) AND (lucidity[tiab] OR "lucid interval*"[tiab] OR "lightening up"[tiab]))'),
 'tubulin':('Микротрубочки и анестетики', '(microtubul*[tiab] OR tubulin[tiab]) AND (consciousness[tiab] OR "loss of righting"[tiab] OR "general anesthetic*"[tiab] OR "general anaesthetic*"[tiab] OR "anesthetic binding"[tiab] OR "inhalational anesthetic*"[tiab] OR "anesthetic sensitivity"[tiab] OR "anaesthetic sensitivity"[tiab])'),
 'quantum':('Квантовые гипотезы', '(quantum[ti] AND (consciousness[ti] OR "brain"[ti] OR microtubul*[ti] OR tubulin[ti])) OR "orch or"[tiab] OR "orchestrated objective reduction"[tiab] OR ((microtubul*[tiab] OR tubulin[tiab] OR "brain function"[tiab] OR "brain tissue"[tiab]) AND (entanglement[tiab] OR "quantum coherence"[tiab] OR "superradiance"[tiab] OR decoherence[tiab] OR "non-classical"[tiab]))'),
 'receiver':('Гипотезы приёмника и нелокальности', '"nonlocal consciousness"[tiab] OR "non-local consciousness"[tiab] OR "transmission theory of consciousness"[tiab] OR "brain as a receiver"[tiab] OR "filter theory of consciousness"[tiab] OR ("consciousness"[ti] AND ("brain-independent"[tiab] OR "nonlocal"[tiab] OR "non-local"[tiab] OR "beyond the brain"[tiab] OR "survival of consciousness"[tiab] OR "brain as a filter"[tiab] OR "after death"[tiab]))'),
 'covert':('Скрытое сознание и проверка контакта', '"cognitive motor dissociation"[tiab] OR "covert consciousness"[tiab] OR "covert awareness"[tiab] OR "willful modulation of brain activity"[tiab] OR "perturbational complexity index"[tiab] OR (("deep brain stimulation"[ti] OR "thalamic stimulation"[ti]) AND (consciousness[tiab] OR "minimally conscious"[tiab]))'),
 'models':('Теории, саморепрезентация и ИИ', '("consciousness"[ti] AND ("global workspace"[tiab] OR "global neuronal workspace"[tiab] OR "integrated information theory"[tiab] OR "artificial intelligence"[ti] OR "artificial consciousness"[ti] OR "machine consciousness"[ti] OR "self model"[tiab] OR "predictive processing"[tiab])) OR ("sense of agency"[ti] AND (prediction[tiab] OR comparator[tiab] OR self[tiab]))'),
 'additional':('Уточняющий поиск по соседним словам',
   '(("consciousness resuscitation"[tiab:~3] OR "awareness resuscitation"[tiab:~3] OR "awareness cardiac arrest"[tiab:~4] OR "consciousness cardiac arrest"[tiab:~4] OR "AWARE II"[tiab:~0]) AND (resuscitation[tiab] OR "cardiac arrest"[tiab])) '
   'OR "brain dying"[tiab:~1] OR "terminal spreading depolarization"[tiab:~2] OR "terminal rally"[tiab:~0] OR "willful modulation brain activity"[tiab:~2] '
   'OR (consciousness[tiab] AND ("transmission theory consciousness"[tiab:~3] OR "brain receiver"[tiab:~3] OR "filter theory consciousness"[tiab:~3] OR "brain filter"[tiab:~3] OR "nonlocal mind"[tiab:~2] OR "consciousness beyond brain"[tiab:~3])) '
   'OR ("dying human brain"[tiab:~2] OR "dying brain"[tiab:~3]) AND (gamma[tiab] OR electroencephalogra*[tiab])'),
 'context':('Дополнительные работы из ссылок и ручного поиска',
      ' OR '.join(p+'[pmid]' for p in '37126719 29331091 32761206 25447435 17671503 24070914 20130250 12239558 26982728 21848460 23946194 17482480 36968538 41219038 40307561 38806961 37821233 11088215 23940340 36160593 40627511 40627517 42719279 31229433 40748700 41665893 39141852'.split())),
}

def get(op,**params):
    params.update(db="pubmed",retmode="json",tool="NousLiteratureIndex")
    url="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"+op+".fcgi?"+urllib.parse.urlencode(params)
    for attempt in range(5):
        time.sleep(.48+attempt*2)
        try:
            with urllib.request.urlopen(url,timeout=45) as r:
                body=json.load(r)
            if "error" in body:
                raise ValueError(body["error"])
            return body
        except (ValueError,OSError) as exc:
            if attempt==4:
                raise
            print("Retry",op,str(exc)[:65],flush=True)


def save(path,data):
    temp=path.with_suffix(".part")
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
    temp.replace(path)


def search():
    cache=HERE.parent/'runtime'/'pubmed'
    cache.mkdir(exist_ok=True,parents=True)
    records={}
    queries={}
    for code,(topic,expr) in QUERIES.items():
        term='('+expr+') AND ("1800/01/01"[dp] : "'+LIMIT_DATE+'"[dp])'
        qcache=cache/(code+'.json')
        stored=json.loads(qcache.read_text(encoding="utf-8")) if qcache.exists() else {}
        if stored.get("term")==term:
            result=stored["data"]
        else:
            result=get("esearch",term=term,retmax=9999)['esearchresult']
            save(qcache,dict(term=term,data=result,at=datetime.now(timezone.utc).isoformat()))
        ids=result["idlist"]
        if len(ids)!=int(result["count"]):
            raise ValueError("Subdivide query "+code)
        print(code,len(ids),result.get('warninglist',''),flush=True)
        queries[code]=dict(topic=topic,query=term,translated=result.get("querytranslation"),
                           count=len(ids),warnings=result.get("warninglist"),errors=result.get("errorlist"))
        for pmid in ids:
            records.setdefault(pmid,[]).append(code)
    print("Unique",len(records),flush=True)
    ids=sorted(records,key=int,reverse=True)
    save(cache/"found.json",dict(queries=queries,ids=records))
    rows=[]
    previous=HERE/'bibliography.json'
    indexed={}
    if previous.is_file():
        indexed={r["pmid"]:r for r in json.loads(previous.read_text(encoding="utf-8"))["rows"]}
    for start in range(0,len(ids),150):
        group=ids[start:start+150]
        part=cache/f"records-{start}.json"
        data=json.loads(part.read_text(encoding="utf-8")) if part.exists() else {}
        if set(data)!=set(group):
            missing=[p for p in group if p not in indexed]
            full=get("esummary",id=','.join(missing),version='2.0')['result'] if missing else {}
            data={p:indexed[p] for p in group if p in indexed}
            for pmid in missing:
                r=full.get(pmid,{})
                if not r.get("title") and not r.get("source"):
                    raise ValueError(f'Missing metadata {pmid}')
                title=re.sub(r"<[^>]{1,30}>","",unescape(r.get('title','')))
                keys={item["idtype"]:item['value'] for item in r.get("articleids",[])}
                data[pmid]=dict(pmid=pmid,title=' '.join(title.split()),journal=r.get('source',''),
                                date=r.get('pubdate',''),author=next((x.get('name','') for x in r.get('authors',[])), ''),
                                doi=keys.get('doi',''),pmc=keys.get('pmc',''),type=" | ".join(r.get("pubtype",[])),
                                url="https://pubmed.ncbi.nlm.nih.gov/"+pmid+"/")
            save(part,data)
            print("Metadata",start+len(group),flush=True)
        for key in group:
            rows.append(dict(data[key],topics=records[key]))
    save(HERE/"bibliography.json",dict(fetched=datetime.now(timezone.utc).isoformat(),cutoff=LIMIT_DATE,
                                       queries=queries,rows=rows))
    with (HERE/'pubmed.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';')
        writer.writeheader()
        for row in rows:
            safe=dict(row,topics=' | '.join(row['topics']))
            writer.writerow({k:("'"+s if s.lstrip().startswith(('=','+','-','@')) else s) for k,s in safe.items()})


if __name__=="__main__":
    search()
