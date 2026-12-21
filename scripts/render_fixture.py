"""Synthetic media smoke test only; no network or product claims."""
import subprocess
import tempfile
import json
import time
from pathlib import Path

def main():
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/"fixture.mp4"
        start=time.monotonic()
        subprocess.run(["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-f","lavfi","-i","color=c=blue:s=540x960:r=24","-f","lavfi","-i","sine=frequency=440:sample_rate=44100","-t","5","-c:v","libx264","-threads","2","-preset","ultrafast","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(out)],check=True,timeout=30)
        elapsed=time.monotonic()-start
        data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height","-show_entries","format=duration,size","-of","json",str(out)],timeout=10))
        assert any(s.get("width")==540 and s.get("height")==960 and s["codec_name"]=="h264" for s in data["streams"])
        assert any(s["codec_name"]=="aac" for s in data["streams"])
        assert abs(float(data["format"]["duration"])-5)<0.1
        print(json.dumps({"elapsed_seconds":elapsed,"probe":data}))

if __name__=="__main__":
    main()
