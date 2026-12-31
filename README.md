# monitoring-alerts-tests

# PySentinel – Automated Web Intelligence & System Monitor

## Project Overview

PySentinel is a Python-based monitoring application
that checks computer system health and website availability.

Week 4 upgrades the project with automatic monitoring,
failure alerts, recovery detection, an HTML dashboard
and automated testing.

## Features

- Disk space monitoring
- Folder size monitoring
- Large file detection
- Website availability checking
- Automatic monitoring every 60 seconds
- Alerts after two consecutive failures
- Recovery notifications
- Alert logging
- HTML status dashboard
- Website uptime report
- Automated testing using pytest

## Technologies Used

- Python
- Requests
- HTML
- CSS
- JSON
- CSV
- Pytest
- Unittest Mock

## Installation

Install the required packages:

```bash
pip install -r requirements.txt
```

## How to Run

Normal monitoring:

```bash
python main.py
```

Automatic monitoring:

```bash
python main.py watch --every 60
```

Website uptime report:

```bash
python main.py report
```

Failure summary:

```bash
python main.py summary
```

## Automated Testing

Run the following command:

```bash
pytest -v
```

The tests check alert thresholds, failure counters,
recovery messages, uptime calculations and website failures
using mocked network requests.

## Configuration

Edit config.json to configure:

- Website URLs
- Disk path
- Folder paths
- Website timeout
- Response time threshold
- Folder size threshold
- File size threshold

## Output Files

- history.json – Monitoring history
- uptime.csv – Website uptime records
- alerts.log – Failure and recovery alerts
- status.html – HTML monitoring dashboard

## Screenshots

Add your terminal screenshot here.

Add your dashboard screenshot here.

Add your pytest screenshot here.

## Conclusion

PySentinel automates system and website monitoring.
It detects repeated failures, identifies recovery
and displays monitoring results through an HTML dashboard.

This project demonstrates Python automation,
monitoring, testing and report generation.
