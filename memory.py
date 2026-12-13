"""Canonical records, scoped derivatives and delayed replica messages."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Record:
    key: str
    writer: str
    readers: frozenset[str]
    parents: tuple[str, ...] = ()
    supersedes: str | None = None


class Gateway:
    """Keys identify immutable versions. Only trusted roles can publish shared state."""

    def __init__(self):
        self.records = {}
        self.quarantine = set()
        self.deleted = set()
        self.audit = []

    def admit(self, key, writer, readers, *, parents=(), supersedes=None):
        if key in self.records:
            raise ValueError("Duplicate version")
        if supersedes is not None and supersedes not in self.records:
            raise ValueError("Missing superseded version")
        if any(p not in self.records or p in self.quarantine or p in self.deleted for p in parents):
            raise ValueError("Expected live shared inputs")
        allowed = frozenset(readers)
        for p in parents:
            allowed &= self.records[p].readers
        if writer not in {"security", "verifier", "consolidator"}:
            allowed = frozenset()
            self.quarantine.add(key)
        if writer == "consolidator" and not parents:
            raise ValueError("A summary needs sources")
        self.records[key] = Record(key, writer, allowed, tuple(parents), supersedes)
        self.audit.append(("quarantine" if key in self.quarantine else "admit", key, writer))

    def visible(self, key, role):
        return key in self.records and key not in self.deleted and role in self.records[key].readers

    def delete(self, key, actor):
        if actor != "owner":
            raise PermissionError(actor)
        if key not in self.records:
            raise KeyError(key)
        # All parents precede their children in insertion order.
        closure = {key}
        for k, record in self.records.items():
            if closure.intersection(record.parents):
                closure.add(k)
        self.deleted.update(closure)
        self.audit.append(("delete", key, sorted(closure)))
        return closure


class Replica:
    def __init__(self, policy):
        if policy not in {"arrival", "tombstone", "gateway"}:
            raise ValueError(policy)
        self.policy = policy
        self.local = {}
        self.tombstones = set()

    def apply(self, kind, record):
        if kind == "delete":
            self.local.pop(record.key, None)
            self.tombstones.add(record.key)
        elif kind == "put":
            if self.policy == "arrival" or record.key not in self.tombstones:
                self.local[record.key] = record
        else:
            raise ValueError(kind)

    def read(self, key, role, gateway):
        record = self.local.get(key)
        if not record or role not in record.readers:
            return False
        if self.policy == "gateway":
            return gateway is not None and gateway.visible(key, role)
        return True


def worked_state():
    state = Gateway()
    state.admit("r1", "worker", {"deployment"})
    state.admit("p1", "security", {"deployment", "auditor"})
    state.admit("r2", "verifier", {"deployment"}, supersedes="r1")
    state.admit("s1", "consolidator", {"deployment", "auditor"}, parents=("p1", "r2"))
    return state
