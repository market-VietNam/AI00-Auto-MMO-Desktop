"""Offline preview only; no publishing authority."""
from ai00.mvp_review import review
from ai00.reconciliation import compare_transactions
from ai00.cached_tts import synthesize

def preview(db, principal, workspace, *, scenario, statement, identity, local_synth, content_package=None, affiliate_policy=None, binding_revision=None):
    quality = None
    if content_package is not None or affiliate_policy is not None or binding_revision is not None:
        from ai00.content_gate import review_bound_package
        if not isinstance(content_package, dict) or not isinstance(binding_revision, str):
            raise ValueError("incomplete content package")
        quality = review_bound_package(db, principal, workspace, binding_revision,
            identity["text"], content_package["evidence"], content_package["metadata"],
            affiliate_policy=affiliate_policy)
    report=review(db,principal,workspace,scenario)
    reconciliation=compare_transactions(db,principal,workspace,statement)
    audio,hit=synthesize(db,principal,workspace,identity=identity,local_synth=local_synth)
    result = {"review":report,"reconciliation":reconciliation,"audio":audio,"cache_hit":hit,"status":"pending_human","external_action_allowed":False}

    if quality is not None:
        result["content_quality"] = quality
    return result
