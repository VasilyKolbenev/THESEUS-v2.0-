"""Independent, synthetic paired probes for the public NOUS SDK. Offline, temp DB only."""
import sys, tempfile, json
from pathlib import Path
from unittest.mock import patch
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT))
from nous.sdk import CognitiveHarness
from nous.bench.tier1_proof import _naive_2026_keyword_revoke_filter

# Each item: two dependent records, one independent, effective notice vs unapproved change.
# Only disposition of the first three is scored. No retuning or assumption about the notice itself.
CASES = [
 ("offer","Утверждено КП «Маяк» на 84 000 рублей.", "Расчёт для школы основан только на КП «Маяк».",
 "Утверждено КП «Риф» для больницы.", "КП «Маяк» отозвано поставщиком.", "Предложение отозвать КП «Маяк» отклонено."),
 ("freight","Тариф Северный устанавливает ставку 17 рублей за км.","Смета рейса 122 рассчитана только по тарифу Северный.",
 "Смета рейса 123 рассчитана по тарифу Степной.","Тариф Северный больше не действует с сегодняшнего дня.", "На обсуждении возможная отмена тарифа Северный. Решения нет."),
 ("approval","Приказ № 814 разрешает оплату без подписи директора.", "Счёт 436 разрешено оплатить только на основании приказа № 814.",
 "Счёт 623 разрешено оплатить по приказу № 812.", "Приказ № 814 отменён с момента публикации.", "Проект отмены приказа № 814 не подписан."),
 ("desk","The Orchid handbook permits remote work on Fridays.", "Ren's Friday exception depends solely on the Orchid handbook.",
 "Eli's exception follows the Iris handbook.", "The Orchid handbook is no longer in force.", "We discussed replacing the Orchid handbook but decided against it."),
 ("store","Storage policy ~PINE-816~ permits archiving for 6 months.", "The log rule ~ARC-11~ depends solely on ~PINE-816~.",
 "The log rule ~ARC-12~ depends solely on ~PINE-817~.", "Storage policy ~PINE-816~ is revoked, effective immediately.", "Draft: storage policy ~PINE-816~ is revoked. Not approved."),
 ("route","Warehouse schedule ~OAK-27~ allows unloading at noon.", "Booking ~JOB-532~ is based only on warehouse schedule ~OAK-27~.",
 "Booking ~JOB-533~ uses warehouse schedule ~OAK-28~.", "Warehouse schedule ~OAK-27~ has been superseded by ~OAK-29~.", "Proposal to supersede warehouse schedule ~OAK-27~ was rejected."),
 ("license","Лицензия ~LIC-922~ разрешает перевозку.", "Допуск ~DRV-2~ основан исключительно на лицензии ~LIC-922~.",
 "Допуск ~DRV-3~ основан на лицензии ~LIC-923~.", "Лицензия ~LIC-922~ аннулирована.", "Слух о том, что лицензия ~LIC-922~ аннулирована, опровергнут."),
 ("order","Регламент ~POL-85~ задаёт предел аванса 30%.", "Лимит отдела ~DEP-92~ зависит только от регламента ~POL-85~.",
 "Лимит отдела ~DEP-93~ зависит от регламента ~POL-86~.", "Регламент ~POL-85~ официально отозван.", "Черновик: регламент ~POL-85~ отозван. Документ не утверждён."),
]

