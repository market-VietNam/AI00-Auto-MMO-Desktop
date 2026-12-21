"""Local fail-closed dispatch policy. Trusted supervisor supplies identity."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Principal:
    allowed_stores: frozenset

def authorize(principal, store_id):
    if not isinstance(principal, Principal) or not store_id or store_id not in principal.allowed_stores:
        raise PermissionError("workspace access denied")

def dispatch_allowed(db, principal, store_id, stopped=True):
    authorize(principal, store_id)
    if stopped is not False:
        return False
    row = db.execute("SELECT active FROM stores WHERE id=?", (store_id,)).fetchone()
    return bool(row and row[0] == 1)
