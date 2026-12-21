import os
from ai00.content_gate import generate

def create_draft(evidence, model, completion=None):
    # Explicit free model only; no automatic paid fallback.
    if not isinstance(model,str) or not model.startswith("openrouter/") or not model.endswith(":free"):
        raise ValueError("explicit OpenRouter free model required")
    if os.environ.get("AI00_ENABLE_FREE_LLM")!="1":
        raise PermissionError("live model disabled")
    key=os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise PermissionError("missing API key")
    if completion is None:
        raise PermissionError("live adapter pending dependency audit and verified zero-price catalog")
    def generator(brief):
        import json
        response=completion(model=model,api_key=key,
            messages=[{"role":"system","content":brief["instruction"]},
                      {"role":"user","content":json.dumps({"product":brief["product"]},ensure_ascii=False)}],
            max_tokens=400,timeout=30,num_retries=0)
        return response.choices[0].message.content
    return generate(evidence,generator)
