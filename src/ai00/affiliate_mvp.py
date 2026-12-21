from urllib.parse import urlsplit
from datetime import datetime

def draft(product):
    name=product["name"].strip()
    source=product["source"]
    url=urlsplit(source)
    if not name or url.scheme!="https" or url.hostname not in {"shopee.vn","www.shopee.vn","shop.tiktok.com","www.tiktok.com"} or url.username or url.password:
        raise ValueError("invalid product evidence")
    observed=datetime.fromisoformat(product["observed_at"])
    if observed.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    price=product.get("price_vnd")
    if price is not None and (type(price) is not int or price<=0):
        raise ValueError("invalid price")
    return {"product":name,"source":source,"observed_at":observed.isoformat(),
            "price_vnd":price,"commission_vnd":None,
            "script":f"Bạn đang tìm hiểu {name}? Hãy xem thông tin và giá hiện tại tại trang sản phẩm. Kiểm tra đánh giá và điều kiện mua trước khi quyết định.",
            "disclosure":"Nội dung có thể chứa liên kết tiếp thị liên kết.",
            "status":"manual_review","publish_allowed":False}

def research_batch(products, now):
    """Rank manually collected evidence, not predicted sales or verified facts."""
    if now.tzinfo is None:
        raise ValueError("timezone required")
    results=[]
    for product in products:
        item=draft(product)
        observed=datetime.fromisoformat(item["observed_at"])
        age=(now-observed).total_seconds()
        if age<0:
            raise ValueError("future evidence")
        score=0
        if age<=86400:
            score+=40
        elif age<=7*86400:
            score+=20
        if item["price_vnd"] is not None:
            score+=30
        # Missing commercial evidence must not become invented revenue.
        item.update({"evidence_score":score,"score_max":100,
                     "opportunity_score":None,"missing":["verified commission","demand","competition"],
                     "source_verified":False})
        results.append(item)
    return sorted(results,key=lambda item:item["evidence_score"],reverse=True)
