# File Integrity Monitor

A Python command-line tool that detects unauthorized changes to files by
tracking SHA-256 hashes. Commonly used in cybersecurity to spot tampering,
malware injection, or accidental modification of critical files and
directories.

## Overview

The tool works in three stages:

1. **Init** — scan a directory and save a baseline snapshot (hash, size,
   modified time for every file).
2. **Check** — rescan the directory and compare it against the saved
   baseline, reporting any modified, added, or removed files.
3. **Watch** — continuously repeat the check on a set interval, so changes
   are caught in near real time.

## Features

- SHA-256 hashing for reliable tamper detection
- Detects **modified**, **added**, and **removed** files
- One-time check mode or continuous watch mode
- JSON baseline file that's human-readable and portable
- Graceful handling of unreadable or locked files
- Full unit test suite included

## Requirements

- Python 3.8+ (uses only the standard library — no external dependencies)

## Installation

```bash
git clone https://github.com/amanyadav889/Port-Scanner.git
cd Port-Scanner
```

## Usage

**1. Create a baseline** for the folder you want to monitor:

```bash
python file_integrity_monitor.py --init --path ./watched_folder
```

**2. Check** the folder against the baseline at any time:

```bash
python file_integrity_monitor.py --check --path ./watched_folder
```

**3. Continuously watch** the folder (checks every 10 seconds by default):

```bash
python file_integrity_monitor.py --watch --path ./watched_folder --interval 10
```

### CLI Options

| Flag         | Description                                  | Default          |
|--------------|-----------------------------------------------|-------------------|
| `--path`     | Directory or file to monitor (required)       | —                 |
| `--baseline` | Path to the baseline JSON file                | `baseline.json`   |
| `--init`     | Create a new baseline                         | —                 |
| `--check`    | Run a single check against the baseline       | —                 |
| `--watch`    | Continuously monitor at `--interval` seconds  | —                 |
| `--interval` | Seconds between checks in watch mode          | `10`              |

## Sample Output

```
[*] Scanning ./watched_folder to build baseline...
[+] Baseline saved to baseline.json (12 files tracked)

[2026-07-24 23:10:02] Integrity check for: ./watched_folder
  ⚠ MODIFIED (1):
      ./watched_folder/config.ini
  + ADDED (1):
      ./watched_folder/new_script.py
```

## Running Tests

```bash
python -m unittest test_file_integrity_monitor.py -v
```

## Project Structure

```
Port-Scanner/
├── file_integrity_monitor.py       # Main monitoring script
├── test_file_integrity_monitor.py  # Unit tests
└── README.md                        # Project documentation
```

## Author

Aman

**Intern ID:** CITS7652
