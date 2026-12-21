"""Offline preview only; no publishing authority."""
from ai00.mvp_review import review
from ai00.reconciliation import compare_transactions
from ai00.cached_tts import synthesize

def preview(db, principal, workspace, *, scenario, statement, identity, local_synth):
    report=review(db,principal,workspace,scenario)
    reconciliation=compare_transactions(db,principal,workspace,statement)
    audio,hit=synthesize(db,principal,workspace,identity=identity,local_synth=local_synth)
    return {"review":report,"reconciliation":reconciliation,"audio":audio,"cache_hit":hit,"status":"pending_human","external_action_allowed":False}
