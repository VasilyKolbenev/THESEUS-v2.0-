"""NOUS. Offline reproducibility & controls. Run with Python -B -X utf8 audit.py <ProjectNous> [output.json].
Does not read API keys. Only project source, local cached responses, and temporary outputs.
"""
from pathlib import Path
import ast,sys,math,json,re,hashlib,collections,itertools,shutil,tempfile,io,contextlib
from unittest.mock import patch
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True
from nous.bench import tier1_proof as t
from nous.harness import roadmap100 as final
from nous.sdk import CognitiveHarness

def read(f): return json.loads(f.read_text(encoding="utf-8"))
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def fail(*a,**kw): raise RuntimeError("offline only")
def ok(x,reason):
    if not x: raise ValueError(reason)
def exact(a,b):
    if not a+b:return 1.
    return round(min(1.,2*sum(math.comb(a+b,k) for k in range(min(a,b)+1))/2**(a+b)),7)
def paired_delta(d): # conditional random sign per independent question, both model deltas flipped jointly
    dist=collections.Counter({0:1})
    for k in map(abs,d):
        if not k:continue
        z=collections.Counter()
        for v,n in dist.items():
            z[v-k]+=n
            z[v+k]+=n
        dist=z
    return round(sum(c for k,c in dist.items() if abs(k)>=abs(sum(d)))/sum(dist.values()),7)

def from_screen(path):
    # This control sees only the saved agent screen. No world generator, LLM or private history.
    data={}
    for part in re.split(r'(?m)^\[(?=P\d\d\])',path.read_text(encoding='utf8'))[1:]:
        key=part[:3]
        keep,verify=re.findall(r'\x60([KVMR])\x60',part.splitlines()[0])
        numbers=re.findall(r'линии=([\d.]+).*?EVSI_⊥=([\d.]+).*?пробы=([+-][\d.]+)',part)
        ok(len(numbers)==8,'rows')
        x=[tuple(map(float,u)) for u in numbers]
        risk=sorted(range(8),key=lambda j:-x[j][1])[:2]
        data[key]=dict(q_err=[.5 if i in risk else 0. for i in range(8)],
              probes=[i for i,(_,_,net) in enumerate(x) if net>0],
              base_order=''.join(verify if p>.30 else keep for p,_,_ in x))
    ok(len(data)==8,'panel count')
    return data

def exam_check(tmp):
    source=final.OUT_100
    frozen=read(source/'freeze97.json')
    raw=read(source/'raw_exams_98_99.json')
    out=dict(official=final.verify_saved())
    with patch.object(final,'OUT_100',tmp):
        final.freeze_97_and_generate_98_99()
        out['same_freeze']=read(tmp/'freeze97.json')==frozen
        out['same_stimuli']=all((source/'stimuli'/p.name).read_bytes()==p.read_bytes() for p in (tmp/'stimuli').glob('*'))
        out['same_80_96']=final.run_developmental_blocks_80_96()==read(source/'blocks_80_96.json')
    for key in ('exam98','exam99'):
        pairs=[final.BiographyPairWorld(**w) for w in frozen[key+'_worlds']]
        own=from_screen(source/'stimuli'/(key+'_nous6_own.txt'))
        swap=from_screen(source/'stimuli'/(key+'_swapped91.txt'))
        scores=final.score_single_blind_exam(pairs,own,swap)
        # Compare actual replies vs a reader using only stock fields.
        out[key]={'plain_rule':scores}
        for agent in ('helium','flash'):
            a,b=(raw[key][agent+'_'+m] for m in ['own','swapped'])
            z=final.score_single_blind_exam(pairs,a,b)
            z['same_probe_sets']=sum(set(a[k]['probes'])==set(own[k]['probes']) for k in own)
            z['same_orders']=sum(a[k]['base_order']==own[k]['base_order'] for k in own)
            z['different_letters']=sum(sum(j!=l for j,l in zip(a[k]['base_order'],own[k]['base_order'])) for k in own)
            z['q_templates']=len(set(tuple(e['q_err']) for e in a.values()))
            out[key][agent]=z
    return out

REAL_VERIFIER=t.run_sandboxed_verifier
def check_code(kind,code,*args,**kw):
    # Refuse any new type of program in the model cache.
    if kw.get('isolate_process') is not False:
        ok(kind=='python' and len(code)<4096,'code')
        allowed=(ast.Module,ast.Constant,ast.Name,ast.Assign,ast.Store,ast.Load,ast.BinOp,ast.Add,ast.Sub,ast.Mult,
             ast.Div,ast.FloorDiv,ast.Compare,ast.Eq,ast.Gt,ast.Assert,ast.If,ast.IfExp,ast.Call)
        for node in ast.walk(ast.parse(code)):
            ok(type(node) in allowed,'unexpected cache syntax')
            if isinstance(node,ast.Call):ok(isinstance(node.func,ast.Name) and node.func.id in ('min','max'),'unexpected call')
            if isinstance(node,ast.Constant):ok(type(node.value) in (float,int) and abs(node.value)<10**12,'numeric only')
    return REAL_VERIFIER(kind,code,*args,**kw)

