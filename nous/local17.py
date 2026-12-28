"""Local CPU inference. Explicit constrained decoding of three action tokens.
No scripts, remote APIs, tool invocation, private conversation or automatic orders.
"""
import hashlib
from pathlib import Path
import sys
import time
from functools import lru_cache
from threading import Lock
from .economy import ROOT,World,GOODS,PEOPLE

DIR=ROOT/'runtime'/'brains'
LOCK=Lock()
CHECK={'model_int8.onnx':'d93222c672992a398eeea3a4a1ca025738efd9a18ba5f1691419ff8ae23a8e75',
       'tokenizer.json':'e7a95fce95bf5b0946d0ddb3f9d7caa030b7e850bbe92b0edb26bcf563e9f3d5'}
def prompt(o):
    mind=o.get('self')
    labels=lambda v:' '.join(f'{k}{n}' for k,n in zip(GOODS,v))
    private=''
    if mind:
        private=' Priority '+dict(zip(['запасы','прогноз','взаимопомощь','отдых'],['reserve','forecast','help','rest']))[mind['value']]+'.'
        if mind['recent']:
            private+=' Previous job/sale/bid '+mind['recent'][-1]['choice']+'. Last stock '+labels(mind['recent'][-1]['actual'])+'.'
            private+=' Bid success rates '+labels(mind['buySuccess'])+'.'
    market=' '.join(str(x['actor'])+':'+x['sell']+'/'+x['buy'] for x in o['public'])
    return ('<|im_start|>system\nManage a town. You need 6 of EACH good per round. '
            'F food, T tools, E energy. Choose one job to produce, one good to sell 6, one to buy 6. X skips a trade. '
            'Reply with three letters, job sale bid.<|im_end|>\n<|im_start|>user\n'
            f'Town {o["actor"]}.{private} Last offers/bids {market}. Stock {labels(o["stock"])}. '
            f'Job yields {labels(o["output"])}. Cash {o["cash"]}. /no_think<|im_end|>\n'
            '<|im_start|>assistant\n<think>\n\n</think>\n\n')

class Local:
    def __init__(self):
        for name,digest in CHECK.items():
            with (DIR/name).open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError('model integrity')
        for d in ['lib','ort']:
            path=str(DIR/d)
            if path not in sys.path:sys.path.insert(0,path)
        import onnxruntime as rt
        from tokenizers import Tokenizer
        import numpy as np
        self.np=np
        options=rt.SessionOptions()
        options.intra_op_num_threads=4
        options.inter_op_num_threads=1
        options.add_session_config_entry('session.intra_op.allow_spinning','0')
        options.enable_cpu_mem_arena=False
        options.enable_mem_pattern=False
        self.net=rt.InferenceSession(str(DIR/'model_int8.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
        self.tok=Tokenizer.from_file(str(DIR/'tokenizer.json'))
        self.names=[x.name for x in self.net.get_inputs() if x.name.startswith('past_')]
        assert len(self.names)==56

    def decide(self,o):
        np=self.np
        tokens=self.tok.encode(prompt(o)).ids
        n=0
        kv=[np.zeros((1,8,0,128),np.float32)]*56
        choices=[]
        for step in range(3):
            length=len(tokens)
            inp=dict(input_ids=np.array([tokens],np.int64),attention_mask=np.ones((1,n+length),np.int64),
                     position_ids=np.arange(n,n+length,dtype=np.int64)[None,:],**dict(zip(self.names,kv)))
            scores,*kv=self.net.run(None,inp)
            n+=length
            legal=GOODS
            if step==1:
                legal=''.join(g for j,g in enumerate(GOODS) if g==choices[0] or o['stock'][j]>=6)+'X'
            elif step==2:legal=GOODS+'X' if o['cash']>=6 else 'X'
            options={c:self.tok.encode((' ' if step else '')+c).ids for c in legal}
            assert all(len(v)==1 for v in options.values())
            winner=max(legal,key=lambda c:float(scores[0,-1,options[c][0]]))
            choices.append(winner)
            tokens=options[winner]
            del scores
        return dict(job=choices[0],sell=choices[1],buy=choices[2],goal='',forecast=None,note='',next='',basis='')

@lru_cache(maxsize=1)
def model():return Local()

if __name__=='__main__':
    w=World()
    for _ in range(2):
        start=time.monotonic()
        moves=[model().decide(w.observe(i)) for i in PEOPLE]
        w.run(moves)
        print([a['job']+a['sell']+a['buy'] for a in moves],w.stock,w.tot,round(time.monotonic()-start,2),flush=True)
