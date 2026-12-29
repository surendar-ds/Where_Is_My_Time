# Progress • 28 December 2026

## Next session • All-vehicle routing review

The priority is to save time for all road users across shared roads, including nonparticipants. Evaluate bikes, cars, autos, cabs, freight, fixed-route buses, ambulances, fire engines and police separately. Account for connected journeys and other traffic. Report unsupported modes explicitly.

1. Give verified emergency trips highest priority. Compare each response against its quickest feasible independent alternative. Reject avoidable regressions. Flag conflicting requests or blocked roads instead of claiming a guaranteed arrival.
2. Keep scheduled bus paths and stops fixed. Rebalance eligible traffic around them. Respect deadlines and user flexibility. Count waiting and travel together. Test 0, 2, 5, 10 and 15 minute waits only where allowed. Require a positive predicted net gain before asking someone to wait.
3. Compare identical demand under independent, route-only and flexible plans. Report savings by mode, app status and journey, slower individuals, worst 5%, deadline misses, stranded trips and the fraction saving 5–10 minutes or more. Treat 5–10 minutes as a goal. Keep the safe feasible baseline when a proposed change fails protection checks.
4. Test normal and peak conditions, partial adoption, sudden and concurrent emergencies, closures, accidents, construction, floods, last-minute trips, diversions and stale feeds with multiple seeds. Validate with SUMO before making real-world claims.

### Regression case to reproduce

In stress_results.csv, seed 731 with 5,000 vehicles, full participation among eligible vehicles and 50% flexibility, 1,817 regular vehicles took longer. The single police trip lost 1.0212 minutes. Average regular elapsed time rose from 13.2569 to 13.4951 minutes. Preserve this case for comparison. These are simulation results only.

This update sets requirements. Changes to routing code and retesting remain pending.

## Earlier build checkpoints

Phase 1 passed. See docs/COMPARISON.md for the reproduced V6 baseline. No deployed service or field trials.

Phase 2 schema and seed passed in temporary PGlite with PostGIS. 3,958 nodes, 5,156 directed edges, 24 candidate paths, 2,075 synthetic profiles, 312 app and fixed-service records and 46,404 initially empty load rows. Synthetic background is reconstructed by the engine. Native PostgreSQL deployment has not been tested.

Phase 3 passed 13 Python tests including graph, deadlines, priority, credit ordering, bus block, incidents and cancellations. python -m simulation.pilot produced simulation/results.csv. This is an in-memory research engine. Recheck is callable, not scheduled. Time credits are an in-memory balance per accepted trip, not a durable account ledger.

Phase 4 in progress. Local FastAPI sandbox, demo OTP, per-actor rate limits, five REST methods, one active trip per actor, cancellation and responder role guard passed four more tests (17 total). Not a deployed API. Work remains on transactional integration, test data loading at startup, durable identity, role provisioning, expiry cleanup, Redis, production OTP transport, WebSockets and scheduler. The demo server starts with empty road loads. It is not the batch experiment.

After the routing review, resume phase 4. Preserve V6. Connect SQL and the API with one idempotent booking transaction and tests for competing updates and restart recovery before starting phase 5. Phases 5–12 are pending. No real-world savings, SUMO winner, privacy certification or emergency dispatch is claimed.
