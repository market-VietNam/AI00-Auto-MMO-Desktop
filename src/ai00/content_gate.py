import re
import unicodedata

RISK = re.compile(r"cam kết|chữa khỏi|trị dứt điểm|100\s*%|tốt nhất|rẻ nhất|đảm bảo",re.IGNORECASE)

def review(script, evidence):
    if not isinstance(script,str) or not script.strip() or len(script)>3000:
        raise ValueError("invalid script")
    script=unicodedata.normalize("NFC",script)
    flags=[]
    if RISK.search(script):
        flags.append("potential_unsubstantiated_claim")
    if re.search(r"\d",script):
        flags.append("numeric_claim_requires_verification")
    if evidence.get("source_verified") is not True:
        flags.append("unverified_source")
    return {"script":script,"flags":flags,"status":"manual_review",
            "publish_allowed":False,
            "disclosure":"Nội dung có thể chứa liên kết tiếp thị liên kết."}

def generate(evidence, generator):
    """Injected trusted model adapter; no credentials or network by default."""
    brief={"product":evidence["product"],"instruction":"Viết kịch bản tiếng Việt ngắn, không tự thêm công dụng, giá, doanh số hoặc cam kết. Chỉ dùng thông tin được cung cấp."}
    return review(generator(brief),evidence)


def review_package(script, evidence, metadata, *, affiliate_policy):
    """Offline heuristic review. Policy must come from trusted account configuration."""
    from ai00.affiliate_link import validate
    result = review(script, evidence)
    flags = result["flags"]
    if not isinstance(metadata, dict):
        metadata = {}
    for field, limit in (("title", 150), ("description", 3000), ("hook", 300), ("cta", 300)):
        value = metadata.get(field)
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            flags.append("invalid_" + field)
        elif RISK.search(unicodedata.normalize("NFC", value)) or re.search(r"\d", value):
            flags.append("claim_review_" + field)
    keywords = metadata.get("keywords")
    if not isinstance(keywords, list) or not 1 <= len(keywords) <= 20 or any(
        not isinstance(k, str) or not k.strip() or len(k) > 100 for k in keywords
    ):
        flags.append("invalid_keywords")
    disclosure = metadata.get("disclosure")
    if not isinstance(disclosure, str) or "tiếp thị liên kết" not in unicodedata.normalize("NFC", disclosure).casefold():
        flags.append("missing_affiliate_disclosure")
    link = {"structure_valid": False, "live_verified": False, "publish_allowed": False, "error": "invalid_policy"}
    if isinstance(affiliate_policy, dict):
        hosts = affiliate_policy.get("allowed_hosts")
        if isinstance(hosts, (set, frozenset, list, tuple)) and hosts and all(isinstance(h, str) and h for h in hosts):
            link = validate(metadata.get("affiliate_url"), allowed_hosts=hosts,
                            tracking_key=affiliate_policy.get("tracking_key"),
                            expected_id=affiliate_policy.get("expected_id"))
    if not link["structure_valid"]:
        flags.append("invalid_affiliate_link")
    result["affiliate"] = link
    result["seo_marketing_verified"] = False
    return result


def review_bound_package(db, principal, workspace, revision, script, evidence, metadata, *, affiliate_policy):
    """Trusted supervisor supplies policy; metadata cannot select account identity."""
    from ai00.security import authorize
    from ai00.workspace_registry import read
    authorize(principal, workspace)
    platform, account, _, _ = read(db, workspace, revision)
    if not isinstance(affiliate_policy, dict) or any(
        affiliate_policy.get(key) != value for key, value in (
            ("workspace", workspace), ("revision", revision),
            ("platform", platform), ("account", account)
        )
    ):
        raise PermissionError("affiliate policy binding mismatch")
    return review_package(script, evidence, metadata, affiliate_policy=affiliate_policy)
