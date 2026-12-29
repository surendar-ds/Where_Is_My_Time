# Target architecture and trust boundaries

This is the design, not a deployment inventory. Check PROGRESS.md for delivered components.

```mermaid
flowchart TD
  P[Mobile PWA] --> A[FastAPI and authenticated WebSockets]
  M[Assistant and MCP tools] --> A
  A --> G[Consent, roles, rate limits]
  G --> R[Trip and routing service]
  G --> I[Reports and moderation]
  I --> E[Validated event stream]
  E --> R
  R --> D[(PostgreSQL and PostGIS)]
  D --> C[Versioned Redis load cache]
  C --> R
  D --> O[Transactional notification outbox]
  O --> A
  H[Historical and live estimates] --> R
  S[Five-minute scheduler] --> R
```

The client presents options with data age and reasons. Only the server can grant roles or mark reports verified. Separate authentication identifiers from routing identifiers. The assistant invokes the same scoped service methods as the PWA. It cannot invent speeds, self-verify emergencies, or execute instructions in reports.

## Trip and load lifecycle

```mermaid
flowchart TD
  A[Trip request] --> B{Valid and eligible?}
  B -->|No| C[Reject with reason]
  B -->|Yes| D[Read versioned forecast]
  D --> E[Score paths and departure windows]
  E --> F{Feasible?}
  F -->|No| H[Offer revised deadline]
  F -->|Yes| I[Confirm chosen plan]
  I --> J{Snapshot current?}
  J -->|No| D
  J -->|Yes| K[Replace future slots atomically]
  K --> L[Refresh cache and notify affected users]
  L --> N{Cancellation or deviation?}
  N -->|Cancel| O[Release remaining slots]
  N -->|Deviation| D
```

Use stable trip IDs and idempotency keys. Lock affected buckets in sorted order, recheck versions, and commit slots, credit entries and outbox together. Cancellation must be repeatable. Preserve traversed history subject to retention. Ignore stale GPS and replan only from a confirmed current location. On cache failure read the durable snapshot. If the database fails, disable booking and retain the last plan with an age warning. Do not show a successful SOS delivery without an acknowledgement. A dial action and location sharing are separate.

## Components and verification

- backend/routing owns directed graph, scoring and reservation logic. db owns persistent schema. data contains only public maps and synthetic fixtures.
- web will contain the accessible React PWA. Keep consent and emergency controls reachable without typing. Map attribution, offline states and dark mode are required.
- simulation will compare identical departures, origins, vehicle IDs, background, incidents and seeds. infra will contain deployment definitions. tests owns cross-component checks. baseline contains the original HTML and its Node audit.
- Acceptance for leave-now requests is end-to-end under two seconds, including routing, validation and commit. Measure p50, p95, p99, worst case and miss count under load. Keep training and global optimisation outside this path.
