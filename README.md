# Where Is My Time? • South Bengaluru development checkpoint

Begin with docs/COMPARISON.md. docs/MASTER.md is the unchanged specification. Read PROGRESS.md for the boundary of tested work, DECISIONS.md for defaults and docs/ARCHITECTURE.md for the target system. This is an offline research prototype and a loopback API. Do not use it for navigation, dispatch or real users.

## Windows PowerShell

Extract the entire folder. Open it in VS Code. Run only the commands in each block from the directory containing this README. Python 3.12 and Node.js 22 are recommended. A network connection is needed for the initial dependency install. An existing virtual environment also works. Do not paste a PowerShell prompt.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci
.\.venv\Scripts\python.exe tests/check_phase1.py
.\.venv\Scripts\python.exe -m unittest discover -s tests
node tests/db.mjs
```

For Linux or macOS substitute python3 and .venv/bin/python. The database test creates an ephemeral PGlite instance with the experimental PostGIS extension, runs db/schema.sql and db/seed.sql, tests constraints and discards it. No local database credentials are needed. The SQL expects a fresh database. For regeneration use Python to preserve UTF-8 in PowerShell.

```powershell
.\.venv\Scripts\python.exe -c "import subprocess,sys; subprocess.run([sys.executable,'-X','utf8','-m','backend.seed'],stdout=open('db/seed.sql','wb'),check=True)"
```

## Repeat both experiments

```powershell
node baseline/audit.cjs
.\.venv\Scripts\python.exe -m simulation.pilot
```

The first command extracts the simulation code from the trusted bundled original HTML, runs ten scenarios and prints CSV. Do not substitute untrusted HTML. The second runs five synthetic adoption cases on the directed network. Reference outputs are baseline/results.csv and simulation/results.csv. They use different measures. See the comparison for interpretation. The archived V6 HTML still opens offline and runs its original engine.

## Local API demo

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.api:app --host 127.0.0.1 --port 8001
```

Open http://127.0.0.1:8001/docs for the interactive API. Leave the terminal running. Press Ctrl+C to stop. Use a second PowerShell tab for the following demo.

```powershell
$base = 'http://127.0.0.1:8001'
Invoke-RestMethod -Method Post -Uri "$base/auth/request" -ContentType application/json -Body '{"account":"demo"}'
$otp = Read-Host 'Enter the six digits printed in the server terminal'
$body = @{account='demo';code=$otp} | ConvertTo-Json
$login = Invoke-RestMethod -Method Post -Uri "$base/auth/verify" -ContentType application/json -Body $body
$headers = @{Authorization="Bearer $($login.access_token)"}
Invoke-RestMethod -Uri "$base/get_traffic?journey=0&minute=540" -Headers $headers
Invoke-RestMethod -Method Post -Uri "$base/plan_trip" -Headers $headers -ContentType application/json -Body '{"journey":0,"mode":"car","now":540,"departure":550,"deadline":590,"key":"demo1"}'
Invoke-RestMethod -Method Delete -Uri "$base/cancel_trip/demo1" -Headers $headers
```

Use a new key for each new booking. Journey indexes 0–5 cover BTM–Koramangala, Hosur Road–Koramangala, Silk Board–Dairy Circle, Madiwala–Koramangala, BTM–Madiwala and Tavarekere–Koramangala. Time is minutes after midnight IST. The response account simulates an authorised responder. Console codes are deliberately for local testing. Do not expose this server on a network. Data resets at restart. Reports remain pending. The road works list starts empty. No paid credentials are needed.

## Technical notes

The NetworkX generator uses a repeated overlap-penalised shortest path search on the supplied major-road subset. It does not verify every turn restriction, vehicle-specific rule or stop. The temporary SQL instance stores immutable bus paths, not a verified timetable. The batch simulation independently recreates bus and background loads using the same seeded generator. It does not write them into SQL.

For a directed segment in a quarter-hour, x is expected PCU divided by hourly capacity / 4. Time is t0 × (1 + 0.15 x⁴). Marginal time is t0 × (1 + 0.75 x⁴). A candidate includes its own forecast contribution. The engine rejects closed roads, past departures and missed deadlines. It allows a detour up to max(5 minutes, 15% of fastest feasible travel time) and minimises marginal minutes plus incident and shift costs. Only private trips may shift by 15 minutes. The batch uses priority, available slack, credits and finally booking order. There is no guarantee of global optimality. Attribution and extract details are in data/NOTICE.md.

Tested in Linux using Python and Node. Windows commands and a native PostgreSQL server have not been exercised here. The temporary PGlite database is only for local checks.

## Mixed traffic stress test

Run `python stress5000.py --output my_run.csv` from this folder. The 5,000 simulated trips include fixed buses, private traffic and three emergency calls. Adjust willingness to wait with `--flex 0` through `--flex 100`. See stress_results.csv for seed 731. The elapsed column includes waiting. Negative savings mean a longer trip.

## Earlier versions

The legacy folder preserves TrafficPlanner, TrafficPriority, the standalone TrafficModel.py, EmergencyPlanner V4 and CityTraffic V5. The V6 ALNS experiment lives in baseline. These prototypes have different assumptions. Use the root instructions for the current pilot.
