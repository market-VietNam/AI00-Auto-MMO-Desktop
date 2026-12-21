"""Trusted local executable paths only; synthetic preview, never publish."""
import pathlib
import subprocess
import tempfile
import time
from ai00.cached_tts import validate

def run_local(command, *, timeout, fence=lambda: None, input=None):
    """Poll a bounded native process and kill/reap it on a stop or timeout."""
    fence()
    with subprocess.Popen(command, stdin=subprocess.PIPE if input is not None else subprocess.DEVNULL) as child:
        deadline = time.monotonic() + timeout
        try:
            while True:
                fence()
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, timeout)
                try:
                    child.communicate(input=input, timeout=min(0.1, remaining))
                    break
                except subprocess.TimeoutExpired:
                    input = None
            if child.returncode:
                raise subprocess.CalledProcessError(child.returncode, command)
            fence()
        finally:
            if child.poll() is None:
                child.kill()
            child.communicate()

def speech(text, settings, *, espeak, ffmpeg, fence=lambda: None):
    if not isinstance(text,str) or not 0<len(text)<=1000 or "\x00" in text:
        raise ValueError("invalid text")
    rate=settings["sample_rate"]
    speed=settings["speed_percent"]
    if type(rate) is not int or rate not in (22050,24000,44100,48000) or type(speed) is not int or not 50<=speed<=200:
        raise ValueError("invalid settings")
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)
        run_local([espeak,"-v","vi","-s",str(100*speed//100),"-w",str(p/"raw.wav"),"--stdin"],input=text.encode("utf-8"),fence=fence,timeout=15)
        run_local([ffmpeg,"-nostdin","-v","error","-i",str(p/"raw.wav"),"-ar",str(rate),"-ac","1","-c:a","pcm_s16le",str(p/"audio.wav")],fence=fence,timeout=15)
        audio=(p/"audio.wav").read_bytes()
        validate(audio,rate)
        return audio

def render_fixture(audio, rate, *, ffmpeg, fence=lambda: None):
    validate(audio,rate)
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)
        (p/"audio.wav").write_bytes(audio)
        run_local([ffmpeg,"-nostdin","-v","error","-f","lavfi","-i","color=c=blue:s=1080x1920:r=30","-i",str(p/"audio.wav"),"-c:v","libx264","-threads","2","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart","-shortest",str(p/"demo.mp4")],fence=fence,timeout=60)
        run_local([ffmpeg,"-nostdin","-v","error","-i",str(p/"demo.mp4"),"-f","null","-"],fence=fence,timeout=30)
        return (p/"demo.mp4").read_bytes()
