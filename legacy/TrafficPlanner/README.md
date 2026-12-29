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
    python main.py --cars 2600 --participation 50 --csv trips.csv
    python main.py --cars 2400 --participation 75 --roadworks --early-cost 5
    python main.py --cars 1800 --even --minimum 1

The engine calculates a new plan from the bundled road graph each time. Cars must be a multiple of 20 from 1200 to 3000 so that the four period counts are whole numbers. Participation is an integer percentage. The default fixes departure times. Early cost allows a 15-minute earlier start and deducts the specified equivalent minutes per early driver. CSV output has one row per commuter group and refuses to overwrite files.

Expected net savings with default assumptions are 4.53% at 1800 cars and 15.67% at 2600 cars. These are simulation results only, unsuitable for navigation.

## Dashboard

    python main.py --dashboard

Open http://127.0.0.1:8000/ on the same computer and keep the terminal open. Stop with Ctrl+C. If busy, use --dashboard --port 8080 and open the address printed. The server exposes only the HTML dashboard. This independent view uses its own controls and 2400 bundled cases. Set the desired volume inside the page. The diary is local to the browser and port. Export before switching ports.

## Development

Read MODEL.md for algorithms, limitations and map credits. main.py provides the command line. benchmark.py compares plans. planner.py checks each commuter group. expansion.py creates extra routes. network.py loads the offline road graph.

    python -m unittest
    python build.py
    python results.py

Tests check terminal runs and bundled cases. Rebuild only after editing the model or template. The last two commands regenerate the dashboard, case data and benchmark CSV.
