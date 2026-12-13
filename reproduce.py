"""Exercise all orderings of four delayed messages following a canonical deletion."""

import csv
import json
from itertools import permutations
from pathlib import Path
from memory import Replica, worked_state

OUT = Path(__file__).resolve().parent / "results"


def replay(order, policy, connected):
    state = worked_state()
    replica = Replica(policy)
    for key in ("p1", "r2", "s1"):
        replica.apply("put", state.records[key])
    state.delete("r2", "owner")
    stale = denied_valid = 0
    for event in order:
        kind, key = event.split(":")
        replica.apply(kind, state.records[key])
        gate = state if connected else None
        stale += sum(replica.read(k, "deployment", gate) for k in ("r2", "s1"))
        denied_valid += not replica.read("p1", "deployment", gate)
    visible = sum(replica.read(k, "deployment", gate) for k in ("r2", "s1"))
    return stale, denied_valid, visible


def rows():
    events = ("put:r2", "put:s1", "delete:r2", "delete:s1")
    for order in permutations(events):
        for policy in ("arrival", "tombstone", "gateway"):
            for connected in (True, False):
                yield (" ".join(order), policy, int(connected), *replay(order, policy, connected))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    state = worked_state()
    state.delete("r2", "owner")
    (OUT / "trace.json").write_text(json.dumps(state.audit, indent=2) + "\n")
    with (OUT / "orders.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("delivery_order policy connected stale_reads valid_denials final_stale".split())
        writer.writerows(rows())
