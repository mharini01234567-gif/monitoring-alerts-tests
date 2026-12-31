
import argparse
import csv
import json
import time
import webbrowser
from datetime import datetime
from pathlib import Path

from checks import (
    DiskSpaceCheck,
    FolderSizeCheck,
    LargeFileCheck,
    WebsiteCheck
)
from config import load_config

BASE_DIR = Path(__file__).resolve().parent

HISTORY_FILE = BASE_DIR / "history.json"
UPTIME_FILE = BASE_DIR / "uptime.csv"
ALERT_FILE = BASE_DIR / "alerts.log"
HTML_FILE = BASE_DIR / "status.html"

failures = {}


def calculate_uptime(total, up):
    if total == 0:
        return 0
    return (up / total) * 100


def build_checks(config):
    checks = [
        DiskSpaceCheck(
            config["disk_path"],
            config["min_free_percent"],
            config.get("fail_free_percent", 5)
        )
    ]

    for folder in config["folders_to_watch"]:
        checks.append(
            FolderSizeCheck(
                folder,
                config["max_folder_mb"],
                config.get("fail_folder_mb")
            )
        )

        checks.append(
            LargeFileCheck(
                folder,
                config["max_file_mb"],
                config.get("fail_file_mb")
            )
        )

    for site in config.get("sites", []):
        if isinstance(site, str):
            url = site
            expected_word = None
        else:
            url = site.get("url", "")
            expected_word = site.get("expected_word")

        checks.append(
            WebsiteCheck(
                url,
                config.get("website_timeout_seconds", 5),
                config.get("slow_response_ms", 2000),
                expected_word
            )
        )

    return checks


def check_alert(name, status):
    count = failures.get(name, 0)

    if status == "FAIL":
        count += 1
        failures[name] = count

        if count == 2:
            message = f"ALERT: {name} failed twice consecutively!"
            print(message)

            with open(ALERT_FILE, "a", encoding="utf-8") as file:
                file.write(message + "\n")

    else:
        if count >= 2:
            message = f"RECOVERED: {name} is working again!"
            print(message)

            with open(ALERT_FILE, "a", encoding="utf-8") as file:
                file.write(message + "\n")

        failures[name] = 0


def save_history(results, timestamp):
    history = []

    if HISTORY_FILE.exists():
        try:
            history = json.loads(
                HISTORY_FILE.read_text(encoding="utf-8")
            )
        except (json.JSONDecodeError, OSError):
            history = []

    history.append({
        "timestamp": timestamp,
        "results": results
    })

    HISTORY_FILE.write_text(
        json.dumps(history[-50:], indent=2),
        encoding="utf-8"
    )


def save_uptime(results, timestamp):
    websites = [
        item for item in results if "url" in item
    ]

    if not websites:
        return

    fields = [
        "timestamp",
        "url",
        "status_code",
        "response_ms",
        "status",
        "detail"
    ]

    new_file = (
        not UPTIME_FILE.exists()
        or UPTIME_FILE.stat().st_size == 0
    )

    with open(UPTIME_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)

        if new_file:
            writer.writeheader()

        for item in websites:
            writer.writerow({
                key: timestamp if key == "timestamp"
                else item.get(key, "")
                for key in fields
            })


def create_html(results, timestamp):
    rows = ""

    for result in results:
        status = result["status"]

        if status == "OK":
            color = "green"
        elif status == "WARN":
            color = "orange"
        else:
            color = "red"

        name = result["name"]
        detail = result["detail"]

        rows += f"""
        <tr>
            <td>{name}</td>
            <td style="color:{color}; font-weight:bold;">
                {status}
            </td>
            <td>{detail}</td>
        </tr>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>PySentinel Dashboard</title>
        <meta http-equiv="refresh" content="60">

        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #f4f0ff;
                padding: 30px;
            }}

            h1 {{
                color: #7040a0;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                background: white;
            }}

            th, td {{
                padding: 12px;
                border: 1px solid #ddd;
                text-align: left;
            }}

            th {{
                background: #7040a0;
                color: white;
            }}
        </style>
    </head>

    <body>
        <h1>PySentinel Status Dashboard</h1>

        <p>Last Checked: {timestamp}</p>

        <table>
            <tr>
                <th>Check Name</th>
                <th>Status</th>
                <th>Details</th>
            </tr>

            {rows}
        </table>

    </body>
    </html>
    """

    HTML_FILE.write_text(html, encoding="utf-8")


def run_checks(checks):
    results = []

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    print("\n========== PYSENTINEL ==========")
    print("Time:", timestamp)

    for check in checks:
        result = check.run()
        results.append(result)

        print(
            f"[{result['status']}] "
            f"{result['name']}: {result['detail']}"
        )

        check_alert(
            result["name"],
            result["status"]
        )

    save_history(results, timestamp)
    save_uptime(results, timestamp)
    create_html(results, timestamp)

    print("\nHTML dashboard updated.")

    return results


def watch(checks, every):
    print("PySentinel Watch Mode Started")
    print("Checking every", every, "seconds")
    print("Press CTRL+C to stop.")

    try:
        webbrowser.open(HTML_FILE.resolve().as_uri())

        while True:
            run_checks(checks)

            print(
                f"\nNext monitoring round in {every} seconds..."
            )

            time.sleep(every)

    except KeyboardInterrupt:
        print("\nPySentinel stopped safely. Goodbye!")


def uptime_report():
    if not UPTIME_FILE.exists():
        print("No uptime data available.")
        return

    stats = {}

    with open(UPTIME_FILE, "r", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            url = row["url"]

            if url not in stats:
                stats[url] = {
                    "total": 0,
                    "up": 0
                }

            stats[url]["total"] += 1

            code = int(row["status_code"] or 0)

            if 200 <= code < 300:
                stats[url]["up"] += 1

    print("\nWEBSITE UPTIME REPORT")

    for url, data in stats.items():
        uptime = calculate_uptime(
            data["total"],
            data["up"]
        )

        print(url)
        print(f"Uptime: {uptime:.2f}%")
        print("Total checks:", data["total"])
        print("------------------------")


def print_summary():
    if not HISTORY_FILE.exists():
        print("No monitoring history available.")
        return

    history = json.loads(
        HISTORY_FILE.read_text(encoding="utf-8")
    )

    print("\nFAILURE SUMMARY")

    for record in history:
        for result in record["results"]:
            if result["status"] == "FAIL":
                print(result["name"], "-", result["detail"])


def main():
    parser = argparse.ArgumentParser(
        description="PySentinel Monitor"
    )

    parser.add_argument(
        "mode",
        nargs="?",
        default="run",
        choices=["run", "watch", "report", "summary"]
    )

    parser.add_argument(
        "--every",
        type=int,
        default=60
    )

    args = parser.parse_args()

    if args.every <= 0:
        parser.error("--every must be greater than zero")

    config = load_config()
    checks = build_checks(config)

    if args.mode == "watch":
        watch(checks, args.every)

    elif args.mode == "report":
        uptime_report()

    elif args.mode == "summary":
        print_summary()

    else:
        run_checks(checks)


if __name__ == "__main__":
    main()
