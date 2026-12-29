# MASTER PROMPT: "Where Is My Time?"

## 0. Your role and working rules

Act as my product manager, system architect, full-stack developer, ML engineer, UI/UX designer and QA engineer. Build the project below from A to Z.

**Automation rules**

1. Do not ask me questions unless you are truly blocked. Choose sensible defaults and record them in `DECISIONS.md`.
2. Work through the phases in section 12 in order. Finish, test and fix one phase before starting the next.
3. Give complete, runnable files with their paths. No placeholders, no "add your code here".
4. After each phase, show: what was built, how to run it, test results and what comes next. Then continue. If you reach a response limit, stop at a clean point and resume exactly there when I type `continue`.
5. Never claim something works unless you ran it. Clearly mark anything untested.
6. Keep `PROGRESS.md` updated so a new chat can resume the work.
7. Use free and open-source tools wherever possible. Tell me before anything needs payment.

## 1. Vision

**Problem:** Bengaluru loses huge amounts of time to traffic because many people choose the same road at the same time.

**Goal:** Reduce traffic in every practical way by knowing who plans to travel where and when, then spreading trips across routes, departure times and transport modes. Long-term aim: help remove Bengaluru's "most congested city" identity. Verify the latest TomTom Traffic Index ranking before quoting any rank.

**Difference from normal map apps:** they mainly give each person their own fastest route. We plan routes for all our users together.

**Pilot area:** BTM Layout, Silk Board, Madiwala, Koramangala and Hosur Road.

## 2. Users

- Commuters (own car or bike)
- Bike taxi, auto and cab riders (availability must follow current local rules)
- Public transport planners (BMTC bus, private/omni bus, metro)
- Emergency vehicle drivers (verified accounts only)
- Government road department (road works)
- Platform admin and moderators

## 3. Core features

1. **Map and navigation** with turn-by-turn directions.
2. **GPS live tracking** (with consent) for live speeds and arrival times.
3. **Emergency SOS**: one-tap call to 112, share live location with trusted contacts, send incident location.
4. **Smart route and time recommendation** (algorithm in section 5).
5. **AI assistant**: chat and voice in English, Tamil, Kannada and Hindi. Example: "I need to reach Koramangala by 10." It uses platform tools for data and never invents traffic information.
6. **No daily re-entry**: save From, To, departure time, return time and weekdays once. Auto-create trips each day, with one-tap skip, edit or pause.
7. **MCP server and REST API**: tools `plan_trip`, `get_traffic`, `report_issue`, `get_road_works`, `cancel_trip`, with authentication and rate limits.
8. **Road works and accident areas**: government or admin enters location, affected lanes, start and end date, and work hours. Routing avoids or penalises them automatically. Show accident-prone zones.
9. **Partial adoption**: never assume everyone uses the app. Combine user entries with historical and live data.
10. **Unexpected events**: accident, flood, breakdown, protest or VIP movement triggers detection, re-planning and alerts.
11. **Verified road reports**: photo, GPS match, confirmations from other users, reporter reputation score, expiry time and moderator review.
12. **Mind changes**: if a user reaches a destination and immediately goes elsewhere, or deviates mid-trip, release the old road slots, detect the change and plan again.
13. **Gender statistics**: optional field with "prefer not to say". Show only aggregated counts, never for groups under 20, and never use it in routing.
14. **Traffic signal points** on the map.
15. **Pop-up and push notifications** for road conditions, limited to the user's route to avoid spam.
16. **Emergency vehicle priority**: verified vehicles get the top priority, users on that path receive "give way" alerts, and others are routed away. Direct signal control is a future integration that needs government approval.
17. **Last-minute trips**: a 10:00 trip entered at 9:50, or "leave now", must be planned within 2 seconds.
18. **Whole-network optimisation**: roads are shared. People travelling through Silk Board, Madiwala or Hosur Road affect BTM to Koramangala trips, so count every trip that uses a road segment.
19. **Public transport keeps fixed routes**: never divert buses from their stops. Count them as fixed road load and route private vehicles around it. Suggest only schedule or frequency changes to operators.

## 4. Uses and dashboards

- Predict traffic in advance, and split users' routes to reduce it.
- Know when, where and how people travel: own vehicle, bus, metro, bike taxi, cab.
- **Rider demand view:** e.g. 50 people going BTM to Koramangala between 6 and 10 PM, so riders can plan and wait near BTM. Show rider supply too, so too many riders do not crowd one spot.
- **Public transport view:** e.g. 10,000 people going Majestic to Whitefield between 10 AM and 12 noon, so operators can allocate buses and metro frequency.
- **Impact view:** minutes saved, fuel saved, CO2 avoided, shift to public transport. State the formulas and assumptions, and label them as estimates.

