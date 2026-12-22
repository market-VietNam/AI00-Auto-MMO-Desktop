"""Pure offline calculations; never authorize external actions."""
def assess(received_vnd, actual_cost_vnd, *, complete, risk_clear, sample_sufficient):
    for value in (received_vnd, actual_cost_vnd):
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError("expected nonnegative integer VND")
    profit = None if not complete or received_vnd is None or actual_cost_vnd is None else received_vnd-actual_cost_vnd
    if risk_clear is not True:
        decision="pause_risk"
    elif profit is None or sample_sufficient is not True:
        decision="collect_evidence"
    elif profit <= 0:
        decision="review_stop"
    else:
        decision="review_continue"
    return {"net_vnd":profit,"decision":decision,"external_action_allowed":False}
