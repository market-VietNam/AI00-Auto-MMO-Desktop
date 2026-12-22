"""Offline preview only; no publishing authority."""
from ai00.mvp_review import review
from ai00.reconciliation import compare_transactions
from ai00.cached_tts import synthesize

def preview(db, principal, workspace, *, scenario, statement, identity, local_synth, content_package=None, affiliate_policy=None, binding_revision=None, platform_metadata=None, platform_policy=None):
    if binding_revision is not None:
        from ai00.platform_policy_store import load
        stored = load(db, principal, workspace, binding_revision)
        if platform_policy is not None and platform_policy != stored:
            raise PermissionError("caller policy differs from stored policy")
        if not isinstance(content_package, dict):
            raise ValueError("missing bound content package")
        if platform_metadata is None:
            platform_metadata = content_package.get("metadata")
        platform_policy = stored
    packaging = None
    if platform_metadata is not None or platform_policy is not None:
        from ai00.security import authorize
        from ai00.platform_packaging import validate
        authorize(principal, workspace)
        if binding_revision is not None or content_package is not None or affiliate_policy is not None:
            from ai00.workspace_registry import read
            platform, account, _, _ = read(db, workspace, binding_revision)
            if not isinstance(platform_policy, dict) or any(
                platform_policy.get(key) != value for key, value in (
                    ("workspace", workspace), ("revision", binding_revision),
                    ("platform", platform), ("account", account)
                )
            ):
                raise PermissionError("platform policy binding mismatch")
            if not isinstance(content_package, dict) or platform_metadata != content_package.get("metadata"):
                raise ValueError("platform metadata differs from content package")
        packaging = validate(platform_metadata, platform_policy)
        if not packaging["metadata_valid"]:
            raise ValueError("invalid platform metadata: " + ", ".join(packaging["errors"]))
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
    if packaging is not None:
        result["platform_packaging"] = packaging
    return result
