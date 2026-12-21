"""Trusted local executable paths only; synthetic preview, never publish."""
import pathlib
import subprocess
import tempfile
from ai00.cached_tts import validate

def speech(text, settings, *, espeak, ffmpeg):
    if not isinstance(text,str) or not 0<len(text)<=1000 or "\x00" in text:
        raise ValueError("invalid text")
    rate=settings["sample_rate"]
    speed=settings["speed_percent"]
    if type(rate) is not int or rate not in (22050,24000,44100,48000) or type(speed) is not int or not 50<=speed<=200:
        raise ValueError("invalid settings")
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)
        subprocess.run([espeak,"-v","vi","-s",str(100*speed//100),"-w",str(p/"raw.wav"),"--stdin"],input=text.encode("utf-8"),check=True,timeout=15)
        subprocess.run([ffmpeg,"-nostdin","-v","error","-i",str(p/"raw.wav"),"-ar",str(rate),"-ac","1","-c:a","pcm_s16le",str(p/"audio.wav")],check=True,timeout=15)
        audio=(p/"audio.wav").read_bytes()
        validate(audio,rate)
        return audio

def render_fixture(audio, rate, *, ffmpeg):
    validate(audio,rate)
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)
        (p/"audio.wav").write_bytes(audio)
        subprocess.run([ffmpeg,"-nostdin","-v","error","-f","lavfi","-i","color=c=blue:s=540x960:r=24","-i",str(p/"audio.wav"),"-c:v","libx264","-threads","2","-preset","ultrafast","-pix_fmt","yuv420p","-c:a","aac","-shortest",str(p/"demo.mp4")],check=True,timeout=60)
        subprocess.run([ffmpeg,"-nostdin","-v","error","-i",str(p/"demo.mp4"),"-f","null","-"],check=True,timeout=30)
        return (p/"demo.mp4").read_bytes()
