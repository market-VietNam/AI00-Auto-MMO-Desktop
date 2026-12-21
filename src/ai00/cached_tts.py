"""Offline adapter; trusted supervisor selects local synthesizer and identity."""
import io
import wave
from ai00 import audio_cache

def validate(audio, rate):
    if type(audio) is not bytes or not 0<len(audio)<=4*1024*1024:
        raise ValueError("invalid audio size")
    with wave.open(io.BytesIO(audio),"rb") as wav:
        if wav.getframerate()!=rate or wav.getnchannels()!=1 or wav.getsampwidth()!=2 or wav.getnframes()<=0:
            raise ValueError("invalid PCM format")
        if len(wav.readframes(wav.getnframes()))!=wav.getnframes()*2:
            raise ValueError("truncated PCM")

def synthesize(db, principal, workspace, *, identity, local_synth):
    audio=audio_cache.get(db,principal,workspace,**identity)
    hit=audio is not None
    if not hit:
        audio=local_synth(identity["text"],dict(identity["settings"]))
    validate(audio,identity["settings"]["sample_rate"])
    if not hit:
        audio_cache.put(db,principal,workspace,audio,**identity)
    return audio,hit
