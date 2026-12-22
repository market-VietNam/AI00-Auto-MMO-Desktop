"""Offline review only; ledger completeness cannot be asserted by caller."""
from ai00.profit_ledger import totals
from ai00.profit_risk import assess
from ai00.product_scoring import score

def review(db, principal, workspace, scenario):
    ledger=totals(db,principal,workspace)
    estimate=score(**scenario)
    actual=assess(ledger["received_vnd"],ledger["cost_vnd"],complete=False,risk_clear=False,sample_sufficient=False)
    return {"scenario":estimate,"ledger":ledger,"actual":actual,"external_action_allowed":False}
