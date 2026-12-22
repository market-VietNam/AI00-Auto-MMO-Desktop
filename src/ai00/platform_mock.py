"""Offline-only platform registry. No real credentials or network access."""
from dataclasses import dataclass
import uuid

@dataclass(frozen=True)
class Binding:
    workspace: str
    platform: str
    account: str
    revision: str

class MockAdapter:
    def verify(self, account):
        return bool(account)
    def collect(self, account):
        return {"account": account, "orders": [], "simulated": True}

class Registry:
    def __init__(self):
        self.adapters = {}
        self.bindings = {}
    def register(self, platform, adapter):
        if not platform or platform in self.adapters:
            raise ValueError("invalid or duplicate platform")
        self.adapters[platform] = adapter
    def bind(self, workspace, platform, account):
        if not workspace or not account or platform not in self.adapters:
            raise ValueError("invalid binding")
        if not self.adapters[platform].verify(account):
            raise PermissionError("mock verification failed")
        binding = Binding(workspace, platform, account, uuid.uuid4().hex)
        self.bindings[workspace] = binding
        return binding
    def disable(self, workspace):
        self.bindings.pop(workspace, None)
    def collect(self, binding):
        if self.bindings.get(binding.workspace) != binding:
            raise PermissionError("stale or disabled binding")
        return self.adapters[binding.platform].collect(binding.account)
