from ai00.profit_ledger import totals

def compare_statement(db, principal, workspace, statement):
    actual=totals(db,principal,workspace)
    fields=("received_vnd","cost_vnd","reversal_vnd")
    if not isinstance(statement,dict) or set(statement)!=set(fields):
        raise ValueError("invalid statement")
    if any(type(statement[k]) is not int or not 0<=statement[k]<=10**15 for k in fields):
        raise ValueError("invalid amount")
    differences={k:None if actual[k] is None else actual[k]-statement[k] for k in fields}
    matched=all(v==0 for v in differences.values())
    return {"matched":matched,"differences":differences,"fixture_net_vnd":statement["received_vnd"]-statement["cost_vnd"]-statement["reversal_vnd"] if matched else None,"verified":False,"external_action_allowed":False}
