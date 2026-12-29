# Where Is My Time? • Master prompt vs V6

## Decision

Keep the shared-road insight, the map extract and the reproducible V6 benchmark. Replace the static assignment model before investing in additional search iterations. The most important missing variable is **when each trip reaches each road**. Two cars may leave at 09:00 and 09:10 and still enter the same Hosur Road section at 09:16. Conversely two trips in one hour may never compete for capacity.

## What the original code actually does

V6 uses six origin–destination pairs, four precomputed options each, a seeded assignment followed by V5 optimisation and adaptive removal and repair. A shared link group has one load for an entire hour. Grouping by route membership, name and capacity can combine noncontiguous sections. The SVG cannot recover the sequence and entry times needed for valid reservations. Return to the directed OpenStreetMap extract.

The strict check compares each packet with its own independent assignment at final loads. This differs from comparing against the fastest available option at a given time. It may reject a coordinated improvement if even one driver loses seconds. The V6 group alternative protects averages but has no enforceable individual detour cap. Its optimiser counts buses among movable participants. Its urgent flag is a scenario control, not verification.

## Reproduced results

Node ran the actual uploaded functions, with 450 iterations, individual protection and the original synthetic demand. Times are occupant-weighted regular minutes. V5 is the starting plan inside V6. Emergency times are excluded. See baseline/results.csv for all counts and precision.

| Scenario | Independent | V5 seed | V6 | Buses rerouted |
|---|---:|---:|---:|---:|
| Morning |10.02857|8.36253|8.36225|2 / 99|
| Peak |12.28569|12.28569|12.28569|0 / 163|
| Emergency |10.05045|10.05045|8.37007|3 / 99|
| Roadwork |9.92171|9.92171|9.92171|0 / 99|
| Crash |10.28104|10.28104|10.28104|0 / 99|

The morning 16.6% is almost entirely the seed plan. ALNS adds roughly 0.02 seconds per person there. The emergency scenario gains about 101 seconds per regular traveller from ALNS. That does not establish that emergencies improve traffic. They change the search trajectory and priority constraints.

Morning participants at 1%, 5%, 10%, 30% and 50% were 23, 107, 205, 621 and 1,037 of 2,075. All five V6 results matched the independent 10.02857 minutes. No regular vehicle saved five minutes in any of the ten runs. Zero detected benefit under this seed and constraint set is not a proof that no better plan exists. These are neither SUMO runs nor observations of Bengaluru traffic.

## Requirement traceability

| Master feature | V6 evidence and missing behaviour | Acceptance check | Phase |
|---|---|---|---|
|1 Navigation|SVG only|Legal turns and route instructions validated on known journeys|5–6|
|2 GPS|No device feed|Consent, stale fixes, withdrawal and ETA tests|6|
|3 SOS|No dispatch|Mock dial and trusted-contact delivery independently|7|
|4 Joint planning|Static ALNS|Compare deadline-safe routes and shifts across shared buckets|3|
|5 Voice and chat|Absent|Four languages, tool-backed answers and unavailable-data fallback|10|
|6 Recurring trips|Absent|Weekday, skip, pause and retry create no duplicates|5|
|7 REST and MCP|No server|Same authorisation and quotas across all five named tools|4,10|
|8 Works and risk zones|Hard-coded checkboxes|Location, lane, date and work-hour boundaries|7|
|9 Partial adoption|Random opt-in only|Reconcile measured background, fixed and booked PCU once|2–3,9|
|10 Unexpected events|Manual scenario rerun|Validate all incident types and alert impacted routes only|6–7|
|11 Report trust|Absent|Require evidence, expiry and independent review|7|
|12 Mind changes|Absent|Replace future reservations once after verified deviation|3,6|
|13 Gender|Absent|Optional, excluded from scoring, suppression below 20|8,12|
|14 Signals|Absent|Show verified signal points without control actions|5|
|15 Notifications|Absent|Deduplicate by route, incident and time window|6|
|16 Emergency|Three synthetic controls|Role checks, priority, give-way notice and clearance|4,7|
|17 Last minute|Extra synthetic demand|Measure leave-now latency, prevent past departures|3–4,12|
|18 Whole network|Shared hourly groups|Count common directed edges at actual entry times|2–3|
|19 Fixed buses|Violated in two benchmarks|Route IDs and stop order immutable, closures escalated|2–3,7|

## Additional product and evaluation gates

- Rider dashboards compare aggregated supply and requests by area and time. Transport dashboards use people, not vehicle counts. Never treat hypothetical examples as observed demand.
- Track door-to-door time including transfers, waiting and schedule disruption. Show mean, average of slowest 5%, individual losses, delayed and unserved counts, and differences by corridor, mode and adoption. Count travel time separately from waiting before departure.
- Prediction starts from historical averages. Evaluate LightGBM on later dates only, with MAE and MAPE excluding zero denominators and reporting exclusions. Synthetic success does not establish predictive accuracy.
- Compare shortest route, booking-order FCFS and fair-share on matched SUMO runs. Hold exogenous demand fixed. Report variation across seeds, fuel and CO2 from documented emission classes. Do not extrapolate a city rank or guarantee 5–10 minutes.
- Before release, test OTP abuse, access controls, deletion, GPS loss, fake reports, database and cache failures. Keep the app unavailable for operational navigation until data quality and safety are validated.

## First fair-share replay • separate experiment

The new Python engine uses actual edge order, scales hourly capacity to 15 minutes, adds expected PCU at edge entry, and considers departure shifts. We generated 2,075 vehicles including 115 fixed-route synthetic buses. Every trip follows the first free-flow path in the comparison run. Nonparticipants and buses keep those paths, with their background estimated from a separate replay. Participating trips reserve 90% expected load and all vehicles show up during evaluation. Each request has a 40-minute window from the original departure, with decisions at 08:30. The figures are means per vehicle, not per passenger.

| Target adoption | App vehicles | Mean before → after, min | Mean app saving, min | Other vehicles saved, min on average | Shifted | Slower |
|---|---:|---:|---:|---:|---:|---:|
|1%|14|10.121 → 10.074|0.074|0.047|1|644|
|5%|92|10.121 → 9.791|0.146|0.339|8|80|
|10%|197|10.121 → 9.496|0.330|0.656|13|85|
|30%|591|10.121 → 8.923|0.554|1.454|15|158|
|50%|957|10.121 → 8.813|0.828|1.719|1|166|

All five replays converged within 12 passes. No bus changed path. No request required fallback or missed its 40-minute deadline. No vehicle saved five minutes. A slower count includes any increase above 0.000001 minutes. At 50%, 1.3081 minutes saved on average across vehicles conceals a smaller gain for participants. This is an incentive problem. Do not promise participants a benefit based on the network mean.

**These are not head-to-head scores.** Demand draws, bus weights, comparison routes, time resolution, eligibility and averaging differ. V6 has no equivalent hourly departure series. Use matched trip IDs in SUMO and a common evaluation engine before declaring a winner. Report the distribution of schedule changes and slower trips. Recheck the detour cap at actual assignment and after changes. A score cap at booking does not guarantee an actual arrival time.

## Recommended sequence

First close the gap between command-line tests and real client requests. Connect the API to the same synthetic background and bus schedule, transactionally persist bookings, make time credits durable, and test concurrent updates. Next expose the choice and time trade-offs in the PWA. Only add ML after collecting enough timestamped data for a held-out comparison. Keep signal control and operational emergency integrations out of the sandbox.
