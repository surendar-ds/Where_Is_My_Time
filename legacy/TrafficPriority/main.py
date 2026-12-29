"""Offline Bengaluru traffic simulator. Run python main.py --help."""
import argparse
import csv
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SLOTS = ("09:00", "09:15", "09:30", "09:45")
ROUTES = "ABCDEFG"


def arguments(argv=None):
    parser = argparse.ArgumentParser(description="Where Is My Time?  |  Offline traffic simulator")
    parser.add_argument("--cars", type=int, default=1800, help="1200 to 3000 in steps of 20 (default 1800)")
    parser.add_argument("--participation", type=int, default=100, help="percentage of willing drivers, 0 to 100 (default 100)")
    parser.add_argument("--minimum", type=float, choices=[0.5, 1, 2], default=0.5, help="minimum net minutes saved per changed trip")
    parser.add_argument("--roadworks", action="store_true", help="simulate Outer Ring Road works")
    parser.add_argument("--even", action="store_true", help="use even demand instead of a 09:15 peak")
    parser.add_argument("--early-cost", type=int, choices=[1, 5, 15], help="allow a 15-minute earlier start at this cost in minutes")
    parser.add_argument("--csv", type=Path, help="create a new CSV of commuter groups")
    parser.add_argument("--priority", action="store_true", help="serve the separate emergency priority simulator")
    parser.add_argument("--dashboard", action="store_true", help="serve the independent interactive dashboard on localhost")
    parser.add_argument("--port", type=int, default=8000, help="dashboard port (default 8000)")
    args = parser.parse_args(argv)
    if not 1200 <= args.cars <= 3000 or args.cars % 20:
        parser.error("Choose a multiple of 20 between 1200 and 3000.")
    if not 0 <= args.participation <= 100:
        parser.error("Participation must be between 0 and 100.")
    if not 1 <= args.port <= 65535:
        parser.error("Choose a port between 1 and 65535.")
    if args.priority and args.dashboard:
        parser.error("Choose --priority or --dashboard.")
    if (args.dashboard or args.priority) and args.csv:
        parser.error("Export with --csv in terminal mode, without --dashboard.")
    return args


def simulate(args):
    # Recompute from the local road graph. No precomputed dashboard data needed.
    from benchmark import matched
    for key, result in matched(args.cars, args.participation, int(args.roadworks),
                               args.minimum, int(args.even)):
        if key.split("-")[-1] == str(args.early_cost):
            return result
    raise ValueError("Unsupported schedule cost")


def report(args, data):
    from benchmark import minutes
    rows = data["rows"]
    n = args.cars
    original = sum(r[4] * r[5] for r in rows) / n
    drive = minutes(data, None) / n
    net = minutes(data, args.early_cost) / n
    changed = sum(r[4] for r in rows if r[:2] != r[2:4])
    earlier = sum(r[4] for r in rows if r[0] != r[2])
    print("\nWHERE IS MY TIME?  |  BTM Layout to Koramangala  |  09:00-10:00 IST")
    print(f"{n:,} cars  |  {args.participation}% participation  |  "
          f"{'even demand' if args.even else '09:15 peak'}  |  roadworks {'on' if args.roadworks else 'off'}")
    print(f"Minimum saving: {args.minimum:g} min  |  "
          + (f"early start cost: {args.early_cost} min" if args.early_cost else "fixed departures"))
    print(f"\nOriginal average       {original:8.2f} min")
    print(f"Previous plan incl cost{data['previous']:8.2f} min")
    print(f"Planned driving        {drive:8.2f} min")
    print(f"Planned incl cost      {net:8.2f} min")
    print(f"Net reduction          {100*(1-net/original):8.2f}% vs original")
    print(f"Collective saving      {(original-net)*n/60:8.2f} driver-hours")
    print(f"Changed trips: {changed}  |  Earlier departures: {earlier}")
    print("\nPlanned cars per route")
    print("Time  " + "".join(f"{v:>6}" for v in ROUTES) + "  Total")
    for slot, loads in zip(SLOTS, data["loads"]):
        print(f"{slot} " + "".join(f"{v:6}" for v in loads) + f"{sum(loads):7}")
    print("Total " + "".join(f"{sum(v):6}" for v in zip(*data['loads'])) + f"{n:7}")
    print("\nSimulated traffic on OpenStreetMap roads. Do not use for navigation.")


def export(path, data, cost):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["usual_time_IST", "usual_route", "planned_time_IST", "planned_route",
                         "cars", "usual_min", "planned_drive_min", "schedule_cost_min", "net_saved_min_per_driver"])
        for s, i, d, j, count, before, after in data["rows"]:
            penalty = (s - d) * (cost or 0)
            writer.writerow([SLOTS[s], ROUTES[i], SLOTS[d], ROUTES[j], count,
                             round(before, 5), round(after, 5), penalty, round(before-after-penalty, 5)])
    print(f"Saved {path.resolve()}")


def dashboard(port, priority=False):
    page = (ROOT / ("priority/EmergencyPlanner.html" if priority else "TrafficPlanner.html")).read_bytes()

    class Dashboard(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.split("?")[0] not in ("/", "/TrafficPlanner.html"):
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)

    with HTTPServer(("127.0.0.1", port), Dashboard) as server:
        print(f"Open http://127.0.0.1:{port}/ in your browser. Press Ctrl+C to stop.", flush=True)
        server.serve_forever()


def main():
    args = arguments()
    try:
        if args.dashboard or args.priority:
            dashboard(args.port, args.priority)
        else:
            data = simulate(args)
            report(args, data)
            if args.csv:
                export(args.csv, data, args.early_cost)
    except FileExistsError:
        raise SystemExit("CSV already exists. Choose a different output name.")
    except OSError as error:
        raise SystemExit(str(error) + (" Try --port 8080 if the port is busy." if args.dashboard else ""))
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
