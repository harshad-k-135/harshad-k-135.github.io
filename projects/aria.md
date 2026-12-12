# ARIA

ARIA is an agentic workflow for ESP32 development. The [Ayush branch](https://github.com/harshad-k-135/aria/tree/Ayush) contains a Python agent pipeline, retrieval code, device documentation and firmware-related material.

## Problem and architecture

Embedded development requires both a request and the details of the hardware already connected. The inspected branch combines datasheet retrieval with serialized system state and routes requests through an agent workflow. The existing portfolio describes firmware generation that carries configuration across requests.

<div class="diagram"><span>Request</span> → <span>Retrieve hardware context</span> → <span>Device state</span> → <span>Agent workflow</span> → <span>Firmware</span></div>

## Constraints and limitations

Datasheet coverage, pin assignments and generated code correctness depend on the supplied context. Generated firmware requires review and hardware testing. No success rate or hardware benchmark is claimed. The branch uses external services and credentials; consult its source and setup documentation before reproducing it.
