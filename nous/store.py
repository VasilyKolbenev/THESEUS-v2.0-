"""Local event history plus a versioned state checkpoint. No network."""
import json
from pathlib import Path
import sqlite3
from uuid import uuid4
from datetime import datetime, timezone
from .mind import Mind, decide, observe, HYPOTHESES
from .world import stimulus, response


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def encode(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",",":"))


def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=5)
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA synchronous=FULL")
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript("""
      CREATE TABLE IF NOT EXISTS agents(
        id TEXT PRIMARY KEY, created TEXT NOT NULL, state TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS events(
        agent TEXT REFERENCES agents(id), n INTEGER NOT NULL, body TEXT NOT NULL,
        PRIMARY KEY(agent,n));
      CREATE TABLE IF NOT EXISTS environments(
        agent TEXT PRIMARY KEY REFERENCES agents(id), mode TEXT NOT NULL, seed INTEGER NOT NULL);
      CREATE TABLE IF NOT EXISTS session(
        slot INTEGER PRIMARY KEY CHECK(slot=1), agent TEXT REFERENCES agents(id),
        mode TEXT NOT NULL, seed INTEGER NOT NULL, revision INTEGER NOT NULL);
    """)
    return db


def create(db, identity=None):
    m=Mind(identity or uuid4().hex)
    db.execute("INSERT INTO agents VALUES (?,?,?)",(m.identity, stamp(),encode(m.snapshot())))
    return m


def load(db, identity):
    row=db.execute("SELECT state FROM agents WHERE id=?",(identity,)).fetchone()
    if not row:
        raise ValueError("Нет такого наблюдателя")
    m=Mind.load(json.loads(row[0]))
    last=db.execute("SELECT n,body FROM events WHERE agent=? ORDER BY n DESC LIMIT 1",(identity,)).fetchone()
    if (m.identity != identity or m.steps!=(last[0] if last else 0)
            or (last and json.loads(last[1])["after"] != json.loads(row[0]))
            or (not last and m!=Mind(identity))):
        raise ValueError("Снимок и журнал расходятся")
    return m


def advance(db,m,mode,seed,total,boot):
    if mode not in HYPOTHESES or not db.in_transaction or total<1:
        raise ValueError("Нужна транзакция с корректным режимом")
    initial=m
    for _ in range(total):
        cue=stimulus(seed,m.steps)
        decision=decide(m,cue)
        actual=response(mode,seed,m.steps,cue,decision["command"])
        prev=m
        m=observe(m,cue,decision["command"],actual,decision["probing"])
        event=dict(n=m.steps,at=stamp(),process=boot,mode=mode,seed=seed,
                   before=prev.beliefs,decision=decision,actual=actual,after=m.snapshot())
        db.execute("INSERT INTO events VALUES (?,?,?)",(m.identity,m.steps,encode(event)))
    if db.execute("UPDATE agents SET state=? WHERE id=? AND state=?",
                  (encode(m.snapshot()),m.identity,encode(initial.snapshot()))).rowcount!=1:
        raise ValueError("Состояние уже изменилось")
    return m


def events(db,identity,n=24):
    cursor=db.execute("SELECT body FROM events WHERE agent=? ORDER BY n DESC LIMIT ?",(identity,n))
    return [json.loads(row[0]) for row in cursor][::-1]


def verify(db,identity):
    m=Mind(identity)
    for e in events(db,identity,-1):
        cue=stimulus(e["seed"],m.steps)
        d=decide(m,cue)
        result=response(e["mode"],e["seed"],m.steps,cue,d["command"])
        if (e['n']!=m.steps+1 or d!=e["decision"] or e["before"]!=list(m.beliefs) or result!=e["actual"]):
            raise ValueError("Ошибка воспроизведения решения")
        m=observe(m,cue,d['command'],result,d['probing'])
        if encode(m.snapshot())!=encode(e["after"]):
            raise ValueError("Ошибка воспроизведения памяти")
    if load(db,identity)!=m:
        raise ValueError("Не совпадает восстановленное состояние")
    return m
