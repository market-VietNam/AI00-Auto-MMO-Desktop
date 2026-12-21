"""Scenario estimates only, not verified revenue or publishing authority."""
from fractions import Fraction

def score(*, commission_vnd, conversion_bps, cancellation_bps, qualified_clicks, cost_vnd):
    values=(commission_vnd,conversion_bps,cancellation_bps,qualified_clicks,cost_vnd)
    if any(v is None for v in values):
        return None
    if any(type(v) is not int or not 0<=v<=10**12 for v in values):
        raise ValueError("invalid nonnegative integer input")
    if conversion_bps>10000 or cancellation_bps>10000:
        raise ValueError("invalid probability")
    expected=Fraction(commission_vnd*qualified_clicks*conversion_bps*(10000-cancellation_bps),100000000)-cost_vnd
    return {"expected_net_vnd":expected.numerator//expected.denominator,"estimated":True,"external_action_allowed":False}
