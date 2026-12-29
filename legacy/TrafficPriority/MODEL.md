# Where Is My Time? | Commuter pilot 3.1

Open TrafficPlanner.html offline. Use the four time buttons to inspect departure groups. Try the 9:15 peak, compare it with even demand, and change the minimum saving. All controls describe a simulation of many people, not personal directions. Keep departure time is the default. The optional diary stores self-reported minutes in this browser where supported. Export the CSV before changing files.

## Reading the 15–18% target

The simulator defaults to 1,800 cars and 100% participation (4.67% saving). With 2,600 cars it gives 16.20% at full participation. For the earlier comparison select 2,600 cars, peak demand, 50% participation, no works, a 30-second threshold and fixed times. Mean time is 18.27 minutes under the original independent three-route assignment, 16.96 under the previous planner and 15.41 with extra candidates. This is a 15.67% reduction against the original and 9.17% against the previous version. The 1,800 case saves 4.53% against the original. Demand changes the result. These scenarios are parameter sweeps with no field validation. This comparison includes the benefit of expanding the set of roads available. It does not isolate coordination alone.

F (8.27 km) and G (6.29 km) can be longer than the original roads. Fuel, fares, reliability, other trips outside this single corridor and added distance costs are excluded. Check real speeds, road restrictions and distance preferences before any pilot. Percentage targets do not enter the optimiser. results.csv contains the whole sweep. Schedule cost None means no shift allowed. The minimum and all cost figures are in minutes.

## Run or change the project

Use Python 3.10+ in the extracted TrafficPlanner folder. No pip installs required. On Windows, py can replace python.

    python planner.py
    python build.py
    python -m unittest
    python results.py

The build regenerates 2,400 cases and embeds them in the HTML. If you only edited the interface, run python -c "from build import render;render()". Tests independently calculate times per road segment, check the car totals, check eligibility limits and verify each group’s minimum benefit. They validate the simulation logic only.

## How it works

1. network.py uses directed OpenStreetMap roads to produce three candidate paths. previous.py assigns independent drivers to those three. engine.py finds two more alternatives near the reference demand using the time added by one more driver. expansion.py adds F and G using marginal link costs from the prior five-route model at 3,000 cars, 50% participation and peak demand. A repeat-link penalty diversifies the second search. All seven are reused across scenarios. benchmark.py compares the extended candidate plan, previous plan and corresponding fixed-time versions using net minutes, keeping the least costly feasible option. legacy.py preserves the previous planner.
2. planner.py splits demand across four quarter hours. Peak weights are 20%, 35%, 25%, 20%. Flat weights are 25% each. Link time is free minutes × (1 + 0.15 × (hourly rate / reference capacity)^4). Each slot uses four times its count for the rate. There is no traffic carry-over. Roadworks halve capacity on the affected Outer Ring Road links.
3. Participation is rounded down for each original time and route group. Try one or more groups changing to a common alternative, first at the same time. If allowed, also try the preceding quarter hour, then revisit same-time options. Each driver can change once. The heuristic checks batches of 8, 2 and 1 with several ratios. It does not search every possible plan.
4. Accept a batch only if it reduces aggregate driving minutes after schedule costs, preserves earlier commitments, leaves unchanged groups no worse off than before, and gives every changed group at least its chosen net saving. Early departure costs 1, 5 or 15 equivalent minutes, depending on preference. A low cost means the driver values the disruption at one minute even though departure shifts by fifteen. These are assumptions, not measured preferences. All accepted changes must occur together. Individual opt-outs can invalidate the prediction.
5. A cases.json row contains original slot, original route, planned slot, planned route, cars, initial minutes and final minutes. Indices start at zero. routeOnly is the driving average before any shifts. The former version used one hour and optimised total time without these constraints. Comparing its headline percentage directly with this version would be misleading.

## Field validation

Before considering live routing, record ordinary journeys on comparable weekdays and times. Use only independently verified, lawful routes. Pair a usual journey duration with a trial duration, including waiting and any detour. Log slower journeys as well as faster ones. The diary records the date logged in India, not a GPS trace. It reports the mean difference and willingness to repeat. It does not establish causality. Track unexpected delays and disagreements between simulation and actual times before widening a pilot.

## Scope and data

Four quarter hours, one origin and destination, and one driver per car. No live demand, signals, intersection queues, GPS, transit or measured journey times. Shared directed links capture shared traffic. Merely crossing at a junction does not cause delay. Basic one-way and access tags are considered, but turn restrictions, conditional access and temporary closures are incomplete. Never use for driving directions.

Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright . Included roads.json.gz extract and derived map database under Open Database License 1.0 https://opendatacommons.org/licenses/odbl/1-0/ . Snapshot timestamp 2026-12-27T13:42:45Z from https://maps.mail.ru/osm/tools/overpass/api/interpreter using roads.overpassql. No network access needed to rebuild.
