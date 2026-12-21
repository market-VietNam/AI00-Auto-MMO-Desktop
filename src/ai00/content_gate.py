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
    if not evidence.get("source_verified",False):
        flags.append("unverified_source")
    return {"script":script,"flags":flags,"status":"manual_review",
            "publish_allowed":False,
            "disclosure":"Nội dung có thể chứa liên kết tiếp thị liên kết."}

def generate(evidence, generator):
    """Injected trusted model adapter; no credentials or network by default."""
    brief={"product":evidence["product"],"instruction":"Viết kịch bản tiếng Việt ngắn, không tự thêm công dụng, giá, doanh số hoặc cam kết. Chỉ dùng thông tin được cung cấp."}
    return review(generator(brief),evidence)
