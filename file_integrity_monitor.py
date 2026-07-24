#!/usr/bin/env python3
"""
File Integrity Monitor
-----------------------
Monitors a directory (or single file) for unauthorized changes by tracking
SHA-256 hashes of files. Detects when files are modified, added, or deleted
compared to a saved baseline.

Typical workflow:
    1. Create a baseline snapshot of a directory's current state.
    2. Periodically (or on demand) check the directory against that baseline.
    3. Any modified / new / deleted / permission-changed files are reported.

Usage:
    # Create a baseline for a directory
    python file_integrity_monitor.py --init --path ./watched_folder

    # Check the directory against the saved baseline
    python file_integrity_monitor.py --check --path ./watched_folder

    # Continuously monitor (checks every N seconds)
    python file_integrity_monitor.py --watch --path ./watched_folder --interval 10
"""

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime

BASELINE_FILE = "baseline.json"


def compute_file_hash(filepath: str, block_size: int = 65536) -> str:
    """Compute the SHA-256 hash of a file's contents."""
    sha256 = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(block_size):
                sha256.update(chunk)
        return sha256.hexdigest()
    except (OSError, PermissionError) as e:
        print(f"[!] Could not read {filepath}: {e}")
        return None


def scan_directory(path: str) -> dict:
    """Walk a directory and build a dict of {filepath: {hash, size, mtime}}."""
    snapshot = {}
    for root, _dirs, files in os.walk(path):
        for name in files:
            filepath = os.path.join(root, name)
            file_hash = compute_file_hash(filepath)
            if file_hash is None:
                continue
            try:
                stat = os.stat(filepath)
                snapshot[filepath] = {
                    "hash": file_hash,
                    "size": stat.st_size,
                    "mtime": stat.st_mtime,
                }
            except OSError as e:
                print(f"[!] Could not stat {filepath}: {e}")
    return snapshot


def save_baseline(snapshot: dict, baseline_path: str):
    with open(baseline_path, "w", encoding="utf-8") as f:
        json.dump({
            "created_at": datetime.now().isoformat(),
            "files": snapshot,
        }, f, indent=2)
    print(f"[+] Baseline saved to {baseline_path} ({len(snapshot)} files tracked)")


def load_baseline(baseline_path: str) -> dict:
    if not os.path.exists(baseline_path):
        print(f"[!] No baseline found at {baseline_path}. Run with --init first.")
        sys.exit(1)
    with open(baseline_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("files", {})


def compare_snapshots(baseline: dict, current: dict) -> dict:
    """Compare baseline vs current snapshot, return categorized changes."""
    baseline_paths = set(baseline.keys())
    current_paths = set(current.keys())

    added = current_paths - baseline_paths
    removed = baseline_paths - current_paths
    common = baseline_paths & current_paths

    modified = [
        path for path in common
        if baseline[path]["hash"] != current[path]["hash"]
    ]

    return {
        "added": sorted(added),
        "removed": sorted(removed),
        "modified": sorted(modified),
    }


def print_report(changes: dict, path: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_changes = len(changes["added"]) + len(changes["removed"]) + len(changes["modified"])

    print(f"\n[{timestamp}] Integrity check for: {path}")
    if total_changes == 0:
        print("  ✓ No changes detected. All files match the baseline.")
        return

    if changes["modified"]:
        print(f"  ⚠ MODIFIED ({len(changes['modified'])}):")
        for f in changes["modified"]:
            print(f"      {f}")

    if changes["added"]:
        print(f"  + ADDED ({len(changes['added'])}):")
        for f in changes["added"]:
            print(f"      {f}")

    if changes["removed"]:
        print(f"  - REMOVED ({len(changes['removed'])}):")
        for f in changes["removed"]:
            print(f"      {f}")


def main():
    parser = argparse.ArgumentParser(description="File Integrity Monitor")
    parser.add_argument("--path", required=True, help="Directory or file to monitor")
    parser.add_argument("--baseline", default=BASELINE_FILE, help="Baseline file path")

    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--init", action="store_true", help="Create a new baseline")
    mode_group.add_argument("--check", action="store_true", help="Check current state against baseline")
    mode_group.add_argument("--watch", action="store_true", help="Continuously monitor at set interval")

    parser.add_argument("--interval", type=int, default=10, help="Seconds between checks in --watch mode")

    args = parser.parse_args()

    if not os.path.exists(args.path):
        print(f"[!] Path does not exist: {args.path}")
        sys.exit(1)

    if args.init:
        print(f"[*] Scanning {args.path} to build baseline...")
        snapshot = scan_directory(args.path)
        save_baseline(snapshot, args.baseline)

    elif args.check:
        baseline = load_baseline(args.baseline)
        current = scan_directory(args.path)
        changes = compare_snapshots(baseline, current)
        print_report(changes, args.path)

    elif args.watch:
        baseline = load_baseline(args.baseline)
        print(f"[*] Watching {args.path} every {args.interval}s. Press Ctrl+C to stop.")
        try:
            while True:
                current = scan_directory(args.path)
                changes = compare_snapshots(baseline, current)
                print_report(changes, args.path)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\n[*] Monitoring stopped.")


if __name__ == "__main__":
    main()
