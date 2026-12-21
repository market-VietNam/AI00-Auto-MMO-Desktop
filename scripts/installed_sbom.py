"""Generate CycloneDX inventory from the active Python environment."""
import importlib.metadata as md
import json
import re
import sys
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

def build():
    distributions = {canonicalize_name(d.metadata["Name"]): d for d in md.distributions() if d.metadata.get("Name")}
    refs = {n: f"pkg:pypi/{n}@{d.version}" for n,d in distributions.items()}
    components=[]
    dependencies=[]
    for n,d in sorted(distributions.items()):
        components.append({"type":"library","name":n,"version":d.version,"purl":refs[n],"bom-ref":refs[n]})
        edges=set()
        for raw in d.requires or []:
            req=Requirement(raw)
            if req.marker and not req.marker.evaluate({"extra":""}):
                continue
            target=canonicalize_name(req.name)
            if target not in refs:
                raise RuntimeError(f"Missing installed dependency: {n} -> {target}")
            edges.add(refs[target])
        dependencies.append({"ref":refs[n],"dependsOn":sorted(edges)})
    return {"bomFormat":"CycloneDX","specVersion":"1.6","version":1,"components":components,"dependencies":dependencies}

if __name__=="__main__":
    with open(sys.argv[1],"w",encoding="utf-8") as f:
        json.dump(build(),f,indent=2)
