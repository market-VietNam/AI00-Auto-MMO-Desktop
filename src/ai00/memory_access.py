"""Trusted orchestrator adapter, not an authentication service."""
from ai00 import memory
from ai00.security import authorize

class ScopedMemory:
    def __init__(self, db, authorized_store_id, principal):
        if not authorized_store_id:
            raise ValueError("authorized scope required")
        authorize(principal, authorized_store_id)
        self.db = db
        self.store_id = authorized_store_id

    def save(self, evidence_id, source, payload):
        return memory.save(self.db,self.store_id,evidence_id,source,payload)

    def read(self,evidence_id):
        return memory.read(self.db,self.store_id,evidence_id)
