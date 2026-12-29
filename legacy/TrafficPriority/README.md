# Emergency priority lab

From the extracted folder containing main.py, use Python 3.10 or newer.

    python main.py --priority --port 8001

Open http://127.0.0.1:8001/ and leave the terminal running. Stop with Ctrl+C. On Windows use py instead of python if needed. No packages or API key required. The browser controls are independent of terminal simulation flags. The original seven-route dashboard and CLI are unchanged. The priority lab uses the three fictional parallel roads from the attached CommuteBalance.html. The old balance modes remain available by opening priority/CommuteBalance.html.

## Reproduce the comparison

Use 2,600 people, full routing participation and no roadwork. For solo trips choose 0% sharing. With priority off, 28.24 minutes drops to 27.48. With 30% matched and 2 extra minutes per person sharing, the result is 24.65. Select Ambulance, leave all three routes eligible and allow 10 seconds of extra commute time on average. The result is 24.81 minutes per person. Simulated ambulance driving drops from 21.28 to 20.30 minutes compared with that same 30% scenario without priority. Average commuter cost is 9.9 seconds. The average cap is not a guarantee to every individual.

## Scope

No access to real vehicles, control rooms or signals. Never use for routing, dispatch or operational decisions. All responders use the same travel-time law. Service-specific checkboxes are assumed passability inputs, not verified clearances. Only one request at a time. The simulated responder contributes negligible load. Drivers are redistributed before trips start. An actual emergency in an existing queue may produce very different results. Voluntary carpooling is a separate assumption, with the same origin and destination and no extra driving distance. A high pickup penalty may erase any savings. Costs are included for both occupants. Seat assignment minimises total minutes but does not enforce personal fairness.

## Source

In the priority folder, priority.js searches integer route splits and assigns passengers. ui contains the controls. cases.json holds the original demo baselines. Run python assemble.py from that folder to regenerate the standalone HTML. Optional developer tests use node verify.js. Python alone is sufficient for the server.

## Existing project

# Where Is My Time? | Bengaluru traffic planner

Extract the entire ZIP and open a terminal in the directory containing main.py.
Use Python 3.10 or newer. Everything runs offline with the standard library.
There is no pip install, API key or database setup.

## Windows PowerShell or Command Prompt

    py --version
    py main.py
    py main.py --cars 2600
    py main.py --dashboard

If the py launcher is missing, try python. On macOS or Linux use python3 instead of py.

## Terminal examples

    python main.py --help
    python main.py --cars 2600 --participation 100 --csv trips.csv
    python main.py --cars 2400 --participation 75 --roadworks --early-cost 5
    python main.py --cars 1800 --even --minimum 1

The engine calculates a new plan from the bundled road graph each time. Cars must be a multiple of 20 from 1200 to 3000 so that the four period counts are whole numbers. Participation is an integer percentage. The default assumes 100% participation and fixes departure times. Early cost allows a 15-minute earlier start and deducts the specified equivalent minutes per early driver. CSV output has one row per commuter group and refuses to overwrite files.

Expected net savings with default assumptions are 4.67% at 1800 cars and 16.20% at 2600 cars. These are simulation results only, unsuitable for navigation.

## Dashboard

    python main.py --dashboard

Open http://127.0.0.1:8000/ on the same computer and keep the terminal open. Stop with Ctrl+C. If busy, use --dashboard --port 8080 and open the address printed. The server exposes only the HTML dashboard. This independent view uses its own controls and 2400 bundled cases. Set the desired volume inside the page. The diary is local to the browser and port. Export before switching ports.

## Development

Read MODEL.md for algorithms, limitations and map credits. main.py provides the command line. benchmark.py compares plans. planner.py checks each commuter group. expansion.py creates extra routes. network.py loads the offline road graph.

    python -m unittest
    python build.py
    python results.py

Tests check terminal runs and bundled cases. Rebuild only after editing the model or template. The last two commands regenerate the dashboard, case data and benchmark CSV.
