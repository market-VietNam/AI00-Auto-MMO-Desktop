"""Cache identity only; no synthesis or external transport."""
import hashlib
import json
from ai00.security import authorize

def cache_key(principal, workspace, *, text, model_digest, voice_digest, settings):
    authorize(principal, workspace)
    if not isinstance(text,str) or not 0<len(text)<=10000:
        raise ValueError("invalid text")
    for digest in (model_digest,voice_digest):
        if not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("invalid digest")
    if not isinstance(settings,dict) or set(settings)!={"sample_rate","speed_percent"}:
        raise ValueError("invalid settings")
    if type(settings["sample_rate"]) is not int or settings["sample_rate"] not in (22050,24000,44100,48000):
        raise ValueError("invalid rate")
    if type(settings["speed_percent"]) is not int or not 50<=settings["speed_percent"]<=200:
        raise ValueError("invalid speed")
    payload=json.dumps(["audio-v1",workspace,text,model_digest,voice_digest,settings],ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

# Logical payload quota, not a physical SQLite file size guarantee.
CAP = 32 * 1024 * 1024
def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS audio_cache (workspace TEXT, key TEXT, audio BLOB NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(workspace,key))")
    db.commit()

def get(db, principal, workspace, **identity):
    key=cache_key(principal,workspace,**identity)
    row=db.execute("SELECT audio,digest FROM audio_cache WHERE workspace=? AND key=?",(workspace,key)).fetchone()
    if row is None:
        return None
    if hashlib.sha256(row[0]).hexdigest()!=row[1]:
        raise ValueError("corrupt audio")
    return row[0]

def put(db, principal, workspace, audio, **identity):
    key=cache_key(principal,workspace,**identity)
    if type(audio) is not bytes or not 0<len(audio)<=4*1024*1024:
        raise ValueError("invalid payload")
    digest=hashlib.sha256(audio).hexdigest()
    db.execute("BEGIN IMMEDIATE")
    try:
        row=db.execute("SELECT digest FROM audio_cache WHERE workspace=? AND key=?",(workspace,key)).fetchone()
        if row is not None:
            if row[0]!=digest:
                raise ValueError("conflicting audio")
        else:
            used=db.execute("SELECT COALESCE(SUM(length(audio)),0) FROM audio_cache").fetchone()[0]
            if used+len(audio)>CAP:
                raise ValueError("cache quota")
            db.execute("INSERT INTO audio_cache VALUES (?,?,?,?)",(workspace,key,audio,digest))
        db.commit()
    except BaseException:
        db.rollback()
        raise

def usage(db, principal, workspace):
    authorize(principal, workspace)
    count, size = db.execute("SELECT COUNT(*), COALESCE(SUM(length(audio)),0) FROM audio_cache WHERE workspace=?", (workspace,)).fetchone()
    return {"entries": count, "payload_bytes": size}

def clear(db, principal, workspace):
    authorize(principal, workspace)
    db.execute("BEGIN IMMEDIATE")
    try:
        count = db.execute("DELETE FROM audio_cache WHERE workspace=?", (workspace,)).rowcount
        db.commit()
        return count
    except BaseException:
        db.rollback()
        raise
