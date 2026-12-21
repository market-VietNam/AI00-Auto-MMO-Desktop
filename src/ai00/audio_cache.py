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
