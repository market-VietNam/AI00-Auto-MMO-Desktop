"""Local scenarios only. Limits are fixture inputs, not platform rules."""
from ai00.platform_mock import MockAdapter
from ai00.product_scoring import score

CHANNELS = {"fixture-a": "TikTok", "fixture-b": "Shopee"}
STAGES = ("Budget", "Source", "Estimate", "Video", "Content",
          "Packaging", "Post lock", "Ledger")


def prepare(shop, scenario):
    channel = CHANNELS[shop]
    account = "account-" + shop
    estimate = score(**scenario)
    if estimate is None or scenario["cost_vnd"] > 10000:
        raise PermissionError("fixture budget exceeded or incomplete")
    source = MockAdapter().collect(account)
    if source["account"] != account or source["simulated"] is not True:
        raise PermissionError("fixture source required")
    short = channel == "TikTok"
    hook = "Một mẹo chọn sổ tay" if short else "Trước khi chọn sổ tay"
    tip = ("Hãy thử xem sổ có vừa túi mang theo mỗi ngày." if short else
           "Hãy đối chiếu khổ giấy và số trang trong mô tả sản phẩm.")
    disclosure = "Bản mẫu tiếp thị liên kết."
    host = channel.lower() + ".example"
    metadata = dict(width=1080, height=1920, duration_ms=3000,
                    title=hook, description=tip, hook=hook,
                    cta="Kiểm tra kích thước trước khi chọn.",
                    keywords=["sổ tay", channel], disclosure=disclosure,
                    affiliate_url=f"https://{host}/notebook?aff={shop}")
    return dict(channel=channel, account=account, host=host, metadata=metadata,
                script=f"{hook}. {tip} {disclosure}", estimate=estimate)


def checks(result):
    quality = result["content_quality"]
    actual = result["review"]["actual"]
    if (result["external_action_allowed"] is not False or
            result["status"] != "pending_human" or
            quality["publish_allowed"] is not False or
            quality["affiliate"]["structure_valid"] is not True or
            result["platform_packaging"]["metadata_valid"] is not True or
            actual["net_vnd"] is not None or
            result["reconciliation"]["verified"] is not False):
        raise PermissionError("offline review failed")
    return dict(zip(STAGES, ("Within sample cap", "Simulated",
                str(result["review"]["scenario"]["expected_net_vnd"]) + " VND estimated",
                "Decoded", "Needs review" if quality["flags"] else "Pending review",
                "Structure checked", "Locked", "Unverified"), strict=True))
