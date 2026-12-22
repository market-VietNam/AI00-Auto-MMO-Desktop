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

def compare_transactions(db, principal, workspace, statement):
    from ai00.security import authorize
    authorize(principal,workspace)
    if not isinstance(statement,list) or not 0<len(statement)<=10000:
        raise ValueError("invalid statement")
    expected={}
    for row in statement:
        if not isinstance(row,dict) or set(row)!={"event_id","kind","amount"}:
            raise ValueError("invalid row")
        eid,kind,amount=row["event_id"],row["kind"],row["amount"]
        if not isinstance(eid,str) or not 0<len(eid)<=128 or eid in expected:
            raise ValueError("invalid or duplicate event")
        if kind not in ("received","cost","reversal") or type(amount) is not int or not 0<=amount<=10**12:
            raise ValueError("invalid amount or kind")
        expected[eid]=(kind,amount)
    actual={eid:(kind,amount) for eid,kind,amount in db.execute("SELECT event_id,kind,amount FROM profit_events WHERE workspace=?",(workspace,))}
    missing=sorted(expected.keys()-actual.keys())
    extra=sorted(actual.keys()-expected.keys())
    conflicts=sorted(k for k in expected.keys() & actual.keys() if expected[k]!=actual[k])
    matched=not (missing or extra or conflicts)
    net=sum(amount if kind=="received" else -amount for kind,amount in expected.values()) if matched else None
    return {"matched":matched,"missing":missing,"extra":extra,"conflicts":conflicts,"fixture_net_vnd":net,"verified":False,"external_action_allowed":False}