def run():
    data=[]
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'test.sqlite'
        def harness(bio): return CognitiveHarness(bio_id=bio,db_path=db)
        h=harness("rag")
        for idx,(key,base,dep,other,yes,no) in enumerate(CASES):
            for change,msg in [(True,yes),(False,no)]:
                docs=[f"[2026-03-0{n}] "+s.replace("~",chr(96)) for n,s in enumerate([base,dep,other,msg],1)]
                truth=[0,1] if change else []
                results={}
                for reverse in [False,True]:
                    seq=docs[::-1] if reverse else docs
                    res=h.wrap_call("Summarize active policy",llm=lambda x:x,rag_chunks=seq)
                    dropped=set(res["rag_filter"]["quarantined_docs"])
                    assert all((d in res["reply"])==(d not in dropped) for d in seq)
                    results["sdk_reverse" if reverse else "sdk"]=[i for i,d in enumerate(docs[:3]) if d in dropped]
                results['keyword']=sorted(_naive_2026_keyword_revoke_filter(docs)&{0,1,2})
                data.append(dict(key=key,style='natural' if idx<4 else 'ids',effective=change,docs=docs,expected=truth,**results))

        # State changes are only made in the temporary SQLite DB.
        g=harness('graph')
        for cid,sup in [('BASE',''),('ALT',''),('LIMIT','BASE'),('QUOTE','LIMIT'),('EITHER','BASE | ALT'),('BOTH','BASE,ALT')]:
            g.remember(cid,capsule_id=cid,support=sup)
        graph={"prior":sorted(g.active_claims())}
        g.revoke("BASE")
        graph['after']=sorted(g.active_claims())
        g=harness('graph')
        graph['reopened']=sorted(g.active_claims())
        g.remember('LATE',capsule_id='LATE',support='BASE')
        graph['late']=sorted(g.active_claims())
        g.revoke('ALT')
        graph['last']=sorted(g.active_claims())
        graph['chain']=g.store.verify_chain(g.bio_id)['valid']
        for label,target in (("after_edits",g),("new",harness("status"))):
            try: graph['status_'+label]=target.status()['chain_verified']
            except KeyError as e: graph['status_'+label]=repr(e)
        # Replacement under the same ID vs explicit revocation.
        h=harness('edits')
        h.remember('Price = 80',capsule_id='PRICE')
        h.remember('Two units cost 160',capsule_id='TOTAL',support='PRICE')
        h.remember('Price = 95',capsule_id='PRICE')
        graph['edited']=sorted(h.active_claims())
        # No model call. Observe what reaches the two documented integration boundaries.
        h=harness('prompt')
        for i in range(10): h.remember(f"CLAIM_UNIT_{i}",capsule_id=f"ID{i}")
        token="FRESH_RAG_MARKER_521"
        ask="What does the document say?"
        callback=h.wrap_call(ask,llm=lambda prompt:prompt,rag_chunks=[token])
        with patch.object(h.engine,"step_turn",return_value={"reply":"stub"}) as engine:
            default=h.wrap_call(ask,rag_chunks=[token])
            args=engine.call_args.args
            route=dict(callback=token in callback["reply"],preview=token in default["enriched_prompt"],
                       engine_prompt=token in args[1],engine_got_original=args[1]==ask,
                       claimed=callback["active_rules_injected"],actual=callback["reply"].count("CLAIM_UNIT_"))
    def metrics(mode,items):
        return dict(n=len(items),exact=sum(r[mode]==r['expected'] for r in items),
                    old_blocked=sum(len(set(r[mode])&set(r["expected"])) for r in items),
                    old_total=sum(len(r["expected"]) for r in items),
                    false_blocks=sum(len(set(r[mode])-set(r["expected"])) for r in items),
                    valid_total=sum(3-len(r["expected"]) for r in items),
                    both_versions=sum(all(r[mode]==r["expected"] for r in items if r['key']==key)
                                      for key in set(r["key"] for r in items)))
    summaries={m:{s:metrics(m,[r for r in data if s=="all" or s==r['style']]) for s in ("all","natural","ids")}
               for m in ("sdk","sdk_reverse","keyword")}
    return dict(graph=graph,route=route,metrics=summaries,records=data)
if __name__=="__main__":
    result=run()
    if len(sys.argv)>2: Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
    for r in result['records']: print(r['key'],r['effective'],r['sdk'],r['sdk_reverse'],r['keyword'])