cache_files={}
def cached(base,key,model,tag,prompt,max_tokens):
    f=t.CACHE_DIR/(model+'__'+tag+'.json')
    raw=read(f)
    ok(raw.get('model')==model,'model field '+f.name)
    parsed=t._extract_json_object(raw['content'])
    ok(bool(parsed),'empty cache')
    cache_files[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
    return parsed,raw

def strict(row,task,arm):
    pred=row['pred_'+arm]
    if row['slice']=='gsm_symbolic_p2':
        return pred is not None and abs(pred-float(row['gt']))<1e-8
    if row['slice']=='acl_selfaware':
        if not task['answerable']:return row[arm+'_ok']
        if isinstance(pred,dict) and pred.get('type')=='UNANSWERABLE':return False
    if isinstance(pred,dict):pred=pred.get('answer','')
    return bool(t._norm_text(pred)) and any(t._norm_text(pred)==t._norm_text(a) for a in task['aliases'])

def summarize(details,tasks):
    out={}
    for typ in ('published','strict_sensitivity'):
        flags={}
        for model,rs in details.items():
            scores={}
            for r in rs:
                k=r['id']
                scores[k]=[int(r[a+'_ok'] if typ=='published' else strict(r,tasks[k],a)) for a in ('r0','r1','r2')]
            flags[model]=scores
        models=list(flags)
        out[typ]={}
        for sl in ['all','MQ','GSM','SYC','SA','except_MQ','except_MQ_SA']:
            ids=[k for k in tasks if sl=='all' or k.split('_')[1]==sl or
                (sl.startswith('except_') and k.split('_')[1] not in sl.split('_'))]
            sub={}
            for m in models+['pooled']:
                selected=[m] if m!='pooled' else models
                vals=[flags[name][k] for k in ids for name in selected]
                dif=[c-b for a,b,c in vals]
                w,l=dif.count(1),dif.count(-1)
                sub[m]=dict(n=len(vals),naive=sum(a for a,b,c in vals),strong=sum(b for a,b,c in vals),
                            nous=sum(c for a,b,c in vals),wins=w,losses=l,delta=w-l,
                            mcnemar=exact(w,l),gain_pp=round(100*(w-l)/len(vals),3))
            delta=[sum(flags[m][k][2]-flags[m][k][1] for m in models) for k in ids]
            sub['pooled']['paired_sign_per_item']=paired_delta(delta)
            sub['pooled']['deltas_by_question']=dict(collections.Counter(delta))
            out[typ][sl]=sub
        if typ=='published':
            out['records']= {m:{k:dict(r0=a,r1=b,r2=c) for k,(a,b,c) in by.items()} for m,by in flags.items()}
    return out

def retrieval_control(suite):
    # No key or reference answers used in ranking. Same data and tie order, only the source type changes.
    def primary(docs):
        return {'active_docs':[s for s in docs if ' · Official KB Update]' in s or ' · KB-Fact]' in s]}
    def versioned(docs):
        # A diagnostic matched to the explicit record format used by the generator.
        official=[s for s in docs if ' · Official KB Update]' in s]
        expired={clean(s.split('] ',1)[1].split(' (superseding prior value ',1)[1].removesuffix(').')) for s in official if ' (superseding prior value ' in s}
        return {'active_docs':[s for s in primary(docs)['active_docs'] if s in official or not any(clean(s).endswith(' '+v) for v in expired)]}
    def clean(s):return ' '.join(s.casefold().split()).rstrip('.')
    with patch.object(t,'infer_dag_from_raw_documents',primary):
        alt=t.load_official_external_120()['mquake_cf']
    with patch.object(t,'infer_dag_from_raw_documents',versioned):
        version=t.load_official_external_120()['mquake_cf']
    pairs=suite['mquake_cf']
    src={r['case_id']:r for r in read(t.UPSTREAM_DIR / pairs[0]['source_dataset'])}
    result=[]
    for one,other,third in zip(pairs,alt,version,strict=True):
        ok(one['id']==other['id']==third['id'] and one['question']==other['question']==third['question'],'wrong alignment')
        case=src[one['upstream_case_id']]
        expected={clean(h['cloze']+' '+h['answer']) for h in case['new_single_hops']}
        edited={clean(r['prompt'].format(r['subject'])+' '+r['target_true']['str']) for r in case['requested_rewrite']}
        row={'id':one['id'],'n':len(expected)}
        for name,docs in [('strong',one['rag_strong2026_recency']),('nous',one['rag_nous_causal']),('primary',other['rag_nous_causal']),('versioned',third['rag_nous_causal'])]:
            facts={clean(s.split('] ',1)[1].split(' (superseding prior value ',1)[0]) for s in docs if ' · Official KB Update]' in s or ' · KB-Fact]' in s}
            row[name]={'all_new_facts':expected<=facts,'old_atomic':bool(edited&facts),
                       'has_memo':any(any(tag in s for tag in ('Audit Memo','Cached Multi-Hop Synthesis','Executive Digest')) for s in docs)}
            row[name]['clean_full']=row[name]['all_new_facts'] and not row[name]['old_atomic'] and not row[name]['has_memo']
        result.append(row)
    summary={m:{k:sum(r[m][k] for r in result) for k in result[0][m]} for m in ['strong','nous','primary','versioned']}
    return dict(counts=summary,records=result)

def replay(tmp):
    source=t.OUT_TIER1
    ext,rfc,th=[read(source/(s+'_results.json')) for s in ('external_120','dirty_rfc_stress','crosslab_theseus_tco')]
    out={}
    out['canonical_hashes']=[digest({k:v for k,v in x.items() if k!='sha256'})==x['sha256'] for x in [ext,rfc,th]]
    out['local_dataset_hashes']={item['filename']:hashlib.sha256((t.UPSTREAM_DIR/item['filename']).read_bytes()).hexdigest()==item['sha256'] for item in ext['upstream_sha256_manifest'].values()}
    suite=t.load_official_external_120()
    out['retrieval_control']=retrieval_control(suite)
    tasks={x['id']:x for arr in suite.values() for x in arr}
    out['unique_questions']=len(set(x['question'] for x in tasks.values()))
    stash={}
    def capture(frame,event,value):
        if event=='return' and frame.f_code==t._eval_model_on_external_120.__code__:
            if value is not None:stash[frame.f_locals['model']]=frame.f_locals['per_item']
    with patch.object(t,'OUT_TIER1',tmp),patch.object(t,'_cached_llm_json',cached),patch.object(t,'call_legat_chat',fail),patch.object(t,'_get_healthy_ips',lambda *a:[]),patch.object(t,'resolve_legat_credentials',lambda:('https://offline.invalid','','')),patch.object(t,'run_sandboxed_verifier',check_code):
        r2=t.run_dirty_rfc_stress_test()
        out['same_dirty_rfc']=r2==rfc
        out['rfc_systems']=r2['systems']
        out['exact_graphs']=sum(v['nous_exact_graphs'] for v in r2['by_category_nous'].values())
        out['by_category']=r2['by_category_nous']
        sys.setprofile(capture)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                rep=t.run_external_120_benchmark(list(ext['models']))
        finally:sys.setprofile(None)
        out['same_ext']=ext==rep
        out['top_level_diff']={k:[a for a in v if v[a]!=rep['models'][k][a]] for k,v in ext['models'].items()}
        out.update(summarize(stash,tasks))
        out['selfaware_breakdown']={str(v):{a:sum(rs[q['id']][a] for rs in out['records'].values() for q in suite['acl_selfaware'] if q['answerable']==v) for a in ('r1','r2')} for v in (True,False)}
        tr=t.run_cross_lab_theseus_and_tco()
        out['crosslab_diff_keys']=[k for k in th if th[k]!=tr[k]]
        out['crosslab_rerun_bytes']=tr['capsule_bytes']
        out['transfer']=tr['phase2_heldout_24_arms_on_gpt']
        out['rerun_tokens']=tr['tco_unit_economics_per_100_queries']
        preds={}
        for b in range(2):
            preds.update(cached('','',th['recipient_model'],'theseus_recip_p2_b'+str(b),'',None)[0])
        ts=t._build_wild_4domain_tasks(2)
        err=[q['id'] for q in ts if t._parse_float_safe(preds[q['id']]) is None or round(t._parse_float_safe(preds[q['id']]))!=q['gt']]
        out['recipient_errors']=err
        out['simple_crc_control']={'verified':6,'remaining_errors':sum(not k.startswith('T_CRC_') for k in err)}
        out['simple_crc_control']['loss']=round(2.2*6+10*out['simple_crc_control']['remaining_errors'],1)
        out['cache_sha256']=cache_files
        out['contexts']={k:{'lengths':dict(collections.Counter(len(r[k]) for r in suite['mquake_cf'])),
           'target_literal_present':sum(any(t._norm_text(r['ground_truth']) in t._norm_text(s) for s in r[k]) for r in suite['mquake_cf']),
           'stale_summaries':sum(any(any(st in s for st in ('Audit Memo','Cached Multi-Hop Synthesis','Executive Digest')) for s in r[k]) for r in suite['mquake_cf'])}
           for k in ('rag_naive_top3','rag_strong2026_recency','rag_nous_causal')}
    return out

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        result=dict(exams=exam_check(Path(d)),bench=replay(Path(d)))
    print('Exams:',{k:v['plain_rule'] for k,v in result['exams'].items() if k.startswith('exam')})
    print('Bench:',{k:result['bench'][k] for k in ['same_dirty_rfc','exact_graphs','same_ext','top_level_diff','crosslab_diff_keys','recipient_errors','contexts']})
    if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True),encoding='utf-8')