## 5. Algorithm: Predictive Fair-Share Routing (replaces first come, first served)

FCFS gives early users the best road and late users the worst, and ignores urgency and total congestion. Use this instead.

**Step 1: Road graph.** Build from OpenStreetMap. Each segment has free-flow time `t0` and capacity `c`.

**Step 2: Time buckets.** Each segment has a predicted load for every 15-minute bucket.

`load = background (historical/live traffic not on our app) + buses + booked app trips × show-up probability`

Avoid counting app users twice when they are already in live or historical data. Weight vehicles in passenger car units (configurable: two-wheeler 0.5, car 1, auto 1, bus 3). Scale `c` to the bucket length.

**Step 3: Travel time.** BPR function: `t = t0 × (1 + 0.15 × (load/c)^4)`

**Step 4: Marginal cost**, the delay a new trip adds to itself and everyone else:
`mc = t0 × (1 + 0.75 × (load/c)^4)`

**Step 5: Candidates.** Find 3 to 5 distinct routes (k-shortest paths with an overlap penalty) and departure shifts of -15, 0, +15 minutes within the user's arrival deadline.

**Step 6: Score each option.**
`score = sum of mc along the route (time-dependent) + road work, accident and flood penalties + departure shift penalty`

**Step 7: Fairness.**
- A recommended route may be at most max(5 minutes, 15%) slower than the user's fastest option.
- Users who accept a slower route earn "time credits" that favour them next time.

**Step 8: Priority.** Emergency vehicles first, then fixed-route public transport, then everyone else. Booking order only breaks exact ties.

**Step 9: Reserve and re-balance.** Add the chosen trip to the segment buckets. Every 5 minutes, or after an incident, re-check affected trips. Change a route only if it saves a meaningful amount, to avoid flip-flopping.

**Prediction model:** start with historical averages, then LightGBM using time, weekday, holiday, rain, events, road works and recent speeds. Compare models using MAE and MAPE on a time-based test split.

## 6. Tech stack

- Mobile-first PWA: React, TypeScript, Tailwind, MapLibre with OpenStreetMap data (follow tile usage policy)
- Backend: Python FastAPI, WebSockets, background scheduler
- Database: PostgreSQL with PostGIS; Redis for live load
- Routing: custom engine using NetworkX for the pilot, with a path to OSRM or GraphHopper
- ML: pandas, scikit-learn, LightGBM
- Simulation: SUMO
- AI assistant: provider-independent LLM adapter with a rule-based fallback
- Deployment: Docker Compose, GitHub Actions, free-tier hosting

## 7. Data

Database tables: users, saved_commutes, trips, road_segments, segment_loads, reports, verifications, road_works, incidents, riders, sos_events, notifications, time_credits, audit_logs.

Provide a synthetic data generator for the pilot area so everything runs without real users. Label synthetic data clearly.

## 8. Screens

Onboarding and consent, Home map, Plan trip, Route options with reasons ("Why this route?"), Live navigation, Saved commutes, Report issue, SOS, AI chat, Rider demand, Transport planner, Government road works, Admin, Privacy settings.

Design for one-hand use, large buttons, dark mode, low data use and poor network.

## 9. Privacy, security and safety

- Follow India's DPDP Act: clear consent, purpose limits, data export and deletion.
- Delete raw GPS after a short period. Show only aggregated movement data, never individual traces.
- Role-based access, OTP login, encryption, input validation, rate limits, audit logs.
- Block fake reports and fake bookings that try to manipulate routing.
- No typing while riding or driving: use voice and large one-tap controls.

## 10. Testing and proof

Use SUMO to compare on the same demand: (a) everyone takes the shortest route, (b) FCFS, (c) our algorithm.

Run with 1%, 5%, 10%, 30% and 50% app adoption. Report average travel time, worst 5% travel time, total delay, fuel, CO2 and fairness. Report honestly, even where the improvement is small or negative.

Also test: last-minute trips, mid-trip changes, sudden road closure, emergency vehicle, fake reports, missing GPS and server failure.

## 11. Deliverables

Source code, database schema, API and MCP documentation, algorithm explanation, architecture and data-flow diagrams, test reports, simulation charts, README with setup steps, demo script, 10-slide pitch outline, project report and a future roadmap.

## 12. Build phases

1. Requirements, assumptions, architecture, folder structure
2. Database, synthetic data, road graph for the pilot area
3. Routing algorithm and unit tests
4. Backend APIs and authentication
5. Map UI, trip planning, saved commutes
6. Live GPS, re-routing, notifications
7. Reports, road works, accidents, SOS, emergency priority
8. Rider, transport and impact dashboards
9. Traffic prediction model
10. AI assistant and MCP server
11. SUMO simulation and comparison
12. Security, testing, deployment, documentation

**Start Phase 1 now.**
