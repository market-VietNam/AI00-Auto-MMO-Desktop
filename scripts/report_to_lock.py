"""Convert a fresh pip dry-run report to a candidate lock; never install."""
import json
import re
import sys
from urllib.parse import urlsplit

def convert(report):
    lines={}
    for item in report["install"]:
        info=item["download_info"]
        url=urlsplit(info["url"])
        digest=info.get("archive_info",{}).get("hashes",{}).get("sha256","")
        if url.scheme!="https" or url.hostname!="files.pythonhosted.org" or not url.path.endswith(".whl") or not re.fullmatch("[0-9a-f]{64}",digest):
            raise ValueError("untrusted or unhashed wheel")
        name=item["metadata"]["name"]
        version=item["metadata"]["version"]
        if not re.fullmatch("[A-Za-z0-9_.-]+",name) or not re.fullmatch("[A-Za-z0-9_.+!-]+",version):
            raise ValueError("invalid package identity")
        key=re.sub("[-_.]+","-",name).lower()
        if key in lines:
            raise ValueError("duplicate package")
        lines[key]=f"{key}=={version} --hash=sha256:{digest}"
    if not lines:
        raise ValueError("empty resolution")
    return "\n".join(lines[k] for k in sorted(lines))+"\n"

if __name__=="__main__":
    with open(sys.argv[1],encoding="utf-8") as f:
        lock=convert(json.load(f))
    with open(sys.argv[2],"x",encoding="utf-8") as f:
        f.write(lock)
