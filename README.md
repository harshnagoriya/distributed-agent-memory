# Distributed agent memory

[![Verify research artifacts](https://github.com/harshnagoriya/distributed-agent-memory/actions/workflows/verify.yml/badge.svg)](https://github.com/harshnagoriya/distributed-agent-memory/actions/workflows/verify.yml)

[**Read the preprint on ResearchGate**](https://www.researchgate.net/publication/415461413_Memory_as_Distributed_State_in_Multi-Agent_LLM_Systems) · [Paper citation](paper/citation.bib) · [Research page](https://harshnagoriya.dev/research.html#distributed-state)

*Memory as Distributed State in Multi-Agent LLM Systems*  
Harsh Sanjaykumar Nagoriya  
International Journal of Knowledge Based Computer Systems · Accepted for publication

The preprint predates the accepted version. Table numbers below refer to the accepted manuscript. The survey motivates this companion implementation. The simulation and CSV results were created separately after acceptance.

## Run locally

Use CPython 3.12 from the root of the repository. No external packages, network access or API keys are needed.

```sh
python3 -m unittest -v
python3 reproduce.py
git diff --exit-code -- results
```

## When can an old write undo a deletion?

[The example](memory.py) follows the state transitions in Table III. The gateway quarantines an unverified proposal, admits a policy and a verified successor, and builds a summary from those two sources. A reader needs access to both sources to see the summary. Deleting the successor also hides its descendants. The [audit trace](results/trace.json) retains identifiers for review.

The new experiment starts after canonical deletion, with a replica that still holds both affected records. It delivers one delayed write and one deletion for each in all 24 orders. After every event the replica receives two probes for deleted records and one for a valid policy. We compare three rules with the gateway reachable or disconnected. The connectivity flag concerns the read path. Already queued messages can still arrive.

| Read rule | Stale reads among 192 probes when connected | Stale copies after all deliveries, summed across orders |
| --- | ---: | ---: |
| Use the last message to arrive | 112 | 24 |
| Remember each deletion locally | 72 | 0 |
| Also consult the canonical gateway | 0 | 0 |

[All 144 cases](results/orders.csv) include the offline trade-off. Refusing reads when the gateway cannot be reached prevents stale responses but also denies all 96 valid policy reads. A local tombstone prevents resurrection only once the deletion arrives.

This is a single-process model of immutable versions. It assumes a trusted caller supplies the writer role. The audit history persists, so the example demonstrates logical hiding only. It makes no claims about physical erasure, real network delay or model accuracy.

The [checksum manifest](SHA256SUMS) covers the tracked files other than itself. The workflow verifies the manifest before and after regenerating the outputs.
