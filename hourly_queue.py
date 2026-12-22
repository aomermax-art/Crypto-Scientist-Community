"""Generic synthetic experiment queue. No network, credentials, market data, or order execution."""
import hashlib
import json
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
 signature TEXT PRIMARY KEY,
 protocol TEXT NOT NULL,
 state TEXT NOT NULL CHECK(state IN ('PENDING','COMPLETE')),
 total INTEGER NOT NULL CHECK(total > 0)
);
CREATE UNIQUE INDEX IF NOT EXISTS one_pending ON jobs(state) WHERE state='PENDING';
CREATE TABLE IF NOT EXISTS chunks (
 signature TEXT REFERENCES jobs(signature),
 idx INTEGER CHECK(idx >= 0),
 value INTEGER,
 PRIMARY KEY(signature,idx)
);
CREATE TABLE IF NOT EXISTS slots (hour TEXT PRIMARY KEY, signature TEXT, disposition TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS freeze_protocol BEFORE UPDATE OF signature,protocol,total ON jobs
 BEGIN SELECT RAISE(ABORT,'immutable protocol'); END;
CREATE TRIGGER IF NOT EXISTS freeze_complete BEFORE UPDATE ON jobs WHEN OLD.state='COMPLETE'
 BEGIN SELECT RAISE(ABORT,'complete job'); END;
CREATE TRIGGER IF NOT EXISTS freeze_chunk BEFORE UPDATE ON chunks
 BEGIN SELECT RAISE(ABORT,'immutable chunk'); END;
CREATE TRIGGER IF NOT EXISTS no_delete_chunk BEFORE DELETE ON chunks
 BEGIN SELECT RAISE(ABORT,'immutable chunk'); END;
CREATE TRIGGER IF NOT EXISTS no_delete_job BEFORE DELETE ON jobs
 BEGIN SELECT RAISE(ABORT,'immutable job'); END;
"""

def connect(path):
    db = sqlite3.connect(path, timeout=5, isolation_level=None)
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(SCHEMA)
    return db

def digest(protocol):
    # Semantic identity omits time, random seed and tuning parameters.
    identity = {key: protocol[key] for key in ("mechanism", "target", "question")}
    return hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()

def step(path, hour, candidate=None, chunk_budget=1):
    if chunk_budget < 1:
        raise ValueError("chunk budget must be positive")
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            pending = db.execute("SELECT signature,total FROM jobs WHERE state='PENDING'").fetchone()
            if pending:
                sig,total = pending
            else:
                if db.execute("SELECT 1 FROM slots WHERE hour=?",(hour,)).fetchone():
                    db.execute("COMMIT")
                    return "SAME_HOUR_SKIPPED"
                if candidate is None:
                    db.execute("INSERT INTO slots VALUES(?,NULL,'NO_CANDIDATE')",(hour,))
                    db.execute("COMMIT")
                    return "NO_CANDIDATE"
                sig=digest(candidate)
                total=int(candidate["chunks"])
                if not 1<=total<=100:
                    raise ValueError("invalid synthetic chunk count")
                if db.execute("SELECT 1 FROM jobs WHERE signature=?",(sig,)).fetchone():
                    db.execute("INSERT INTO slots VALUES(?,?,'DUPLICATE')",(hour,sig))
                    db.execute("COMMIT")
                    return "DUPLICATE"
                db.execute("INSERT INTO jobs VALUES(?,?,'PENDING',?)",(sig,json.dumps(candidate,sort_keys=True),total))
            finished={row[0] for row in db.execute("SELECT idx FROM chunks WHERE signature=?",(sig,))}
            for i in [j for j in range(total) if j not in finished][:chunk_budget]:
                # Deterministic, meaningless synthetic calculation only.
                db.execute("INSERT INTO chunks VALUES(?,?,?)",(sig,i,(i+1)**2))
                finished.add(i)
            status="COMPLETE" if len(finished)==total else "PENDING"
            if status=="COMPLETE":
                db.execute("UPDATE jobs SET state='COMPLETE' WHERE signature=?",(sig,))
            db.execute("INSERT INTO slots VALUES(?,?,?) ON CONFLICT(hour) DO UPDATE SET signature=excluded.signature,disposition=excluded.disposition",(hour,sig,status))
            db.execute("COMMIT")
            return status
        except Exception:
            db.execute("ROLLBACK")
            raise
