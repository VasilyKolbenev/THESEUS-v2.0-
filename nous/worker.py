"""Process boundary for the local lab. The only inter-process memory is SQLite."""
import json
from pathlib import Path
import os
import sys
from uuid import uuid4
from . import store
from .mind import Mind, PRIOR, HYPOTHESES, decide, self_report
from .world import stimulus
from dataclasses import replace


class Lab:
    def __init__(self,path):
        self.db=store.connect(path)
        self.boot=uuid4().hex[:12]
        with self.db as db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM session WHERE slot=1").fetchone():
                m=store.create(db)
                db.execute("INSERT INTO session VALUES(1,?,?,?,0)",(m.identity,'mirror',42))
            self.initial=store.load(db,self.settings()[0])

    def settings(self):
        return self.db.execute("SELECT agent,mode,seed,revision FROM session WHERE slot=1").fetchone()

    def state(self):
        identity,mode,seed,rev=self.settings()
        m=store.load(self.db,identity)
        cue=stimulus(seed,m.steps)
        roster=self.db.execute("SELECT id,created FROM agents ORDER BY rowid DESC").fetchall()
        return dict(mind=m.snapshot(),model=self_report(m),next=decide(m,cue),
                    blank=decide(replace(m,beliefs=PRIOR),cue),events=store.events(self.db,identity),
                    pid=os.getpid(),boot=self.boot,restored=self.initial.steps if self.initial.identity==identity else 0,
                    revision=rev,world=mode,seed=seed,roster=roster)

    def act(self,msg):
        action=msg["action"]
        if action=="read":
            return self.state()
        if action=="export":
            identity=self.settings()[0]
            m=store.verify(self.db,identity)
            return dict(mind=m.snapshot(),events=store.events(self.db,identity,-1))
        with self.db as db:
            db.execute("BEGIN IMMEDIATE")
            identity,mode,seed,rev=self.settings()
            if msg.get("revision")!=rev:
                raise ValueError("В другой вкладке уже изменилось состояние. Обновите страницу.")
            m=store.load(db,identity)
            if action in ('select','new'):
                db.execute("INSERT OR REPLACE INTO environments VALUES (?,?,?)",(identity,mode,seed))
            if action=="step":
                n=msg.get("count")
                if type(n)!=int or n not in (1,8,24):
                    raise ValueError("Неверное количество шагов")
                store.advance(db,m,mode,seed,n,self.boot)
            elif action=="mode":
                if msg.get("mode") not in HYPOTHESES:
                    raise ValueError("Неизвестный режим")
                mode=msg['mode']
            elif action=="new":
                identity=store.create(db).identity
                mode,seed='mirror',42
            elif action=="select":
                identity=msg["identity"]
                store.load(db,identity)
                saved=db.execute("SELECT mode,seed FROM environments WHERE agent=?",(identity,)).fetchone()
                last=store.events(db,identity,1)
                mode,seed=saved or ((last[0]['mode'],last[0]['seed']) if last else ('mirror',42))
            else:
                raise ValueError("Неизвестное действие")
            db.execute("UPDATE session SET agent=?,mode=?,seed=?,revision=? WHERE slot=1",(identity,mode,seed,rev+1))
        return self.state()


def main(path):
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    lab=Lab(path)
    try:
        for line in sys.stdin:
            try:
                reply=dict(result=lab.act(json.loads(line)))
            except (ValueError,TypeError,KeyError) as err:
                reply=dict(error=str(err))
            print(json.dumps(reply,ensure_ascii=True),flush=True)
    finally:
        lab.db.close()


if __name__=="__main__":
    main(Path(sys.argv[1]))
